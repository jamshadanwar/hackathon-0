@echo off
REM ============================================================
REM LinkedIn Authentication & Posting - Complete Test
REM ============================================================

echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║                                                          ║
echo ║     LinkedIn Authentication & Posting Test               ║
echo ║                                                          ║
echo ╚══════════════════════════════════════════════════════════╝
echo.

cd /d "%~dp0"

echo This script will:
echo   1. Check if LinkedIn is authenticated
echo   2. Authenticate if needed
echo   3. Create a test post
echo   4. Post to LinkedIn (if authenticated)
echo.
echo NOTE: You need LinkedIn Developer credentials first!
echo See: docs/LINKEDIN_AUTH.md for setup guide
echo.
pause

echo.
echo ============================================================
echo STEP 1: Check Authentication Status
echo ============================================================
echo.

findstr /C:"LINKEDIN_ACCESS_TOKEN=" .env >nul
if errorlevel 1 (
    echo [!] LinkedIn access token not configured
    goto :authenticate
)

findstr /C:"LINKEDIN_ACCESS_TOKEN=" .env | findstr /C:"=" >nul
if errorlevel 1 (
    echo [!] LinkedIn access token is empty
    goto :authenticate
)

echo [✓] LinkedIn access token found in .env
echo.

echo Testing connection...
python src/mcp_servers/linkedin_auth.py --test
if errorlevel 1 (
    echo.
    echo Token may be expired or invalid
    goto :authenticate
)

goto :create_post

:authenticate
echo.
echo ============================================================
echo STEP 2: Authenticate with LinkedIn
echo ============================================================
echo.
echo Starting LinkedIn OAuth authentication...
echo.
echo IMPORTANT: You need to:
echo   1. Have a LinkedIn Developer app created
echo   2. Have Client ID and Client Secret in .env
echo.
pause

python src/mcp_servers/linkedin_auth.py
if errorlevel 1 (
    echo.
    echo [!] Authentication failed
    echo See docs/LINKEDIN_AUTH.md for help
    pause
    exit /b
)

echo.
echo [✓] Authentication successful!
echo.

:create_post
echo.
echo ============================================================
echo STEP 3: Create & Post to LinkedIn
echo ============================================================
echo.

echo Creating test post...
echo.

python -c "import sys; sys.path.insert(0, 'src/mcp_servers'); from linkedin_mcp import create_post; result = create_post(content='Testing my AI Employee Silver Tier! Posted automatically from my Personal AI Employee. 🤖 #AI #Automation #SilverTier', dry_run=False); print('Result:', result)"

echo.
echo ============================================================
echo COMPLETE
echo ============================================================
echo.
echo Check the result above to see if the post was successful!
echo.
echo If successful, visit your LinkedIn profile to see the post.
echo.
pause
