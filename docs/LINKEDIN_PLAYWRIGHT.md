# 🎭 LinkedIn Playwright - Browser Automation

## Post to LinkedIn Without API Credentials!

This uses **Playwright Chromium** to automate LinkedIn posting through browser automation - just like a human would do!

---

## ✅ Benefits

| Feature | LinkedIn API | Playwright |
|---------|-------------|------------|
| **Credentials** | Need developer approval | ✅ Just login |
| **Setup Time** | 1-3 days approval | ✅ 2 minutes |
| **Posting** | Limited by API | ✅ Same as human |
| **Images** | Complex upload | ✅ Drag & drop |
| **Approval** | Required | ✅ Not needed |

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Install Playwright (Already Done!)

```bash
pip install playwright
playwright install chromium
```

✅ Already installed!

---

### Step 2: Login to LinkedIn

Run the login script:

```bash
python src/mcp_servers/linkedin_playwright.py --login
```

**What happens:**
1. Chromium browser opens
2. LinkedIn login page loads
3. You log in normally
4. Session is saved
5. Browser closes

**Done!** Your LinkedIn session is now saved.

---

### Step 3: Post to LinkedIn!

**Option A: Interactive Menu (Easiest)**
```bash
test_linkedin_playwright.bat
```

**Option B: Command Line**
```bash
# Text post
python src/mcp_servers/linkedin_playwright.py --post "Hello LinkedIn! 🤖 #AI"

# With image
python src/mcp_servers/linkedin_playwright.py --post "Check this out!" --image "path/to/image.png"

# Headless (background)
python src/mcp_servers/linkedin_playwright.py --post "Hello!" --headless
```

**Option C: Python Code**
```python
from src.mcp_servers.linkedin_playwright import LinkedInPlaywright
import asyncio

async def post():
    linkedin = LinkedInPlaywright()
    result = await linkedin.post("Hello from AI Employee! 🤖")
    print(result)

asyncio.run(post())
```

---

## 📝 Usage Examples

### Example 1: Simple Text Post

```bash
python src/mcp_servers/linkedin_playwright.py --post "Just launched my AI Employee! It automates Gmail, WhatsApp, and LinkedIn. #AI #Automation"
```

### Example 2: Post with Image

```bash
python src/mcp_servers/linkedin_playwright.py --post "Check out my AI Employee dashboard!" --image "vault/Dashboard.png"
```

### Example 3: Scheduled Post (via Python)

```python
import asyncio
from datetime import datetime, timedelta
from src.mcp_servers.linkedin_playwright import LinkedInPlaywright

async def schedule_post():
    post_time = datetime.now() + timedelta(hours=1)
    print(f"Post scheduled for {post_time}")
    # Use a scheduler like APScheduler to call post() at that time

asyncio.run(schedule_post())
```

### Example 4: Multiple Posts

```python
posts = [
    "Starting my day with AI automation! 🌅 #Productivity",
    "Just posted a new update about my AI Employee! 🤖",
    "Wrapping up work - AI handled 50 tasks today! ✅",
]

for content in posts:
    await linkedin.post(content)
    await asyncio.sleep(5)  # Be human-like
```

---

## 🔧 How It Works

```
1. First Run: --login
   ↓
2. Browser opens
   ↓
3. You log in to LinkedIn
   ↓
4. Session saved to vault/.linkedin_session
   ↓
5. Future posts use saved session
   ↓
6. Browser automates posting like a human
   ↓
7. Post appears on your LinkedIn!
```

---

## 🎯 Integration with AI Employee

### Automatic Posting Flow

```
1. Qwen Orchestrator detects post-worthy content
   ↓
2. Calls LinkedIn MCP
   ↓
3. LinkedIn MCP calls Playwright
   ↓
4. Browser opens (or headless)
   ↓
5. Logs in with saved session
   ↓
6. Creates post
   ↓
7. Clicks "Post" button
   ↓
8. ✅ Posted to LinkedIn!
```

### Example: Auto-Post from File

```python
# File dropped: vault/Inbox/announcement.txt
# Content: "Excited to announce our AI Employee launch!"

# Qwen analyzes and decides to post
await linkedin.post("Excited to announce our AI Employee launch! #AI #Automation")
```

---

## 🐛 Troubleshooting

### "Not logged in"

**Fix:**
```bash
python src/mcp_servers/linkedin_playwright.py --login
```

### "Browser doesn't open"

**Fix:**
- Remove `--headless` flag
- Check if Chromium installed: `playwright install chromium`

### "Post button not found"

**Causes:**
- LinkedIn UI changed
- Not logged in
- Network issue

**Fix:**
```bash
# Re-login
python src/mcp_servers/linkedin_playwright.py --login

# Try visible mode
python src/mcp_servers/linkedin_playwright.py --post "test" --headless
```

### "Session expired"

**Fix:**
```bash
# Delete old session
del vault\.linkedin_session

# Re-login
python src/mcp_servers/linkedin_playwright.py --login
```

---

## 🔒 Security

- ✅ Session stored locally
- ✅ No API credentials needed
- ✅ Uses your existing LinkedIn account
- ✅ Same security as manual posting

**Note:** Session file contains authentication cookies - keep it secure!

---

## 📊 Comparison

| Method | Setup | Posting | Best For |
|--------|-------|---------|----------|
| **Playwright** | 2 min | Browser automation | ✅ Personal use |
| **LinkedIn API** | 1-3 days | API calls | Enterprise apps |

**For Personal AI Employee, Playwright is recommended!**

---

## 🎬 Demo Script

**Show this sequence:**

1. **Login (first time):**
   ```bash
   python src/mcp_servers/linkedin_playwright.py --login
   ```
   Browser opens → Login → Session saved

2. **Post:**
   ```bash
   python src/mcp_servers/linkedin_playwright.py --post "Hello from my AI Employee! 🤖" --headless
   ```

3. **Show Result:**
   - Open LinkedIn
   - Show the post on your profile!

---

## ✅ Complete Checklist

```
Playwright Setup:
✓ Playwright installed
✓ Chromium downloaded
✓ Logged in to LinkedIn
✓ Test post created
✓ Post visible on LinkedIn
```

---

## 📞 Resources

- **Playwright Docs:** https://playwright.dev/python/
- **LinkedIn:** https://linkedin.com/
- **AI Employee Docs:** See docs/ folder

---

**Ready to post? Run the login!** 🚀

```bash
python src/mcp_servers/linkedin_playwright.py --login
```

---

*For Personal AI Employee Hackathon - Silver Tier*
