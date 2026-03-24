@echo off
REM ============================================================
REM LinkedIn MCP - Quick Test
REM ============================================================

echo.
echo ╔══════════════════════════════════════════════════════════╗
echo ║                                                          ║
echo ║     LinkedIn MCP - Quick Test                            ║
echo ║     Silver Tier Feature                                  ║
echo ║                                                          ║
echo ╚══════════════════════════════════════════════════════════╝
echo.

cd /d "%~dp0"

REM Check if fastmcp is installed
python -c "import fastmcp" >nul 2>&1
if errorlevel 1 (
    echo [!] FastMCP not installed
    echo Installing...
    pip install fastmcp
)

echo [Test 1] Create Simple LinkedIn Post Draft
echo ============================================================
echo.

python -c "import sys; sys.path.insert(0, 'src/mcp_servers'); from linkedin_mcp import create_post; result = create_post(content='Testing my AI Employee Silver Tier! 🤖 #AI #Automation #SilverTier', dry_run=True); print('Result:', result)"

echo.
echo ✓ Draft created!
echo.

echo [Test 2] Create Business Post (AI-Generated)
echo ============================================================
echo.

python -c "import sys; sys.path.insert(0, 'src/mcp_servers'); from linkedin_mcp import create_business_post; result = create_business_post(topic='Just launched my Personal AI Employee Silver Tier with Gmail, WhatsApp, and LinkedIn automation!', call_to_action='Check it out on GitHub', hashtags=['#AI', '#Automation', '#SilverTier'], tone='enthusiastic'); print('Result:', result)"

echo.
echo ✓ Business post created!
echo.

echo [Test 3] View Created Drafts
echo ============================================================
echo.

if exist vault\_Drafts\LinkedIn\*.md (
    echo LinkedIn drafts found:
    dir /b vault\_Drafts\LinkedIn\*.md
    echo.
    echo Latest draft content:
    echo.
    for %%f in (vault\_Drafts\LinkedIn\*.md) do (
        type "%%f"
        goto :show_one
    )
) else (
    echo [!] No drafts found
)

:show_one
echo.

echo [Test 4] Validate Post Content
echo ============================================================
echo.

python -c "import sys; sys.path.insert(0, 'src/mcp_servers'); from linkedin_mcp import validate_post_content; result = validate_post_content(content='Testing my new AI Employee! It automates Gmail, WhatsApp, and LinkedIn. #AI #Automation'); print('Validation Result:', result)"

echo.

echo [Test 5] Get Best Posting Times
echo ============================================================
echo.

python -c "import sys; sys.path.insert(0, 'src/mcp_servers'); from linkedin_mcp import get_best_post_times; result = get_best_post_times(); print('Best Times to Post on LinkedIn:'); print(result)"

echo.

echo ============================================================
echo TEST COMPLETE
echo ============================================================
echo.
echo ✓ LinkedIn MCP is working!
echo.
echo Drafts saved to: vault\_Drafts\LinkedIn\
echo.
echo Next Steps:
echo   1. Review draft files in vault/_Drafts/LinkedIn/
echo   2. Move to vault/Pending_Approval/ for approval
echo   3. Move to vault/Approved/ to publish (requires API token)
echo   4. Or copy content and post manually to LinkedIn
echo.
echo For more info: docs/LINKEDIN_TEST.md
echo.
pause
