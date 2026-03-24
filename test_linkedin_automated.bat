@echo off
REM ============================================================
REM LinkedIn Auto Poster - FULLY AUTOMATED
REM ============================================================
REM Workflow:
REM   1. First time: Manual login (visible browser, session saved)
REM   2. All posts: Fully automated (headless, no interaction)
REM ============================================================

echo.
echo ========================================================================
echo   LinkedIn Auto Poster - FULLY AUTOMATED
echo   Silver Tier - AI Employee FTE
echo ========================================================================
echo.

cd /d "%~dp0"

:menu
echo.
echo ========================================================================
echo   MAIN MENU
echo ========================================================================
echo.
echo Select an option:
echo.
echo 1. LOGIN to LinkedIn (First time only - visible browser)
echo 2. POST text to LinkedIn (Automated - headless)
echo 3. POST with image (Automated - headless)
echo 4. TEST POST (Demo - automated)
echo 5. Check session status
echo 6. Exit
echo.
set /p choice="Enter choice (1-6): "

if "%choice%"=="1" goto :login
if "%choice%"=="2" goto :post_text
if "%choice%"=="3" goto :post_image
if "%choice%"=="4" goto :test_post
if "%choice%"=="5" goto :check_session
if "%choice%"=="6" goto :exit

echo Invalid choice
goto :menu

:login
echo.
echo ========================================================================
echo   STEP 1: LOGIN TO LINKEDIN
echo ========================================================================
echo.
echo A browser window will open.
echo.
echo INSTRUCTIONS:
echo   - Log in to LinkedIn normally (email, password, 2FA)
echo   - Wait until you see your LinkedIn feed
echo   - Browser will close automatically and save session
echo.
echo The session will be saved for all future posts!
echo.
pause

python src/mcp_servers/linkedin_auto_poster.py --login

if errorlevel 1 (
    echo.
    echo [!] Login failed - please try again
    pause
    goto :menu
)

echo.
echo [✓] Login successful!
echo.
echo You can now use options 2-4 to post automatically!
pause
goto :menu

:check_session
echo.
echo ========================================================================
echo   CHECK SESSION STATUS
echo ========================================================================
echo.

if exist "vault\.linkedin_session" (
    echo [✓] LinkedIn session found!
    echo.
    echo Session file: vault\.linkedin_session
    for %%A in ("vault\.linkedin_session") do echo Size: %%~zA bytes
    echo.
    echo You can now post to LinkedIn automatically!
    echo.
) else (
    echo [X] No LinkedIn session found!
    echo.
    echo Please login first using option 1.
    echo.
)

pause
goto :menu

:post_text
echo.
echo ========================================================================
echo   CREATE LINKEDIN POST
echo ========================================================================
echo.

if not exist "vault\.linkedin_session" (
    echo [!] Not logged in! Please login first (option 1).
    pause
    goto :menu
)

echo Enter your post content:
echo (Press Enter after typing, max 3000 characters)
echo.
set /p content="Post: "

if "%content%"=="" (
    echo [!] Post content cannot be empty!
    pause
    goto :menu
)

echo.
echo Posting to LinkedIn (headless mode)...
echo.

python src/mcp_servers/linkedin_auto_poster.py --post "%content%"

if errorlevel 1 (
    echo.
    echo [!] Post failed - check Logs/ folder for screenshots
    pause
    goto :menu
)

echo.
echo [✓] Post successful!
pause
goto :menu

:post_image
echo.
echo ========================================================================
echo   CREATE LINKEDIN POST WITH IMAGE
echo ========================================================================
echo.

if not exist "vault\.linkedin_session" (
    echo [!] Not logged in! Please login first (option 1).
    pause
    goto :menu
)

echo Enter your post content:
echo.
set /p content="Post: "

if "%content%"=="" (
    echo [!] Post content cannot be empty!
    pause
    goto :menu
)

echo.
set /p image="Image path: "

if not exist "%image%" (
    echo [!] Image file not found: %image%
    pause
    goto :menu
)

echo.
echo Posting to LinkedIn with image (headless mode)...
echo.

python src/mcp_servers/linkedin_auto_poster.py --post "%content%" --image "%image%"

if errorlevel 1 (
    echo.
    echo [!] Post failed - check Logs/ folder for screenshots
    pause
    goto :menu
)

echo.
echo [✓] Post with image successful!
pause
goto :menu

:test_post
echo.
echo ========================================================================
echo   TEST POST - DEMO
echo ========================================================================
echo.

if not exist "vault\.linkedin_session" (
    echo [!] Not logged in! Please login first (option 1).
    pause
    goto :menu
)

echo This will post a demo message to LinkedIn:
echo.
echo "Testing my AI Employee Silver Tier! Posted automatically
echo using Playwright browser automation. #AI #Automation #SilverTier"
echo.
set /p confirm="Post this? (y/n): "

if /i not "%confirm%"=="y" (
    goto :menu
)

echo.
echo Posting demo message (headless mode)...
echo.

python src/mcp_servers/linkedin_auto_poster.py --post "Testing my AI Employee Silver Tier! Posted automatically using Playwright browser automation. 🤖 #AI #Automation #SilverTier"

if errorlevel 1 (
    echo.
    echo [!] Post failed - check Logs/ folder for screenshots
    pause
    goto :menu
)

echo.
echo [✓] Test post successful!
echo.
echo Check your LinkedIn profile to see the post!
pause
goto :menu

:exit
echo.
echo Goodbye!
exit /b
