@echo off
REM ============================================================
REM LinkedIn Test Post - Fully Automated
REM ============================================================

echo.
echo ========================================================================
echo   LinkedIn Test Post - Fully Automated
echo ========================================================================
echo.

cd /d "%~dp0"

REM Check if logged in
if not exist "vault\.linkedin_session" (
    echo [!] Not logged in!
    echo.
    echo Please login first:
    echo   python src/mcp_servers/linkedin_auto_poster.py --login
    echo.
    pause
    exit /b 1
)

echo [✓] LinkedIn session found
echo.
echo Posting test message to LinkedIn (headless mode)...
echo.

python src/mcp_servers/linkedin_auto_poster.py --post "Testing my AI Employee Silver Tier! Posted automatically using Playwright browser automation. #AI #Automation #SilverTier"

if errorlevel 1 (
    echo.
    echo [!] Post failed - check Logs/ folder for screenshots
    pause
    exit /b 1
)

echo.
echo ========================================================================
echo   SUCCESS! Check your LinkedIn profile to see the post!
echo ========================================================================
echo.
pause
