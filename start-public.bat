@echo off
rem Yos dasturchi: saytni internetga ochiq HTTPS havola bilan ishga tushirish (Cloudflare Tunnel)
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start-public.ps1"
pause
