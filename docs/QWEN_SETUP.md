# 🤖 Personal AI Employee with Qwen Code

## Complete Setup & Testing Guide (Bronze Tier)

This guide helps you set up and test the **Bronze Tier** of Personal AI Employee using **Qwen Code** as the orchestrator instead of Claude Code.

---

## 📋 Table of Contents

1. [How It Works](#how-it-works)
2. [Architecture Overview](#architecture-overview)
3. [Quick Setup (5 Minutes)](#quick-setup-5-minutes)
4. [Testing Guide](#testing-guide)
5. [Using Qwen Code](#using-qwen-code)
6. [Troubleshooting](#troubleshooting)
7. [Next Steps](#next-steps)

---

## How It Works

### The Basic Concept

Your Personal AI Employee works like a human employee:

1. **Eyes & Ears (Watchers)**: Python scripts that monitor Gmail, WhatsApp, and folders
2. **Brain (Qwen Code)**: AI that analyzes tasks and creates plans
3. **Hands (MCP Servers)**: Scripts that execute approved actions
4. **Memory (Obsidian Vault)**: Markdown files storing all state and history

### Simple Example: Invoice Processing

```
1. Email arrives with invoice
   ↓
2. Gmail Watcher detects it → Creates task file
   ↓
3. Qwen Code reads task → Creates action plan
   ↓
4. You review plan → Approve payment
   ↓
5. Email MCP sends reply → Odoo MCP logs transaction
   ↓
6. Task moved to Done/ → Logged for audit
```

---

## Architecture Overview

```
┌────────────────────────────────────────────────────────────┐
│  WATCHERS (Python Scripts)                                 │
│  • gmail_watcher.py - Monitors emails                      │
│  • filesystem_watcher.py - Monitors folders               │
│  • whatsapp_watcher.py - Monitors messages                │
│                                                             │
│  When they detect something → Create .md file             │
└────────────────────┬───────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────────────┐
│  QWEN CODE ORCHESTRATOR (The Brain)                        │
│  • qwen_orchestrator.py                                    │
│  • Reads files from Needs_Action/                         │
│  • Calls Qwen API to analyze tasks                        │
│  • Creates plans in Plans/                                │
└────────────────────┬───────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────────────┐
│  HUMAN-IN-THE-LOOP (You)                                   │
│  • Review plans in Plans/                                 │
│  • Approve/reject in Pending_Approval/                    │
└────────────────────┬───────────────────────────────────────┘
                     │
                     ▼
┌────────────────────────────────────────────────────────────┐
│  MCP SERVERS (Action Scripts)                              │
│  • email_mcp.py - Sends emails                             │
│  • browser_mcp.py - Automates web tasks                   │
│  • odoo_mcp.py - Updates accounting                        │
│                                                             │
│  Execute approved actions → Move to Done/                 │
└────────────────────────────────────────────────────────────┘
```

---

## Quick Setup (5 Minutes)

### Step 1: Install Python Dependencies

Open Command Prompt or PowerShell:

```bash
cd "D:\Agentic AI\AI Employee FTE"

# Create virtual environment (if not already done)
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install required packages
pip install pyyaml watchdog python-dotenv
```

### Step 2: Configure Environment

```bash
# Copy environment template
copy .env.example .env

# Edit .env file (use Notepad or any editor)
notepad .env
```

In `.env`, set your **DashScope API Key**:

```bash
DASHSCOPE_API_KEY=sk-your-actual-api-key-here
QWEN_MODEL=qwen-max
VAULT_PATH=D:/Agentic AI/AI Employee FTE/vault
```

**Get API Key:**
1. Go to https://dashscope.console.aliyun.com/
2. Sign in or create account
3. Copy your API key
4. Paste in `.env`

### Step 3: Install Qwen SDK (Optional for API mode)

```bash
pip install dashscope
```

### Step 4: Run the Quick Test

**Option A: Automated Test Script**
```bash
test_bronze.bat
```

**Option B: Manual Test**

Terminal 1 - Start File Watcher:
```bash
python src/watchers/filesystem_watcher.py
```

Terminal 2 - Create test file:
```bash
echo Test invoice - Amount $100 > vault\Inbox\test.txt
```

Watch the magic happen! ✨

---

## Testing Guide

### Test 1: File Watcher ✅

**What it tests**: File system monitoring

**Steps**:
1. Start watcher: `python src/watchers/filesystem_watcher.py`
2. Drop file: `echo test > vault\Inbox\test.txt`
3. Check `vault\Needs_Action/` for new action file

**Expected Result**: 
- File copied to `vault/_Processing/`
- Action file created in `vault\Needs_Action/`
- Log entry in `vault/Logs/`

### Test 2: Manual Qwen Analysis ✅

**What it tests**: AI reasoning with Qwen

**Steps**:
1. Open action file from `Needs_Action/`
2. Copy content
3. Go to https://dashscope.console.aliyun.com/
4. Paste content and ask: "Analyze this task and create an action plan"
5. Copy Qwen's response
6. Save as plan file in `vault/Plans/`

**Expected Result**: 
- Qwen provides structured analysis
- Plan file created with action steps

### Test 3: Automated Qwen Orchestrator ✅

**What it tests**: Full automation

**Prerequisites**:
- `DASHSCOPE_API_KEY` set in `.env`
- `pip install dashscope`

**Steps**:
1. Run orchestrator: `python src/orchestration/qwen_orchestrator.py`
2. Drop test file: `echo test > vault\Inbox\test2.txt`
3. Wait 30 seconds
4. Check `vault/Plans/` for auto-created plan

**Expected Result**:
- File detected automatically
- Qwen API called for analysis
- Plan file created without manual intervention

---

## Using Qwen Code

### Option 1: Web Interface (No Setup Required)

**Best for**: Testing and manual analysis

1. Go to: https://dashscope.console.aliyun.com/
2. Open "Playground" or "Console"
3. Select model: **qwen-max**
4. Paste your task content
5. Use this prompt template:

```
You are an AI Employee assistant. Analyze this task:

[Paste action file content here]

Create an action plan with:
1. Analysis of what needs to be done
2. Step-by-step action plan
3. Whether human approval is needed
4. Recommended tools/MCP servers
```

### Option 2: API (Automated)

**Best for**: Full automation

**Setup**:
```bash
pip install dashscope
```

**Code Example** (already implemented in `qwen_orchestrator.py`):

```python
import dashscope
from dashscope import Generation

dashscope.api_key = "your-api-key"

response = Generation.call(
    model="qwen-max",
    messages=[
        {"role": "system", "content": "You are a helpful AI assistant."},
        {"role": "user", "content": "Analyze this task..."}
    ]
)

print(response.output.choices[0].message.content)
```

### Option 3: CLI (If Available)

**Best for**: Quick local testing

```bash
# If you have qwen-coder CLI installed
qwen --prompt "Analyze this task: [content]"
```

---

## Troubleshooting

### "Module not found" Error

```bash
# Make sure virtual environment is activated
venv\Scripts\activate

# Install missing packages
pip install pyyaml watchdog python-dotenv
```

### "Watcher not detecting files"

1. Check watcher is running (terminal should show "Starting File System Watcher")
2. Verify file dropped in correct folder: `vault/Inbox/` (not `Needs_Action/`)
3. Check file has `.txt` or supported extension

### "Qwen API error" or "DASHSCOPE_API_KEY not set"

1. Open `.env` file
2. Verify `DASHSCOPE_API_KEY=sk-...` is set correctly
3. Check API key at https://dashscope.console.aliyun.com/
4. Ensure dashscope installed: `pip install dashscope`

### "File already processed"

The watcher tracks processed files to avoid duplicates. Use a **new filename** each time for testing.

### Watcher Crashes Immediately

Check Python version:
```bash
python --version
```
Need Python 3.11 or higher.

---

## Next Steps

### Bronze Tier Complete ✓

You now have:
- ✅ File monitoring working
- ✅ Action file generation
- ✅ Qwen Code integration (manual or automated)
- ✅ Audit logging

### Upgrade to Silver Tier

Add these features:
1. **Gmail Watcher**: Monitor emails automatically
   - Set up Gmail API credentials
   - Run: `python src/watchers/gmail_watcher.py --auth`

2. **Email MCP**: Send email drafts
   - Install: `pip install google-api-python-client`
   - Run: `fastmcp run src/mcp_servers/email_mcp.py`

3. **Approval Workflow**: Human-in-the-loop
   - Review files in `Pending_Approval/`
   - Move to `Approved/` to execute

### Upgrade to Gold Tier

Add:
- Odoo accounting integration
- Social media posting
- Weekly CEO briefings
- Ralph Wiggum persistence loop

### Upgrade to Platinum Tier

Deploy to cloud for 24/7 operation:
- Oracle Cloud Free VM or AWS
- Multi-agent coordination
- Vault sync between cloud and local

---

## 📊 Complete Feature Matrix

| Feature | Bronze | Silver | Gold | Platinum |
|---------|--------|--------|------|----------|
| File Watcher | ✅ | ✅ | ✅ | ✅ |
| Gmail Watcher | ⬜ | ✅ | ✅ | ✅ |
| WhatsApp Watcher | ⬜ | ✅ | ✅ | ✅ |
| Qwen Orchestrator | ✅ | ✅ | ✅ | ✅ |
| Email MCP | ⬜ | ✅ | ✅ | ✅ |
| Odoo MCP | ⬜ | ⬜ | ✅ | ✅ |
| Social MCP | ⬜ | ⬜ | ✅ | ✅ |
| Cloud Deployment | ⬜ | ⬜ | ⬜ | ✅ |
| Multi-Agent | ⬜ | ⬜ | ⬜ | ✅ |

---

## 📚 Documentation Reference

| File | Purpose |
|------|---------|
| `README.md` | Main project documentation |
| `QWEN.md` | Project configuration |
| `AGENTS.md` | Agent skills specification |
| `docs/TESTING_GUIDE.md` | Detailed testing instructions |
| `docs/QUICKSTART.md` | 5-minute quick start |
| `vault/Dashboard.md` | Real-time status |
| `vault/Company_Handbook.md` | Rules and guidelines |

---

## 🎬 Hackathon Submission Checklist

```
Bronze Tier Submission:
□ GitHub repository with all code
□ README.md with setup instructions
□ Working File System Watcher
□ Qwen Code integration (manual or automated)
□ Demo video (5-10 minutes) showing:
  - File watcher detecting files
  - Action file creation
  - Qwen analysis (manual or automated)
  - Audit logs
□ Submit form: https://forms.gle/JR9T1SJq5rmQyGkGA
□ Tier declaration: BRONZE
```

---

## 💡 Tips for Success

1. **Start Simple**: Master Bronze tier before adding complexity
2. **Test Incrementally**: Test each component separately
3. **Use the Logs**: Check `vault/Logs/` for debugging
4. **Document Everything**: Record your setup process for the demo video
5. **Join Meetings**: Wednesday 10 PM PKT for help and ideas

---

## 📞 Getting Help

- **Documentation**: Check `docs/` folder
- **Wednesday Meetings**: Zoom call for live help
- **Logs**: Always check `vault/Logs/YYYY-MM-DD.jsonl` first
- **GitHub Issues**: Report bugs and ask questions

---

**Ready to build your AI Employee? Let's go! 🚀**

*For the original hackathon specification, see:*  
`Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md`
