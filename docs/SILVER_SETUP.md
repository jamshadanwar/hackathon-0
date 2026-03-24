# 🥈 Silver Tier - Setup & Testing Guide

## Complete Guide to Silver Tier Features

Silver Tier adds **automated communication** and **human-in-the-loop approval** to your AI Employee.

---

## 📋 Silver Tier Features

| Feature | Status | Description |
|---------|--------|-------------|
| **Gmail Watcher** | ✅ | Monitors Gmail 24/7 for important emails |
| **WhatsApp Watcher** | ✅ | Monitors WhatsApp for urgent messages |
| **Email MCP** | ✅ | Send and draft emails via Gmail API |
| **LinkedIn MCP** | ✅ | Auto-post to LinkedIn for business |
| **Approval Workflow** | ✅ | Human-in-the-loop for sensitive actions |
| **Task Scheduler** | ✅ | Scheduled operations (cron/Task Scheduler) |

---

## 🚀 Quick Setup (15 Minutes)

### Step 1: Install Silver Tier Dependencies

```bash
cd "D:\Agentic AI\AI Employee FTE"

# Install all Silver Tier requirements
pip install -r requirements/watchers.txt
pip install -r requirements/mcp.txt
```

### Step 2: Configure Environment

Edit `.env` file:

```bash
# Gmail API
GMAIL_CREDENTIALS_PATH=D:/path/to/gmail/credentials.json
GMAIL_TOKEN_PATH=./vault/.gmail_token.json

# WhatsApp (optional)
WHATSAPP_SESSION_PATH=./vault/.whatsapp_session

# LinkedIn (optional)
LINKEDIN_ACCESS_TOKEN=your_linkedin_token

# Approval settings
APPROVAL_EXPIRY_HOURS=24
PAYMENT_APPROVAL_THRESHOLD=100
```

---

## 📧 Gmail Watcher Setup

### Step 1: Get Gmail API Credentials

1. **Go to Google Cloud Console**: https://console.cloud.google.com/

2. **Create or select a project**

3. **Enable Gmail API**:
   - APIs & Services → Library
   - Search "Gmail API"
   - Click "Enable"

4. **Create OAuth 2.0 Credentials**:
   - APIs & Services → Credentials
   - Create Credentials → OAuth client ID
   - Application type: **Desktop app**
   - Download `credentials.json`

5. **Save credentials**:
   ```bash
   # Save to a secure location
   D:/Agentic AI/AI Employee FTE/credentials/gmail_credentials.json
   ```

6. **Configure .env**:
   ```bash
   GMAIL_CREDENTIALS_PATH=D:/Agentic AI/AI Employee FTE/credentials/gmail_credentials.json
   ```

### Step 2: Authenticate Gmail

```bash
# Run authentication
python src/watchers/gmail_watcher.py --auth
```

**What happens:**
1. Browser opens automatically
2. Sign in to your Google account
3. Grant permissions
4. Token saved to `.gmail_token.json`

### Step 3: Test Gmail Watcher

```bash
# Dry run mode (won't mark emails as read)
python src/watchers/gmail_watcher.py --dry-run

# Live mode (marks emails as read)
python src/watchers/gmail_watcher.py
```

**Expected output:**
```
Found 3 unread important messages
2 new messages to process
Created action file: vault/Needs_Action/EMAIL_...md
```

---

## 💬 WhatsApp Watcher Setup

### Step 1: Install Playwright

```bash
pip install playwright
playwright install
```

### Step 2: First-Time Login

```bash
# Run with login flag (shows browser for QR code)
python src/watchers/whatsapp_watcher.py --login
```

**What happens:**
1. Browser opens to WhatsApp Web
2. Scan QR code with your phone:
   - Open WhatsApp on phone
   - Menu → Linked Devices
   - Link a Device
   - Scan QR code
3. Session saved for future use

### Step 3: Run WhatsApp Watcher

```bash
# Headless mode (background)
python src/watchers/whatsapp_watcher.py

# Visible mode (for debugging)
# Edit .env: WHATSAPP_HEADLESS=false
python src/watchers/whatsapp_watcher.py
```

**Expected output:**
```
WhatsApp Web loaded (session active)
Found 2 messages with keywords
Created action file: vault/Needs_Action/WHATSAPP_...md
```

