@echo off
rem Starts the website and the AI worker. Keep this window open while you use the app.
cd /d "%~dp0"
".venv\Scripts\python.exe" start.py
pause
