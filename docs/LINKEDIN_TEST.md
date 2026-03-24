# 💼 LinkedIn MCP - Quick Test Guide

## Test LinkedIn Auto-Posting (No API Credentials Needed!)

The LinkedIn MCP works in **draft mode** by default, so you can test it without LinkedIn API credentials.

---

## 🚀 Quick Test (3 Commands)

### Test 1: Create LinkedIn Post Draft

```bash
cd "D:\Agentic AI\AI Employee FTE"

python -c "import sys; sys.path.insert(0, 'src/mcp_servers'); from linkedin_mcp import create_post; result = create_post(content='Testing my AI Employee Silver Tier! 🤖 #AI #Automation #SilverTier', dry_run=True); print(result)"
```

**Expected Output:**
```json
{
  "success": true,
  "dry_run": true,
  "draft_id": "DRAFT_20260317_120000",
  "draft_file": "vault/_Drafts/LinkedIn/DRAFT_20260317_120000.md",
  "message": "Draft created - requires approval before publishing"
}
```

---

### Test 2: Create Business Post

```bash
python -c "import sys; sys.path.insert(0, 'src/mcp_servers'); from linkedin_mcp import create_business_post; result = create_business_post(topic='Just launched my Personal AI Employee Silver Tier!', call_to_action='Check it out on GitHub', tone='enthusiastic'); print(result)"
```

**Expected:** Business-focused post draft created

---

### Test 3: Run LinkedIn MCP Server

```bash
fastmcp run src/mcp_servers/linkedin_mcp.py
```

**Keep this running** - it's now available as an MCP server!

---

## 📁 Where Drafts Are Saved

```
vault/_Drafts/LinkedIn/
├── DRAFT_20260317_120000.md
└── DRAFT_20260317_130000.md
```

Open these files to see your draft posts!

---

## 🎯 LinkedIn MCP Features

### 1. Create Post Draft

```python
from linkedin_mcp import create_post

result = create_post(
    content='Your post content here',
    visibility='PUBLIC',
    dry_run=True  # Creates draft for approval
)
```

### 2. Schedule Post

```python
from linkedin_mcp import schedule_post

result = schedule_post(
    content='Scheduled post content',
    schedule_time='2026-03-20T09:00:00',  # ISO format
    dry_run=True
)
```

### 3. Create Business Post (AI-Generated)

```python
from linkedin_mcp import create_business_post

result = create_business_post(
    topic='Your business topic',
    call_to_action='Contact us today',
    hashtags=['#AI', '#Automation'],
    tone='professional'  # or 'friendly', 'enthusiastic'
)
```

### 4. Validate Post Content

```python
from linkedin_mcp import validate_post_content

result = validate_post_content(content='Your post content')
# Returns validation issues and warnings
```

### 5. Get Best Posting Times

```python
from linkedin_mcp import get_best_post_times

result = get_best_post_times()
# Returns optimal posting times
```

---

## 📝 Example Draft File

When you create a draft, it saves to:

```markdown
---
type: linkedin_draft
created: 2026-03-17T12:00:00
visibility: PUBLIC
scheduled: Immediate
status: draft
---

# LinkedIn Post Draft

## Content

Testing my AI Employee Silver Tier! 🤖 #AI #Automation #SilverTier

## Media

No media attached

## To Publish

Move this file to vault/Pending_Approval/ for review

```

---

## ✅ Approval Workflow

### To Publish a Draft:

1. **Create draft** (automatically saved to `_Drafts/LinkedIn/`)
2. **Review the draft** file
3. **Move to Pending_Approval/**:
   ```bash
   move vault\_Drafts\LinkedIn\DRAFT_*.md vault\Pending_Approval\
   ```
4. **Approval Manager** will process it
5. **Move to Approved/** to publish (requires LinkedIn API for actual posting)

---

## 🧪 Test Script

Run this complete test:

```bash
test_linkedin.bat
```

Or manually:

```bash
@echo off
echo Testing LinkedIn MCP...

echo [Test 1] Create simple post
python -c "import sys; sys.path.insert(0, 'src/mcp_servers'); from linkedin_mcp import create_post; print(create_post(content='Hello LinkedIn! #Test', dry_run=True))"

echo [Test 2] Create business post
python -c "import sys; sys.path.insert(0, 'src/mcp_servers'); from linkedin_mcp import create_business_post; print(create_business_post(topic='AI Employee Launch', call_to_action='Learn more', tone='enthusiastic'))"

echo [Test 3] Validate content
python -c "import sys; sys.path.insert(0, 'src/mcp_servers'); from linkedin_mcp import validate_post_content; print(validate_post_content(content='Short'))"

echo [Test 4] Get best times
python -c "import sys; sys.path.insert(0, 'src/mcp_servers'); from linkedin_mcp import get_best_post_times; print(get_best_post_times())"

echo Check drafts in: vault\_Drafts\LinkedIn\
```

---

## 🔗 Integration with Qwen Orchestrator

The Qwen Orchestrator can automatically create LinkedIn posts when it detects relevant tasks:

**Example Flow:**
1. File dropped: `vault/Inbox/product_launch.txt`
2. Qwen analyzes: "This is a product launch announcement"
3. Creates LinkedIn post draft automatically
4. Saves to `vault/_Drafts/LinkedIn/`
5. You review and approve

---

## 📊 LinkedIn MCP Resources

### View Recent Drafts
```
linkedin://drafts
```

### View Best Posting Times
```
linkedin://best-times
```

---

## 🎬 Demo for Hackathon Video

**Show this sequence:**

1. **Create Draft:**
   ```bash
   python -c "from src.mcp_servers.linkedin_mcp import create_business_post; create_business_post(topic='AI Employee Silver Tier', call_to_action='Check it out', tone='enthusiastic')"
   ```

2. **Show Draft File:**
   ```bash
   type vault\_Drafts\LinkedIn\DRAFT_*.md
   ```

3. **Explain Workflow:**
   - Draft created automatically
   - Requires human approval
   - Move to Pending_Approval/
   - Move to Approved/ to publish

4. **Show Approval Manager:**
   ```bash
   python src/orchestration/approval_manager.py
   ```

---

## 🚀 Production LinkedIn Posting

To actually post to LinkedIn (not just drafts):

### Option 1: LinkedIn API (Production)

1. Go to: https://www.linkedin.com/developers/
2. Create app
3. Get access token
4. Add to `.env`:
   ```bash
   LINKEDIN_ACCESS_TOKEN=your_token_here
   ```
5. Set `dry_run=False` in code

### Option 2: Manual Posting (Silver Tier)

1. Create draft (as shown above)
2. Review draft file
3. Copy content
4. Post manually to LinkedIn
5. Mark as done in vault

---

## ✅ Quick Reference

| Command | What It Does |
|---------|-------------|
| `create_post(content='...')` | Create post draft |
| `create_business_post(topic='...')` | AI-generated business post |
| `schedule_post(content='...', schedule_time='...')` | Schedule for later |
| `validate_post_content(content='...')` | Check content issues |
| `get_best_post_times()` | Get optimal posting times |

---

## 📞 Troubleshooting

### "FastMCP not installed"
```bash
pip install fastmcp
```

### "Draft not created"
- Check `vault/_Drafts/LinkedIn/` folder exists
- Check file permissions
- Run with `dry_run=True`

### "Want to actually post"
- Get LinkedIn API token
- Add to `.env`
- Set `dry_run=False`

---

**Your LinkedIn MCP is ready for Silver Tier demo!** 🎉

*For complete Silver Tier setup, see docs/SILVER_SETUP.md*
