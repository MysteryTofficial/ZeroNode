@echo off
rem ZeroNode launcher (Windows). The first start sets everything up by itself.
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
    py -3 zeronode.py %*
) else (
    python zeronode.py %*
)
if errorlevel 1 (
    echo.
    echo If Python is missing, install it from python.org and tick "Add python.exe to PATH" and "tcl/tk".
    pause
)
