@echo off
setlocal DisableDelayedExpansion
where py.exe >nul 2>nul
if not errorlevel 1 (
  py -3 -I -B -X utf8 "%~dp0install.py"
  goto done
)
where python.exe >nul 2>nul
if not errorlevel 1 (
  python -I -B -X utf8 "%~dp0install.py"
  goto done
)
python3 -I -B -X utf8 "%~dp0install.py"
:done
if errorlevel 1 (
  echo Install Python 3.9+ and extract all files before starting.
  pause
  exit /b 1
)
pause