---

## 📧 Email MCP Setup

### Step 1: Install Dependencies

```bash
pip install fastmcp google-api-python-client google-auth-httplib2 google-auth-oauthlib
```

### Step 2: Run Email MCP Server

```bash
fastmcp run src/mcp_servers/email_mcp.py
```

### Step 3: Test Email MCP

In another terminal, use Qwen/Claude Code:

```bash
cd vault
claude  # or qwen

# Ask to send a test email
"Use the Email MCP to send a test email to yourself"
```

---

## 💼 LinkedIn MCP Setup

### Step 1: Get LinkedIn API Access

**Option A: LinkedIn API (Production)**
1. Go to: https://www.linkedin.com/developers/
2. Create app
3. Get access token
4. Add to .env: `LINKEDIN_ACCESS_TOKEN=...`

**Option B: Manual Posting (Silver Tier)**
- Use draft mode
- Review and post manually
- No API credentials needed

### Step 2: Run LinkedIn MCP

```bash
fastmcp run src/mcp_servers/linkedin_mcp.py
```

### Step 3: Create Test Post

```bash
# Create draft post
python -c "
from src.mcp_servers.linkedin_mcp import create_post
result = create_post(
    content='Testing my new AI Employee! 🤖 #AI #Automation',
    dry_run=True
)
print(result)
"
```

---

## ✅ Approval Workflow Setup

### Step 1: Run Approval Manager

```bash
python src/orchestration/approval_manager.py
```

### Step 2: Create Approval Request

When Email MCP or LinkedIn MCP creates a draft, it automatically creates an approval file in:

```
vault/Pending_Approval/APPROVAL_EMAIL_20260317_120000.md
```

### Step 3: Review and Approve

**To approve:**
1. Open the approval file
2. Review details
3. Move file to `vault/Approved/`
4. Approval Manager executes the action

**To reject:**
1. Move file to `vault/Rejected/`

---

## 🕐 Task Scheduler Setup

### Windows Task Scheduler

**Step 1: Create Scheduled Task**

```bash
# Open Task Scheduler
taskschd.msc
```

**Step 2: Create Basic Task**

1. **Action**: Create Basic Task
2. **Name**: "AI Employee - Gmail Check"
3. **Trigger**: Daily or When I log on
4. **Action**: Start a program
5. **Program**: `python.exe`
6. **Arguments**: `src/watchers/gmail_watcher.py`
7. **Start in**: `D:\Agentic AI\AI Employee FTE`

### Linux/Mac Cron

```bash
# Edit crontab
crontab -e

# Add entries
# Check Gmail every 5 minutes
*/5 * * * * cd /path/to/ai-employee && python src/watchers/gmail_watcher.py

# Check WhatsApp every minute
* * * * * cd /path/to/ai-employee && python src/watchers/whatsapp_watcher.py

# Run orchestrator every 30 seconds (via systemd or supervisor)
```

---

## 🧪 Silver Tier Testing

### Test 1: Gmail Integration

```bash
# 1. Send yourself a test email with subject "URGENT: Test"
# 2. Run Gmail watcher
python src/watchers/gmail_watcher.py --dry-run

# 3. Check for action file
dir vault\Needs_Action\EMAIL_*.md

# 4. View the file
type vault\Needs_Action\EMAIL_*.md
```

### Test 2: WhatsApp Integration

```bash
# 1. Send yourself a WhatsApp message with "invoice"
# 2. Run WhatsApp watcher
python src/watchers/whatsapp_watcher.py

# 3. Check for action file
dir vault\Needs_Action\WHATSAPP_*.md
```

### Test 3: Email MCP

```bash
# 1. Create approval request
python src/orchestration/approval_manager.py

# 2. Move approval file to Approved/
move vault\Pending_Approval\APPROVAL_*.md vault\Approved\

# 3. Check if email was sent (check logs)
type vault\Logs\*.jsonl
```

### Test 4: LinkedIn Post

```bash
# 1. Create draft post
fastmcp run src/mcp_servers/linkedin_mcp.py

# 2. Check draft file
type vault\_Drafts\LinkedIn\DRAFT_*.md

# 3. Move to Pending_Approval for review
move vault\_Drafts\LinkedIn\DRAFT_*.md vault\Pending_Approval\
```

