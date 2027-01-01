# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 The ZeroNode authors
"""Attacks that once worked: replayed handshakes, a removed group member coming back with a new identity, many
password tries at once — and members' keys lost at a restart."""

import asyncio
import json
import os
import secrets
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

import pytest

os.environ["ZERONODE_HOME"] = tempfile.mkdtemp(prefix="zn-security-")
os.environ["ZERONODE_NO_AUTO_SETUP"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import zeronode as zn  # noqa: E402
from zeronode_parts import webui  # noqa: E402

ONION_B, ONION_M = "b" * 56 + ".onion", "m" * 56 + ".onion"


# -- handshakes -----------------------------------------------------------------------------------------------------
class Node:
    def __init__(self, onion=""):
        self.identity, self.sent, self.log = zn.generate_identity(), [], []
        self.registry = zn.PeerRegistry()
        self.session = zn.PeerSessionManager(self.identity, self.registry, lambda addr, data: self.sent.append((addr, data)),
                                             lambda _tag, text: self.log.append(text))
        self.session.own_onion = lambda: onion
        self.id = self.identity.node_id

    def hello_to(self, host, port=9944):
        self.session.initiate(host, port, quiet=True)
        return self.sent[-1][1]


def connect(a, b, host=ONION_B, conn=("127.0.0.1", 50001)):
    b.session.handle(a.hello_to(host), conn)
    a.session.handle(b.sent[-1][1], (host, 9944))
    return a.registry.get(b.id), b.registry.get(a.id)


def edited(data, **changes):
    return zn.encode_message({**zn.decode_message(data), **changes})


def old_style(monkeypatch, make):
    """What ZeroNode 8.2.0 sends: a plain random nonce, no "to"."""
    with monkeypatch.context() as patch:
        patch.setattr(zn, "bound_nonce", lambda _ts, _to: secrets.token_bytes(32).hex())
        data = zn.decode_message(make())
    data.pop("to")
    return zn.encode_message(data)


def test_handshake_works_over_onion_and_rekeys_on_an_inbound_connection():
    a, b = Node(), Node(ONION_B)
    at_a, at_b = connect(a, b)
    assert at_a.tx_key == at_b.rx_key and at_a.rx_key == at_b.tx_key
    hello = b.hello_to("127.0.0.1", 50001)  # B only knows A's temporary local port
    assert zn.decode_message(hello)["to"] == f"node:{a.id}"
    a.session.handle(hello, (ONION_B, 9944))
    b.session.handle(a.sent[-1][1], ("127.0.0.1", 50001))
    assert a.registry.get(b.id).tx_key == b.registry.get(a.id).rx_key != b""


def test_hello_for_someone_else_is_refused():
    a, b = Node(), Node(ONION_B)
    _at_a, at_b = connect(a, b)
    keys = at_b.tx_key
    captured = a.hello_to(ONION_M)  # A dialed M; M passes it on to B at once
    b.sent.clear()
    b.session.handle(captured, ("127.0.0.1", 666))
    b.session.handle(edited(captured, to=f"onion:{ONION_B}"), ("127.0.0.1", 666))
    b.session.handle(edited(captured, to=""), ("127.0.0.1", 666))
    assert not b.sent and at_b.address == "127.0.0.1:50001" and at_b.tx_key == keys


def test_old_hello_cant_be_dated_anew(monkeypatch):
    a = Node()
    captured = a.hello_to(ONION_B)
    real = time.time
    monkeypatch.setattr(zn.time, "time", lambda: real() + 86400)
    b = Node(ONION_B)  # (restarted: no memory of used nonces)
    for data in (captured, edited(captured, ts=zn.time.time()), edited(captured, ts=float("nan"))):
        b.session.handle(data, ("127.0.0.1", 666))
    assert b.registry.count() == 0 and not b.sent


def test_a_new_handshake_cant_pass_as_an_old_style_one():
    a, b = Node(), Node(ONION_B)
    captured = a.hello_to(ONION_M)
    nonce = zn.decode_message(captured)["nonce"]
    for spelling in (nonce.upper(), nonce[:2] + " " + nonce[2:], " " + nonce):
        assert bytes.fromhex(spelling) == bytes.fromhex(nonce)
        b.session.handle(edited(captured, nonce=spelling), ("127.0.0.1", 666))
    assert b.registry.count() == 0


def test_older_versions_still_connect_but_not_in_an_updated_nodes_name(monkeypatch):
    a, b = Node(), Node(ONION_B)
    before_update = old_style(monkeypatch, lambda: a.hello_to(ONION_M))
    b.session.handle(old_style(monkeypatch, lambda: a.hello_to(ONION_B)), ("127.0.0.1", 50001))
    assert b.registry.get(a.id) is not None                       # 8.2.0 → new
    # new → 8.2.0: the old check only looks at the signature over the same transcript
    hello = zn.decode_message(a.hello_to(ONION_B))
    transcript = zn._hello_transcript(hello["node"], hello["ed"], hello["x"], hello["nonce"], hello["port"], hello["e"])
    zn.Ed25519PublicKey.from_public_bytes(bytes.fromhex(hello["ed"])).verify(bytes.fromhex(hello["sig"]), transcript)
    assert len(bytes.fromhex(hello["nonce"])) == 32
    _at_a, at_b = connect(a, b)                                   # A updated
    b.session.handle(before_update, ("127.0.0.1", 666))
    assert at_b.address == "127.0.0.1:50001"
    monkeypatch.setattr(zn, "HANDSHAKE_ACCEPT_UNBOUND", False)
    late = Node(ONION_B)
    late.session.handle(before_update, ("127.0.0.1", 50001))
    assert late.registry.count() == 0


# -- groups ---------------------------------------------------------------------------------------------------------
class Net:
    """Group members on a direct wire: messages are queued and delivered in order."""

    def __init__(self, tmp_path):
        self.tmp, self.queue, self.nodes, self.linked = tmp_path, [], {}, {}

    def add(self, name):
        node = type("Member", (), {})()
        node.identity = zn.generate_identity()
        node.id, node.home, node.peers, node.rekeyed = node.identity.node_id, self.tmp / name, {}, []
        node.groups = zn.GroupManager(node.home)
        registry = zn.PeerRegistry()
        registry.all = lambda: list(node.peers.values())
        registry.get = node.peers.get
        wire = type("Wire", (), {"send_to_peer": lambda _s, peer, message, via=None: self.queue.append(
            (node.id, peer.node_id, json.loads(json.dumps(message))))})()
        node.disc = zn.ContentDiscovery(zn.ContentStore(), registry, wire, lambda *_: None, group_manager=node.groups,
                                        node_id=node.id, identity=node.identity)
        node.disc.on_rekey = node.rekeyed.append
        node.disc.add_group_peer_listener(node.disc.send_governance_to)  # (the app does this first when they meet)
        self.nodes[node.id] = node
        return node

    def link(self, a, b):
        key = secrets.token_bytes(32)
        for me, other in ((a, b), (b, a)):
            me.peers[other.id] = zn.PeerRecord(
                node_id=other.id, address="127.0.0.1:1", ed_public_raw=other.identity.ed_public_raw,
                x_public_raw=other.identity.x_public_raw, session_key=key, tx_key=b"", rx_key=b"")
        for me, other in ((a, b), (b, a)):
            me.disc.send_membership_proofs(me.peers[other.id])
        self.run()

    def unlink(self, a, b):
        a.peers.pop(b.id), b.peers.pop(a.id)

    def run(self):
        for _ in range(5000):
            if not self.queue:
                return
            sender, to, message = self.queue.pop(0)
            node = self.nodes[to]
            if sender in node.peers:
                node.disc.incoming(message, node.peers[sender])
        raise AssertionError("the nodes never stop talking")

    def remove(self, by, gid, target, action="kick"):
        """What the app does when someone clicks "remove" / "ban"."""
        assert by.groups.apply_remote_governance(gid, action, target.id, None, by.id)
        envelope = zn.build_group_governance(by.identity, by.groups.get(gid), action, target.id)
        by.groups.gov_remember(gid, envelope)
        by.disc.gossip_governance(gid, envelope)
        by.disc.rekey_if_due(gid, force=True)
        self.run()


@pytest.fixture
def club(tmp_path, monkeypatch):
    real, last = time.time, [0.0]

    def ticking():  # Windows' clock can stand still for 16 ms; two changes of the same thing need two times
        last[0] = max(real(), last[0] + 0.001)
        return last[0]

    monkeypatch.setattr(zn.time, "time", ticking)
    net = Net(tmp_path)
    owner, admin, member, bad = (net.add(n) for n in ("owner", "admin", "member", "bad"))
    group = owner.groups.create_group("Club", owner=owner.id)
    net.gid = group.group_id
    net.uri = zn.build_group_join_uri(group.name, group.secret.hex(), group.salt.hex(), owner=owner.id)
    for node in (admin, member, bad):
        node.groups.join_from_uri(net.uri)
    for node in (admin, member, bad):
        net.link(owner, node)
    net.link(admin, member)
    net.link(admin, bad)
    owner.groups.apply_remote_governance(net.gid, "promote", admin.id, None, owner.id)
    promote = zn.build_group_governance(owner.identity, group, "promote", admin.id)
    owner.groups.gov_remember(net.gid, promote)
    owner.disc.gossip_governance(net.gid, promote)
    net.run()
    assert member.groups.role_of(net.gid, admin.id) == "admin"
    return net, owner, admin, member, bad


def comes_back(net, *through):
    """The removed person with a new identity and everything they still have: the old key."""
    again = net.add("again" + secrets.token_hex(3))
    again.groups.join_from_uri(net.uri)
    for node in through:
        net.link(again, node)
    return again, [node.disc.peer_in_group(net.gid, node.peers[again.id]) for node in through]


@pytest.mark.parametrize("action", ["kick", "ban"])
def test_removed_by_the_owner_cant_return_with_a_new_identity(club, action):
    net, owner, admin, member, bad = club
    old = owner.groups.get(net.gid).secret
    net.remove(owner, net.gid, bad, action)
    new = owner.groups.get(net.gid).secret
    assert new != old and owner.rekeyed == [net.gid]
    assert admin.groups.get(net.gid).secret == member.groups.get(net.gid).secret == new
    assert bad.groups.get(net.gid).secret == old
    again, let_in = comes_back(net, owner, admin, member)
    assert let_in == [False] * 3 and again.groups.get(net.gid).secret == old
    assert owner.disc.peer_in_group(net.gid, owner.peers[member.id])
    assert member.disc.peer_in_group(net.gid, member.peers[owner.id])


def test_removed_by_an_admin_the_owner_changes_the_key(club):
    net, owner, admin, member, bad = club
    net.unlink(admin, member)  # the member only hears of it through the owner
    net.remove(admin, net.gid, bad)
    keys = {n.groups.get(net.gid).secret for n in (owner, admin, member)}
    assert len(keys) == 1 and bad.groups.get(net.gid).secret not in keys
    assert member.groups.is_banned(net.gid, bad.id) and not owner.groups.rekey_pending()


def test_while_the_owner_is_offline_nobody_unknown_gets_in(club, monkeypatch):
    net, owner, admin, member, bad = club
    old = owner.groups.get(net.gid).secret
    for node in (admin, member, bad):
        net.unlink(owner, node)
    net.remove(admin, net.gid, bad)
    assert admin.groups.get(net.gid).secret == old and admin.groups.rekey_pending() == [net.gid]
    assert zn.GroupManager(admin.home).rekey_pending() == [net.gid]  # still known after a restart
    _again, let_in = comes_back(net, admin, member)
    assert let_in == [False, False]
    assert admin.disc.peer_in_group(net.gid, admin.peers[member.id])  # known members aren't affected
    net.link(owner, admin)
    net.link(owner, member)
    assert owner.groups.get(net.gid).secret == admin.groups.get(net.gid).secret == member.groups.get(net.gid).secret != old
    assert not admin.groups.rekey_pending()


def test_an_absent_owner_doesnt_close_the_group_for_ever(club, monkeypatch):
    net, owner, admin, _member, bad = club
    net.unlink(owner, admin)
    net.remove(admin, net.gid, bad)
    admin.groups.get(net.gid).rekey_due -= zn.GROUP_REKEY_HOLD_S + 1
    assert comes_back(net, admin)[1] == [True]


def test_admin_removals_close_together_share_one_key_change(club):
    net, owner, admin, member, bad = club
    epoch = owner.groups.get(net.gid).secret_epoch
    net.remove(admin, net.gid, bad)
    net.remove(admin, net.gid, member)
    assert owner.groups.get(net.gid).secret_epoch == epoch + 1 and owner.groups.rekey_pending() == [net.gid]
    owner.disc._rekeyed_at[net.gid] -= zn.GROUP_REKEY_MIN_INTERVAL_S
    assert owner.disc.rekey_if_due(net.gid) and not owner.disc.rekey_if_due(net.gid)
    net.run()
    assert admin.groups.get(net.gid).secret == owner.groups.get(net.gid).secret != member.groups.get(net.gid).secret


def test_key_change_keeps_a_switched_off_invite_off(club):
    net, owner, admin, member, bad = club
    owner.groups.apply_remote_governance(net.gid, "invite", "", False, owner.id)
    net.remove(owner, net.gid, bad)
    assert [n.groups.get(net.gid).invite_enabled for n in (owner, admin, member)] == [False] * 3


def test_offline_member_and_unbanned_member_get_the_new_key(club):
    net, owner, admin, member, bad = club
    net.unlink(owner, member)
    net.unlink(admin, member)
    net.remove(owner, net.gid, bad)
    for _ in range(5):  # several changes missed
        owner.groups.rotate_secret(net.gid)
        owner.groups.gov_remember(net.gid, zn.build_group_governance(owner.identity, owner.groups.get(net.gid), "rotate_secret"))
    net.link(owner, member)
    assert member.groups.get(net.gid).secret == owner.groups.get(net.gid).secret
    owner.groups.apply_remote_governance(net.gid, "unban", bad.id, None, owner.id)
    pardon = zn.build_group_governance(owner.identity, owner.groups.get(net.gid), "unban", bad.id)
    owner.groups.gov_remember(net.gid, pardon)
    owner.disc.gossip_governance(net.gid, pardon)
    net.run()
    assert bad.groups.get(net.gid).secret == owner.groups.get(net.gid).secret


def test_app_revokes_limited_invites_of_that_group_only():
    settings = {"invite_tickets": {"t1": {"group": "g1"}, "t2": {"group": "g2"}}}
    app = type("App", (), {})()
    app.settings = type("S", (), {"get": lambda _s, k: settings[k], "set": lambda _s, k, v: settings.update({k: v})})()
    app.runtime = type("R", (), {"post_to_ui": lambda *_: None})()
    app._post_log, app._refresh_group_page = lambda *_: None, None
    zn.ZeroNodeApp._on_group_rekeyed(app, "g1")
    assert settings["invite_tickets"] == {"t2": {"group": "g2"}}


def test_member_keys_survive_a_restart(tmp_path):
    groups, friend, x_key = zn.GroupManager(tmp_path), "ab" * 32, "cd" * 32
    gid = groups.create_group("Club", owner="ef" * 32).group_id
    groups.add_member(gid, friend, x_key=x_key)
    groups.add_member(gid, "12" * 32)
    again = zn.GroupManager(tmp_path).get(gid)
    assert again.members[friend]["x"] == x_key and "x" not in again.members["12" * 32]
    meta = next((tmp_path / "groups").glob("*.meta.json"))
    saved = json.loads(meta.read_text(encoding="utf-8"))
    assert all(isinstance(seen, (int, float)) for seen in saved["members"].values())  # older versions still read it
    del saved["member_keys"], saved["rekey_due"]                                     # …and their files load here
    meta.write_text(json.dumps(saved), encoding="utf-8")
    assert set(zn.GroupManager(tmp_path).get(gid).members) == {friend, "12" * 32}


# -- web interface --------------------------------------------------------------------------------------------------
def test_many_passwords_at_once_hit_the_limit():
    class Backend(webui.WebBackend):
        stored = webui.hash_web_password("the right password")

        def password_hash(self):
            return self.stored

        def log(self, tag, message):
            pass

    async def scenario():
        server = webui.WebServer(Backend(), "127.0.0.1", 0)
        await server.start()
        port = server.server.sockets[0].getsockname()[1]

        async def login(password):
            reader, writer = await asyncio.open_connection("127.0.0.1", port)
            body = json.dumps({"password": password}).encode()
            writer.write(b"POST /api/login HTTP/1.1\r\nHost: localhost\r\nContent-Length: %d\r\n\r\n" % len(body) + body)
            status = int((await reader.readline()).split()[1])
            writer.close()
            return status

        try:
            assert await login("wrong") == 403 and await login("the right password") == 200
            assert not server.failures  # signing in clears the count
            seen = Counter(await asyncio.gather(*(login(f"guess {i}") for i in range(40))))
            assert seen == {403: webui.WEB_LOGIN_FAILS, 429: 40 - webui.WEB_LOGIN_FAILS}
            assert await login("the right password") == 429
            server.failures = {who: [t - 60 for t in times] for who, times in server.failures.items()}
            assert await login("the right password") == 200
        finally:
            await server.stop()

    asyncio.run(scenario())


# -- clocks that stand still (Windows: up to 16 ms) -------------------------------------------------------------------
def test_two_posts_in_the_same_clock_tick_both_arrive(tmp_path, monkeypatch):
    groups, me = zn.GroupManager(tmp_path), zn.generate_identity()
    gid = groups.create_group("Club", owner=me.node_id).group_id
    now = time.time()
    monkeypatch.setattr(zn.time, "time", lambda: now)
    posts = [groups.make_post(me, gid, "chat", text) for text in ("first", "second", "third")]
    assert len({p["id"] for p in posts}) == 3  # the id also picks the encryption key: never one for two texts
    assert [p.text for p in sorted(groups.log(gid).posts("chat"), key=lambda p: p.ts)] == ["first", "second", "third"]
    monkeypatch.setattr(zn.time, "time", lambda: now - 3600)  # the clock was set back: follow it
    assert groups.make_post(me, gid, "chat", "later")["ts"] == now - 3600


# -- a broken line: one side forgot the session, the other goes on with it ---------------------------------------------
def test_a_forgotten_session_is_reported_and_the_greeting_is_only_for_that_node():
    a, b, other = Node(), Node(ONION_B), Node()
    at_a, _at_b = connect(a, b)
    asked = []
    b.session.on_unknown = lambda node, addr: asked.append((node, addr))
    b.registry.remove(a.id)  # B noticed that the line broke; A didn't
    a.session.send_to_peer(at_a, {"type": "dm", "text": "hi"})
    b.session.handle(a.sent[-1][1], ("127.0.0.1", 50002))
    assert asked == [(a.id, ("127.0.0.1", 50002))]

    b.session.initiate("127.0.0.1", 50002, quiet=True, node_id=a.id)
    greeting = b.sent[-1][1]
    other.session.handle(greeting, ("127.0.0.1", 50003))  # passed on to somebody else: no use
    assert other.registry.get(b.id) is None
    a.session.handle(greeting, (ONION_B, 9944))
    b.session.handle(a.sent[-1][1], ("127.0.0.1", 50002))
    assert a.registry.get(b.id).session_key == b.registry.get(a.id).session_key


def test_a_device_can_say_itself_that_it_is_no_longer_linked(tmp_path):
    friends, friend, device, stranger = (zn.FriendsManager(tmp_path), *(zn.generate_identity() for _ in range(3)))
    friends.request(friend.node_id)
    friends.accepted(friend.node_id, "Ann")
    certs = [zn.make_device_cert(friend, device.node_id), zn.make_device_cert(device, friend.node_id)]
    friends.learn_devices(friend.node_id, certs)
    assert friends.device_owner(device.node_id) == friend.node_id

    class App:
        """Just what _handle_device needs."""
        settings = {"my_devices": {}}
        runtime = type("R", (), {"post_to_ui": staticmethod(lambda *_a: None)})()
        _social_changed = _post_log = staticmethod(lambda *_a: None)
    app = App()
    app.friends = friends

    def says(node, revokes):
        zn.ZeroNodeApp._handle_device(app, "devices", {"type": "devices", "certs": [], "revokes": revokes},
                                      type("P", (), {"node_id": node.node_id, "short_id": node.node_id[:12]})())
        return friends.device_owner(device.node_id)
    revoke = zn.make_device_revoke(device, friend.node_id)
    assert says(stranger, [revoke]) == friend.node_id  # not theirs to say
    assert says(device, [{**revoke, "at": revoke["at"] + 5}]) == friend.node_id  # signature doesn't fit
    assert says(device, [revoke]) == ""
