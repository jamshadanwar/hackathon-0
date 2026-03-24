# 🎯 Bronze Tier - Complete Testing Guide

## Fully Local Setup (No API Keys Required)

This guide shows you how to test the **Bronze Tier** with **fully local AI analysis** using Qwen Code CLI - no API keys, no internet required.

---

## 📋 What We're Testing

### Bronze Tier Features

1. ✅ **File System Watcher** - Monitors `vault/Inbox/` for new files
2. ✅ **Action File Generation** - Creates structured tasks in `vault/Needs_Action/`
3. ✅ **Qwen CLI Orchestrator** - Analyzes tasks and creates plans (local AI)
4. ✅ **Audit Logging** - Records all actions to `vault/Logs/`
5. ✅ **Dashboard Updates** - Real-time status in `Dashboard.md`

---

## 🚀 Quick Test (30 Seconds)

### Option 1: Automated Test Script

```bash
cd "D:\Agentic AI\AI Employee FTE"
test_qwen_cli.bat
```

This single command will:
- Start the orchestrator
- Create a test invoice file
- Wait for processing
- Show you the results

**Expected Output:**
```
✓ File moved to In_Progress/
✓ PLAN FILE CREATED: PLAN_test_invoice_001.md
✓ Dashboard updated
```

---

## 📖 Step-by-Step Manual Test

### Step 1: Install Dependencies

```bash
cd "D:\Agentic AI\AI Employee FTE"
pip install pyyaml watchdog python-dotenv
```

### Step 2: Verify .env File

```bash
# Check if .env exists
if not exist .env copy .env.example .env
```

The `.env` file should have:
```bash
QWEN_COMMAND=ollama
QWEN_MODEL=qwen2.5-coder:7b
VAULT_PATH=D:/Agentic AI/AI Employee FTE/vault
```

**Note:** If you don't have Ollama installed, it will use **rule-based mode** (still works!).

### Step 3: Start File Watcher

**Terminal 1:**
```bash
python src/watchers/filesystem_watcher.py
```

You should see:
```
Starting File System Watcher...
Watching: vault/Inbox folder
Press Ctrl+C to stop
```

### Step 4: Create Test File

**Terminal 2:**
```bash
echo Invoice #123 - Client ABC - $500 > "vault\Inbox\test_invoice.txt"
```

### Step 5: Watch the Magic

**In Terminal 1**, you should see:
```
File created: D:\...\vault\Inbox\test_invoice.txt
Copied file to processing: vault\_Processing\test_invoice_...txt
Created action file: vault\Needs_Action\FILE_test_invoice_...md
```

**Check the folders:**
```bash
# Action file created
dir vault\Needs_Action\

# File copied to processing
dir vault\_Processing\
```

### Step 6: Start Qwen CLI Orchestrator

**Terminal 3** (or stop File Watcher first):
```bash
python src/orchestration/qwen_cli_orchestrator.py
```

You'll see:
```
Starting Qwen CLI Orchestrator...
Qwen CLI available: False  # If Ollama not installed
Running in RULE-BASED mode
```

**This is OK!** It will still create plans using rules.

### Step 7: Watch Processing

The orchestrator will:
1. Find file in `Needs_Action/`
2. Read the content
3. Analyze (rule-based or AI)
4. Create plan in `Plans/`
5. Update Dashboard

**Check results:**
```bash
# Plan file created
dir vault\Plans\

# View the plan
type vault\Plans\PLAN_test_invoice*.md
```

---

## 🧪 Test Scenarios

### Test 1: Invoice Processing

**Create file:**
```bash
echo Invoice #001 - Amount $500 - Due Jan 31 > vault\Inbox\invoice_001.txt
```

**Expected Plan:**
- Detects "invoice" keyword
- Categorizes as billing document
- Suggests accounting actions
- Flags for approval (payment over $100)

### Test 2: Email Task

**Create file:**
```bash
echo Email from client - Urgent - Need proposal by Friday > vault\Inbox\email_urgent.txt
```

**Expected Plan:**
- Detects "email" and "urgent"
- Marks as high priority
- Suggests email MCP for response
- Creates deadline reminder

### Test 3: General Document

**Create file:**
```bash
echo Meeting notes - Project Alpha discussion > vault\Inbox\meeting_notes.txt
```

**Expected Plan:**
- Categorizes as general document
- Suggests filing/archiving
- No approval required

---

## 📊 Understanding the Output

### Action File (Needs_Action/)

```markdown
---
type: file_drop
original_name: test_invoice.txt
file_type: Text File
size: 44
status: pending
---

## File Dropped for Processing

**Original Name:** test_invoice.txt
**File Type:** Text File
**Size:** 44.0 B

## Suggested Actions
- [ ] Analyze file content
- [ ] Categorize and file appropriately
```

### Plan File (Plans/)

**Rule-Based Mode:**
```markdown
---
analysis_method: rule_based
---

## AI Analysis

### Analysis
**Type:** Invoice/Billing document detected
**Action:** Review and process for accounting

### Action Plan
- [ ] Review file content
- [ ] Categorize document type
- [ ] Determine required action
- [ ] Execute or request approval
```

