@echo off
REM Run from the project folder (the one containing main.py)
py -m pip install pyinstaller
if errorlevel 1 (
  echo.
  echo Python was not found. Install Python from python.org and tick "Add Python to PATH".
  pause
  exit /b 1
)
py -m PyInstaller --noconfirm --onedir --windowed --name BloodSync ^
  --add-data "cpp_engine/ds_engine.exe;cpp_engine" ^
  --add-data "database/bb.db;database" ^
  main.py
if errorlevel 1 (
  echo.
  echo Build failed. Send a screenshot of the errors above.
  pause
  exit /b 1
)
echo.
echo Done. Run dist\BloodSync\BloodSync.exe
pause
