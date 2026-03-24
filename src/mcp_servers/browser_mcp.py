"""
Browser MCP Server - Gold Tier

Web automation using Playwright for:
- Payment portals
- Bank statement downloads
- Form filling
- Data extraction
- Screenshot capture

Usage:
    fastmcp run src/mcp_servers/browser_mcp.py

Or with Claude Code:
    claude --mcp "browser" "fastmcp run src/mcp_servers/browser_mcp.py"
"""

import os
import sys
import json
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

try:
    from fastmcp import FastMCP
except ImportError:
    print("Installing fastmcp...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "fastmcp"])
    from fastmcp import FastMCP

from playwright.async_api import async_playwright


# Initialize MCP server
mcp = FastMCP("Browser Automation")

# Global browser state
_browser_state = {
    "playwright": None,
    "browser": None,
    "context": None,
    "page": None,
    "headless": True,
}

# Session storage
SESSION_PATH = Path(__file__).parent.parent / "vault" / ".browser_session"
SCREENSHOT_PATH = Path(__file__).parent.parent / "vault" / "Logs" / "browser_screenshots"
SCREENSHOT_PATH.mkdir(parents=True, exist_ok=True)


class BrowserManager:
    """Manage browser instance and sessions."""

    @staticmethod
    async def start(headless: bool = True) -> None:
        """Start browser if not already running."""
        if _browser_state["browser"] is None:
            _browser_state["headless"] = headless
            _browser_state["playwright"] = await async_playwright().start()
            
            _browser_state["browser"] = await _browser_state["playwright"].chromium.launch(
                headless=headless,
                args=[
                    "--disable-gpu",
                    "--disable-dev-shm-usage",
                    "--no-sandbox",
                    "--disable-blink-features=AutomationControlled",
                ]
            )
            
            # Load session if exists
            if SESSION_PATH.exists():
                try:
                    with open(SESSION_PATH, "r", encoding="utf-8") as f:
                        storage_state = json.load(f)
                    _browser_state["context"] = await _browser_state["browser"].new_context(
                        storage_state=storage_state,
                        viewport={"width": 1920, "height": 1080},
                    )
                    print("✓ Browser session loaded")
                except Exception as e:
                    print(f"⚠ Could not load session: {e}")
                    _browser_state["context"] = await _browser_state["browser"].new_context(
                        viewport={"width": 1920, "height": 1080},
                    )
            else:
                _browser_state["context"] = await _browser_state["browser"].new_context(
                    viewport={"width": 1920, "height": 1080},
                )
            
            _browser_state["page"] = await _browser_state["context"].new_page()
            
            # Hide automation flags
            await _browser_state["page"].add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined,
                });
            """)
            
            print("✓ Browser started")

    @staticmethod
    async def save_session() -> None:
        """Save browser session."""
        if _browser_state["context"]:
            try:
                storage_state = await _browser_state["context"].storage_state()
                with open(SESSION_PATH, "w", encoding="utf-8") as f:
                    json.dump(storage_state, f, indent=2)
                print("✓ Browser session saved")
            except Exception as e:
                print(f"⚠ Could not save session: {e}")

    @staticmethod
    async def stop() -> None:
        """Stop browser and save session."""
        await BrowserManager.save_session()
        
        if _browser_state["browser"]:
            await _browser_state["browser"].close()
            _browser_state["browser"] = None
        
        if _browser_state["playwright"]:
            await _browser_state["playwright"].stop()
            _browser_state["playwright"] = None
        
        print("✓ Browser stopped")

    @staticmethod
    def get_page():
        """Get current page."""
        if _browser_state["page"] is None:
            raise RuntimeError("Browser not started. Call navigate() first.")
        return _browser_state["page"]


@mcp.tool()
async def browser_navigate(url: str, headless: bool = True) -> Dict[str, Any]:
    """
    Navigate to a URL and return page content.
    
    Args:
        url: URL to navigate to
        headless: Run browser in background (default: True)
    
    Returns:
        Dictionary with page title, URL, and content snippet
    """
    await BrowserManager.start(headless=headless)
    
    page = BrowserManager.get_page()
    
    print(f"🌐 Navigating to: {url}")
    
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=30000)
        await page.wait_for_load_state("networkidle", timeout=30000)
    except Exception as e:
        print(f"⚠ Navigation warning: {e}")
    
    title = await page.title()
    current_url = page.url
    
    # Get content snippet
    content = await page.content()
    content_snippet = content[:500] + "..." if len(content) > 500 else content
    
    return {
        "success": True,
        "url": current_url,
        "title": title,
        "content_snippet": content_snippet,
        "timestamp": datetime.now().isoformat(),
    }


@mcp.tool()
async def browser_click(selector: str) -> Dict[str, Any]:
    """
    Click an element matching the selector.
    
    Args:
        selector: CSS selector for the element to click
    
    Returns:
        Dictionary with click result
    """
    page = BrowserManager.get_page()
    
    print(f"🖱️  Clicking: {selector}")
    
    try:
        element = await page.query_selector(selector)
        if element is None:
            return {
                "success": False,
                "error": f"Element not found: {selector}",
            }
        
        await element.scroll_into_view_if_needed()
        await element.click()
        await asyncio.sleep(1)  # Wait for action to complete
        
        return {
            "success": True,
            "clicked": selector,
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


@mcp.tool()
async def browser_fill(selector: str, value: str) -> Dict[str, Any]:
    """
    Fill a form field with a value.
    
    Args:
        selector: CSS selector for the input field
        value: Value to fill
    
    Returns:
        Dictionary with fill result
    """
    page = BrowserManager.get_page()
    
    print(f"⌨️  Filling {selector} with: {'*' * len(value) if 'password' in selector.lower() else value}")
    
    try:
        element = await page.query_selector(selector)
        if element is None:
            return {
                "success": False,
                "error": f"Element not found: {selector}",
            }
        
        await element.fill(value)
        await asyncio.sleep(0.5)
        
        return {
            "success": True,
            "filled": selector,
            "value_length": len(value),
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


@mcp.tool()
async def browser_fill_form(form_data: Dict[str, str], submit: bool = False) -> Dict[str, Any]:
    """
    Fill multiple form fields.
    
    Args:
        form_data: Dictionary of selector -> value mappings
        submit: Whether to submit the form after filling
    
    Returns:
        Dictionary with fill results
    """
    page = BrowserManager.get_page()
    
    print(f"📝 Filling form with {len(form_data)} fields")
    
    results = {
        "success": True,
        "filled_fields": [],
        "failed_fields": [],
    }
    
    for selector, value in form_data.items():
        try:
            element = await page.query_selector(selector)
            if element:
                await element.fill(value)
                results["filled_fields"].append(selector)
                print(f"  ✓ Filled: {selector}")
            else:
                results["failed_fields"].append(selector)
                print(f"  ✗ Not found: {selector}")
        except Exception as e:
            results["failed_fields"].append(selector)
            print(f"  ✗ Error filling {selector}: {e}")
    
    if submit and results["success"]:
        # Try to find and click submit button
        submit_selectors = [
            'button[type="submit"]',
            'input[type="submit"]',
            'button:has-text("Submit")',
            'button:has-text("Save")',
        ]
        
        for sel in submit_selectors:
            try:
                btn = await page.query_selector(sel)
                if btn:
                    await btn.click()
                    print(f"  ✓ Form submitted via: {sel}")
                    break
            except:
                continue
    
    results["timestamp"] = datetime.now().isoformat()
    return results


@mcp.tool()
async def browser_screenshot(name: Optional[str] = None, full_page: bool = False) -> Dict[str, Any]:
    """
    Take a screenshot of the current page.
    
    Args:
        name: Optional name for the screenshot file
        full_page: Capture full page (default: False - viewport only)
    
    Returns:
        Dictionary with screenshot path
    """
    page = BrowserManager.get_page()
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    screenshot_name = name or f"screenshot_{timestamp}"
    screenshot_path = SCREENSHOT_PATH / f"{screenshot_name}.png"
    
    print(f"📸 Taking screenshot: {screenshot_path}")
    
    try:
        await page.screenshot(
            path=str(screenshot_path),
            full_page=full_page,
        )
        
        return {
            "success": True,
            "path": str(screenshot_path),
            "timestamp": timestamp,
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


@mcp.tool()
async def browser_get_text(selector: str) -> Dict[str, Any]:
    """
    Get text content of an element.
    
    Args:
        selector: CSS selector for the element
    
    Returns:
        Dictionary with text content
    """
    page = BrowserManager.get_page()
    
    try:
        element = await page.query_selector(selector)
        if element is None:
            return {
                "success": False,
                "error": f"Element not found: {selector}",
            }
        
        text = await element.inner_text()
        
        return {
            "success": True,
            "text": text,
            "selector": selector,
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


@mcp.tool()
async def browser_get_attribute(selector: str, attribute: str) -> Dict[str, Any]:
    """
    Get attribute value of an element.
    
    Args:
        selector: CSS selector for the element
        attribute: Attribute name (e.g., "href", "src", "value")
    
    Returns:
        Dictionary with attribute value
    """
    page = BrowserManager.get_page()
    
    try:
        element = await page.query_selector(selector)
        if element is None:
            return {
                "success": False,
                "error": f"Element not found: {selector}",
            }
        
        value = await element.get_attribute(attribute)
        
        return {
            "success": True,
            "value": value,
            "selector": selector,
            "attribute": attribute,
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


@mcp.tool()
async def browser_wait_for(selector: str, timeout: int = 10000) -> Dict[str, Any]:
    """
    Wait for an element to appear.
    
    Args:
        selector: CSS selector to wait for
        timeout: Timeout in milliseconds
    
    Returns:
        Dictionary with wait result
    """
    page = BrowserManager.get_page()
    
    print(f"⏳ Waiting for: {selector} (timeout: {timeout}ms)")
    
    try:
        await page.wait_for_selector(selector, timeout=timeout)
        
        return {
            "success": True,
            "found": selector,
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


@mcp.tool()
async def browser_evaluate(javascript: str) -> Dict[str, Any]:
    """
    Execute JavaScript code on the page.
    
    Args:
        javascript: JavaScript code to execute
    
    Returns:
        Dictionary with evaluation result
    """
    page = BrowserManager.get_page()
    
    print(f"🔧 Evaluating JavaScript")
    
    try:
        result = await page.evaluate(javascript)
        
        return {
            "success": True,
            "result": result,
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


@mcp.tool()
async def browser_upload_file(selector: str, file_path: str) -> Dict[str, Any]:
    """
    Upload a file to a file input element.
    
    Args:
        selector: CSS selector for the file input
        file_path: Path to the file to upload
    
    Returns:
        Dictionary with upload result
    """
    page = BrowserManager.get_page()
    
    print(f"📎 Uploading file: {file_path} to {selector}")
    
    if not os.path.exists(file_path):
        return {
            "success": False,
            "error": f"File not found: {file_path}",
        }
    
    try:
        element = await page.query_selector(selector)
        if element is None:
            return {
                "success": False,
                "error": f"Element not found: {selector}",
            }
        
        await element.set_input_files(file_path)
        
        return {
            "success": True,
            "uploaded": file_path,
            "selector": selector,
            "timestamp": datetime.now().isoformat(),
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


@mcp.tool()
async def browser_close() -> Dict[str, Any]:
    """
    Close the browser and save session.
    
    Returns:
        Dictionary with close result
    """
    print("🚪 Closing browser...")
    await BrowserManager.stop()
    
    return {
        "success": True,
        "message": "Browser closed and session saved",
        "timestamp": datetime.now().isoformat(),
    }


# Cleanup on shutdown
@mcp.shutdown
async def shutdown():
    """Clean up browser on server shutdown."""
    await BrowserManager.stop()


if __name__ == "__main__":
    # Run MCP server
    mcp.run()
