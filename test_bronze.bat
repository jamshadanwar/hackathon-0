@echo off
REM ============================================================
REM Personal AI Employee - Quick Test Script (Bronze Tier)
REM ============================================================

echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║                                                          ║
echo ║     Personal AI Employee - Bronze Tier Test              ║
echo ║     Using Qwen Code as Orchestrator                      ║
echo ║                                                          ║
echo ╚══════════════════════════════════════════════════════════╝
echo.

REM Check if .env exists
if not exist .env (
    echo [!] .env file not found!
    echo [+] Copying .env.example to .env...
    copy .env.example .env
    echo.
    echo [!] Please edit .env and set your DASHSCOPE_API_KEY
    echo [!] Then run this script again
    echo.
    pause
    exit /b
)

echo [✓] .env file found
echo.

REM Test 1: Check if watcher is working
echo ============================================================
echo TEST 1: File System Watcher
echo ============================================================
echo.
echo Starting File Watcher in background...
echo Watcher will monitor: vault\Inbox\
echo.

REM Start watcher in background
start "File Watcher" cmd /k "python src/watchers/filesystem_watcher.py"

echo [+] File Watcher started!
echo.
echo Waiting 3 seconds for watcher to initialize...
timeout /t 3 /nobreak >nul
echo.

echo [+] Creating test file in vault\Inbox\...
echo This is a test invoice - Amount: $100 - Date: 2026-03-17 > vault\Inbox\test_invoice.txt
echo.

echo Waiting 5 seconds for watcher to detect file...
timeout /t 5 /nobreak >nul
echo.

REM Check if action file was created
dir /b vault\Needs_Action\FILE_*.md >nul 2>&1
if %errorlevel% equ 0 (
    echo [✓] SUCCESS! Action file created in Needs_Action folder
    echo.
    echo Action files created:
    dir /b vault\Needs_Action\FILE_*.md
    echo.
) else (
    echo [!] No action file detected yet
    echo     Check if watcher is running
    echo.
)

echo.
echo ============================================================
echo TEST 2: View Action File Content
echo ============================================================
echo.

REM Get the first action file
for %%f in (vault\Needs_Action\FILE_*.md) do (
    echo Content of: %%f
    echo ----------------------------------------------------------
    type "%%f"
    echo.
    echo ----------------------------------------------------------
    goto :found_file
)
:found_file

echo.
echo ============================================================
echo TEST 3: Manual Qwen Analysis
echo ============================================================
echo.
echo To analyze this task with Qwen Code:
echo.
echo 1. Copy the content above
echo 2. Go to: https://dashscope.console.aliyun.com/
echo 3. Paste in the playground
echo 4. Ask Qwen to create an action plan
echo.
echo OR use the automated Qwen Orchestrator:
echo    python src/orchestration/qwen_orchestrator.py
echo.

echo ============================================================
echo TEST 4: Check Logs
echo ============================================================
echo.
if exist vault\Logs\*.jsonl (
    echo Log files created:
    dir /b vault\Logs\*.jsonl
    echo.
    echo Latest log entries:
    for %%f in (vault\Logs\*.jsonl) do (
        echo.
        echo File: %%f
        type "%%f"
    )
) else (
    echo [!] No log files found
)

echo.
echo ============================================================
echo TEST COMPLETE
echo ============================================================
echo.
echo Next Steps:
echo   1. Review the action file in vault/Needs_Action/
echo   2. Use Qwen Code to analyze it (manual or automated)
echo   3. Check the audit logs in vault/Logs/
echo.
echo To stop the File Watcher, close its terminal window
echo.
echo For full testing guide, see: docs/TESTING_GUIDE.md
echo.
pause
