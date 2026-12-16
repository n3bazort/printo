@echo off
chcp 65001 >nul
cd /d "%~dp0"
py -3 --version >nul 2>nul && (set PY=py -3) || (set PY=python)
if not exist .venv (
  echo Instalando por primera vez... (necesita internet, tarda 1-2 minutos)
  %PY% -m venv .venv
  .venv\Scripts\python -m pip install --upgrade pip
  .venv\Scripts\pip install -r requirements.txt
)
if not exist cloudflared.exe (
  echo Descargando cloudflared oficial de Cloudflare...
  curl -L -o cloudflared.exe https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe
)
.venv\Scripts\pip install -q -r requirements.txt
echo Configurando la laptop para que NO se suspenda (la pantalla si puede apagarse)...
powercfg /change standby-timeout-ac 0 >nul 2>nul
powercfg /change standby-timeout-dc 0 >nul 2>nul
powercfg /change hibernate-timeout-ac 0 >nul 2>nul
powercfg /change hibernate-timeout-dc 0 >nul 2>nul
powercfg /setacvalueindex SCHEME_CURRENT SUB_BUTTONS LIDACTION 0 >nul 2>nul
powercfg /setdcvalueindex SCHEME_CURRENT SUB_BUTTONS LIDACTION 0 >nul 2>nul
powercfg /setactive SCHEME_CURRENT >nul 2>nul
reg add "HKCU\Console" /v QuickEdit /t REG_DWORD /d 0 /f >nul 2>nul
start "" http://localhost:8000/admin?pin=1234
timeout /t 12 >nul
start "" http://localhost:8000/qr
.venv\Scripts\python app.py
pause
