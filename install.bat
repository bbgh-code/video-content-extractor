@echo off
REM ==============================================
REM  Video Content Extractor — Windows Installer
REM ==============================================

echo.
echo ==========================================
echo  Video Content Extractor v1.0 - Installer
echo ==========================================
echo.

REM Check Python
python --version >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo ERROR: Python not found. Install Python ^>= 3.10 first.
    echo https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/3] Installing from current directory...
pip install . 2>&1
if %ERRORLEVEL% neq 0 (
    echo.
    echo ERROR: Installation failed.
    echo Try: pip install . -v  (for verbose output)
    pause
    exit /b 1
)

echo.
echo [2/3] Verifying installation...
video-extract --version >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo WARNING: video-extract command not found in PATH.
    echo You may need to restart your terminal.
)

echo.
echo [3/3] Pre-downloading Whisper model ^(small, ~500MB^)...
python -c "import whisper; whisper.load_model('small'); print('Model ready.')" 2>&1

echo.
echo ==========================================
echo  Installation complete!
echo ==========================================
echo.
echo Usage:
echo   video-extract "https://www.douyin.com/video/xxx"
echo   video-extract ./my_video.mp4
echo   vext "URL" -l en
echo.
pause
