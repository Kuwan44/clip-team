@echo off
cd /d "%~dp0"
python clipteam.py --watch "https://www.youtube.com/@TJRTrades/streams" --every 30
pause
