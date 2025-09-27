@echo off
REM Batch script to create ChordMaster distributable release archives
REM Usage: build_release.bat [zip|tar.gz] [include_gui] [include_dev]

setlocal enabledelayedexpansion

REM Set default values
set "ARCHIVE_FORMAT=zip"
set "INCLUDE_GUI=true"
set "INCLUDE_DEV=false"
set "OUTPUT_DIR=dist"
set "TIMESTAMP=%DATE:~-4,4%%DATE:~-10,2%%DATE:~-7,2%_%TIME:~0,2%%TIME:~3,2%%TIME:~6,2%"
set "TIMESTAMP=%TIMESTAMP: =0%"

REM Parse command line arguments
:parse_args
if "%~1"=="" goto :continue_args
if /i "%~1"=="zip" set "ARCHIVE_FORMAT=zip"
if /i "%~1"=="tar.gz" set "ARCHIVE_FORMAT=tar.gz"
if /i "%~1"=="--include-gui" set "INCLUDE_GUI=true"
if /i "%~1"=="--no-gui" set "INCLUDE_GUI=false"
if /i "%~1"=="--include-dev" set "INCLUDE_DEV=true"
if /i "%~1"=="--no-dev" set "INCLUDE_DEV=false"
if /i "%~1"=="--output-dir" set "OUTPUT_DIR=%~2" && shift
shift
goto :parse_args

:continue_args

echo Building ChordMaster release archive...
echo Format: %ARCHIVE_FORMAT%
echo Include GUI: %INCLUDE_GUI%
echo Include Dev: %INCLUDE_DEV%
echo Output Directory: %OUTPUT_DIR%

REM Create output directory
if not exist "%OUTPUT_DIR%" mkdir "%OUTPUT_DIR%"

REM Get version from chordmaster/__init__.py if it exists
set "VERSION=1.0"
if exist "chordmaster\__init__.py" (
    for /f "tokens=3 delims=='" %%i in ('findstr /r "__version__.*=.*['\""].*['\""]" chordmaster\__init__.py') do set "VERSION=%%i"
)

REM Set archive name
set "ARCHIVE_NAME=chordmaster-v!VERSION!_!TIMESTAMP!.%ARCHIVE_FORMAT%"
set "ARCHIVE_PATH=%OUTPUT_DIR%\%ARCHIVE_NAME%"

echo Creating archive: !ARCHIVE_PATH!

REM Create temporary directory for building the release
set "TEMP_DIR=temp_release_%RANDOM%"
if exist "%TEMP_DIR%" rmdir /s /q "%TEMP_DIR%"
mkdir "%TEMP_DIR%"

REM Create directory structure in temp folder
mkdir "%TEMP_DIR%\chordmaster"
mkdir "%TEMP_DIR%\setup"
mkdir "%TEMP_DIR%\quickstart"
mkdir "%TEMP_DIR%\docs"
mkdir "%TEMP_DIR%\chordmaster\cli"
mkdir "%TEMP_DIR%\chordmaster\config"
mkdir "%TEMP_DIR%\chordmaster\embeddings"
mkdir "%TEMP_DIR%\chordmaster\gui"
mkdir "%TEMP_DIR%\chordmaster\plugins"
mkdir "%TEMP_DIR%\chordmaster\vector_stores"
mkdir "%TEMP_DIR%\chordmaster\vectorizers"

REM Copy core files and directories
echo Copying core application files...
xcopy /e /i /q chordmaster "%TEMP_DIR%\chordmaster" >nul
xcopy /e /i /q setup "%TEMP_DIR%\setup" >nul
xcopy /e /i /q quickstart "%TEMP_DIR%\quickstart" >nul
xcopy /e /i /q docs "%TEMP_DIR%\docs" >nul

REM Copy main scripts
copy /y analysis_script.py "%TEMP_DIR%" >nul
copy /y batch_generator.py "%TEMP_DIR%" >nul
copy /y chord_progression_generator_fixed.py "%TEMP_DIR%" >nul
copy /y fix_syntax.py "%TEMP_DIR%" >nul
copy /y midi_analysis_script.py "%TEMP_DIR%" >nul
copy /y midi_integrity_audit.py "%TEMP_DIR%" >nul
copy /y midi_vector_database.py "%TEMP_DIR%" >nul
copy /y midi_vectorizer.py "%TEMP_DIR%" >nul
copy /y simple_gui_fixed.py "%TEMP_DIR%" >nul
copy /y test_midi_vector_database.py "%TEMP_DIR%" >nul
copy /y test_vectorizer.py "%TEMP_DIR%" >nul
copy /y validate_midi_pipeline.py "%TEMP_DIR%" >nul
copy /y vectorization_example.py "%TEMP_DIR%" >nul
copy /y architecture_design.md "%TEMP_DIR%" >nul
copy /y midi_audit_report.md "%TEMP_DIR%" >nul
copy /y README.md "%TEMP_DIR%" >nul

REM Copy GUI files if requested
if /i "%INCLUDE_GUI%"=="true" (
    echo Copying GUI components...
    REM GUI components are already copied as part of chordmaster directory
)

REM Copy dev files if requested
if /i "%INCLUDE_DEV%"=="true" (
    echo Copying development files...
    mkdir "%TEMP_DIR%\tests"
    xcopy /e /i /q tests "%TEMP_DIR%\tests" >nul
)

REM Create the archive based on format
if /i "%ARCHIVE_FORMAT%"=="zip" (
    echo Creating ZIP archive...
    
    REM Use PowerShell to create the ZIP archive
    powershell -Command "Compress-Archive -Path '%TEMP_DIR%\*' -DestinationPath '%ARCHIVE_PATH%' -Force"
) else if /i "%ARCHIVE_FORMAT%"=="tar.gz" (
    echo Creating TAR.GZ archive...
    
    REM Check if tar is available (Windows 10+ has it)
    where tar >nul 2>&1
    if errorlevel 1 (
        echo Error: tar command not found. Please use Windows 10 or install Git for Windows.
        goto :cleanup
    ) else (
        tar -a -c -f "%ARCHIVE_PATH%" -C "%TEMP_DIR%" .
    )
)

REM Check if archive was created successfully
if exist "%ARCHIVE_PATH%" (
    echo.
    echo Successfully created: %ARCHIVE_PATH%
    echo File size: 
    for %%A in ("%ARCHIVE_PATH%") do echo %%~zA bytes
    
    REM Create release info file
    echo Creating release information...
    echo {"version":"%VERSION%","build_timestamp":"%DATE% %TIME%","archive_path":"%ARCHIVE_PATH%","archive_size":%%~zA,"platform":"windows","build_command":"%0 %*"} > "%ARCHIVE_PATH%.json"
    echo Release info saved to: %ARCHIVE_PATH%.json
) else (
    echo Error: Failed to create archive
    goto :cleanup
)

:cleanup
REM Clean up temporary directory
if exist "%TEMP_DIR%" rmdir /s /q "%TEMP_DIR%"

echo.
echo Build process completed!
pause