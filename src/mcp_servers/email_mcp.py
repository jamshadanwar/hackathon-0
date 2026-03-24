"""
Email MCP Server - Gmail integration for Personal AI Employee.

This MCP server provides email capabilities:
- Send emails
- Create drafts
- Search/read emails
- Mark as read/unread

Uses FastMCP framework for Model Context Protocol.

Usage:
    fastmcp run src/mcp_servers/email_mcp.py

Or configure in Claude Code MCP settings:
    {
      "name": "email",
      "command": "python",
      "args": ["-m", "mcp_servers.email_mcp"],
      "cwd": "D:/Agentic AI/AI Employee FTE/src"
    }
"""

import os
import sys
import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

try:
    from fastmcp import FastMCP
except ImportError:
    print("FastMCP not installed. Install with: pip install fastmcp")
    sys.exit(1)

# Initialize MCP server
mcp = FastMCP("Email")

# Global service instance
_gmail_service = None


def get_gmail_service():
    """Get or create Gmail API service instance."""
    global _gmail_service
    
    if _gmail_service is not None:
        return _gmail_service
    
    try:
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        from google.auth.transport.requests import Request
        import pickle
        
        scopes = [
            "https://www.googleapis.com/auth/gmail.send",
            "https://www.googleapis.com/auth/gmail.compose",
            "https://www.googleapis.com/auth/gmail.readonly",
            "https://www.googleapis.com/auth/gmail.modify",
        ]
        
        creds = None
        token_path = Path(os.getenv("GMAIL_TOKEN_PATH", "./vault/.gmail_token.json"))
        creds_path = os.getenv("GMAIL_CREDENTIALS_PATH", "")
        
        # Load existing token
        if token_path.exists():
            with open(token_path, "rb") as token:
                creds = pickle.load(token)
        
        # Refresh or get new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                raise RuntimeError(
                    "Gmail credentials not available. "
                    "Run gmail_watcher.py --auth first."
                )
            
            # Save refreshed token
            with open(token_path, "wb") as token:
                pickle.dump(creds, token)
        
        _gmail_service = build("gmail", "v1", credentials=creds)
        return _gmail_service
        
    except Exception as e:
        raise RuntimeError(f"Failed to initialize Gmail API: {e}")


@mcp.tool()
def send_email(
    to: str,
    subject: str,
    body: str,
    cc: Optional[List[str]] = None,
    bcc: Optional[List[str]] = None,
    attachment_paths: Optional[List[str]] = None,
    dry_run: bool = True,
) -> Dict[str, Any]:
    """
    Send an email via Gmail API.
    
    Args:
        to: Recipient email address
        subject: Email subject
        body: Email body (plain text or HTML)
        cc: CC recipients (optional)
        bcc: BCC recipients (optional)
        attachment_paths: List of file paths to attach (optional)
        dry_run: If True, create draft but don't send (default: True)
    
    Returns:
        Dictionary with status and message details
    """
    try:
        # Check dry run mode
        if os.getenv("DRY_RUN", "true").lower() == "true":
            dry_run = True
        
        service = get_gmail_service()
        
        # Create message
        message = MIMEMultipart()
        message["to"] = to
        message["subject"] = subject
        
        # Add CC/BCC
        if cc:
            message["cc"] = ", ".join(cc)
        if bcc:
            message["bcc"] = ", ".join(bcc)
        
        # Add body (check if HTML)
        if body.startswith("<html") or "<" in body:
            message.attach(MIMEText(body, "html"))
        else:
            message.attach(MIMEText(body, "plain"))
        
        # Add attachments
        if attachment_paths:
            for file_path in attachment_paths:
                try:
                    with open(file_path, "rb") as attachment:
                        part = MIMEBase("application", "octet-stream")
                        part.set_payload(attachment.read())
                    
                    encoders.encode_base64(part)
                    part.add_header(
                        "Content-Disposition",
                        f"attachment; filename= {Path(file_path).name}",
                    )
                    message.attach(part)
                except Exception as e:
                    return {
                        "success": False,
                        "error": f"Failed to attach {file_path}: {e}",
                    }
        
        # Encode message
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        
        if dry_run:
            # Create draft only
            draft = (
                service.users()
                .drafts()
                .create(userId="me", body={"message": {"raw": raw_message}})
                .execute()
            )
            
            return {
                "success": True,
                "dry_run": True,
                "draft_id": draft["id"],
                "message": f"Draft created for {to}",
                "subject": subject,
            }
        else:
            # Send email
            sent_message = (
                service.users()
                .messages()
                .send(userId="me", body={"raw": raw_message})
                .execute()
            )
            
            return {
                "success": True,
                "dry_run": False,
                "message_id": sent_message["id"],
                "thread_id": sent_message["threadId"],
                "message": f"Email sent to {to}",
                "subject": subject,
            }
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


