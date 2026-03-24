"""
LinkedIn Auto Poster - Fully Automated Posting

Workflow:
1. First time: Run with --login to manually authenticate in browser (visible)
2. Session saved automatically for future use
3. All posting: Fully automated in background (headless mode)

Usage:
    # First time login (visible browser - you log in manually)
    python src/mcp_servers/linkedin_auto_poster.py --login

    # Post to LinkedIn (fully automated, headless)
    python src/mcp_servers/linkedin_auto_poster.py --post "Your post content here"

    # Post with image
    python src/mcp_servers/linkedin_auto_poster.py --post "Your post" --image "path/to/image.png"

    # Force visible browser for debugging
    python src/mcp_servers/linkedin_auto_poster.py --post "Your post" --visible
"""

import os
import sys
import json
import time
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()


class LinkedInAutoPoster:
    """Fully automated LinkedIn posting with session persistence."""

    def __init__(self, headless: bool = True):
        """
        Initialize LinkedIn auto poster.

        Args:
            headless: Run browser in background (default: True for automation)
        """
        self.headless = headless
        self.browser = None
        self.context = None
        self.page = None
        self.playwright = None

        # Session storage - saved in project root vault directory
        # Go up 2 levels from src/mcp_servers/ to reach project root
        project_root = Path(__file__).parent.parent.parent
        self.session_path = project_root / "vault" / ".linkedin_session"
        self.session_path.parent.mkdir(parents=True, exist_ok=True)

        # LinkedIn URLs
        self.login_url = "https://www.linkedin.com/login"
        self.feed_url = "https://www.linkedin.com/feed/"

    async def start_browser(self):
        """Start Playwright browser with session support."""
        from playwright.async_api import async_playwright

        self.playwright = await async_playwright().start()

        # Launch Chromium with anti-detection flags
        self.browser = await self.playwright.chromium.launch(
            headless=self.headless,
            args=[
                "--disable-gpu",
                "--disable-dev-shm-usage",
                "--no-sandbox",
                "--disable-blink-features=AutomationControlled",
                "--disable-features=IsolateOrigins,site-per-process",
            ]
        )

        # Load session if exists
        if self.session_path.exists():
            print("✓ Loading saved LinkedIn session...")
            try:
                with open(self.session_path, "r", encoding="utf-8") as f:
                    storage_state = json.load(f)

                self.context = await self.browser.new_context(
                    storage_state=storage_state,
                    viewport={"width": 1920, "height": 1080},
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
                )
                print("✓ Session loaded successfully")
            except Exception as e:
                print(f"⚠ Could not load session: {e}")
                print("  Starting fresh session...")
                self.context = await self.browser.new_context(
                    viewport={"width": 1920, "height": 1080},
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
                )
        else:
            print("ℹ No saved session found - starting fresh")
            self.context = await self.browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            )

        self.page = await self.context.new_page()

        # Hide automation flags
        await self.page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined,
            });
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5],
            });
        """)

    async def close_browser(self):
        """Close browser and save session."""
        if self.context:
            try:
                # Save session state
                storage_state = await self.context.storage_state()
                with open(self.session_path, "w", encoding="utf-8") as f:
                    json.dump(storage_state, f, indent=2)
                print("✓ Session saved to:", self.session_path)
            except Exception as e:
                print(f"⚠ Could not save session: {e}")

        if self.browser:
            await self.browser.close()

        if self.playwright:
            await self.playwright.stop()

    async def login(self):
        """
        Manual login to LinkedIn - visible browser for user authentication.
        
        The browser window will open and you log in normally.
        Session is saved automatically when you reach your feed.
        """
        # Force visible browser for login
        if self.browser:
            await self.browser.close()
        
        from playwright.async_api import async_playwright
        self.playwright = await async_playwright().start()
        
        self.browser = await self.playwright.chromium.launch(
            headless=False,  # Always visible for manual login
            args=[
                "--disable-gpu",
                "--disable-dev-shm-usage",
                "--no-sandbox",
            ]
        )
        
        # Fresh context for login
        self.context = await self.browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        )
        self.page = await self.context.new_page()

        print("\n" + "="*70)
        print(" LINKEDIN LOGIN - MANUAL AUTHENTICATION")
        print("="*70)
        print("\n📋 INSTRUCTIONS:")
        print("   1. A browser window will open")
        print("   2. Log in to LinkedIn normally (enter email, password, 2FA if enabled)")
        print("   3. Wait until you see your LinkedIn feed")
        print("   4. The browser will close automatically and save your session")
        print("\n⚠️  IMPORTANT:")
        print("   - Stay on the LinkedIn tab")
        print("   - Complete any CAPTCHA or 2FA if prompted")
        print("   - Wait for your feed to load before closing browser")
        print("="*70)
        print("\n⏳ Opening browser...")

        # Navigate to login
        await self.page.goto(self.login_url, wait_until="networkidle")
        
        print("\n👉 Please log in to LinkedIn in the browser window...")
        print("\n   Waiting for you to reach the feed page...")
        print("   (Timeout: 180 seconds)")
        print()

        # Wait for user to log in - monitor URL changes
        start_time = time.time()
        timeout = 180  # 3 minutes
        logged_in = False

        while time.time() - start_time < timeout:
            await asyncio.sleep(2)
            current_url = self.page.url
            
            # Check if we're on feed or other authenticated pages
            if any(pattern in current_url for pattern in [
                "/feed",
                "/mynetwork", 
                "/jobs",
                "/messaging",
                "/notifications",
            ]):
                print(f"\n✓ Detected authenticated page: {current_url}")
                logged_in = True
                
                # Wait a bit more to ensure page is fully loaded
                await asyncio.sleep(3)
                break
            
            # Check for login page still
            if "/login" in current_url or "/checkpoint" in current_url:
                continue  # Still logging in

        if not logged_in:
            print("\n⚠️  Timeout: Did not detect successful login")
            print("   Please try again or check for CAPTCHA/2FA requirements")
            await self.close_browser()
            return False

        # Save session
        await self.close_browser()

        print("\n" + "="*70)
        print(" ✅ LINKEDIN SESSION SAVED!")
        print("="*70)
        print("\n🎉 You can now post to LinkedIn automatically!")
        print("\nUsage:")
        print('   python src/mcp_servers/linkedin_auto_poster.py --post "Your post content"')
        print("\nFor debugging (visible browser):")
        print('   python src/mcp_servers/linkedin_auto_poster.py --post "Your post" --visible')
        print("="*70)
        
        return True

    async def post(self, content: str, image_path: Optional[str] = None) -> dict:
        """
        Create a post on LinkedIn - FULLY AUTOMATED.

        Args:
            content: Post text content (max 3000 characters)
            image_path: Path to image file (optional)

        Returns:
            Dictionary with post result
        """
        await self.start_browser()

        print("\n" + "="*70)
        print(" LINKEDIN AUTO POST")
        print("="*70)
        print(f"\n📝 Content: {content[:80]}{'...' if len(content) > 80 else ''}")
        if image_path:
            print(f"📎 Image: {image_path}")
        print("="*70)

        try:
            # Navigate to feed
            print("\n🌐 Navigating to LinkedIn...")
            try:
                # Use domcontentloaded for faster load, then wait for network
                await self.page.goto(self.feed_url, wait_until="domcontentloaded", timeout=30000)
                await self.page.wait_for_load_state("networkidle", timeout=30000)
            except Exception as e:
                # If timeout, check if we're actually on LinkedIn
                current_url = self.page.url
                if "linkedin.com" in current_url:
                    print(f"✓ On LinkedIn (URL: {current_url})")
                else:
                    print(f"⚠ Navigation issue: {e}")
                    raise
            await asyncio.sleep(3)

            # Check if logged in
            if "login" in self.page.url or "checkpoint" in self.page.url:
                print("\n❌ NOT LOGGED IN!")
                print("\n   Please run login first:")
                print('   python src/mcp_servers/linkedin_auto_poster.py --login')
                await self.close_browser()
                return {
                    "success": False,
                    "error": "not_logged_in",
                    "message": "Please run login first"
                }

            print("✓ Successfully loaded LinkedIn feed")

            # ========== STEP 1: Open post creator ==========
            print("\n🔘 Step 1: Opening post creator...")
            await asyncio.sleep(1)

            share_selectors = [
                'button:has-text("Start a post")',
                'button:has-text("Share")',
                '.share-box-feed-entry__trigger',
                'div[role="button"]:has-text("Start")',
            ]

            clicked = False
            for selector in share_selectors:
                try:
                    element = await self.page.query_selector(selector)
                    if element:
                        await element.scroll_into_view_if_needed()
                        await asyncio.sleep(0.5)
                        await element.click()
                        print(f"✓ Clicked post button")
                        clicked = True
                        await asyncio.sleep(1.5)
                        break
                except Exception as e:
                    continue

            if not clicked:
                print("❌ Could not find post creation button")
                await self.screenshot("error_no_share_button")
                await self.close_browser()
                return {
                    "success": False,
                    "error": "no_post_button",
                    "message": "Could not find post creation button"
                }

            # ========== STEP 2: Enter post content ==========
            print("\n✏️  Step 2: Entering post content...")
            await asyncio.sleep(1)

            editor_selectors = [
                'div[role="textbox"][contenteditable="true"]',
                'div.ql-editor[contenteditable="true"]',
                'div[aria-label*="What do you want to share?"]',
                'div[aria-label*="Write a post"]',
            ]

            editor_found = False
            for selector in editor_selectors:
                try:
                    editor = await self.page.query_selector(selector)
                    if editor:
                        # Clear and type content
                        await editor.fill("")
                        await asyncio.sleep(0.3)
                        
                        # Type with human-like delay
                        await editor.type(content, delay=30 + (len(content) // 100) * 10)
                        print(f"✓ Content entered ({len(content)} characters)")
                        editor_found = True
                        await asyncio.sleep(1)
                        break
                except:
                    continue

            if not editor_found:
                print("❌ Could not find post editor")
                await self.screenshot("error_no_editor")
                await self.close_browser()
                return {
                    "success": False,
                    "error": "no_editor",
                    "message": "Could not find post editor"
                }

            # ========== STEP 3: Add image if provided ==========
            if image_path:
                print(f"\n📎 Step 3: Adding image...")
                if os.path.exists(image_path):
                    # Wait for media button to appear
                    await asyncio.sleep(1)
                    
                    # Find file input for media
                    file_input = await self.page.query_selector('input[type="file"][accept*="image"]')
                    if file_input:
                        await file_input.set_input_files(image_path)
                        print(f"✓ Image attached: {os.path.basename(image_path)}")
                        await asyncio.sleep(3)  # Wait for upload
                    else:
                        # Try alternative: click media button first
                        media_buttons = [
                            'button:has-text("Media")',
                            'button:has-text("Add media")',
                            'button[aria-label*="media"]',
                            'button[aria-label*="image"]',
                        ]
                        
                        for btn_selector in media_buttons:
                            try:
                                media_btn = await self.page.query_selector(btn_selector)
                                if media_btn:
                                    await media_btn.click()
                                    await asyncio.sleep(1)
                                    file_input = await self.page.query_selector('input[type="file"]')
                                    if file_input:
                                        await file_input.set_input_files(image_path)
                                        print(f"✓ Image attached via media button")
                                        await asyncio.sleep(3)
                                        break
                            except:
                                continue
                else:
                    print(f"⚠️  Image not found: {image_path}")

            # ========== STEP 4: Click Post button ==========
            print("\n🚀 Step 4: Posting...")
            await asyncio.sleep(2)

            post_selectors = [
                'button:has-text("Post")',
                'button:has-text("Share")', 
                'button[aria-label="Post"]',
                'button[data-control-name="post_post"]',
                '.artdeco-button--primary:has-text("Post")',
                '.artdeco-button--primary:has-text("Share")',
            ]

            post_clicked = False
            for selector in post_selectors:
                try:
                    post_button = await self.page.query_selector(selector)
                    if post_button:
                        # Check if disabled
                        is_disabled = await post_button.get_attribute("disabled")
                        if is_disabled == "disabled":
                            print(f"  Button found but disabled: {selector}")
                            continue
                        await post_button.scroll_into_view_if_needed()
                        await asyncio.sleep(0.5)
                        await post_button.click()
                        print("✓ Post button clicked")
                        post_clicked = True
                        await asyncio.sleep(3)
                        break
                except Exception as e:
                    print(f"  Trying next selector... ({selector})")
                    continue

            if not post_clicked:
                # Take screenshot to debug
                print("❌ Could not find or click Post button")
                print("   Taking screenshot for debugging...")
                await self.screenshot("error_no_post_button")
                
                # Try to get all buttons on page for debugging
                try:
                    buttons = await self.page.query_selector_all('button')
                    print(f"   Found {len(buttons)} buttons on page")
                    for i, btn in enumerate(buttons[:10]):
                        try:
                            text = await btn.inner_text()
                            if text.strip():
                                print(f"   Button {i}: '{text.strip()[:50]}'")
                        except:
                            pass
                except:
                    pass
                    
                await self.close_browser()
                return {
                    "success": False,
                    "error": "post_button_failed",
                    "message": "Could not click Post button"
                }

            # ========== STEP 5: Verify submission ==========
            print("\n⏳ Verifying post submission...")
            await asyncio.sleep(2)

            current_url = self.page.url
            page_content = await self.page.content()

            # Success indicators
            success_indicators = [
                "feed" in current_url,
                "Thanks for sharing" in page_content,
                "Post" not in page_content,  # Post button gone
            ]

            if any(success_indicators[:2]):
                print("\n" + "="*70)
                print(" ✅ POST SUCCESSFUL!")
                print("="*70)
                await self.close_browser()
                return {
                    "success": True,
                    "posted": True,
                    "message": "Successfully posted to LinkedIn!",
                    "content_preview": content[:100],
                    "timestamp": datetime.now().isoformat(),
                }
            else:
                print("⚠️  Post status unclear - checking...")
                await self.screenshot("post_result")
                await self.close_browser()
                return {
                    "success": False,
                    "error": "unclear_result",
                    "message": "Post status unclear, check screenshot",
                    "url": current_url,
                }

        except Exception as e:
            print(f"\n❌ Error: {e}")
            await self.screenshot("error_exception")
            await self.close_browser()
            return {
                "success": False,
                "error": "exception",
                "message": str(e),
            }

    async def screenshot(self, name: str):
        """Take a screenshot for debugging."""
        try:
            logs_dir = Path(__file__).parent.parent / "vault" / "Logs"
            logs_dir.mkdir(parents=True, exist_ok=True)
            
            screenshot_path = logs_dir / f"linkedin_{name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            await self.page.screenshot(path=str(screenshot_path), full_page=True)
            print(f"📸 Screenshot saved: {screenshot_path}")
        except Exception as e:
            print(f"⚠️  Could not save screenshot: {e}")


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(
        description="LinkedIn Auto Poster - Fully Automated",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # First time login (visible browser)
  python src/mcp_servers/linkedin_auto_poster.py --login

  # Post to LinkedIn (automated, headless)
  python src/mcp_servers/linkedin_auto_poster.py --post "Your post content"

  # Post with image
  python src/mcp_servers/linkedin_auto_poster.py --post "Your post" --image "image.png"

  # Post with visible browser (debugging)
  python src/mcp_servers/linkedin_auto_poster.py --post "Your post" --visible
        """
    )
    parser.add_argument("--login", action="store_true", help="Manual login to LinkedIn (visible browser)")
    parser.add_argument("--post", type=str, help="Post content to LinkedIn")
    parser.add_argument("--image", type=str, help="Image path to attach")
    parser.add_argument("--visible", action="store_true", help="Show browser window (for debugging)")

    args = parser.parse_args()

    async def run():
        if args.login:
            # Login flow - always visible
            linkedin = LinkedInAutoPoster(headless=False)
            success = await linkedin.login()
            sys.exit(0 if success else 1)

        elif args.post:
            # Post flow - headless by default
            linkedin = LinkedInAutoPoster(headless=not args.visible)
            
            # Check if session exists
            if not linkedin.session_path.exists():
                print("\n❌ NOT LOGGED IN!")
                print("\n   Please login first:")
                print('   python src/mcp_servers/linkedin_auto_poster.py --login')
                sys.exit(1)

            result = await linkedin.post(args.post, args.image)
            
            print(f"\n{'='*70}")
            print(" RESULT")
            print('='*70)
            print(json.dumps(result, indent=2))

            if result.get("success"):
                print("\n🎉 Check your LinkedIn profile to see the post!")
                sys.exit(0)
            else:
                print("\n⚠️  Post failed. Check Logs/ for screenshots.")
                sys.exit(1)

        else:
            parser.print_help()

    # Run async
    asyncio.run(run())


if __name__ == "__main__":
    main()
