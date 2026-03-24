"""
Test LinkedIn MCP - No FastMCP CLI Required

This script tests LinkedIn MCP functionality directly without needing the fastmcp command.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from mcp_servers.linkedin_mcp import (
    create_post,
    create_business_post,
    validate_post_content,
    get_best_post_times,
)

def main():
    print("=" * 60)
    print("LinkedIn MCP - Direct Test")
    print("=" * 60)
    print()
    
    # Test 1: Create simple post
    print("[Test 1] Create Simple Post Draft")
    print("-" * 60)
    result = create_post(
        content="Testing my AI Employee Silver Tier! 🤖 #AI #Automation",
        dry_run=True
    )
    print(f"Result: {result}")
    print()
    
    # Test 2: Create business post
    print("[Test 2] Create Business Post")
    print("-" * 60)
    result = create_business_post(
        topic="Just launched my Personal AI Employee with Gmail, WhatsApp, and LinkedIn automation!",
        call_to_action="Check it out on GitHub",
        hashtags=["#AI", "#Automation", "#SilverTier"],
        tone="enthusiastic"
    )
    print(f"Result: {result}")
    print()
    
    # Test 3: Validate content
    print("[Test 3] Validate Post Content")
    print("-" * 60)
    result = validate_post_content(
        content="Testing my new AI Employee! It automates Gmail, WhatsApp, and LinkedIn. #AI #Automation"
    )
    print(f"Result: {result}")
    print()
    
    # Test 4: Get best posting times
    print("[Test 4] Get Best Posting Times")
    print("-" * 60)
    result = get_best_post_times()
    print(f"Result: {result}")
    print()
    
    print("=" * 60)
    print("✅ All LinkedIn MCP tests completed!")
    print("=" * 60)
    print()
    print("Drafts saved to: vault/_Drafts/LinkedIn/")
    print()

if __name__ == "__main__":
    main()
