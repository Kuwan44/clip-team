@echo off
cd /d "%~dp0"
set /p URL=Video-Link einfuegen: 
python clipteam.py "%URL%"
pause
