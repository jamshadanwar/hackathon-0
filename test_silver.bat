@echo off
REM ============================================================
REM Personal AI Employee - Silver Tier Test Suite
REM ============================================================

echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║                                                          ║
echo ║     Silver Tier Test Suite                               ║
echo ║     Gmail + WhatsApp + Approval + LinkedIn               ║
echo ║                                                          ║
echo ╚══════════════════════════════════════════════════════════╝
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [!] Python not found! Install Python 3.11+
    pause
    exit /b
)

echo [✓] Python found
echo.

REM Menu
echo ============================================================
echo SELECT TEST TO RUN
echo ============================================================
echo.
echo 1. Gmail Watcher Test
echo 2. WhatsApp Watcher Test
echo 3. Email MCP Test
echo 4. LinkedIn MCP Test
echo 5. Approval Workflow Test
echo 6. Complete Silver Tier Test (All tests)
echo 7. Setup Guide
echo 0. Exit
echo.
set /p choice="Enter choice (0-7): "

if "%choice%"=="1" goto test_gmail
if "%choice%"=="2" goto test_whatsapp
if "%choice%"=="3" goto test_email_mcp
if "%choice%"=="4" goto test_linkedin_mcp
if "%choice%"=="5" goto test_approval
if "%choice%"=="6" goto test_all
if "%choice%"=="7" goto setup_guide
if "%choice%"=="0" exit /b

echo Invalid choice
pause
exit /b

REM ============================================================
REM Gmail Watcher Test
REM ============================================================
:test_gmail
echo.
echo ============================================================
REM Gmail Watcher Test
echo ============================================================
echo.
echo This test will:
echo   1. Check Gmail API credentials
echo   2. Authenticate if needed
echo   3. Check for unread emails
echo   4. Create action files
echo.

REM Check credentials
findstr /C:"GMAIL_CREDENTIALS_PATH=" .env >nul
if errorlevel 1 (
    echo [!] GMAIL_CREDENTIALS_PATH not set in .env
    echo.
    echo Please configure Gmail API credentials first:
    echo   1. See docs/SILVER_SETUP.md for setup guide
    echo   2. Get credentials from Google Cloud Console
    echo   3. Add to .env: GMAIL_CREDENTIALS_PATH=D:/path/to/credentials.json
    echo.
    pause
    exit /b
)

echo [✓] Gmail credentials configured
echo.

REM Check if authenticated
if exist vault\.gmail_token.json (
    echo [✓] Gmail token found (authenticated)
) else (
    echo [!] Gmail token not found
    echo.
    echo Starting authentication...
    python src/watchers/gmail_watcher.py --auth
    if errorlevel 1 (
        echo [!] Authentication failed
        pause
        exit /b
    )
)

echo.
echo Running Gmail Watcher (dry run, 30 seconds)...
echo.

REM Run watcher for 30 seconds
timeout /t 5 /nobreak >nul
start "Gmail Watcher" cmd /k "python src/watchers/gmail_watcher.py --dry-run"

echo Waiting 30 seconds for Gmail check...
timeout /t 30 /nobreak

REM Check for action files
dir /b vault\Needs_Action\EMAIL_*.md >nul 2>&1
if not errorlevel 1 (
    echo.
    echo [✓] Gmail action files created!
    dir /b vault\Needs_Action\EMAIL_*.md
) else (
    echo.
    echo [!] No action files created yet
    echo     Check Gmail Watcher terminal for errors
)

echo.
pause
exit /b

REM ============================================================
REM WhatsApp Watcher Test
REM ============================================================
:test_whatsapp
echo.
echo ============================================================
echo WhatsApp Watcher Test
echo ============================================================
echo.
echo This test will:
echo   1. Check Playwright installation
echo   2. Start WhatsApp Web session
echo   3. Monitor for keyword messages
echo   4. Create action files
echo.

REM Check Playwright
python -c "import playwright" >nul 2>&1
if errorlevel 1 (
    echo [!] Playwright not installed
    echo.
    echo Install with: pip install playwright
    echo Then: playwright install
    echo.
    pause
    exit /b
)

echo [✓] Playwright installed
echo.

REM Check session
if exist vault\.whatsapp_session (
    echo [✓] WhatsApp session found
) else (
    echo [!] WhatsApp session not found
    echo.
    echo Starting first-time login (QR code scan required)...
    python src/watchers/whatsapp_watcher.py --login
    if errorlevel 1 (
        echo [!] Login failed
        pause
        exit /b
    )
)

echo.
echo Starting WhatsApp Watcher (30 seconds)...
echo.

start "WhatsApp Watcher" cmd /k "python src/watchers/whatsapp_watcher.py"

echo Waiting 30 seconds...
timeout /t 30 /nobreak

REM Check for action files
dir /b vault\Needs_Action\WHATSAPP_*.md >nul 2>&1
if not errorlevel 1 (
    echo.
    echo [✓] WhatsApp action files created!
    dir /b vault\Needs_Action\WHATSAPP_*.md
) else (
    echo.
    echo [!] No action files created yet
    echo     Send a WhatsApp message with keywords: urgent, invoice, payment
)

echo.
pause
exit /b

