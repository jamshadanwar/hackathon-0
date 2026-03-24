# 🚀 Complete LinkedIn Posting Setup

## Quick Start Guide

This guide will help you:
1. Get LinkedIn API credentials
2. Authenticate your AI Employee
3. Post to LinkedIn automatically

---

## ⚡ Quick Setup (10 Minutes)

### Step 1: Get LinkedIn Credentials

1. **Go to LinkedIn Developer Portal:**
   ```
   https://www.linkedin.com/developers/
   ```

2. **Create an App:**
   - Click "Create app"
   - Fill in app name: `AI Employee`
   - Select or create LinkedIn page
   - Accept terms

3. **Get Credentials:**
   - Go to "Auth" tab
   - Copy **Client ID**
   - Copy **Client Secret**

4. **Set Redirect URL:**
   - Add: `http://localhost:8080`
   - Click "Add" then "Update"

---

### Step 2: Configure .env File

Edit your `.env` file and add:

```bash
# LinkedIn API
LINKEDIN_CLIENT_ID=your_client_id_here
LINKEDIN_CLIENT_SECRET=your_client_secret_here
LINKEDIN_REDIRECT_URI=http://localhost:8080
LINKEDIN_ACCESS_TOKEN=
```

Replace `your_client_id_here` and `your_client_secret_here` with your actual credentials.

---

### Step 3: Authenticate

Run the authentication script:

```bash
python src/mcp_servers/linkedin_auth.py
```

**What happens:**
1. Browser opens automatically
2. Sign in to LinkedIn
3. Grant permissions
4. Redirects to localhost:8080
5. Access token saved to `.env`

---

### Step 4: Test Authentication

```bash
python src/mcp_servers/linkedin_auth.py --test
```

**Expected output:**
```
✅ LinkedIn Authentication Test - SUCCESS

Profile: Your Name
ID: xxxxxxxx

✅ You can now post to LinkedIn!
```

---

### Step 5: Post to LinkedIn!

**Option A: Automatic Test**
```bash
test_linkedin_full.bat
```

**Option B: Python Direct**
```bash
python -c "import sys; sys.path.insert(0, 'src/mcp_servers'); from linkedin_mcp import create_post; result = create_post(content='Hello LinkedIn! Posted from my AI Employee! 🤖 #AI #Automation', dry_run=False); print(result)"
```

**Option C: Create Draft First (Safe)**
```bash
python -c "import sys; sys.path.insert(0, 'src/mcp_servers'); from linkedin_mcp import create_post; result = create_post(content='Test post', dry_run=True); print(result)"
```

---

## 📊 How It Works

### Draft Mode (Default)
```python
create_post(content="...", dry_run=True)
```
- ✅ Creates draft in `vault/_Drafts/LinkedIn/`
- ✅ Requires approval
- ✅ Safe for testing

### Live Mode (After Authentication)
```python
create_post(content="...", dry_run=False)
```
- ✅ Posts directly to LinkedIn
- ✅ Returns post URL
- ✅ Requires access token

---

## 🔧 Troubleshooting

### "Client credentials not configured"

**Fix:**
1. Check `.env` file has:
   ```bash
   LINKEDIN_CLIENT_ID=86xxxxxxxxxxxx
   LINKEDIN_CLIENT_SECRET=xxxxxxxxxxxxxxxx
   ```
2. No quotes around values
3. No extra spaces

### "Authentication failed"

**Fix:**
1. Check redirect URL in LinkedIn app: `http://localhost:8080`
2. Make sure app is in "development mode"
3. Try again with `--refresh` flag:
   ```bash
   python src/mcp_servers/linkedin_auth.py --refresh
   ```

### "Token expired"

**Fix:**
```bash
python src/mcp_servers/linkedin_auth.py --refresh
```

### "Permission denied"

**Fix:**
1. Request permissions in LinkedIn Developer portal:
   - `w_member_social` - Post to profile
   - `r_basicprofile` - Read profile
2. Wait for approval (1-3 days)
3. Or test with your own account in development mode

---

## 📝 Code Examples

### Post Text Only
```python
from linkedin_mcp import create_post

result = create_post(
    content="Just launched my AI Employee! 🚀 #AI #Automation",
    dry_run=False
)
print(f"Posted! URL: {result['post_url']}")
```

### Post with Approval Workflow
```python
# 1. Create draft
result = create_post(
    content="Announcing our new product!",
    dry_run=True
)
# Draft saved to vault/_Drafts/LinkedIn/

# 2. Review draft file
# 3. Move to Pending_Approval/
# 4. Move to Approved/ to publish
```

### Schedule Post
```python
from linkedin_mcp import schedule_post

result = schedule_post(
    content="Scheduled post content",
    schedule_time="2026-03-20T09:00:00",
    dry_run=False
)
```

### Business Post (AI-Generated)
```python
from linkedin_mcp import create_business_post

result = create_business_post(
    topic="AI Employee Silver Tier Launch",
    call_to_action="Check it out on GitHub",
    hashtags=["#AI", "#Automation", "#SilverTier"],
    tone="enthusiastic",
    dry_run=False
)
```

---

## 🎯 Integration with AI Employee

### Automatic Posting Flow

1. **Qwen Orchestrator** detects post-worthy content
2. **Creates LinkedIn post** via MCP
3. **Draft saved** to `vault/_Drafts/LinkedIn/`
4. **You review** and approve
5. **Move to Approved/** folder
6. **Posted to LinkedIn** automatically!

### Example: Auto-Post from File Drop

```
1. Drop file: vault/Inbox/product_launch.txt
   Content: "Excited to announce our new AI Employee!"

2. Qwen analyzes: "This is a product announcement"

3. Creates LinkedIn draft:
   vault/_Drafts/LinkedIn/DRAFT_20260317_120000.md

4. You review and approve

5. Posted to LinkedIn! ✅
```

---

## 🔒 Security

- ✅ Access tokens stored locally
- ✅ Tokens auto-refresh (60 days)
- ✅ OAuth2 secure authentication
- ✅ Never commit `.env` to git

---

## 📊 API Limits

| Action | Limit |
|--------|-------|
| Posts per day | 200 |
| Posts per hour | 50 |
| Token validity | 60 days |

---

## ✅ Complete Checklist

```
LinkedIn Setup:
□ Created LinkedIn Developer app
□ Got Client ID
□ Got Client Secret
□ Set redirect URL: http://localhost:8080
□ Added credentials to .env
□ Ran authentication
□ Tested connection
□ Created first post
```

---

## 🎬 Demo for Hackathon

**Show this sequence:**

1. **Check authentication:**
   ```bash
   python src/mcp_servers/linkedin_auth.py --test
   ```

2. **Create post:**
   ```bash
   python -c "from src.mcp_servers.linkedin_mcp import create_post; create_post(content='Demo post from AI Employee!', dry_run=False)"
   ```

3. **Show result:**
   - Post ID
   - Post URL
   - Success message

4. **Visit LinkedIn:**
   - Open your profile
   - Show the actual post!

---

## 📞 Resources

- **Full Setup Guide:** `docs/LINKEDIN_AUTH.md`
- **LinkedIn API Docs:** https://learn.microsoft.com/en-us/linkedin/
- **API Explorer:** https://www.linkedin.com/developers/tools/explorer

---

**Ready to post? Run the authentication!** 🚀

```bash
python src/mcp_servers/linkedin_auth.py
```

---

*For Personal AI Employee Hackathon - Silver Tier*
