@echo off
rem Mo Asset Split (server rieng, 127.0.0.1:8782), dong cua so nay de tat. Them --lan de may khac cung mang mo duoc.
cd /d "%~dp0\..\.."
start "" http://127.0.0.1:8782/asset
".venv\Scripts\python.exe" -I tools\asset_split\server.py %*
