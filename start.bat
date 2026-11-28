@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Yosh dasturchi ishga tushirilmoqda...
python -m pip install -q -r requirements.txt
start "" http://127.0.0.1:5000/
python app.py
pause
