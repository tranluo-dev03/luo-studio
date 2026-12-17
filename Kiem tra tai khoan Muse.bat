@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" "app\luo-kiem-tra-tai-khoan\kiem_tra.py" %*
) else if exist "runtime\python.exe" (
  "runtime\python.exe" "app\luo-kiem-tra-tai-khoan\kiem_tra.py" %*
) else (
  python "app\luo-kiem-tra-tai-khoan\kiem_tra.py" %*
)
if errorlevel 1 pause
