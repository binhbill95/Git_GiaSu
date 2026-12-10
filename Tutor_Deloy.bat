@echo off
rem TutorFlow (ban backup Ubuntu) - double-click de chay
rem Server web tai http://127.0.0.1:5010/  (doi port: Tutor_Deloy.bat 8001)
setlocal
cd /d "%~dp0"
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
set "PY=%~dp0.venv\Scripts\python.exe"
set "PORT=5010"
if not "%~1"=="" set "PORT=%~1"
if not exist "%PY%" (
  echo [LOI] Khong tim thay venv tai:
  echo   %PY%
  echo Hay tao venv truoc:  py -3.13 -m venv .venv  roi:  .venv\Scripts\python.exe -m pip install -e .
  pause
  exit /b 1
)
if not exist "%~dp0.env" (
  echo [CANH BAO] Khong co file .env ^(GEMINI_API_KEY^) trong thu muc nay.
  echo App se bao loi khi can goi Gemini, nhung giao dien van mo duoc.
)
powershell -NoProfile -ExecutionPolicy Bypass -Command "if (Get-NetTCPConnection -LocalPort %PORT% -State Listen -ErrorAction SilentlyContinue) { exit 0 } else { exit 1 }"
if "%errorlevel%"=="0" (
  echo TutorFlow da dang chay o cong %PORT% - mo trinh duyet...
  start "" "http://127.0.0.1:%PORT%/"
  exit /b 0
)
echo Dang khoi dong TutorFlow o cong %PORT% ...
start "TutorFlow-%PORT%" /min "%PY%" -X utf8 -m uvicorn thirtytutors.main:app --host 127.0.0.1 --port %PORT%
ping -n 4 127.0.0.1 >nul
start "" "http://127.0.0.1:%PORT%/"
echo Da mo trinh duyet. Dong cua so "TutorFlow-%PORT%" de tat server.
exit /b 0
