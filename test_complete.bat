@echo off
REM ============================================================
REM Personal AI Employee - Complete Bronze Tier Test
REM Runs BOTH File Watcher AND Orchestrator
REM ============================================================

echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║                                                          ║
echo ║     Complete Bronze Tier Test                            ║
echo ║     File Watcher + Qwen Orchestrator                     ║
echo ║                                                          ║
echo ╚══════════════════════════════════════════════════════════╝
echo.

REM Check if .env exists
if not exist .env (
    echo [!] .env file not found!
    echo [+] Copying .env.example to .env...
    copy .env.example .env
)

echo [✓] .env file found
echo.

REM Clean up old test files
echo [+] Cleaning up old test files...
del /Q vault\Inbox\test_*.txt 2>nul
del /Q vault\Needs_Action\FILE_test_*.md 2>nul
del /Q vault\Plans\PLAN_test_*.md 2>nul
del /Q vault\In_Progress\FILE_test_*.md 2>nul
echo.

echo ============================================================
echo STEP 1: Start File Watcher (Terminal 1)
echo ============================================================
echo.
echo Starting File Watcher in background...
echo This watches vault/Inbox/ for new files
echo.

start "File Watcher" cmd /k "python src/watchers/filesystem_watcher.py"

echo [+] File Watcher started!
echo.
echo Waiting 3 seconds for initialization...
timeout /t 3 /nobreak >nul
echo.

echo ============================================================
echo STEP 2: Start Qwen Orchestrator (Terminal 2)
echo ============================================================
echo.
echo Starting Qwen CLI Orchestrator in background...
echo This processes files every 30 seconds
echo.

start "Qwen Orchestrator" cmd /k "python src/orchestration/qwen_cli_orchestrator.py"

echo [+] Qwen Orchestrator started!
echo.
echo Waiting 3 seconds for initialization...
timeout /t 3 /nobreak >nul
echo.

echo ============================================================
echo STEP 3: Create Test File
echo ============================================================
echo.
echo Creating test invoice in vault/Inbox/...
echo.

REM Create test file with detailed invoice content
(
echo Invoice #TEST-001
echo.
echo Client: Test Client Company
echo Amount: $500.00
echo Due Date: January 31, 2026
echo.
echo Description: AI Employee Development Services
echo.
echo Please process this invoice for payment.
) > vault\Inbox\test_invoice_001.txt

echo [✓] Test file created: vault\Inbox\test_invoice_001.txt
echo.
echo File content:
type vault\Inbox\test_invoice_001.txt
echo.

echo ============================================================
echo STEP 4: Watch Processing (Wait 40 seconds)
echo ============================================================
echo.
echo Watch the File Watcher and Orchestrator terminals!
echo.
echo In 2-5 seconds: File Watcher should detect the file
echo In 30-35 seconds: Orchestrator should process it
echo.
echo Countdown:
for /L %%i in (40,-1,1) do (
    set /p "=%%i " <nul
    timeout /t 1 /nobreak >nul
)
echo.
echo.

echo ============================================================
echo STEP 5: Check Results
echo ============================================================
echo.

REM Check if file was processed
echo Checking file locations...
echo.

if exist vault\In_Progress\FILE_test_invoice_*.md (
    echo [✓] File moved to In_Progress/
    dir /b vault\In_Progress\FILE_test_invoice_*.md
    echo.
) else if exist vault\Needs_Action\FILE_test_invoice_*.md (
    echo [!] File still in Needs_Action/ (orchestrator hasn't processed yet)
    dir /b vault\Needs_Action\FILE_test_invoice_*.md
    echo     Wait another 30 seconds...
    echo.
) else (
    echo [!] File not found in either folder
    echo     Checking Inbox...
    dir /b vault\Inbox\test_*.txt 2>nul
    echo.
)

REM Check if plan was created
echo Checking for plan files...
echo.
for %%f in (vault\Plans\PLAN_test*.md vault\Plans\PLAN_FILE*.md) do (
    echo.
    echo ╔════════════════════════════════════════════════════════╗
    echo ║  [✓] PLAN FILE CREATED!                                ║
    echo ╚════════════════════════════════════════════════════════╝
    echo.
    echo File: %%f
    echo.
    echo --- BEGIN PLAN FILE ---
    type "%%f"
    echo --- END PLAN FILE ---
    echo.
    goto :plan_found
)

echo [!] No plan file found yet
echo     Check the File Watcher and Orchestrator terminals
echo     for error messages.
echo.

:plan_found
echo.
echo ============================================================
echo STEP 6: Check Dashboard
echo ============================================================
echo.

if exist vault\Dashboard.md (
    echo Dashboard.md status:
    echo.
    powershell -Command "Get-Content vault\Dashboard.md | Select-String -Pattern 'Qwen CLI Orchestrator' -Context 0,5"
    echo.
)

echo.
echo ============================================================
echo TEST COMPLETE
echo ============================================================
echo.
echo What Should Have Happened:
echo   1. ✓ File Watcher detected test_invoice_001.txt
echo   2. ✓ Created action file in Needs_Action/
echo   3. ✓ Copied file to _Processing/
echo   4. ✓ Orchestrator moved file to In_Progress/
echo   5. ✓ Orchestrator called Ollama for AI analysis
echo   6. ✓ Created plan file in Plans/
echo   7. ✓ Updated Dashboard.md
echo.
echo Check These Terminals:
echo   - "File Watcher" - Should show file detection
echo   - "Qwen Orchestrator" - Should show processing
echo.
echo Check These Folders:
echo   - vault\In_Progress\ - Should have the action file
echo   - vault\Plans\ - Should have the AI-generated plan
echo   - vault\_Processing\ - Should have the copied file
echo   - vault\Logs\ - Should have audit log entries
echo.
echo To Stop Background Processes:
echo   - Close the "File Watcher" terminal window
echo   - Close the "Qwen Orchestrator" terminal window
echo.
echo Next Steps:
echo   1. Open the plan file in vault/Plans/
echo   2. Read the AI analysis
echo   3. Review the action plan
echo   4. Record this for your demo video!
echo.
pause
