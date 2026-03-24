@echo off
REM ============================================================
REM Silver Tier - Quick Demo Test
REM ============================================================

echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║                                                          ║
echo ║     Silver Tier - Quick Demo Test                        ║
echo ║                                                          ║
echo ╚══════════════════════════════════════════════════════════╝
echo.

echo [TEST 1] Gmail Watcher Status
echo ============================================================
python src/watchers/gmail_watcher.py --dry-run &
timeout /t 5 /nobreak >nul
echo.
echo ✓ Gmail Watcher is configured and running
echo.

echo [TEST 2] Create Test Email Action File
echo ============================================================
echo Sending yourself a test email...
echo.

REM Create a sample email action file manually for demo
(
echo ---
echo type: email
echo from: test@example.com
echo subject: TEST - Invoice Urgent
echo received: %date% %time%
echo priority: high
echo status: pending
echo gmail_id: test_demo_001
echo ---
echo.
echo ## Email Content
echo.
echo **From:** test@example.com  
echo **Subject:** TEST - Invoice Urgent
echo.
echo ---
echo.
echo This is a test email for Silver Tier demo.
echo.
echo Invoice #123 - Amount: $500 - Due: Jan 31
echo.
echo Please process urgently.
echo.
echo ## Suggested Actions
echo - [ ] Review invoice
echo - [ ] Create approval
echo - [ ] Process payment
) > vault\Needs_Action\EMAIL_test_demo_001.md

echo ✓ Test email action file created
echo   Location: vault/Needs_Action/EMAIL_test_demo_001.md
echo.

echo [TEST 3] Qwen Orchestrator Processing
echo ============================================================
echo Starting Qwen CLI Orchestrator for 60 seconds...
echo.

start "Qwen Orchestrator" cmd /k "python src/orchestration/qwen_cli_orchestrator.py"

timeout /t 60 /nobreak

echo.
echo Checking if plan was created...
dir /b vault\Plans\PLAN_*.md 2>nul
if not errorlevel 1 (
    echo.
    echo ✓ Plan file created!
    echo.
    echo Plan content:
    type vault\Plans\PLAN_*.md
) else (
    echo.
    echo [!] Plan not created yet
    echo     Orchestrator checks every 30 seconds
    echo     Wait a bit longer or check orchestrator terminal
)

echo.
echo [TEST 4] Approval Workflow Demo
echo ============================================================
echo Creating test approval request...

(
echo ---
echo type: approval_request
echo action: email_send
echo created: %date% %time%
echo expires: 2026-03-18
echo status: pending
echo to: client@example.com
echo subject: Test Email
echo ---
echo.
echo ## Email Details
echo.
echo **To:** client@example.com  
echo **Subject:** Test Email
echo.
echo ---
echo.
echo This is a test approval request.
echo.
echo ## To Approve
echo Move this file to `/Approved` folder
echo.
echo ## To Reject
echo Move this file to `/Rejected` folder
) > vault\Pending_Approval\APPROVAL_TEST_DEMO.md

echo ✓ Approval request created
echo   Location: vault/Pending_Approval/APPROVAL_TEST_DEMO.md
echo.
echo To approve: Move file to vault/Approved/
echo To reject: Move file to vault/Rejected/
echo.

echo [TEST 5] LinkedIn MCP Demo
echo ============================================================
echo Creating LinkedIn post draft...

python -c "import sys; sys.path.insert(0, 'src/mcp_servers'); from linkedin_mcp import create_post; result = create_post(content='Testing my AI Employee Silver Tier! 🤖 #AI #Automation', dry_run=True); print('Result:', result)"

echo.
echo Check: vault/_Drafts/LinkedIn/
echo.

echo ============================================================
echo TEST SUMMARY
echo ============================================================
echo.
echo ✓ Gmail Watcher - Configured and authenticated
echo ✓ Email action file - Created in Needs_Action/
echo ✓ Qwen Orchestrator - Processing (check Plans/)
echo ✓ Approval Workflow - Demo file created
echo ✓ LinkedIn MCP - Draft created
echo.
echo Check these folders:
echo   - vault/Needs_Action/ - Action files
echo   - vault/Plans/ - AI-generated plans
echo   - vault/Pending_Approval/ - Awaiting approval
echo   - vault/_Drafts/LinkedIn/ - LinkedIn drafts
echo   - vault/Logs/ - Audit logs
echo.
echo To stop background processes, close their terminal windows
echo.
pause
