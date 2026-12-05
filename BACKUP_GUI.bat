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
  goto :failed
)
%PYTHON_CMD% -c "import sys; raise SystemExit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Python 3.10 or newer is required.
  goto :failed
)
%PYTHON_CMD% -c "import PySide6" >nul 2>nul
if errorlevel 1 (
  echo [ERROR] The optional GUI dependency PySide6 is missing.
  echo Install it with: %PYTHON_CMD% -m pip install -e ".[gui]"
  goto :failed
)
%PYTHON_CMD% -m usb_backup_heist.ui.main
if errorlevel 1 goto :failed
goto :end
:failed
echo.
pause
:end
endlocal
