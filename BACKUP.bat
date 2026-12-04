@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 -m usb_backup_heist
  goto :end
)
where python >nul 2>nul
if %errorlevel%==0 (
  python -m usb_backup_heist
  goto :end
)
echo Python 3.10 or newer was not found.
echo Install Python from https://www.python.org/downloads/ and try again.
pause
:end
if not "%errorlevel%"=="0" pause
endlocal
