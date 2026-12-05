@echo off
setlocal
cd /d "%~dp0"

set "PYTHON_CMD="
where py >nul 2>nul
if %errorlevel%==0 set "PYTHON_CMD=py -3"
if not defined PYTHON_CMD (
  where python >nul 2>nul
  if %errorlevel%==0 set "PYTHON_CMD=python"
)

if not defined PYTHON_CMD (
  echo [ERROR] Python 3.10 or newer was not found.
  echo Install Python from https://www.python.org/downloads/
  goto :failed
)

%PYTHON_CMD% -c "import sys; raise SystemExit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
if errorlevel 1 (
  echo [ERROR] USB Backup Heist requires Python 3.10 or newer.
  %PYTHON_CMD% --version
  goto :failed
)

echo Starting USB Backup Heist...
%PYTHON_CMD% -m usb_backup_heist
if errorlevel 1 goto :failed
goto :end

:failed
echo.
echo The application could not start or ended with an error.
pause

:end
endlocal
