# 🤖 Local Qwen CLI Setup (No API Key Required)

## Complete Guide for Offline AI Analysis

This guide shows you how to set up **Qwen Code CLI** locally for fully automated AI analysis without any API keys or internet connection.

---

## 🎯 What You'll Get

✅ **Fully Local AI** - Runs on your machine, no API calls  
✅ **No API Keys** - Free, unlimited usage  
✅ **Automatic Analysis** - AI analyzes tasks automatically  
✅ **Privacy First** - All data stays on your machine  

---

## 📋 Options

### Option 1: Ollama (Recommended - Easiest)

**Best for:** Windows/Mac/Linux users who want easy setup

**Pros:**
- One-click installer
- Automatic model management
- Fast and optimized
- Active community

**Cons:**
- Requires downloading Ollama (300MB)

---

### Option 2: LM Studio (Alternative)

**Best for:** Users who want GUI interface

**Pros:**
- Beautiful GUI
- Easy model browsing
- Built-in chat interface

**Cons:**
- Larger download (1GB+)
- More resource intensive

---

### Option 3: Rule-Based (No Installation)

**Best for:** Testing without AI, or systems that can't install software

**Pros:**
- No installation required
- Works immediately
- Still provides basic automation

**Cons:**
- Not AI-powered (uses simple rules)
- Less intelligent analysis

---

## 🚀 Setup Instructions

### Option 1: Ollama Setup (10 Minutes)

#### Step 1: Download Ollama

**Windows:**
1. Go to: https://ollama.com/download
2. Click "Download for Windows"
3. Run installer (OllamaSetup.exe)
4. Click "Install"

**Mac:**
```bash
brew install ollama
```

**Linux:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
```

#### Step 2: Verify Installation

Open Command Prompt or Terminal:

```bash
ollama --version
```

You should see: `ollama version 0.x.x`

#### Step 3: Download Qwen Model

```bash
ollama pull qwen2.5-coder:7b
```

This downloads a 4GB model. Wait for completion.

**Alternative models:**
- Smaller (faster, less accurate): `ollama pull qwen2.5-coder:1.5b`
- Larger (slower, more accurate): `ollama pull qwen2.5-coder:14b`
- General purpose: `ollama pull qwen2.5:7b`

#### Step 4: Test Qwen Model

```bash
ollama run qwen2.5-coder:7b "Hello, how are you?"
```

You should get a response from Qwen.

#### Step 5: Configure Personal AI Employee

Edit `.env` file:

```bash
QWEN_COMMAND=ollama
QWEN_MODEL=qwen2.5-coder:7b
```

#### Step 6: Run Orchestrator

```bash
python src/orchestration/qwen_cli_orchestrator.py
```

**Success!** You now have fully local AI analysis! 🎉

---

### Option 2: LM Studio Setup (15 Minutes)

#### Step 1: Download LM Studio

1. Go to: https://lmstudio.ai/
2. Download for your OS
3. Install and launch

#### Step 2: Download Qwen Model

1. Click "Discover" tab
2. Search for "Qwen2.5-Coder"
3. Choose 7B model (recommended)
4. Click "Download"

#### Step 3: Start Local Server

1. Go to "Local Server" tab
2. Select downloaded model
3. Click "Start Server"
4. Note the port (default: 1234)

#### Step 4: Configure Orchestrator

The orchestrator will use HTTP API instead of CLI. (Future feature - currently use Ollama)

---

### Option 3: Rule-Based (No Setup)

#### Just Run the Orchestrator

```bash
python src/orchestration/qwen_cli_orchestrator.py
```

If no Qwen CLI is detected, it automatically uses **rule-based analysis**.

**What is Rule-Based Analysis?**

Instead of AI, it uses simple keyword matching:

```
IF content contains "invoice" → Categorize as billing
IF content contains "urgent" → Mark as high priority
IF content contains "email" → Suggest email MCP
```

**Not as smart as AI, but still useful for basic automation!**

---

## 🧪 Testing Your Setup

### Test 1: Quick Test

```bash
# Run the test script
test_qwen_cli.bat
```

This will:
1. Start orchestrator
2. Create test invoice file
3. Wait for processing
4. Show the generated plan

### Test 2: Manual Test

**Terminal 1:**
```bash
python src/orchestration/qwen_cli_orchestrator.py
```

**Terminal 2:**
```bash
echo Test invoice - Amount $100 > vault\Inbox\manual_test.txt
```

**Watch what happens:**
1. File detected in Inbox
2. Action file created in Needs_Action
3. Moved to In_Progress
4. **Plan created in Plans/** ← This is where AI analysis happens!
5. Dashboard updated

### Test 3: Check if AI is Working

Open the plan file in `vault/Plans/`:

**If AI is working**, you'll see:
```markdown
## AI Analysis

### Analysis
This is an invoice for $100 that needs processing...