---

## 📊 Silver Tier Architecture

```
┌─────────────────────────────────────────────────────────┐
│  WATCHERS (Perception)                                  │
│  • Gmail Watcher → Monitors emails                      │
│  • WhatsApp Watcher → Monitors messages                 │
│  • File Watcher → Monitors folders                      │
│                                                          │
│  All create files in: /Needs_Action/                    │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│  QWEN CLI ORCHESTRATOR (Brain)                          │
│  • Reads files from Needs_Action/                       │
│  • Analyzes with Qwen AI (local)                        │
│  • Creates plans in Plans/                              │
│  • Creates approvals in Pending_Approval/               │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│  APPROVAL MANAGER (Human-in-the-Loop)                   │
│  • Monitors Pending_Approval/                           │
│  • Waits for human decision                             │
│  • Executes approved actions                            │
│  • Logs rejected actions                                │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│  MCP SERVERS (Action)                                   │
│  • Email MCP → Sends emails                             │
│  • LinkedIn MCP → Posts to social                       │
│  • Browser MCP → Automates web (Gold)                   │
│                                                          │
│  All actions logged to: /Logs/                          │
└─────────────────────────────────────────────────────────┘
```

---

## 🎯 Silver Tier Checklist

```
Setup:
□ Dependencies installed
□ .env configured
□ Gmail API credentials obtained
□ Gmail authentication completed
□ WhatsApp session created
□ LinkedIn MCP configured (optional)

Testing:
□ Gmail watcher detects emails
□ WhatsApp watcher detects messages
□ Action files created in Needs_Action/
□ Orchestrator processes files
□ Approval requests created
□ Approval workflow works
□ Email MCP can send drafts
□ LinkedIn MCP can create posts

Production:
□ Watchers running with PM2
□ Approval manager running
□ Scheduled tasks configured
□ Audit logging working
□ Demo video recorded
```

---

## 🐛 Troubleshooting

### "Gmail authentication failed"

**Solution:**
1. Check credentials file path in .env
2. Ensure Gmail API is enabled in Google Cloud Console
3. Delete `.gmail_token.json` and re-authenticate

### "WhatsApp QR code not showing"

**Solution:**
1. Run with `--login` flag
2. Check browser opened
3. Try visible mode: `WHATSAPP_HEADLESS=false`

### "Approval not executing"

**Solution:**
1. Check Approval Manager is running
2. Verify file moved to `Approved/` folder
3. Check logs for errors

### "LinkedIn post not created"

**Solution:**
1. Check draft mode is enabled (default)
2. Review draft file in `_Drafts/LinkedIn/`
3. Move to `Pending_Approval/` for approval

---

## 📚 Next Steps

### After Silver Tier Works

1. ✅ Test all watchers
2. ✅ Test approval workflow
3. ✅ Record demo video
4. ✅ Submit to hackathon (Silver Tier)

### Upgrade to Gold Tier

1. **Odoo MCP** - Accounting integration
2. **Browser MCP** - Web automation
3. **CEO Briefings** - Weekly reports
4. **Ralph Wiggum Loop** - Persistence

---

## 🎬 Demo Video Script (Silver Tier)

**Intro (30 sec):**
> "This is my Silver Tier AI Employee with Gmail, WhatsApp, and LinkedIn automation."

**Demo Part 1 - Gmail (1 min):**
> "Watch me send an email... Gmail Watcher detects it and creates an action file."

**Demo Part 2 - WhatsApp (1 min):**
> "Now a WhatsApp message with 'invoice'... Detected and action created."

**Demo Part 3 - Approval Workflow (1 min):**
> "Email requires approval... Move to Approved folder... Email sent!"

**Demo Part 4 - LinkedIn (1 min):**
> "Creating LinkedIn post... Draft created... Approved... Posted!"

**Conclusion (30 sec):**
> "Silver Tier complete with multi-channel communication and human oversight."

---

**Ready to build Silver Tier? Let's go! 🚀**

*For Bronze Tier setup, see docs/BRONZE_TESTING.md*  
*For Gold Tier, see docs/GOLD_SETUP.md (coming soon)*
