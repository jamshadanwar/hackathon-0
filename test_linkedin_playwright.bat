@echo off
REM ============================================================
REM LinkedIn Playwright - Quick Start
REM ============================================================

echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║                                                          ║
echo ║     LinkedIn Playwright - Browser Automation             ║
echo ║     No API Credentials Required!                         ║
echo ║                                                          ║
echo ╚══════════════════════════════════════════════════════════╝
echo.

cd /d "%~dp0"

echo This will:
echo   1. Open Chromium browser
echo   2. Log in to LinkedIn (session saved)
echo   3. Use browser automation to post
echo.
echo NO LinkedIn API credentials needed!
echo.
pause

echo.
echo ============================================================
echo STEP 1: Login to LinkedIn (First Time Only)
echo ============================================================
echo.
echo A browser window will open.
echo Please log in to your LinkedIn account.
echo After login, the browser will close and save your session.
echo.
pause

python src/mcp_servers/linkedin_playwright.py --login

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
python src/mcp_servers/linkedin_playwright.py --post "%content%"
goto :menu

:post_image
echo.
set /p content="Enter your post content: "
set /p image="Enter image path: "
python src/mcp_servers/linkedin_playwright.py --post "%content%" --image "%image%"
goto :menu

:test_post
echo.
echo Posting test message...
python src/mcp_servers/linkedin_playwright.py --post "Testing my AI Employee Silver Tier! Posted automatically using Playwright browser automation. 🤖 #AI #Automation #SilverTier" --headless
goto :menu

:exit
exit /b
