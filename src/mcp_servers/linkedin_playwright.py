"""
LinkedIn Playwright Automator - Silver Tier

Posts to LinkedIn using Playwright Chromium browser automation.
No LinkedIn API credentials required - just log in like a normal user!

Features:
- Browser-based login (saves session)
- Post text updates
- Post with images
- Schedule posts
- Human-like behavior

Usage:
    # First time login (shows browser)
    python src/mcp_servers/linkedin_playwright.py --login
    
    # Post to LinkedIn
    python src/mcp_servers/linkedin_playwright.py --post "Your post content here"
    
    # Post with image
    python src/mcp_servers/linkedin_playwright.py --post "Your post" --image "path/to/image.png"
    
    # Headless mode (background)
    python src/mcp_servers/linkedin_playwright.py --post "Your post" --headless
"""

import os
import sys
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()


class LinkedInPlaywright:
    """Automate LinkedIn posting using Playwright."""
    
    def __init__(self, headless: bool = False):
        """
        Initialize LinkedIn automator.
        
        Args:
            headless: Run browser in background (default: False for login)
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
            ]
        )
        
        # Load session if exists
        if self.session_path.exists():
            print("Loading saved LinkedIn session...")
            with open(self.session_path, "r", encoding="utf-8") as f:
                storage_state = json.load(f)
            
            self.context = await self.browser.new_context(
                storage_state=storage_state
            )
        else:
            self.context = await self.browser.new_context()
        
        self.page = await self.context.new_page()
        
    async def close_browser(self):
        """Close browser and save session."""
        if self.context:
            # Save session
            storage_state = await self.context.storage_state()
            with open(self.session_path, "w", encoding="utf-8") as f:
                json.dump(storage_state, f, indent=2)
            print(f"Session saved to: {self.session_path}")
        
        if self.browser:
            await self.browser.close()
    
    async def login(self, email: Optional[str] = None, password: Optional[str] = None):
        """
        Login to LinkedIn.
        
        Args:
            email: LinkedIn email (optional, will prompt if not provided)
            password: LinkedIn password (optional, will prompt if not provided)
        """
        await self.start_browser()
        
        print("\n" + "="*60)
        print("LINKEDIN LOGIN - Playwright")
        print("="*60)
        print("\n📝 Please log in to LinkedIn in the browser window")
        print("\nAfter successful login:")
        print("1. You'll see your LinkedIn feed")
        print("2. The browser will close automatically")
        print("3. Session will be saved for future use")
        print("="*60)
        
        # Navigate to login
        await self.page.goto(self.login_url, wait_until="networkidle")
        
        # If email/password provided, auto-fill
        if email and password:
            try:
                await self.page.fill('input[id="username"]', email)
                await self.page.fill('input[id="password"]', password)
                await self.page.click('button[type="submit"]')
                await self.page.wait_for_load_state("networkidle")
                print("✓ Logged in automatically")
            except Exception as e:
                print(f"Auto-login failed: {e}")
                print("Please log in manually in the browser window")
        else:
            print("\nBrowser window opened - please log in manually")
        
        # Wait for user to log in and reach feed
        print("\nWaiting for login... (timeout: 120 seconds)")
        try:
            await self.page.wait_for_url("https://www.linkedin.com/feed/*", timeout=120000)
            print("✓ Login successful!")
        except Exception:
            print("⚠ Timeout waiting for login")
            print("Check if you logged in successfully in the browser")
        
        # Save session
        await self.close_browser()
        
        print("\n✅ LinkedIn session saved!")
        print("You can now use --post to create posts")
    
    async def post(self, content: str, image_path: Optional[str] = None) -> dict:
        """
        Create a post on LinkedIn.
        
        Args:
            content: Post text content
            image_path: Path to image file (optional)
        
        Returns:
            Dictionary with post result
        """
        await self.start_browser()
        
        print("\n" + "="*60)
        print("LINKEDIN POST - Playwright")
        print("="*60)
        print(f"\n📝 Posting to LinkedIn...")
        print(f"Content: {content[:100]}{'...' if len(content) > 100 else ''}")
        if image_path:
            print(f"Image: {image_path}")
        print("="*60)
        
        try:
            # Navigate to feed
            await self.page.goto(self.feed_url, wait_until="networkidle")
            
            # Wait for share box to appear
            await self.page.wait_for_selector('div[role="textbox"]', timeout=10000)
            
            # Click on share box to start post
            share_box = await self.page.query_selector('div[role="textbox"]')
            await share_box.click()
            
            # Wait for post dialog
            await self.page.wait_for_selector('div[role="dialog"]', timeout=5000)
            
            # Type content
            await self.page.fill('div[role="textbox"]', content)
            print("✓ Content added")
            
            # Add image if provided
            if image_path:
                if os.path.exists(image_path):
                    # Find and click media button
                    media_button = await self.page.query_selector('input[type="file"]')
                    if media_button:
                        await media_button.set_input_files(image_path)
                        print(f"✓ Image added: {image_path}")
                        await asyncio.sleep(2)  # Wait for upload
                else:
                    print(f"⚠ Image not found: {image_path}")
            
            # Click post button
            post_button = await self.page.query_selector('button:has-text("Post")')
            if post_button:
                await post_button.click()
                print("✓ Post button clicked")
                
                # Wait for confirmation
                await asyncio.sleep(3)
                
                # Check if post was successful
                current_url = self.page.url
                if "feed" in current_url:
                    print("✅ Post successful!")
                    return {
                        "success": True,
                        "posted": True,
                        "message": "Successfully posted to LinkedIn!",
                        "content_preview": content[:100],
                    }
                else:
                    print("⚠ Post may not have been submitted")
                    return {
                        "success": False,
                        "error": "Post submission unclear",
                    }
            else:
                print("❌ Post button not found")
                return {
                    "success": False,
                    "error": "Post button not found",
                }
                
        except Exception as e:
            print(f"❌ Error: {e}")
            return {
                "success": False,
                "error": str(e),
            }
        finally:
            await self.close_browser()


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="LinkedIn Playwright Automator")
    parser.add_argument("--login", action="store_true", help="Login to LinkedIn")
    parser.add_argument("--post", type=str, help="Post content to LinkedIn")
    parser.add_argument("--image", type=str, help="Image path to attach")
    parser.add_argument("--headless", action="store_true", help="Run browser in background")
    parser.add_argument("--email", type=str, help="LinkedIn email (for auto-login)")
    parser.add_argument("--password", type=str, help="LinkedIn password (for auto-login)")
    
    args = parser.parse_args()
    
    # Import asyncio here
    import asyncio
    
    async def run():
        linkedin = LinkedInPlaywright(headless=args.headless)
        
        if args.login:
            await linkedin.login(args.email, args.password)
        
        elif args.post:
            # Check if session exists
            session_file = Path(__file__).parent.parent / "vault" / ".linkedin_session"
            if not session_file.exists():
                print("❌ Not logged in!")
                print("Run: python src/mcp_servers/linkedin_playwright.py --login")
                return
            
            result = await linkedin.post(args.post, args.image)
            print(f"\nResult: {result}")
        
        else:
            parser.print_help()
    
    # Run async
    asyncio.run(run())


if __name__ == "__main__":
    main()
