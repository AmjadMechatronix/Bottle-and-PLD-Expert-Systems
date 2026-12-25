@echo off
echo ===================================================
echo   PLD-EXPERT: Building Standalone Windows Executable
echo ===================================================
echo.

REM Check PyInstaller
python -m pip install pyinstaller --quiet

echo Building PLD-EXPERT.exe...
python -m PyInstaller --noconfirm --onedir --windowed ^
    --name "PLD-EXPERT" ^
    --add-data "data;data" ^
    --hidden-import "expert_system" ^
    --hidden-import "database" ^
    --hidden-import "app" ^
    --hidden-import "PySide6.QtCore" ^
    --hidden-import "PySide6.QtGui" ^
    --hidden-import "PySide6.QtWidgets" ^
    main.py

echo.
if exist "dist\PLD-EXPERT\PLD-EXPERT.exe" (
    echo ===================================================
    echo   BUILD SUCCESSFUL!
    echo   Executable located at: dist\PLD-EXPERT\PLD-EXPERT.exe
    echo ===================================================
) else (
    echo [ERROR] Build failed. Check compiler output above.
)
pause