### Action Plan
- [ ] Review invoice details
- [ ] Verify amount and client
- [ ] Process for payment
...
```

**If using rule-based**, you'll see:
```markdown
## AI Analysis

### Analysis
**Type:** Invoice/Billing document detected
**Action:** Review and process for accounting

*Note: This is a rule-based analysis. Install ollama for AI-powered analysis.*
```

---

## 🔧 Troubleshooting

### "ollama: command not found"

**Solution:**
1. Make sure Ollama is installed
2. Restart your terminal
3. Check PATH: `ollama --version`

### "model not found"

**Solution:**
```bash
ollama pull qwen2.5-coder:7b
```

### "orchestrator crashes immediately"

**Solution:**
1. Check Python version: `python --version` (need 3.11+)
2. Install dependencies: `pip install pyyaml watchdog python-dotenv`
3. Check .env file exists

### "plan file not created"

**Check:**
1. Is orchestrator running? (check terminal)
2. Any error messages in orchestrator terminal?
3. Check logs: `vault/Logs/YYYY-MM-DD.jsonl`

### "AI analysis is very slow"

**Solutions:**
1. Use smaller model: `ollama pull qwen2.5-coder:1.5b`
2. Close other applications (free up RAM)
3. Increase check interval in .env: `ORCHESTRATOR_CHECK_INTERVAL=60`

---

## 📊 Performance Comparison

| Model | Size | Speed | Accuracy | RAM Usage |
|-------|------|-------|----------|-----------|
| **Rule-Based** | 0MB | Instant | Basic | 50MB |
| **Qwen 1.5B** | 1GB | Fast | Good | 2GB |
| **Qwen 7B** | 4GB | Medium | Better | 8GB |
| **Qwen 14B** | 8GB | Slow | Best | 16GB |

**Recommendation:** Start with **Qwen 7B** for best balance.

---

## 🎯 What Each Mode Can Do

### Rule-Based Mode (No AI)

✅ Detect file type (invoice, email, document)  
✅ Extract basic metadata  
✅ Suggest generic actions  
✅ Keyword-based priority  

❌ Can't understand context  
❌ Can't create detailed plans  
❌ Can't handle complex tasks  

### AI Mode (With Ollama)

✅ Everything in Rule-Based, PLUS:  
✅ Understand context and intent  
✅ Create detailed action plans  
✅ Handle complex multi-step tasks  
✅ Learn from patterns  
✅ Provide intelligent suggestions  

---

## 📝 Example: Invoice Processing

### Rule-Based Analysis

```markdown
### Analysis
**Type:** Invoice/Billing document detected
**Action:** Review and process for accounting

### Action Plan
- [ ] Review file content
- [ ] Categorize document type
- [ ] Determine required action
```

### AI Analysis (With Ollama)

```markdown
### Analysis
This is an invoice from Test Client Company for $500.00, 
due on January 31, 2026. The invoice is for AI Employee 
Development Services.

Key details:
- Client: Test Client Company
- Amount: $500.00
- Due: January 31, 2026 (14 days from now)
- Service: AI Employee Development

### Action Plan
- [ ] Verify invoice details match purchase order
- [ ] Check if service was delivered satisfactorily
- [ ] Confirm budget availability ($500)
- [ ] Schedule payment for January 30, 2026
- [ ] Log to accounting system (Odoo)
- [ ] File invoice in Accounting/2026/01/

### Approval Required
Yes - Payment over $100 requires human approval

### Recommended Tools
- Odoo MCP for accounting entry
- Email MCP to send confirmation to client
```

**See the difference?** AI provides much more intelligent analysis! 🚀

---

## 🎓 Advanced Configuration

### Change Model

Edit `.env`:
```bash
# For faster analysis (less accurate)
QWEN_MODEL=qwen2.5-coder:1.5b

# For better analysis (slower)
QWEN_MODEL=qwen2.5-coder:14b
```

### Change Check Interval

```bash
# Check every 60 seconds instead of 30
ORCHESTRATOR_CHECK_INTERVAL=60
```

### Custom Prompt

Edit `qwen_cli_orchestrator.py`, find `_build_prompt()` method and customize the prompt.

---

## 📚 Resources

- **Ollama Docs:** https://ollama.ai/
- **Qwen Models:** https://ollama.ai/library/qwen2.5-coder
- **LM Studio:** https://lmstudio.ai/
- **Personal AI Employee:** See README.md

---

## ✅ Quick Reference

```bash
# Install Ollama (Windows/Mac/Linux)
# Download from: https://ollama.com/

# Pull Qwen model
ollama pull qwen2.5-coder:7b

# Test model
ollama run qwen2.5-coder:7b "Hello"

# Run orchestrator
python src/orchestration/qwen_cli_orchestrator.py

# Run test
test_qwen_cli.bat

# Check logs
type vault\Logs\*.jsonl
```

---

**Ready to go fully local? Let's do this! 🚀**

*No API keys. No internet required. Complete privacy.*
