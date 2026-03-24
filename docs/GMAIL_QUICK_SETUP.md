# 📧 Gmail API Setup - Quick Guide

## Step-by-Step Instructions

### Step 1: Create Google Cloud Project

1. Go to **Google Cloud Console**: https://console.cloud.google.com/
2. Click **"Select a project"** → **"New Project"**
3. Name it: `AI Employee` (or any name you like)
4. Click **"Create"**

---

### Step 2: Enable Gmail API

1. In your new project, go to **"APIs & Services"** → **"Library"**
2. Search for: **"Gmail API"**
3. Click on **"Gmail API"**
4. Click **"Enable"**

---

### Step 3: Create OAuth Credentials

1. Go to **"APIs & Services"** → **"Credentials"**
2. Click **"+ CREATE CREDENTIALS"** → **"OAuth client ID"**
3. If prompted, configure **OAuth consent screen**:
   - User Type: **External**
   - App name: `AI Employee`
   - User support email: Your email
   - Developer contact: Your email
   - Click **"Save and Continue"**
   - Scopes: Skip (click **"Save and Continue"**)
   - Test users: Add your email address
   - Click **"Save and Continue"**

4. Back to **Create OAuth Client ID**:
   - Application type: **Desktop app**
   - Name: `AI Employee Gmail`
   - Click **"Create"**

5. **Download the JSON file**:
   - Click **"Download JSON"**
   - Save it as: `gmail_credentials.json`
   - Save location: `D:\Agentic AI\AI Employee FTE\credentials\`

---

### Step 4: Save Credentials File

Create the credentials folder and save the file:

```bash
# Create credentials folder
mkdir "D:\Agentic AI\AI Employee FTE\credentials"

# Move the downloaded file there
# (Or manually save it there when downloading)
```

Your file should be at:
```
D:\Agentic AI\AI Employee FTE\credentials\gmail_credentials.json
```

---

### Step 5: Configure .env File

Edit your `.env` file (in project root):

```bash
# Open .env file
notepad .env
```

Add or update this line:

```bash
GMAIL_CREDENTIALS_PATH=D:/Agentic AI/AI Employee FTE/credentials/gmail_credentials.json
```

**Important:** Use forward slashes `/` not backslashes `\`

---

### Step 6: Authenticate Gmail

Now run the authentication:

```bash
python src/watchers/gmail_watcher.py --auth
```

**What happens:**
1. Your browser opens automatically
2. Sign in to your Google account
3. Grant permissions to the app
4. You'll see "Authentication successful!"
5. Token saved to: `vault\.gmail_token.json`

---

### Step 7: Test Gmail Watcher

```bash
# Test in dry-run mode (won't mark emails as read)
python src/watchers/gmail_watcher.py --dry-run

# Or live mode (marks emails as read)
python src/watchers/gmail_watcher.py
```

---

## ✅ Verification

After successful setup, you should have:

```
D:\Agentic AI\AI Employee FTE\
├── .env                          # Has GMAIL_CREDENTIALS_PATH set
├── credentials\
│   └── gmail_credentials.json    # OAuth credentials from Google
└── vault\
    └── .gmail_token.json         # Authentication token (after --auth)
```

---

## 🐛 Troubleshooting

### "Credentials file not found"

**Check:**
1. File exists at: `credentials/gmail_credentials.json`
2. Path in `.env` is correct
3. Use forward slashes: `D:/path/to/file.json`

### "Authentication failed"

**Try:**
1. Delete `vault\.gmail_token.json`
2. Run `--auth` again
3. Make sure your email is added as a test user

### "Gmail API not enabled"

**Fix:**
1. Go to Google Cloud Console
2. APIs & Services → Library
3. Search "Gmail API"
4. Click "Enable"

---

## 📚 Next Steps

After Gmail is working:

1. **Test Gmail Watcher:**
   ```bash
   python src/watchers/gmail_watcher.py --dry-run
   ```

2. **Send yourself a test email** with subject "Test"

3. **Run watcher** - it should detect the email

4. **Check action file** in `vault/Needs_Action/`

---

## 🔒 Security Notes

- ✅ Credentials stored locally (not uploaded anywhere)
- ✅ Token stored in vault (add to .gitignore)
- ✅ OAuth2 with refresh tokens (secure)
- ✅ Only read/modify permissions (no delete)

**Never share your `gmail_credentials.json` or `.gmail_token.json` files!**

---

## 📞 Need Help?

- **Full guide:** `docs/SILVER_SETUP.md`
- **Video tutorial:** Search "Gmail API OAuth2 Python" on YouTube
- **Google Docs:** https://developers.google.com/gmail/api/quickstart/python

---

*For Personal AI Employee Hackathon - Silver Tier*