@mcp.tool()
def draft_email(
    to: str,
    subject: str,
    body: str,
    cc: Optional[List[str]] = None,
    attachment_paths: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Create a draft email for review.
    
    Args:
        to: Recipient email address
        subject: Email subject
        body: Email body
        cc: CC recipients (optional)
        attachment_paths: List of file paths to attach (optional)
    
    Returns:
        Dictionary with draft details
    """
    return send_email(
        to=to,
        subject=subject,
        body=body,
        cc=cc,
        attachment_paths=attachment_paths,
        dry_run=True,
    )


@mcp.tool()
def search_emails(
    query: str,
    max_results: int = 10,
    include_body: bool = False,
) -> Dict[str, Any]:
    """
    Search Gmail for messages matching query.
    
    Args:
        query: Gmail search query (e.g., "is:unread from:example@gmail.com")
        max_results: Maximum number of results (default: 10)
        include_body: Include message body in results (default: False)
    
    Returns:
        Dictionary with search results
    """
    try:
        service = get_gmail_service()
        
        results = (
            service.users()
            .messages()
            .list(userId="me", q=query, maxResults=max_results)
            .execute()
        )
        
        messages = results.get("messages", [])
        
        if not include_body:
            return {
                "success": True,
                "count": len(messages),
                "messages": [
                    {"id": msg["id"], "threadId": msg["threadId"]}
                    for msg in messages
                ],
            }
        else:
            # Get full message details
            detailed_messages = []
            for msg in messages:
                message = (
                    service.users()
                    .messages()
                    .get(userId="me", id=msg["id"], format="metadata")
                    .execute()
                )
                
                headers = message.get("payload", {}).get("headers", [])
                header_dict = {h["name"]: h["value"] for h in headers}
                
                detailed_messages.append({
                    "id": msg["id"],
                    "threadId": msg["threadId"],
                    "from": header_dict.get("From", ""),
                    "to": header_dict.get("To", ""),
                    "subject": header_dict.get("Subject", ""),
                    "date": header_dict.get("Date", ""),
                    "snippet": message.get("snippet", ""),
                })
            
            return {
                "success": True,
                "count": len(detailed_messages),
                "messages": detailed_messages,
            }
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


@mcp.tool()
def get_email(message_id: str) -> Dict[str, Any]:
    """
    Get a specific email by ID.
    
    Args:
        message_id: Gmail message ID
    
    Returns:
        Dictionary with message details
    """
    try:
        service = get_gmail_service()
        
        message = (
            service.users()
            .messages()
            .get(userId="me", id=message_id, format="full")
            .execute()
        )
        
        # Extract headers
        headers = message.get("payload", {}).get("headers", [])
        header_dict = {h["name"]: h["value"] for h in headers}
        
        # Get body
        body = ""
        if "parts" in message["payload"]:
            for part in message["payload"]["parts"]:
                if part["mimeType"] == "text/plain":
                    body_data = part["body"].get("data", "")
                    if body_data:
                        body = base64.urlsafe_b64decode(body_data).decode()
                        break
        
        return {
            "success": True,
            "id": message["id"],
            "threadId": message["threadId"],
            "from": header_dict.get("From", ""),
            "to": header_dict.get("To", ""),
            "subject": header_dict.get("Subject", ""),
            "date": header_dict.get("Date", ""),
            "body": body,
            "snippet": message.get("snippet", ""),
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


@mcp.tool()
def mark_as_read(message_id: str) -> Dict[str, Any]:
    """
    Mark an email as read.
    
    Args:
        message_id: Gmail message ID
    
    Returns:
        Dictionary with status
    """
    try:
        service = get_gmail_service()
        
        (
            service.users()
            .messages()
            .modify(userId="me", id=message_id, body={"removeLabelIds": ["UNREAD"]})
            .execute()
        )
        
        return {
            "success": True,
            "message": f"Message {message_id} marked as read",
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


@mcp.tool()
def mark_as_unread(message_id: str) -> Dict[str, Any]:
    """
    Mark an email as unread.
    
    Args:
        message_id: Gmail message ID
    
    Returns:
        Dictionary with status
    """
    try:
        service = get_gmail_service()
        
        (
            service.users()
            .messages()
            .modify(userId="me", id=message_id, body={"addLabelIds": ["UNREAD"]})
            .execute()
        )
        
        return {
            "success": True,
            "message": f"Message {message_id} marked as unread",
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


@mcp.tool()
def get_unread_count() -> Dict[str, Any]:
    """
    Get count of unread emails.
    
    Returns:
        Dictionary with unread count
    """
    try:
        service = get_gmail_service()
        
        results = (
            service.users()
            .messages()
            .list(userId="me", q="is:unread", maxResults=1)
            .execute()
        )
        
        # Get estimate from result size
        messages = results.get("messages", [])
        
        # If we got results, there might be more
        # Gmail API doesn't give total count directly
        if len(messages) > 0:
            # Check if we hit the limit (500)
            if len(messages) >= 500:
                count = "500+"
            else:
                # Get actual count by fetching all IDs
                count = len(messages)  # This is approximate
        else:
            count = 0
        
        return {
            "success": True,
            "unread_count": count,
        }
    
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
        }


# Resource for viewing recent emails
@mcp.resource("emails://recent")
def get_recent_emails() -> str:
    """Get recent emails as formatted text."""
    result = search_emails(query="", max_results=5, include_body=False)
    
    if not result["success"]:
        return f"Error: {result.get('error', 'Unknown error')}"
    
    if result["count"] == 0:
        return "No recent emails found."
    
    output = "Recent Emails:\n\n"
    for msg in result["messages"]:
        output += f"- ID: {msg['id']}\n"
    
    return output


@mcp.resource("emails://unread")
def get_unread_emails() -> str:
    """Get unread emails as formatted text."""
    result = search_emails(query="is:unread", max_results=10, include_body=False)
    
    if not result["success"]:
        return f"Error: {result.get('error', 'Unknown error')}"
    
    if result["count"] == 0:
        return "No unread emails."
    
    output = f"Unread Emails ({result['count']} total):\n\n"
    for msg in result["messages"]:
        output += f"- ID: {msg['id']}\n"
    
    return output


if __name__ == "__main__":
    # Run the MCP server
    mcp.run()