**AI Mode (with Ollama):**
```markdown
---
analysis_method: qwen_cli
---

## AI Analysis

### Analysis
This is an invoice for $500 that needs to be processed.
The invoice is from Client ABC and is due on January 31.

Key details:
- Amount: $500
- Client: Client ABC
- Due: January 31

### Action Plan
- [ ] Verify invoice details
- [ ] Check budget availability
- [ ] Schedule payment
- [ ] Log to accounting system
- [ ] Send confirmation to client

### Approval Required
Yes - Payment over $100 requires human approval
```

### Dashboard Update

```markdown
## 🤖 Qwen CLI Orchestrator Status
*Last updated: 2026-03-17 06:30:00*
*Mode: Rule-Based (Install ollama for AI)*

### Current Queue
- Needs Action: 0
- In Progress: 1
- Plans: 1
- Done: 0
```

---

## 🎯 AI vs Rule-Based Mode

### How to Check Which Mode You're In

Run the orchestrator and look for:

**AI Mode:**
```
Qwen CLI available: True
Qwen command: ollama qwen2.5-coder:7b
```

**Rule-Based Mode:**
```
Qwen CLI available: False
Running in RULE-BASED mode
```

### Comparison

| Feature | Rule-Based | AI (Ollama) |
|---------|-----------|-------------|
| Setup | None | Install Ollama |
| Speed | Instant | 5-30 seconds |
| Analysis | Basic keywords | Contextual understanding |
| Plan Detail | Generic | Specific & actionable |
| Privacy | 100% local | 100% local |
| Cost | Free | Free |

**Recommendation:** Start with rule-based to test, then add Ollama for better analysis.

---

## 🛠️ Installing Ollama for AI Mode (Optional)

### Step 1: Download Ollama

**Windows:**
1. https://ollama.com/download
2. Download & run installer

**Mac:**
```bash
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

### Step 2: Pull Qwen Model

```bash
ollama pull qwen2.5-coder:7b
```

Wait for 4GB download to complete.

### Step 3: Test

```bash
ollama run qwen2.5-coder:7b "Hello"
```

### Step 4: Restart Orchestrator

```bash
python src/orchestration/qwen_cli_orchestrator.py
```

Now you should see:
```
Qwen CLI available: True
```

---

## 📝 Checklist for Hackathon Submission

```
Bronze Tier Testing:
□ File watcher detects new files
□ Action files created in Needs_Action/
□ Orchestrator processes files
□ Plan files created in Plans/
□ Dashboard.md updated
□ Audit logs in Logs/

Documentation:
□ README.md explains setup
□ docs/LOCAL_QWEN_SETUP.md for AI mode
□ docs/TESTING_GUIDE.md for manual testing
□ QWEN.md project configuration
□ AGENTS.md agent skills

Demo Video (5-10 min):
□ Show file watcher in action
□ Create test file
□ Show action file creation
□ Show plan generation
□ Explain rule-based vs AI mode
□ Show audit logs
□ Explain Silver/Gold/Gold upgrades

Submission:
□ GitHub repository
□ Demo video uploaded
□ Form submitted: https://forms.gle/JR9T1SJq5rmQyGkGA
□ Tier: BRONZE
```

---

## 🐛 Troubleshooting

### "Watcher exits immediately"

**Fix:**
```bash
pip install watchdog
```

### "No action file created"

**Check:**
1. File dropped in `vault/Inbox/` (not `Needs_Action/`)
2. Watcher terminal shows no errors
3. File has supported extension (.txt, .md, etc.)

### "Orchestrator crashes"

**Fix:**
```bash
pip install python-dotenv
```

### "Plan file not created"

**Check:**
1. Orchestrator is running
2. Any error messages in terminal?
3. Check logs: `type vault\Logs\*.jsonl`

### "Ollama not found"

**Fix:**
1. Install Ollama from https://ollama.com/
2. Restart terminal
3. Test: `ollama --version`

---

## 📚 Next Steps

### After Bronze Tier Works

1. **Test all scenarios** (invoice, email, document)
2. **Record demo video** showing the workflow
3. **Submit to hackathon**

### Upgrade to Silver Tier

1. **Gmail Watcher** - Monitor emails automatically
2. **Email MCP** - Send email drafts
3. **Approval Workflow** - Human-in-the-loop

### Upgrade to Gold Tier

1. **Odoo MCP** - Accounting integration
2. **Social MCP** - Auto-post to social media
3. **CEO Briefings** - Weekly reports

---

## 💡 Pro Tips

1. **Start with rule-based** - Get Bronze working first
2. **Add Ollama later** - Upgrade to AI when ready
3. **Check logs often** - `vault/Logs/` has all details
4. **Use test scripts** - `test_qwen_cli.bat` for quick testing
5. **Document everything** - Screenshots for demo video

---

## 📞 Getting Help

- **Logs:** `vault/Logs/YYYY-MM-DD.jsonl`
- **Docs:** `docs/LOCAL_QWEN_SETUP.md`
- **Wednesday Meetings:** 10 PM PKT Zoom call
- **Demo:** Run `test_qwen_cli.bat`

---

**Ready to test? Run this command:**

```bash
test_qwen_cli.bat
```

**Your AI Employee is waiting! 🤖**
