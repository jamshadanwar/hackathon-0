"""
LinkedIn MCP Server - Silver Tier

Posts to LinkedIn for business lead generation and updates.

Features:
- Create and post updates
- Schedule posts for optimal times
- Draft mode for approval workflow
- Analytics tracking
- Company page support

Silver Tier Requirements:
- LinkedIn API credentials
- OAuth2 authentication
- Human approval before posting

Usage:
    # With FastMCP:
    fastmcp run src/mcp_servers/linkedin_mcp.py
    
    # Direct Python test:
    python test_linkedin_direct.py

Or configure in Claude/Qwen MCP settings
"""

import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

# Try to import FastMCP, but make it optional for testing
try:
    from fastmcp import FastMCP
    FASTMCP_AVAILABLE = True
    # Initialize MCP server
    mcp = FastMCP("LinkedIn")
except ImportError:
    FASTMCP_AVAILABLE = False
    print("Note: FastMCP not installed. Running in standalone mode.")
    print("Install with: pip install fastmcp")
    # Create a dummy decorator for testing
    def mcp_tool(*args, **kwargs):
        def decorator(func):
            return func
        return decorator
    def mcp_resource(*args, **kwargs):
        def decorator(func):
            return func
        return decorator

# Global variables for LinkedIn API
_linkedin_client = None


def _create_draft(
    content: str,
    visibility: str = "PUBLIC",
    media_paths: Optional[List[str]] = None,
    schedule_time: Optional[str] = None,
) -> Dict[str, Any]:
    """Create a draft LinkedIn post."""
    # Validate content length
    if len(content) > 3000:
        return {
            "success": False,
            "error": "Content exceeds 3000 character limit",
        }
    
    # Create draft post
    draft_id = f"DRAFT_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    # Save draft to file
    vault_path = Path(os.getenv("VAULT_PATH", "vault"))
    drafts_path = vault_path / "_Drafts" / "LinkedIn"
    drafts_path.mkdir(parents=True, exist_ok=True)
    
    draft_content = f"""---
type: linkedin_draft
created: {datetime.now().isoformat()}
visibility: {visibility}
scheduled: {schedule_time or 'Immediate'}
status: draft
---

# LinkedIn Post Draft

## Content

{content}

## Media

{media_paths or 'No media attached'}

## To Publish

Move this file to vault/Pending_Approval/ for review

"""
    
    draft_file = drafts_path / f"{draft_id}.md"
    draft_file.write_text(draft_content, encoding="utf-8")
    
    return {
        "success": True,
        "dry_run": True,
        "draft_id": draft_id,
        "draft_file": str(draft_file),
        "message": "Draft created - requires approval before publishing",
        "content_preview": content[:100] + "..." if len(content) > 100 else content,
    }


def _post_to_linkedin(
    content: str,
    visibility: str = "PUBLIC",
    media_paths: Optional[List[str]] = None,
    schedule_time: Optional[str] = None,
) -> Dict[str, Any]:
    """Actually post to LinkedIn API."""
    import requests
    
    access_token = os.getenv("LINKEDIN_ACCESS_TOKEN", "")
    if not access_token:
        return {
            "success": False,
            "error": "LinkedIn access token not found",
            "message": "Run: python src/mcp_servers/linkedin_auth.py",
        }
    
    # LinkedIn API endpoint for creating posts
    url = "https://api.linkedin.com/v2/posts"
    
    # Get author URN (person URN)
    author_urn = _get_author_urn(access_token)
    if not author_urn:
        return {
            "success": False,
            "error": "Could not get author URN",
        }
    
    # Build post payload
    payload = {
        "author": author_urn,
        "lifecycleState": "PUBLISHED",
        "specificContent": {
            "com.linkedin.ugc.ShareContent": {
                "shareCommentary": {
                    "text": content
                },
                "shareMediaCategory": "NONE" if not media_paths else "IMAGE",
            }
        },
        "visibility": {
            "com.linkedin.ugc.MemberNetworkVisibility": visibility
        }
    }
    
    # Add media if provided
    if media_paths:
        # Upload media and get URN
        media_urn = _upload_media(access_token, media_paths[0])
        if media_urn:
            payload["specificContent"]["com.linkedin.ugc.ShareContent"]["media"] = [media_urn]
    
    # Make API call
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
        "X-Restli-Protocol-Version": "2.0.0",
    }
    
    response = requests.post(url, json=payload, headers=headers)
    
    if response.status_code in [200, 201]:
        result = response.json()
        post_id = result.get("id", "unknown")
        post_url = f"https://www.linkedin.com/feed/update/{post_id}"
        
        return {
            "success": True,
            "posted": True,
            "post_id": post_id,
            "post_url": post_url,
            "message": "Successfully posted to LinkedIn!",
            "content_preview": content[:100] + "..." if len(content) > 100 else content,
        }
    else:
        return {
            "success": False,
            "error": f"LinkedIn API error: {response.status_code}",
            "details": response.text,
        }