REM ============================================================
REM Email MCP Test
REM ============================================================
:test_email_mcp
echo.
echo ============================================================
echo Email MCP Test
echo ============================================================
echo.
echo This test will:
echo   1. Start Email MCP server
echo   2. Create a test draft email
echo   3. Show approval workflow
echo.

echo Starting Email MCP server...
start "Email MCP" cmd /k "fastmcp run src/mcp_servers/email_mcp.py"

echo.
echo Email MCP started in background
echo.
echo To test manually:
echo   1. Open Qwen/Claude Code
echo   2. Ask: "Use Email MCP to create a test draft"
echo   3. Check vault/_Drafts/Email/
echo.
echo The MCP server is running in the "Email MCP" window
echo.
pause

REM Kill MCP process
taskkill /F /FI "WINDOWTITLE eq Email MCP*" >nul 2>&1

exit /b

REM ============================================================
REM LinkedIn MCP Test
REM ============================================================
:test_linkedin_mcp
echo.
echo ============================================================
echo LinkedIn MCP Test
echo ============================================================
echo.
echo This test will:
echo   1. Start LinkedIn MCP server
echo   2. Create a test draft post
echo   3. Show approval workflow
echo.

echo Creating test LinkedIn post draft...
python -c "
import sys
sys.path.insert(0, 'src/mcp_servers')
from linkedin_mcp import create_post

result = create_post(
    content='Testing my AI Employee Silver Tier! 🤖 #AI #Automation #SilverTier',
    dry_run=True
)

print('Result:', result)
"

echo.
echo Check draft in: vault/_Drafts/LinkedIn/
echo.

dir /b vault\_Drafts\LinkedIn\*.md 2>nul
if not errorlevel 1 (
    echo.
    echo [✓] LinkedIn draft created!
) else (
    echo.
    echo [!] No draft created
)

echo.
pause
exit /b

REM ============================================================
REM Approval Workflow Test
REM ============================================================
:test_approval
echo.
echo ============================================================
echo Approval Workflow Test
echo ============================================================
echo.
echo This test will:
echo   1. Create a test approval request
echo   2. Show how to approve/reject
echo   3. Demonstrate workflow
echo.

echo Creating test approval request...

REM Create test approval file
set "timestamp=%date:~-4%%date:~3,2%%date:~0,2%_%time:~0,2%%time:~3,2%"
set "filename=APPROVAL_TEST_%timestamp: =0%.md"

(
echo ---
echo type: approval_request
echo action: test_action
echo created: %date% %time%
echo status: pending
echo ---
echo.
echo ## Test Approval Request
echo.
echo This is a test approval for Silver Tier testing.
echo.
echo ## To Approve
echo Move this file to `/Approved` folder
echo.
echo ## To Reject
echo Move this file to `/Rejected` folder
) > "vault\Pending_Approval\%filename%"

echo.
echo [✓] Test approval file created: vault\Pending_Approval\%filename%
echo.
echo To approve: Move file to vault/Approved/
echo To reject: Move file to vault/Rejected/
echo.
echo Starting Approval Manager...
start "Approval Manager" cmd /k "python src/orchestration/approval_manager.py"

echo.
echo Approval Manager running in background
echo.
pause

taskkill /F /FI "WINDOWTITLE eq Approval Manager*" >nul 2>&1

exit /b

REM ============================================================
REM Complete Silver Tier Test
REM ============================================================
:test_all
echo.
echo ============================================================
echo Complete Silver Tier Test
echo ============================================================
echo.
echo This will run all tests sequentially:
echo   1. Gmail Watcher
echo   2. WhatsApp Watcher
echo   3. Email MCP
echo   4. LinkedIn MCP
echo   5. Approval Workflow
echo.
echo This will take approximately 5 minutes.
echo.
set /p confirm="Continue? (y/n): "
if /i not "%confirm%"=="y" exit /b

echo.
echo Starting complete Silver Tier test...
echo.

call :test_gmail
call :test_whatsapp
call :test_email_mcp
call :test_linkedin_mcp
call :test_approval

echo.
echo ============================================================
echo ALL TESTS COMPLETED
echo ============================================================
echo.
echo Check these folders for results:
echo   - vault/Needs_Action/ - Action files from watchers
echo   - vault/Plans/ - AI-generated plans
echo   - vault/Pending_Approval/ - Awaiting approval
echo   - vault/_Drafts/ - Email and LinkedIn drafts
echo   - vault/Logs/ - Audit logs
echo.
pause
exit /b

REM ============================================================
REM Setup Guide
REM ============================================================
:setup_guide
echo.
echo ============================================================
echo Silver Tier Setup Guide
echo ============================================================
echo.
echo For complete setup instructions, see:
echo   docs/SILVER_SETUP.md
echo.
echo Quick start:
echo   1. pip install -r requirements/watchers.txt
echo   2. pip install -r requirements/mcp.txt
echo   3. Configure .env (see .env.example)
echo   4. python src/watchers/gmail_watcher.py --auth
echo   5. python src/watchers/whatsapp_watcher.py --login
echo.
echo Open docs/SILVER_SETUP.md for detailed guide?
set /p open="Open now? (y/n): "
if /i "%open%"=="y" start notepad docs/SILVER_SETUP.md

exit /b
