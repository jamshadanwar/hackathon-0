@echo off
REM ============================================================
REM LinkedIn Auto Poster - Fully Automated Test
REM ============================================================

echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║                                                          ║
echo ║     LinkedIn Auto Poster - FULLY AUTOMATED               ║
echo ║     No Manual Intervention Required!                     ║
echo ║                                                          ║
echo ╚══════════════════════════════════════════════════════════╝
echo.

cd /d "%~dp0"

echo This will:
echo   1. Open LinkedIn in browser
echo   2. Auto-login (if session saved)
echo   3. Auto-type your post
echo   4. Auto-click Post button
echo   5. Post to LinkedIn automatically!
echo.
echo NO manual clicking required!
echo.
pause

echo.
echo ============================================================
echo STEP 1: Login (First Time Only)
echo ============================================================
echo.
echo Enter your LinkedIn credentials:
echo.
set /p email="Email: "
set /p password="Password: "

echo.
echo Logging in to LinkedIn...
echo.

python src/mcp_servers/linkedin_playwright_auto.py --login --email "%email%" --password "%password%"

if errorlevel 1 (
    echo.
    echo [!] Login failed
    pause
    exit /b
)

echo.
echo [✓] Login successful!
echo.

:menu
echo.
echo ============================================================
echo STEP 2: Create Post
echo ============================================================
echo.
echo Select an option:
echo.
echo 1. Post text only
echo 2. Post with image
echo 3. Test post (demo)
echo 4. Exit
echo.
set /p choice="Enter choice (1-4): "

if "%choice%"=="1" goto :post_text
if "%choice%"=="2" goto :post_image
if "%choice%"=="3" goto :test_post
if "%choice%"=="4" goto :exit

echo Invalid choice
goto :menu

:post_text
echo.
set /p content="Enter your post content: "
echo.
echo Posting to LinkedIn...
python src/mcp_servers/linkedin_playwright_auto.py --post "%content%" --headless
goto :menu

:post_image
echo.
set /p content="Enter your post content: "
set /p image="Enter image path: "
echo.
echo Posting to LinkedIn...
python src/mcp_servers/linkedin_playwright_auto.py --post "%content%" --image "%image%" --headless
goto :menu

:test_post
echo.
echo Posting test message...
echo.
python src/mcp_servers/linkedin_playwright_auto.py --post "Testing my AI Employee Silver Tier! Posted automatically using Playwright browser automation. 🤖 #AI #Automation #SilverTier" --headless
goto :menu

:exit
exit /b
