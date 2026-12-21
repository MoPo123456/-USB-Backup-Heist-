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
  echo [ERROR] Python 3.10 or newer is required.
  %PYTHON_CMD% --version
  goto :failed
)

if not exist ".venv\Scripts\python.exe" (
  echo [1/5] Creating isolated build environment...
  %PYTHON_CMD% -m venv .venv
  if errorlevel 1 goto :failed
)
set "VENV_PY=.venv\Scripts\python.exe"

echo [2/5] Installing application and build dependencies...
"%VENV_PY%" -m pip install --upgrade pip
if errorlevel 1 goto :failed
"%VENV_PY%" -m pip install -e ".[gui]" -r requirements-build.txt
if errorlevel 1 goto :failed

echo [3/5] Running unit tests...
"%VENV_PY%" -m unittest discover -s tests -v
if errorlevel 1 (
  echo [ERROR] Tests failed. Packaging has been stopped.
  goto :failed
)

echo [4/5] Building command-line edition...
"%VENV_PY%" -m PyInstaller --noconfirm --clean --onedir --name USB-Backup-Heist-CLI build_cli.py
if errorlevel 1 goto :failed

echo [5/5] Building graphical edition...
"%VENV_PY%" -m PyInstaller --noconfirm --clean --onedir --windowed --name USB-Backup-Heist-GUI --collect-data usb_backup_heist build_gui.py
if errorlevel 1 goto :failed

echo.
echo BUILD COMPLETE
echo CLI: dist\USB-Backup-Heist-CLI\USB-Backup-Heist-CLI.exe
echo GUI: dist\USB-Backup-Heist-GUI\USB-Backup-Heist-GUI.exe
echo Copy the COMPLETE output folders, not only the EXE files.
echo Test both builds on Windows 10 before using real personal data.
goto :end

:failed
echo.
echo BUILD STOPPED. Read the error above; no successful release is claimed.
pause
exit /b 1

:end
pause
endlocal
