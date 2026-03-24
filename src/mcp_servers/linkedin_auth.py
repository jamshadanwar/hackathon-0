"""
LinkedIn Authentication Script

Handles OAuth2 authentication flow for LinkedIn API.

Usage:
    # Start authentication
    python src/mcp_servers/linkedin_auth.py
    
    # Test authentication
    python src/mcp_servers/linkedin_auth.py --test
    
    # Refresh token
    python src/mcp_servers/linkedin_auth.py --refresh
"""

import os
import sys
import webbrowser
import http.server
import socketserver
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from datetime import datetime, timedelta
import json

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()


class LinkedInAuth:
    """Handle LinkedIn OAuth2 authentication."""
    
    def __init__(self):
        self.client_id = os.getenv("LINKEDIN_CLIENT_ID", "")
        self.client_secret = os.getenv("LINKEDIN_CLIENT_SECRET", "")
        self.redirect_uri = os.getenv("LINKEDIN_REDIRECT_URI", "http://localhost:8080")
        self.access_token = os.getenv("LINKEDIN_ACCESS_TOKEN", "")
        self.token_path = Path(__file__).parent.parent / "vault" / ".linkedin_token.json"
        
        # Ensure vault exists
        self.token_path.parent.mkdir(parents=True, exist_ok=True)
        
        # LinkedIn OAuth URLs
        self.auth_url = "https://www.linkedin.com/oauth/v2/authorization"
        self.token_url = "https://www.linkedin.com/oauth/v2/accessToken"
        self.base_url = "https://api.linkedin.com/v2"
        
        # Scopes
        self.scopes = [
            "w_member_social",  # Post to profile
            "r_basicprofile",   # Read basic profile
        ]
    
    def get_auth_url(self) -> str:
        """Generate LinkedIn authorization URL."""
        import urllib.parse
        
        params = {
            "response_type": "code",
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "scope": " ".join(self.scopes),
            "state": "ai_employee_auth_" + datetime.now().strftime("%Y%m%d%H%M%S"),
        }
        
        return f"{self.auth_url}?{urllib.parse.urlencode(params)}"
    
    def open_browser(self, url: str) -> None:
        """Open browser for authentication."""
        print("\n" + "="*60)
        print("LINKEDIN AUTHENTICATION")
        print("="*60)
        print("\n1. Your browser will open")
        print("2. Sign in to your LinkedIn account")
        print("3. Grant permissions to the app")
        print("4. You'll be redirected to localhost:8080")
        print("5. Authentication will complete automatically")
        print("\nIf browser doesn't open, copy this URL:")
        print(url)
        print("="*60)
        
        webbrowser.open(url)
    
    def start_redirect_server(self) -> str:
        """Start local server to catch redirect."""
        auth_code = [None]  # Use list to allow modification in nested function
        
        class AuthHandler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                # Parse the authorization code from redirect
                query_components = parse_qs(urlparse(self.path).query)
                
                if "code" in query_components:
                    auth_code[0] = query_components["code"][0]
                    
                    # Send success response
                    self.send_response(200)
                    self.send_header("Content-type", "text/html")
                    self.end_headers()
                    
                    html = """
                    <html>
                    <head><title>Authentication Successful</title></head>
                    <body>
                        <h1>✅ LinkedIn Authentication Successful!</h1>
                        <p>You can close this window and return to the terminal.</p>
                    </body>
                    </html>
                    """
                    self.wfile.write(html.encode())
                else:
                    # Send error response
                    self.send_response(400)
                    self.send_header("Content-type", "text/html")
                    self.end_headers()
                    
                    html = """
                    <html>
                    <head><title>Authentication Failed</title></head>
                    <body>
                        <h1>❌ Authentication Failed</h1>
                        <p>No authorization code received.</p>
                    </body>
                    </html>
                    """
                    self.wfile.write(html.encode())
            
            def log_message(self, format, *args):
                # Suppress logging
                pass
        
        # Start server
        with socketserver.TCPServer(("", 8080), AuthHandler) as httpd:
            print("\nWaiting for authentication...")
            httpd.handle_request()  # Handle one request
            httpd.server_close()
        
        return auth_code[0]
    
    def exchange_code_for_token(self, code: str) -> dict:
        """Exchange authorization code for access token."""
        import requests
        
        data = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": self.redirect_uri,
            "client_id": self.client_id,
            "client_secret": self.client_secret,
        }
        
        response = requests.post(self.token_url, data=data)
        
        if response.status_code == 200:
            token_data = response.json()
            return token_data
        else:
            raise Exception(f"Failed to get token: {response.status_code} - {response.text}")
    
    def authenticate(self) -> bool:
        """Run full authentication flow."""
        if not self.client_id or not self.client_secret:
            print("\n❌ LinkedIn credentials not configured!")
            print("\nTo configure:")
            print("1. Go to: https://www.linkedin.com/developers/")
            print("2. Create an app")
            print("3. Get Client ID and Client Secret")
            print("4. Add to .env file:")
            print("   LINKEDIN_CLIENT_ID=your_client_id")
            print("   LINKEDIN_CLIENT_SECRET=your_client_secret")
            return False
        
        # Generate auth URL
        auth_url = self.get_auth_url()
        
        # Open browser
        self.open_browser(auth_url)
        
        # Start redirect server
        auth_code = self.start_redirect_server()
        
        if not auth_code:
            print("\n❌ No authorization code received")
            return False
        
        # Exchange code for token
        print("\nExchanging authorization code for access token...")
        try:
            token_data = self.exchange_code_for_token(auth_code)
            
            # Save token
            token_data["expires_at"] = (
                datetime.now() + timedelta(days=60)
            ).isoformat()
            
            with open(self.token_path, "w", encoding="utf-8") as f:
                json.dump(token_data, f, indent=2)
            
            # Update .env file
            self._update_env_file(token_data["access_token"])
            
            print("\n✅ Authentication successful!")
            print(f"Access token saved to: {self.token_path}")
            print(f"Token expires: {token_data['expires_at']}")
            
            return True
            
        except Exception as e:
            print(f"\n❌ Error: {e}")
            return False
    
    def _update_env_file(self, access_token: str) -> None:
        """Update .env file with new access token."""
        env_path = Path(__file__).parent.parent / ".env"
        
        if not env_path.exists():
            return
        
        content = env_path.read_text(encoding="utf-8")
        
        # Update or add LINKEDIN_ACCESS_TOKEN
        if "LINKEDIN_ACCESS_TOKEN=" in content:
            # Replace existing
            lines = content.split("\n")
            new_lines = []
            for line in lines:
                if line.startswith("LINKEDIN_ACCESS_TOKEN="):
                    new_lines.append(f"LINKEDIN_ACCESS_TOKEN={access_token}")
                else:
                    new_lines.append(line)
            content = "\n".join(new_lines)
        else:
            # Add new
            content += f"\nLINKEDIN_ACCESS_TOKEN={access_token}\n"
        
        env_path.write_text(content, encoding="utf-8")
    
    def load_token(self) -> bool:
        """Load token from file."""
        if not self.token_path.exists():
            return False
        
        try:
            with open(self.token_path, "r", encoding="utf-8") as f:
                token_data = json.load(f)
            
            # Check if expired
            expires_at = datetime.fromisoformat(token_data.get("expires_at", ""))
            if expires_at < datetime.now():
                print("Token expired")
                return False
            
            self.access_token = token_data.get("access_token", "")
            return bool(self.access_token)
            
        except Exception as e:
            print(f"Error loading token: {e}")
            return False
    
    def get_profile(self) -> dict:
        """Get current user's profile."""
        import requests
        
        if not self.access_token:
            if not self.load_token():
                raise Exception("Not authenticated")
        
        headers = {
            "Authorization": f"Bearer {self.access_token}",
        }
        
        response = requests.get(
            f"{self.base_url}/me",
            headers=headers
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise Exception(f"Failed to get profile: {response.status_code}")
    
    def test_connection(self) -> bool:
        """Test if authentication is working."""
        try:
            profile = self.get_profile()
            print("\n" + "="*60)
            print("✅ LinkedIn Authentication Test - SUCCESS")
            print("="*60)
            print(f"\nProfile: {profile.get('localizedFirstName', 'Unknown')} {profile.get('localizedLastName', 'Unknown')}")
            print(f"ID: {profile.get('id', 'Unknown')}")
            print("\n✅ You can now post to LinkedIn!")
            return True
            
        except Exception as e:
            print(f"\n❌ Test failed: {e}")
            return False


def main():
    """Main entry point."""
    auth = LinkedInAuth()
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--test":
            # Test authentication
            print("Testing LinkedIn authentication...")
            success = auth.test_connection()
            sys.exit(0 if success else 1)
            
        elif sys.argv[1] == "--refresh":
            # Refresh token
            print("Refreshing LinkedIn token...")
            success = auth.authenticate()
            sys.exit(0 if success else 1)
    
    else:
        # Full authentication
        print("Starting LinkedIn authentication...")
        success = auth.authenticate()
        sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
