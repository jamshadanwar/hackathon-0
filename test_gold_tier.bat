@echo off
REM ============================================================
REM Gold Tier Demo Test
REM ============================================================
REM Tests all Gold Tier features:
REM - Browser MCP Server
REM - Odoo 19 MCP Server
REM - CEO Briefing Generator
REM - Ralph Wiggum Persistence Loop
REM - Security Scanner
REM ============================================================

echo.
echo ========================================================================
echo   GOLD TIER DEMO - AI Employee FTE
echo ========================================================================
echo.

cd /d "%~dp0"

echo Testing Gold Tier Components...
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [!] Python not found!
    pause
    exit /b 1
)

echo [✓] Python found
echo.

:menu
echo ========================================================================
echo   GOLD TIER TEST MENU
echo ========================================================================
echo.
echo Select a component to test:
echo.
echo 1. Browser MCP Server (Web Automation)
echo 2. Odoo 19 MCP Server (Accounting)
echo 3. CEO Briefing Generator
echo 4. Ralph Wiggum Persistence Loop
echo 5. Security Scanner
echo 6. Run All Tests
echo 7. Exit
echo.
set /p choice="Enter choice (1-7): "

if "%choice%"=="1" goto :test_browser
if "%choice%"=="2" goto :test_odoo
if "%choice%"=="3" goto :test_briefing
if "%choice%"=="4" goto :test_ralph
if "%choice%"=="5" goto :test_security
if "%choice%"=="6" goto :test_all
if "%choice%"=="7" goto :exit

echo Invalid choice
goto :menu

:test_browser
echo.
echo ========================================================================
echo   TEST: Browser MCP Server
echo ========================================================================
echo.
echo This will start the Browser MCP server for web automation.
echo.
echo Features:
echo   - Navigate to URLs
echo   - Click elements
echo   - Fill forms
echo   - Take screenshots
echo   - Upload files
echo.
pause

echo.
echo Starting Browser MCP Server...
echo.
echo Press Ctrl+C to stop the server
echo.

python -m fastmcp run src/mcp_servers/browser_mcp.py

if errorlevel 1 (
    echo.
    echo [!] Browser MCP test failed
    echo     Make sure fastmcp and playwright are installed:
    echo     pip install fastmcp playwright
    echo     playwright install chromium
) else (
    echo [✓] Browser MCP test completed
)

pause
goto :menu

:test_odoo
echo.
echo ========================================================================
echo   TEST: Odoo 19 MCP Server
echo ========================================================================
echo.
echo This will start the Odoo MCP server for accounting integration.
echo.
echo Requires .env configuration:
echo   ODOO_URL=https://your-odoo-instance.com
echo   ODOO_DB=your_database
echo   ODOO_API_KEY=your_api_key
echo.
pause

echo.
echo Starting Odoo MCP Server...
echo.
echo Press Ctrl+C to stop the server
echo.

python -m fastmcp run src/mcp_servers/odoo_mcp.py

if errorlevel 1 (
    echo.
    echo [!] Odoo MCP test failed
    echo     Check your Odoo credentials in .env
) else (
    echo [✓] Odoo MCP test completed
)

pause
goto :menu

:test_briefing
echo.
echo ========================================================================
echo   TEST: CEO Briefing Generator
echo ========================================================================
echo.
echo This will generate a CEO briefing for last week.
echo.

echo Running CEO Briefing Generator...
echo.

python src/orchestration/ceo_briefing.py --weekly

if errorlevel 1 (
    echo.
    echo [!] CEO Briefing test failed
) else (
    echo [✓] CEO Briefing generated successfully
    echo     Check vault/Briefings/ for the report
)

pause
goto :menu

:test_ralph
echo.
echo ========================================================================
echo   TEST: Ralph Wiggum Persistence Loop
echo ========================================================================
echo.
echo This will demonstrate the persistence loop with a sample task.
echo.

set /p task="Enter a task objective (or press Enter for demo): "

if "%task%"=="" (
    set task=Process all files in Needs_Action folder
)

echo.
echo Running Ralph Wiggum Loop with task:
echo   %task%
echo.
echo Note: This is a demo - actual Claude integration requires setup
echo.

python src/orchestration/ralph_wiggum.py --task "%task%" --max-iterations 3 --check-interval 5

if errorlevel 1 (
    echo.
    echo [!] Ralph Wiggum test failed
) else (
    echo [✓] Ralph Wiggum test completed
    echo     Check vault/In_Progress/ralph/ and vault/Done/
)

pause
goto :menu

:test_security
echo.
echo ========================================================================
echo   TEST: Security Scanner
echo ========================================================================
echo.
echo This will scan the vault for security issues and credential leaks.
echo.

echo Running Security Scan...
echo.

python src/utils/security.py --scan

if errorlevel 1 (
    echo.
    echo [!] Security scan failed
) else (
    echo [✓] Security scan completed
    echo     Check vault/Logs/ for security reports
)

pause
goto :menu

:test_all
echo.
echo ========================================================================
echo   RUN ALL GOLD TIER TESTS
echo ========================================================================
echo.
echo This will run all Gold Tier component tests sequentially.
echo.
set /p confirm="Continue? (y/n): "

if /i not "%confirm%"=="y" goto :menu

echo.
echo Starting comprehensive Gold Tier test suite...
echo.

REM Test 1: Security Scanner
echo.
echo ------------------------------------------------------------------------
echo TEST 1/5: Security Scanner
echo ------------------------------------------------------------------------
python src/utils/security.py --scan --no-save
echo.

REM Test 2: CEO Briefing
echo.
echo ------------------------------------------------------------------------
echo TEST 2/5: CEO Briefing Generator
echo ------------------------------------------------------------------------
python src/orchestration/ceo_briefing.py --no-save
echo.

REM Test 3: Ralph Wiggum (quick demo)
echo.
echo ------------------------------------------------------------------------
echo TEST 3/5: Ralph Wiggum Persistence Loop
echo ------------------------------------------------------------------------
python src/orchestration/ralph_wiggum.py --task "Demo task" --max-iterations 1 --check-interval 1
echo.

REM Test 4: Browser MCP (syntax check only)
echo.
echo ------------------------------------------------------------------------
echo TEST 4/5: Browser MCP Server
echo ------------------------------------------------------------------------
python -m py_compile src/mcp_servers/browser_mcp.py
if errorlevel 1 (
    echo [!] Browser MCP syntax check failed
) else (
    echo [✓] Browser MCP syntax OK
)
echo.

REM Test 5: Odoo MCP (syntax check only)
echo.
echo ------------------------------------------------------------------------
echo TEST 5/5: Odoo 19 MCP Server
echo ------------------------------------------------------------------------
python -m py_compile src/mcp_servers/odoo_mcp.py
if errorlevel 1 (
    echo [!] Odoo MCP syntax check failed
) else (
    echo [✓] Odoo MCP syntax OK
)
echo.

echo.
echo ========================================================================
echo   ALL TESTS COMPLETED
echo ========================================================================
echo.

pause
goto :menu

:exit
echo.
echo Goodbye!
exit /b
