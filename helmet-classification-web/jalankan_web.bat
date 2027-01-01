@echo off
cd /d "%~dp0"
echo HelmCheck - menyiapkan website...

set "PY="
py -3.12 -c "pass" >nul 2>nul && set "PY=py -3.12"
if not defined PY py -3.11 -c "pass" >nul 2>nul && set "PY=py -3.11"
if not defined PY python -c "import sys; sys.exit(not (3,11)<=sys.version_info[:2]<=(3,12))" >nul 2>nul && set "PY=python"
if not defined PY goto nopython

if exist ".venv\Scripts\python.exe" goto install
echo [1/3] Membuat environment Python...
%PY% -m venv .venv
if errorlevel 1 goto gagal

:install
echo [2/3] Memasang dependensi. Pertama kali bisa lama, jangan ditutup.
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto gagal

echo [3/3] Menyalakan server. Tunggu "Application startup complete",
echo lalu buka http://127.0.0.1:8000 di browser.
".venv\Scripts\python.exe" -m uvicorn backend.main:app --port 8000
goto gagal

:nopython
echo [ERROR] Python 3.11 atau 3.12 tidak ditemukan.
echo Pasang dari https://www.python.org/downloads/ lalu jalankan lagi.
pause
exit /b 1

:gagal
echo.
echo [BERHENTI] Screenshot jendela ini dan kirim.
pause
