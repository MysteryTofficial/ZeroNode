# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 The ZeroNode authors
"""Translations of ZeroNode's window and main pages (de, es, fr, hu)."""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Translations of the window (navigation, toolbar, menu, input bar). Pages are English for now.
# ---------------------------------------------------------------------------
LANGUAGES = {"en": "English", "de": "Deutsch", "es": "Español", "fr": "Français", "hu": "Magyar"}
_UI_KEYS = (
    "🏠 Home", "💬 Chats", "👥 People", "🔗 Connected now", "📁 Files", "⇅ Downloads & uploads", "🌐 Websites",
    "🔒 Groups", "⚙ Settings", "🪪 You & your devices", "🛡 Privacy & safety", "🌐 Network & Tor", "⬆ Updates",
    "🎨 Layout & look", "❓ Help", "＋ Add friend", "📤 Share a file", "🌐 New site", "＋ New group",
    "🔑 Join group", "🔗 Invite…", "New tab", "Close tab", "Reload", "Copy page address", "★ Bookmark this site",
    "Transfers", "Downloads folder", "Node identity", "Back up identity…", "Restore identity…",
    "💾 Back up everything…", "💾 Restore a full backup…", "Privacy & Transport", "Help", "Show activity log",
    "🔒 Lock now", "Quit ZeroNode", "Send ➤", "Message {}", "🔎 Search", "Search sites, groups, chats, files…",
    "🩺 Connection doctor", "📊 Data usage", "🔔 Mentions", "📥 Shared with me",
    "🔔 Notifications", "📂 Files & downloads", "🖥 Web interface", "Admin panel", "🏷 Stickers", "🎞 GIFs",
)
_UI_TEXT = {
    "de": ("🏠 Start", "💬 Chats", "👥 Personen", "🔗 Jetzt verbunden", "📁 Dateien", "⇅ Downloads & Uploads",
           "🌐 Webseiten", "🔒 Gruppen", "⚙ Einstellungen", "🪪 Du & deine Geräte", "🛡 Privatsphäre & Sicherheit",
           "🌐 Netzwerk & Tor", "⬆ Updates", "🎨 Layout & Aussehen", "❓ Hilfe", "＋ Freund hinzufügen", "📤 Datei teilen",
           "🌐 Neue Seite", "＋ Neue Gruppe", "🔑 Gruppe beitreten", "🔗 Einladen…", "Neuer Tab", "Tab schließen",
           "Neu laden", "Seitenadresse kopieren", "★ Seite merken", "Übertragungen", "Download-Ordner",
           "Knoten-Identität", "Identität sichern…", "Identität wiederherstellen…", "💾 Alles sichern…",
           "💾 Vollsicherung wiederherstellen…", "Privatsphäre & Übertragung", "Hilfe", "Aktivitätsprotokoll anzeigen",
           "🔒 Jetzt sperren", "ZeroNode beenden", "Senden ➤", "Nachricht an {}", "🔎 Suche", "Seiten, Gruppen, Chats, Dateien suchen…", "🩺 Verbindungsdoktor", "📊 Datenverbrauch", "🔔 Erwähnungen", "📥 Mit mir geteilt", "🔔 Benachrichtigungen", "📂 Dateien & Downloads", "🖥 Weboberfläche", "Verwaltung", "🏷 Sticker", "🎞 GIFs"),
    "es": ("🏠 Inicio", "💬 Chats", "👥 Personas", "🔗 Conectados ahora", "📁 Archivos", "⇅ Descargas y subidas",
           "🌐 Sitios web", "🔒 Grupos", "⚙ Ajustes", "🪪 Tú y tus dispositivos", "🛡 Privacidad y seguridad", "🌐 Red y Tor",
           "⬆ Actualizaciones", "🎨 Diseño y aspecto", "❓ Ayuda", "＋ Añadir amigo", "📤 Compartir archivo",
           "🌐 Nuevo sitio", "＋ Nuevo grupo", "🔑 Unirse a un grupo", "🔗 Invitar…", "Nueva pestaña",
           "Cerrar pestaña", "Recargar", "Copiar dirección de la página", "★ Guardar este sitio", "Transferencias",
           "Carpeta de descargas", "Identidad del nodo", "Copia de la identidad…", "Restaurar identidad…",
           "💾 Copia de todo…", "💾 Restaurar una copia completa…", "Privacidad y transporte", "Ayuda",
           "Mostrar registro de actividad", "🔒 Bloquear ahora", "Salir de ZeroNode", "Enviar ➤", "Mensaje para {}", "🔎 Buscar", "Buscar sitios, grupos, chats, archivos…", "🩺 Diagnóstico de conexión", "📊 Uso de datos", "🔔 Menciones", "📥 Compartido conmigo", "🔔 Notificaciones", "📂 Archivos y descargas", "🖥 Interfaz web", "Administración", "🏷 Stickers", "🎞 GIFs"),
    "fr": ("🏠 Accueil", "💬 Discussions", "👥 Personnes", "🔗 Connectés", "📁 Fichiers", "⇅ Téléchargements",
           "🌐 Sites web", "🔒 Groupes", "⚙ Paramètres", "🪪 Toi et tes appareils", "🛡 Confidentialité et sécurité",
           "🌐 Réseau et Tor", "⬆ Mises à jour", "🎨 Disposition et apparence", "❓ Aide", "＋ Ajouter un ami",
           "📤 Partager un fichier", "🌐 Nouveau site", "＋ Nouveau groupe", "🔑 Rejoindre un groupe", "🔗 Inviter…",
           "Nouvel onglet", "Fermer l'onglet", "Recharger", "Copier l'adresse de la page", "★ Ajouter aux favoris",
           "Transferts", "Dossier des téléchargements", "Identité du nœud", "Sauvegarder l'identité…",
           "Restaurer l'identité…", "💾 Tout sauvegarder…", "💾 Restaurer une sauvegarde complète…",
           "Confidentialité et transport", "Aide", "Afficher le journal d'activité", "🔒 Verrouiller maintenant",
           "Quitter ZeroNode", "Envoyer ➤", "Message à {}", "🔎 Rechercher", "Rechercher sites, groupes, discussions, fichiers…", "🩺 Diagnostic de connexion", "📊 Consommation de données", "🔔 Mentions", "📥 Partagé avec moi", "🔔 Notifications", "📂 Fichiers et téléchargements", "🖥 Interface web", "Administration", "🏷 Autocollants", "🎞 GIF"),
    "hu": ("🏠 Kezdőlap", "💬 Csevegések", "👥 Ismerősök", "🔗 Most csatlakozva", "📁 Fájlok",
           "⇅ Letöltések és feltöltések", "🌐 Weboldalak", "🔒 Csoportok", "⚙ Beállítások", "🪪 Te és az eszközeid",
           "🛡 Adatvédelem és biztonság", "🌐 Hálózat és Tor", "⬆ Frissítések", "🎨 Elrendezés és megjelenés", "❓ Súgó",
           "＋ Ismerős hozzáadása", "📤 Fájl megosztása", "🌐 Új oldal", "＋ Új csoport", "🔑 Csatlakozás csoporthoz",
           "🔗 Meghívás…", "Új lap", "Lap bezárása", "Újratöltés", "Oldalcím másolása", "★ Oldal könyvjelzőzése",
           "Átvitelek", "Letöltések mappa", "Csomópont-azonosító", "Azonosító mentése…", "Azonosító visszaállítása…",
           "💾 Minden mentése…", "💾 Teljes mentés visszaállítása…", "Adatvédelem és átvitel", "Súgó",
           "Tevékenységnapló megjelenítése", "🔒 Zárolás most", "Kilépés a ZeroNode-ból", "Küldés ➤", "Üzenet: {}", "🔎 Keresés", "Oldalak, csoportok, csevegések, fájlok keresése…", "🩺 Kapcsolatdiagnosztika", "📊 Adatforgalom", "🔔 Említések", "📥 Velem megosztva", "🔔 Értesítések", "📂 Fájlok és letöltések", "🖥 Webes felület", "Adminisztráció", "🏷 Matricák", "🎞 GIF-ek"),
}
_UI_LANG: dict[str, str] = {"code": "en"}