def _get_author_urn(access_token: str) -> Optional[str]:
    """Get the author's person URN."""
    import requests
    
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(
        "https://api.linkedin.com/v2/me",
        headers=headers
    )
    
    if response.status_code == 200:
        data = response.json()
        return f"urn:li:person:{data['id']}"
    else:
        return None


def _upload_media(access_token: str, file_path: str) -> Optional[str]:
    """Upload media to LinkedIn and return media URN."""
    # Simplified - full implementation would handle multipart upload
    # For now, return None (post without media)
    print(f"Note: Media upload not implemented in this version: {file_path}")
    return None


def get_linkedin_client():
    """Get or create LinkedIn API client."""
    global _linkedin_client
    
    if _linkedin_client is not None:
        return _linkedin_client
    
    try:
        # LinkedIn API implementation
        # Note: Actual implementation depends on LinkedIn API library
        # This is a placeholder structure
        
        access_token = os.getenv("LINKEDIN_ACCESS_TOKEN", "")
        if not access_token:
            raise RuntimeError("LINKEDIN_ACCESS_TOKEN not set in .env")
        
        # Initialize client (placeholder)
        # In production, use: linkedin-api or requests with LinkedIn OAuth
        _linkedin_client = {
            "access_token": access_token,
            "initialized": True,
        }
        
        return _linkedin_client
        
    except Exception as e:
        raise RuntimeError(f"Failed to initialize LinkedIn API: {e}")


# Conditional decorator definitions
if FASTMCP_AVAILABLE:
    tool_decorator = mcp.tool
    resource_decorator = mcp.resource
else:
    tool_decorator = mcp_tool
    resource_decorator = mcp_resource


@mcp.tool() if FASTMCP_AVAILABLE else mcp_tool()
def create_post(
    content: str,
    visibility: str = "PUBLIC",
    media_paths: Optional[List[str]] = None,
    schedule_time: Optional[str] = None,
    dry_run: bool = True,
) -> Dict[str, Any]:
    """
    Create a LinkedIn post.
    
    Args:
        content: Post content (text, max 3000 characters)
        visibility: Post visibility (PUBLIC, CONNECTIONS, etc.)
        media_paths: List of image/video file paths (optional)
        schedule_time: ISO format datetime for scheduling (optional)
        dry_run: If True, create draft but don't publish (default: True)
    
    Returns:
        Dictionary with post details and status
    """
    try:
        # Check if we should actually post
        should_post = not dry_run and os.getenv("DRY_RUN", "false").lower() != "true"
        
        # Check if LinkedIn is authenticated
        is_authenticated = bool(os.getenv("LINKEDIN_ACCESS_TOKEN", ""))
        
        if should_post and is_authenticated:
            # Actually post to LinkedIn!
            return _post_to_linkedin(content, visibility, media_paths, schedule_time)
        elif should_post and not is_authenticated:
            # Want to post but not authenticated
            return {
                "success": False,
                "error": "LinkedIn not authenticated",
                "message": "Run: python src/mcp_servers/linkedin_auth.py",
                "fallback": "Creating draft instead",
            }
        else:
            # Create draft (default behavior)
            return _create_draft(content, visibility, media_paths, schedule_time)
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


