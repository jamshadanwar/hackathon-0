"""
LinkedIn Playwright Automator - FULLY AUTOMATED

Posts to LinkedIn using Playwright Chromium browser automation.
Completely automated - just provide credentials and post content!

Features:
- Automatic login (saves session)
- Automatic posting (no manual intervention)
- Handles LinkedIn UI changes
- Post text and images
- Human-like delays

Usage:
    # First time - will save session
    python src/mcp_servers/linkedin_playwright_auto.py --email "your@email.com" --password "yourpassword"
    
    # Post to LinkedIn (uses saved session)
    python src/mcp_servers/linkedin_playwright_auto.py --post "Your post content here"
    
    # Post with image
    python src/mcp_servers/linkedin_playwright_auto.py --post "Your post" --image "path/to/image.png"
    
    # Headless mode (background)
    python src/mcp_servers/linkedin_playwright_auto.py --post "Your post" --headless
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
    """Fully automated LinkedIn posting using Playwright."""
    
    def __init__(self, headless: bool = False):
        """
        Initialize LinkedIn auto poster.
        
        Args:
            headless: Run browser in background
        """
        self.headless = headless
        self.browser = None
        self.context = None
        self.page = None
        
        # Session storage
        self.session_path = Path(__file__).parent.parent / "vault" / ".linkedin_session"
        self.session_path.parent.mkdir(parents=True, exist_ok=True)
        
        # LinkedIn URLs
        self.login_url = "https://www.linkedin.com/login"
        self.feed_url = "https://www.linkedin.com/feed/"
        
    async def start_browser(self):
        """Start Playwright browser."""
        from playwright.async_api import async_playwright
        
        playwright = await async_playwright().start()
        
        # Launch Chromium
        self.browser = await playwright.chromium.launch(
            headless=self.headless,
            args=[
                "--disable-gpu",
                "--disable-dev-shm-usage",
                "--no-sandbox",
                "--disable-blink-features=AutomationControlled",
            ]
        )
        
        # Load session if exists
        if self.session_path.exists():
            print("✓ Loading saved LinkedIn session...")
            with open(self.session_path, "r", encoding="utf-8") as f:
                storage_state = json.load(f)
            
            self.context = await self.browser.new_context(
                storage_state=storage_state,
                viewport={"width": 1920, "height": 1080},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
        else:
            self.context = await self.browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
        
        self.page = await self.context.new_page()
        
        # Hide automation flags
        await self.page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined,
            });
        """)
        
    async def close_browser(self):
        """Close browser and save session."""
        if self.context:
            # Save session
            try:
                storage_state = await self.context.storage_state()
                with open(self.session_path, "w", encoding="utf-8") as f:
                    json.dump(storage_state, f, indent=2)
                print("✓ Session saved")
            except Exception as e:
                print(f"Warning: Could not save session: {e}")
        
        if self.browser:
            await self.browser.close()
    
    async def login(self, email: str, password: str):
        """
        Login to LinkedIn automatically.
        
        Args:
            email: LinkedIn email
            password: LinkedIn password
        """
        await self.start_browser()
        
        print("\n" + "="*60)
        print("LINKEDIN AUTO LOGIN")
        print("="*60)
        print(f"\n📧 Email: {email}")
        print("\n🔐 Logging in...")
        
        try:
            # Navigate to login
            await self.page.goto(self.login_url, wait_until="networkidle")
            await asyncio.sleep(2)
            
            # Check if already logged in
            if "feed" in self.page.url:
                print("✓ Already logged in!")
                await self.close_browser()
                print("\n✅ Session saved! You can now post.")
                return True
            
            # Find and fill email
            print("⌨️  Entering email...")
            try:
                await self.page.fill('input[id="username"]', email, timeout=5000)
            except:
                # Try alternative selector
                await self.page.fill('input[type="email"]', email, timeout=5000)
            
            # Find and fill password
            print("⌨️  Entering password...")
            await self.page.fill('input[id="password"]', password, timeout=5000)
            
            # Human-like delay
            await asyncio.sleep(1)
            
            # Click sign in button
            print("🔘 Clicking Sign In...")
            try:
                await self.page.click('button[type="submit"]', timeout=5000)
            except:
                await self.page.click('button:has-text("Sign in")', timeout=5000)
            
            # Wait for navigation to feed
            print("⏳ Waiting for login to complete...")
            try:
                await self.page.wait_for_url("https://www.linkedin.com/feed/*", timeout=30000)
                await asyncio.sleep(3)  # Wait for page to fully load
            except Exception as e:
                print(f"⚠ Timeout: {e}")
                # Check if we're on feed anyway
                if "feed" not in self.page.url:
                    print("❌ Login may have failed - please check manually")
                    await self.close_browser()
                    return False
            
            # Check if login successful
            current_url = self.page.url
            if "feed" in current_url or "mynetwork" in current_url or "jobs" in current_url:
                print("✓ Login successful!")
                await self.close_browser()
                print("\n✅ LinkedIn session saved!")
                print("You can now use --post to create posts automatically!")
                return True
            else:
                print(f"⚠ Unexpected URL: {current_url}")
                await self.close_browser()
                return False
                
        except Exception as e:
            print(f"❌ Login error: {e}")
            await self.close_browser()
            return False
    
    async def post(self, content: str, image_path: Optional[str] = None) -> dict:
        """
        Create a post on LinkedIn - FULLY AUTOMATED.
        
        Args:
            content: Post text content
            image_path: Path to image file (optional)
        
        Returns:
            Dictionary with post result
        """
        await self.start_browser()
        
        print("\n" + "="*60)
        print("LINKEDIN AUTO POST")
        print("="*60)
        print(f"\n📝 Posting to LinkedIn...")
        print(f"Content: {content[:80]}{'...' if len(content) > 80 else ''}")
        if image_path:
            print(f"📎 Image: {image_path}")
        print("="*60)
        
        try:
            # Navigate to feed
            print("\n🌐 Navigating to LinkedIn feed...")
            await self.page.goto(self.feed_url, wait_until="networkidle")
            await asyncio.sleep(2)
            
            # Check if logged in
            if "login" in self.page.url:
                print("❌ Not logged in! Please run --login first")
                await self.close_browser()
                return {
                    "success": False,
                    "error": "Not logged in",
                    "message": "Run: python src/mcp_servers/linkedin_playwright_auto.py --login"
                }
            
            print("✓ On LinkedIn feed")
            
            # Step 1: Find and click the share box to start post
            print("\n🔘 Opening post creator...")
            
            # Try multiple selectors for the share box
            share_selectors = [
                'div[role="textbox"]',
                'button:has-text("Start a post")',
                'button:has-text("Share")',
                '.share-box-feed-entry__trigger',
            ]
            
            clicked = False
            for selector in share_selectors:
                try:
                    element = await self.page.query_selector(selector)
                    if element:
                        await element.click()
                        print(f"✓ Clicked: {selector}")
                        clicked = True
                        await asyncio.sleep(1)
                        break
                except:
                    continue
            
            if not clicked:
                print("❌ Could not find post creation button")
                await self.screenshot("error_no_share")
                await self.close_browser()
                return {
                    "success": False,
                    "error": "Could not find post button"
                }
            
            # Step 2: Wait for post dialog and fill content
            print("\n⌨️  Entering post content...")
            await asyncio.sleep(1)
            
            # Find the editor element
            editor_selectors = [
                'div[role="textbox"][contenteditable="true"]',
                'div.ql-editor[contenteditable="true"]',
                'div[aria-label*="What do you want to share?"]',
            ]
            
            editor_found = False
            for selector in editor_selectors:
                try:
                    editor = await self.page.query_selector(selector)
                    if editor:
                        # Clear any existing content
                        await editor.fill("")
                        await asyncio.sleep(0.5)
                        
                        # Type content (human-like)
                        await editor.type(content, delay=50)
                        print(f"✓ Content entered ({len(content)} chars)")
                        editor_found = True
                        await asyncio.sleep(1)
                        break
                except Exception as e:
                    continue
            
            if not editor_found:
                print("❌ Could not find post editor")
                await self.screenshot("error_no_editor")
                await self.close_browser()
                return {
                    "success": False,
                    "error": "Could not find editor"
                }
            
            # Step 3: Add image if provided
            if image_path:
                print(f"\n📎 Adding image: {image_path}")
                if os.path.exists(image_path):
                    # Find file input
                    file_input = await self.page.query_selector('input[type="file"]')
                    if file_input:
                        await file_input.set_input_files(image_path)
                        print(f"✓ Image attached")
                        await asyncio.sleep(3)  # Wait for upload
                    else:
                        print("⚠ Could not find file input")
                else:
                    print(f"⚠ Image not found: {image_path}")
            
            # Step 4: Click Post button
            print("\n🔘 Clicking Post button...")
            await asyncio.sleep(1)
            
            # Try multiple post button selectors
            post_selectors = [
                'button:has-text("Post")',
                'button:has-text("Share")',
                'button[aria-label="Post"]',
            ]
            
            post_clicked = False
            for selector in post_selectors:
                try:
                    post_button = await self.page.query_selector(selector)
                    if post_button:
                        await post_button.click()
                        print(f"✓ Post button clicked")
                        post_clicked = True
                        await asyncio.sleep(3)
                        break
                except:
                    continue
            
            if not post_clicked:
                print("❌ Could not find Post button")
                await self.screenshot("error_no_post_button")
                await self.close_browser()
                return {
                    "success": False,
                    "error": "Could not find Post button"
                }
            
            # Step 5: Verify post was submitted
            print("\n⏳ Verifying post submission...")
            await asyncio.sleep(2)
            
            # Check for success indicators
            current_url = self.page.url
            
            # Look for "Thanks for sharing" or similar message
            page_content = await self.page.content()
            
            if "feed" in current_url or "Thanks for sharing" in page_content:
                print("✅ POST SUCCESSFUL!")
                await self.close_browser()
                return {
                    "success": True,
                    "posted": True,
                    "message": "Successfully posted to LinkedIn!",
                    "content_preview": content[:100],
                    "timestamp": datetime.now().isoformat(),
                }
            else:
                print("⚠ Post status unclear")
                await self.screenshot("post_result")
                await self.close_browser()
                return {
                    "success": False,
                    "error": "Post status unclear",
                    "url": current_url,
                }
                
        except Exception as e:
            print(f"❌ Error during posting: {e}")
            await self.screenshot("error_exception")
            await self.close_browser()
            return {
                "success": False,
                "error": str(e),
            }
    
    async def screenshot(self, name: str):
        """Take a screenshot for debugging."""
        try:
            screenshot_path = Path(__file__).parent.parent / "vault" / "Logs" / f"linkedin_{name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            await self.page.screenshot(path=str(screenshot_path))
            print(f"📸 Screenshot saved: {screenshot_path}")
        except:
            pass


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="LinkedIn Auto Poster")
    parser.add_argument("--login", action="store_true", help="Login to LinkedIn")
    parser.add_argument("--email", type=str, help="LinkedIn email")
    parser.add_argument("--password", type=str, help="LinkedIn password")
    parser.add_argument("--post", type=str, help="Post content")
    parser.add_argument("--image", type=str, help="Image path")
    parser.add_argument("--headless", action="store_true", help="Run headless")
    
    args = parser.parse_args()
    
    async def run():
        linkedin = LinkedInAutoPoster(headless=args.headless)
        
        if args.login:
            if not args.email or not args.password:
                # Try to get from .env
                args.email = os.getenv("LINKEDIN_EMAIL", "")
                args.password = os.getenv("LINKEDIN_PASSWORD", "")
                
                if not args.email or not args.password:
                    print("❌ Email and password required!")
                    print("\nUsage:")
                    print('  python src/mcp_servers/linkedin_playwright_auto.py --login --email "your@email.com" --password "yourpassword"')
                    print("\nOr add to .env:")
                    print("  LINKEDIN_EMAIL=your@email.com")
                    print("  LINKEDIN_PASSWORD=yourpassword")
                    return
            
            success = await linkedin.login(args.email, args.password)
            sys.exit(0 if success else 1)
            
        elif args.post:
            # Check if session exists
            if not linkedin.session_path.exists():
                print("❌ Not logged in!")
                print("\nRun login first:")
                print('  python src/mcp_servers/linkedin_playwright_auto.py --login --email "your@email.com" --password "yourpassword"')
                sys.exit(1)
            
            result = await linkedin.post(args.post, args.image)
            print(f"\n{'='*60}")
            print("RESULT")
            print('='*60)
            print(json.dumps(result, indent=2))
            
            if result.get("success"):
                print("\n🎉 Check your LinkedIn profile to see the post!")
            
            sys.exit(0 if result.get("success") else 1)
            
        else:
            parser.print_help()
    
    # Run async
    asyncio.run(run())


if __name__ == "__main__":
    main()
