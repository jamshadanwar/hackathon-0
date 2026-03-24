# 🔗 LinkedIn API Authentication & Posting Guide

## Complete Setup for LinkedIn Auto-Posting

This guide shows you how to:
1. Get LinkedIn API credentials
2. Authenticate your AI Employee
3. Post to LinkedIn automatically (not just drafts)

---

## 📋 Prerequisites

- LinkedIn account (personal or business)
- LinkedIn Developer account
- Company page (optional, for posting to company page)

---

## Step 1: Create LinkedIn Developer App

### 1.1 Go to LinkedIn Developer Portal

Visit: https://www.linkedin.com/developers/

### 1.2 Create an App

1. Click **"Create app"** button
2. Sign in with your LinkedIn account
3. Fill in app details:
   - **App name:** `AI Employee` (or your preferred name)
   - **LinkedIn Page:** Select your company page (or create one)
   - **App Logo:** Upload a logo (optional)
   - **Privacy Policy URL:** Can use `https://example.com/privacy` for testing
   - **User Agreement URL:** Can use `https://example.com/terms` for testing

4. Check the boxes for:
   - ✅ Share on LinkedIn
   - ✅ Sign In with LinkedIn

5. Click **"Create app"**

### 1.3 Get Your Credentials

After creating the app:

1. Go to **"Auth"** tab
2. Note down:
   - **Client ID** (looks like: `86xxxxxxxxxxxx`)
   - **Client Secret** (looks like: `xxxxxxxxxxxxxxxx`)

3. Set **Redirect URL**:
   - Add: `http://localhost:8080`
   - Click **"Add"**
   - Click **"Update"**

---

## Step 2: Request API Permissions

### 2.1 Required Permissions

For posting to LinkedIn, you need:

- `w_member_social` - Post to your personal profile
- `r_basicprofile` - Read basic profile info
- `w_organization_social` - Post to company page (optional)

### 2.2 Request Access

1. Go to **"Auth"** tab → **"Permissions"**
2. Request the permissions listed above
3. Fill out the request form:
   - Explain your use case (AI Employee auto-posting)
   - Describe how you'll use the API
   - Submit for review

**Note:** LinkedIn may take 1-3 business days to approve.

**For testing**, you can use the app in **development mode** with your own account.

---

## Step 3: Configure .env File

Edit your `.env` file:

```bash
# LinkedIn API Configuration
LINKEDIN_CLIENT_ID=your_client_id_here
LINKEDIN_CLIENT_SECRET=your_client_secret_here
LINKEDIN_REDIRECT_URI=http://localhost:8080
LINKEDIN_ACCESS_TOKEN=
```

Fill in your credentials from Step 1.

---

## Step 4: Authenticate & Get Access Token

### Option A: Manual OAuth Flow (Recommended for First Time)

Run the authentication script:

```bash
python src/mcp_servers/linkedin_auth.py
```

This will:
1. Open your browser
2. Ask you to sign in to LinkedIn
3. Grant permissions
4. Redirect to localhost
5. Save access token to `.env`

### Option B: Get Token Manually

1. Construct this URL (replace YOUR_CLIENT_ID):

```
https://www.linkedin.com/oauth/v2/authorization?response_type=code&client_id=YOUR_CLIENT_ID&redirect_uri=http://localhost:8080&scope=w_member_social%20r_basicprofile&state=123456
```

2. Paste in browser
3. Sign in and grant permissions
4. You'll be redirected to: `http://localhost:8080?code=AUTHORIZATION_CODE`
5. Copy the `code` parameter

6. Exchange code for token:

```bash
curl -X POST https://www.linkedin.com/oauth/v2/accessToken \
  -d "grant_type=authorization_code" \
  -d "code=YOUR_CODE" \
  -d "redirect_uri=http://localhost:8080" \
  -d "client_id=YOUR_CLIENT_ID" \
  -d "client_secret=YOUR_CLIENT_SECRET"
```

7. Copy the `access_token` from response
8. Add to `.env`:

```bash
LINKEDIN_ACCESS_TOKEN=your_access_token_here
```

---

## Step 5: Test LinkedIn Posting

### Test 1: Verify Authentication

```bash
python src/mcp_servers/linkedin_auth.py --test
```

Should show your LinkedIn profile info.

### Test 2: Create & Post

```bash
python test_linkedin_post.py
```

This will:
1. Create a post
2. Post to LinkedIn
3. Show the post URL

---

## 🔧 Troubleshooting

### "Invalid Client Credentials"

**Check:**
- Client ID and Secret are correct in `.env`
- No extra spaces in values
- App is approved by LinkedIn

### "Token Expired"

LinkedIn access tokens expire after 60 days.

**Fix:**
```bash
python src/mcp_servers/linkedin_auth.py --refresh
```

### "Permission Denied"

**Check:**
- You requested the right permissions
- LinkedIn approved your app
- Using correct access token

### "Network Error"

**Check:**
- Internet connection
- LinkedIn API status: https://www.linkedinstatus.com/

---

## 📝 Code Examples

### Post to Your Profile

```python
from mcp_servers.linkedin_mcp import create_post

result = create_post(
    content="Hello LinkedIn! Posted from my AI Employee! 🤖",
    visibility="PUBLIC",
    dry_run=False  # Actually post!
)
print(result)
```

### Post with Image

```python
result = create_post(
    content="Check out my AI Employee project!",
    media_paths=["path/to/image.png"],
    dry_run=False
)
```

### Schedule Post

```python
result = schedule_post(
    content="Scheduled post content",
    schedule_time="2026-03-20T09:00:00",
    dry_run=False
)
```

---

## 🔒 Security Best Practices

- ✅ Never commit `.env` file to git
- ✅ Store tokens securely
- ✅ Refresh tokens before expiry
- ✅ Use minimum required permissions
- ✅ Monitor API usage

---

## 📊 API Rate Limits

| Endpoint | Limit |
|----------|-------|
| Posts per day | 200 |
| Posts per hour | 50 |
| API calls per day | 500,000 |

---

## 🎯 Next Steps

After authentication:

1. **Test posting:**
   ```bash
   python test_linkedin_post.py
   ```

2. **Integrate with AI Employee:**
   - Posts will be created by Qwen Orchestrator
   - Require approval before posting
   - Logged to audit trail

3. **Set up scheduling:**
   - Schedule posts for optimal times
   - Automate regular updates

---

## 📞 Resources

- **LinkedIn API Docs:** https://learn.microsoft.com/en-us/linkedin/
- **API Explorer:** https://www.linkedin.com/developers/tools/explorer
- **Community:** https://learn.microsoft.com/answers/products/linkedin

---

**Ready to post? Run the authentication script!** 🚀

```bash
python src/mcp_servers/linkedin_auth.py
```