# Page texts (titles of the main pages and the Home page) — same languages.
_PAGE_KEYS = (
    "Home", "Chats", "People", "Websites", "🔎 Search", "CONTENT INDEX", "You & your devices", "Network & Tor",
    "Privacy & safety", "UPDATES", "Layout & look", "🩺 Connection doctor", "📊 Data usage", "HELP",
    "● You're online — privately, through Tor.", "Nobody you connect with can see your IP address or location.",
    "Connecting to Tor…", "Nothing is sent until Tor is ready. The first start can take a minute.", "Your address",
    "📋 Copy my contact link", "Get started", "Quick actions", "Recent chats", "Your websites",
    "Notifications", "Files & downloads", "Web interface", "Stickers", "GIFs",
)
_PAGE_TEXT = {
    "de": ("Start", "Chats", "Personen", "Webseiten", "🔎 Suche", "Dateien", "Du & deine Geräte", "Netzwerk & Tor",
           "Privatsphäre & Sicherheit", "Updates", "Layout & Aussehen", "🩺 Verbindungsdoktor", "📊 Datenverbrauch", "Hilfe",
           "● Du bist online — privat, über Tor.", "Niemand, mit dem du verbunden bist, sieht deine IP-Adresse oder deinen Standort.",
           "Verbinde mit Tor…", "Nichts wird gesendet, bevor Tor bereit ist. Der erste Start kann eine Minute dauern.",
           "Deine Adresse", "📋 Meinen Kontaktlink kopieren", "Erste Schritte", "Schnellaktionen", "Letzte Chats", "Deine Webseiten", "Benachrichtigungen", "Dateien & Downloads", "Weboberfläche", "Sticker", "GIFs"),
    "es": ("Inicio", "Chats", "Personas", "Sitios web", "🔎 Buscar", "Archivos", "Tú y tus dispositivos", "Red y Tor", "Privacidad y seguridad",
           "Actualizaciones", "Diseño y aspecto", "🩺 Diagnóstico de conexión", "📊 Uso de datos", "Ayuda",
           "● Estás en línea — en privado, a través de Tor.", "Nadie con quien te conectes puede ver tu dirección IP ni tu ubicación.",
           "Conectando con Tor…", "No se envía nada hasta que Tor esté listo. El primer inicio puede tardar un minuto.",
           "Tu dirección", "📋 Copiar mi enlace de contacto", "Primeros pasos", "Acciones rápidas", "Chats recientes", "Tus sitios web", "Notificaciones", "Archivos y descargas", "Interfaz web", "Stickers", "GIFs"),
    "fr": ("Accueil", "Discussions", "Personnes", "Sites web", "🔎 Rechercher", "Fichiers", "Toi et tes appareils", "Réseau et Tor",
           "Confidentialité et sécurité", "Mises à jour", "Disposition et apparence", "🩺 Diagnostic de connexion",
           "📊 Consommation de données", "Aide", "● Tu es en ligne — en privé, via Tor.",
           "Personne avec qui tu te connectes ne voit ton adresse IP ni ta position.", "Connexion à Tor…",
           "Rien n'est envoyé tant que Tor n'est pas prêt. Le premier démarrage peut prendre une minute.", "Ton adresse",
           "📋 Copier mon lien de contact", "Pour commencer", "Actions rapides", "Discussions récentes", "Tes sites web", "Notifications", "Fichiers et téléchargements", "Interface web", "Autocollants", "GIF"),
    "hu": ("Kezdőlap", "Csevegések", "Ismerősök", "Weboldalak", "🔎 Keresés", "Fájlok", "Te és az eszközeid", "Hálózat és Tor",
           "Adatvédelem és biztonság", "Frissítések", "Elrendezés és megjelenés", "🩺 Kapcsolatdiagnosztika", "📊 Adatforgalom", "Súgó",
           "● Online vagy — privátan, Toron keresztül.", "Senki, akivel kapcsolatban vagy, nem látja az IP-címedet vagy a helyzetedet.",
           "Csatlakozás a Torhoz…", "Semmi sem megy ki, amíg a Tor nem áll készen. Az első indítás egy percig is eltarthat.",
           "A címed", "📋 Kapcsolati link másolása", "Első lépések", "Gyors műveletek", "Legutóbbi csevegések", "A weboldalaid", "Értesítések", "Fájlok és letöltések", "Webes felület", "Matricák", "GIF-ek"),
}


def set_ui_language(code: str) -> None:
    _UI_LANG["code"] = code if code in LANGUAGES else "en"


def tr(text: str) -> str:
    """The window's text in the chosen language (English when there's no translation)."""
    table = _UI_TEXT.get(_UI_LANG["code"])
    if table is not None and text in _UI_KEYS:
        return table[_UI_KEYS.index(text)]
    pages = _PAGE_TEXT.get(_UI_LANG["code"])
    if pages is not None and text in _PAGE_KEYS:
        return pages[_PAGE_KEYS.index(text)]
    return text
