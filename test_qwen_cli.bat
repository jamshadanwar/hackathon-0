@echo off
REM ============================================================
REM Personal AI Employee - Qwen CLI Orchestrator Test
REM ============================================================

echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║                                                          ║
echo ║     Qwen CLI Orchestrator - Automatic Test               ║
echo ║     No API Key Required - Local AI Analysis              ║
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
echo.

echo ============================================================
echo STEP 1: Start Qwen CLI Orchestrator
echo ============================================================
echo.
echo Starting orchestrator in background...
echo The orchestrator will:
echo   1. Watch Needs_Action/ folder
echo   2. Analyze files with Qwen CLI (or rule-based)
echo   3. Create plans in Plans/ folder
echo   4. Update Dashboard.md
echo.

REM Start orchestrator in background
start "Qwen CLI Orchestrator" cmd /k "python src/orchestration/qwen_cli_orchestrator.py"

echo [+] Orchestrator started!
echo.
echo Waiting 3 seconds for initialization...
timeout /t 3 /nobreak >nul
echo.

echo ============================================================
echo STEP 2: Create Test File
echo ============================================================
echo.
echo Creating test invoice file in vault\Inbox\...
echo.

REM Create test file with invoice content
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
echo STEP 3: Wait for Processing
echo ============================================================
echo.
echo Waiting 35 seconds for orchestrator to detect and process...
echo.

REM Countdown
for /L %%i in (35,-1,1) do (
    set /p "=%%i " <nul
    timeout /t 1 /nobreak >nul
)
echo.
echo.

echo ============================================================
echo STEP 4: Check Results
echo ============================================================
echo.

REM Check if file was moved to In_Progress
if exist vault\In_Progress\FILE_test_invoice_*.md (
    echo [✓] File moved to In_Progress/
    dir /b vault\In_Progress\FILE_test_invoice_*.md
    echo.
) else (
    echo [!] File still in Needs_Action (checking...)
    dir /b vault\Needs_Action\FILE_test_invoice_*.md 2>nul
    echo.
)

REM Check if plan was created
echo Checking for plan files...
for %%f in (vault\Plans\PLAN_test_invoice_*.md) do (
    echo.
    echo [✓] PLAN FILE CREATED: %%f
    echo.
    echo ============================================================
    echo PLAN FILE CONTENT:
    echo ============================================================
    type "%%f"
    echo.
    echo ============================================================
    goto :plan_found
)

echo [!] No plan file found yet
echo     The orchestrator may still be processing
echo     Check the orchestrator terminal for errors
echo.

:plan_found
echo.
echo ============================================================
echo STEP 5: Check Dashboard Update
echo ============================================================
echo.

if exist vault\Dashboard.md (
    echo Dashboard.md exists
    echo.
    echo Last 20 lines:
    powershell -Command "Get-Content vault\Dashboard.md -Tail 20"
    echo.
)

echo.
echo ============================================================
echo TEST COMPLETE
echo ============================================================
echo.
echo What Just Happened:
echo   1. File Watcher detected test_invoice_001.txt
echo   2. Created action file in Needs_Action/
echo   3. Qwen CLI Orchestrator analyzed the file
echo   4. Created plan file in Plans/
echo   5. Updated Dashboard.md
echo.
echo Next Steps:
echo   - Review the plan file in vault/Plans/
echo   - Check orchestrator terminal for any errors
echo   - To stop orchestrator, close its terminal window
echo.
echo To Enable AI Analysis (Optional):
echo   1. Download ollama: https://ollama.com/
echo   2. Run: ollama pull qwen2.5-coder:7b
echo   3. Restart orchestrator
echo.
echo Currently using: Rule-based analysis (works without AI)
echo.
pause
