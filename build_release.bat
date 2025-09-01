@echo off
setlocal

title CTB Style Browser - Release Builder

echo ######################################################
echo #         CTB Style Browser - Release Builder        #
echo ######################################################
echo.

REM --- Configuration ---
set VENV_DIR=venv
set PYTHON_EXE=%VENV_DIR%\Scripts\python.exe
set PIP_EXE=%VENV_DIR%\Scripts\pip.exe
set PYINSTALLER_EXE=%VENV_DIR%\Scripts\pyinstaller.exe
set REQUIREMENTS_FILE=requirements.txt
set MAIN_APP_SPEC=build.spec
set MERGER_SCRIPT=scripts/merger_ctb.py
set RELEASE_DIR=release

REM --- Step 1: Check for Python ---
echo [1/6] Checking for Python installation...
python --version >nul 2>nul
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not found in PATH.
    goto :error
)
echo Python found.
echo.

REM --- Step 2: Create and activate virtual environment ---
echo [2/6] Setting up virtual environment...
if not exist "%VENV_DIR%\Scripts\activate" (
    echo Creating virtual environment in '%VENV_DIR%'...
    python -m venv %VENV_DIR%
    if %errorlevel% neq 0 (
        echo ERROR: Failed to create virtual environment.
        goto :error
    )
) else (
    echo Virtual environment already exists.
)
echo.

REM --- Step 3: Install requirements ---
echo [3/6] Installing dependencies from %REQUIREMENTS_FILE%...
%PIP_EXE% install -r %REQUIREMENTS_FILE%
if %errorlevel% neq 0 (
    echo ERROR: Failed to install requirements.
    goto :error
)
echo Dependencies installed successfully.
echo.

REM --- Step 4: Build applications ---
echo [4/6] Building executables...
echo.
echo   -> Building main application (CTB_Style_Browser.exe)...
%PYINSTALLER_EXE% %MAIN_APP_SPEC%
if %errorlevel% neq 0 (
    echo ERROR: Failed to build the main application.
    goto :error
)
echo   -> Main application built successfully.
echo.

echo   -> Building utility script (merger_ctb.exe)...
%PYINSTALLER_EXE% --onefile --clean --icon "assets/icon.ico" %MERGER_SCRIPT%
if %errorlevel% neq 0 (
    echo ERROR: Failed to build the merger script.
    goto :error
)
echo   -> Utility script built successfully.
echo.

REM --- Step 5: Create release directory ---
echo [5/6] Creating release package in '%RELEASE_DIR%'...
if exist "%RELEASE_DIR%" (
    echo   -> Removing old release directory...
    rmdir /s /q "%RELEASE_DIR%"
)
mkdir "%RELEASE_DIR%"
echo   -> Release directory created.
echo.

REM --- Step 6: Copy files to release directory ---
echo [6/6] Copying files to release directory...

xcopy /Q /Y "dist\CTB_Style_Browser.exe" "%RELEASE_DIR%\" > nul
echo   - Copied CTB_Style_Browser.exe

xcopy /Q /Y "dist\merger_ctb.exe" "%RELEASE_DIR%\scripts\" > nul
echo   - Copied merger_ctb.exe to scripts\

xcopy /Q /Y "scripts\merger_ctb.py" "%RELEASE_DIR%\scripts\" > nul
echo   - Copied merger_ctb.py to scripts\

xcopy /E /I /Q /Y "Styles" "%RELEASE_DIR%\Styles\" > nul
echo   - Copied Styles\ directory

xcopy /E /I /Q /Y "Resources" "%RELEASE_DIR%\Resources\" > nul
echo   - Copied Resources\ directory

xcopy /Q /Y "styles.json" "%RELEASE_DIR%\" > nul
echo   - Copied styles.json

xcopy /Q /Y "assets\help.md" "%RELEASE_DIR%\" > nul
echo   - Copied help.md

echo.
echo All files copied successfully.
echo.

goto :success

:success
echo ######################################################
echo #         RELEASE CREATED SUCCESSFULLY!              #
echo #                                                    #
echo # You can find all files in the '%RELEASE_DIR%' folder. #
echo ######################################################
goto :eof

:error
echo.
echo ######################################################
echo #              AN ERROR OCCURRED!                    #
echo #         Build process has been stopped.            #
echo ######################################################
pause
exit /b 1

:eof
endlocal