@tool_decorator()
def schedule_post(
    content: str,
    schedule_time: str,
    visibility: str = "PUBLIC",
    media_paths: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Schedule a LinkedIn post for future publishing.
    
    Args:
        content: Post content
        schedule_time: ISO format datetime (e.g., "2026-03-20T09:00:00")
        visibility: Post visibility
        media_paths: List of media file paths
    
    Returns:
        Dictionary with scheduled post details
    """
    return create_post(
        content=content,
        visibility=visibility,
        media_paths=media_paths,
        schedule_time=schedule_time,
        dry_run=True,  # Always create draft for approval
    )


@tool_decorator()
def create_business_post(
    topic: str,
    call_to_action: str = "",
    hashtags: Optional[List[str]] = None,
    tone: str = "professional",
    dry_run: bool = True,
) -> Dict[str, Any]:
    """
    Create a business-focused LinkedIn post with AI-generated content.
    
    Args:
        topic: Business topic or announcement
        call_to_action: CTA (e.g., "Contact us", "Learn more")
        hashtags: List of hashtags (optional)
        tone: Post tone (professional, friendly, enthusiastic)
        dry_run: Create draft for approval
    
    Returns:
        Dictionary with generated post
    """
    # Generate post content based on topic
    generated_content = _generate_business_post(topic, call_to_action, hashtags, tone)
    
    return create_post(
        content=generated_content,
        visibility="PUBLIC",
        dry_run=dry_run,
    )


def _generate_business_post(
    topic: str,
    call_to_action: str,
    hashtags: Optional[List[str]],
    tone: str,
) -> str:
    """Generate business post content."""
    # Tone-based formatting
    tone_prefixes = {
        "professional": "📊 Business Update:",
        "friendly": "👋 Hello network!",
        "enthusiastic": "🚀 Exciting news!",
    }
    
    prefix = tone_prefixes.get(tone, "📢")
    
    # Default hashtags
    if not hashtags:
        hashtags = ["#Business", "#Update"]
    
    # Format post
    post = f"""{prefix}

{topic}

{call_to_action if call_to_action else "Get in touch to learn more."}

{" ".join(hashtags)}"""
    
    return post


@tool_decorator()
def get_analytics(
    days: int = 7,
    post_id: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Get LinkedIn post analytics.
    
    Args:
        days: Number of days to retrieve (default: 7)
        post_id: Specific post ID (optional, gets all if not specified)
    
    Returns:
        Dictionary with analytics data
    """
    try:
        # Placeholder analytics
        # In production, call LinkedIn Analytics API
        return {
            "success": True,
            "period_days": days,
            "posts": [],
            "total_impressions": 0,
            "total_engagement": 0,
            "message": "Analytics not configured - connect LinkedIn API",
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


@tool_decorator()
def get_best_post_times() -> Dict[str, Any]:
    """
    Get recommended best times to post on LinkedIn.
    
    Returns:
        Dictionary with optimal posting times
    """
    return {
        "success": True,
        "best_times": {
            "tuesday": "9:00 AM - 11:00 AM",
            "wednesday": "9:00 AM - 11:00 AM",
            "thursday": "9:00 AM - 11:00 AM",
            "friday": "9:00 AM - 10:00 AM",
        },
        "timezone": "Local",
        "note": "Best engagement on Tuesday-Thursday mornings",
    }


@tool_decorator()
def validate_post_content(content: str) -> Dict[str, Any]:
    """
    Validate LinkedIn post content.
    
    Args:
        content: Post content to validate
    
    Returns:
        Dictionary with validation results
    """
    issues = []
    warnings = []
    
    # Check length
    if len(content) > 3000:
        issues.append(f"Content exceeds 3000 characters: {len(content)}")
    elif len(content) > 2500:
        warnings.append(f"Content approaching limit: {len(content)}/3000")
    
    # Check for too many hashtags
    hashtag_count = content.count("#")
    if hashtag_count > 10:
        warnings.append(f"Consider reducing hashtags: {hashtag_count} found")
    
    # Check for links
    if "http" in content:
        warnings.append("Posts with links may have reduced reach")
    
    # Check length for engagement
    if len(content) < 50:
        warnings.append("Very short posts may have lower engagement")
    
    return {
        "valid": len(issues) == 0,
        "issues": issues,
        "warnings": warnings,
        "character_count": len(content),
        "hashtag_count": hashtag_count,
    }


# Resource for viewing recent drafts
@resource_decorator("linkedin://drafts")
def get_recent_drafts() -> str:
    """Get recent LinkedIn drafts as formatted text."""
    vault_path = Path(os.getenv("VAULT_PATH", "vault"))
    drafts_path = vault_path / "_Drafts" / "LinkedIn"
    
    if not drafts_path.exists():
        return "No LinkedIn drafts found."
    
    drafts = list(drafts_path.glob("*.md"))[-5:]  # Last 5 drafts
    
    if not drafts:
        return "No LinkedIn drafts found."
    
    output = "Recent LinkedIn Drafts:\n\n"
    for draft in drafts:
        output += f"- {draft.name}\n"
    
    return output


@resource_decorator("linkedin://best-times")
def get_best_times_resource() -> str:
    """Get best posting times as formatted text."""
    result = get_best_post_times()
    
    output = "Best Times to Post on LinkedIn:\n\n"
    for day, time in result["best_times"].items():
        output += f"- {day.capitalize()}: {time}\n"
    
    output += f"\n{result['note']}"
    
    return output


if __name__ == "__main__":
    # Run the MCP server
    if FASTMCP_AVAILABLE:
        mcp.run()
    else:
        print("\nFastMCP not available - running in standalone mode")
        print("To use MCP server features, install FastMCP:")
        print("  pip install fastmcp")
        print("\nOr test directly with Python:")
        print("  python test_linkedin_direct.py")
