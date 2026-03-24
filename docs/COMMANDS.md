# 🚀 Exact Commands to Run Personal AI Employee

## Quick Start (Copy-Paste These Commands)

---

## ✅ Method 1: One-Click Test (Easiest)

```bash
cd "D:\Agentic AI\AI Employee FTE"
test_complete.bat
```

This runs everything automatically!

**What it does:**
- Starts File Watcher
- Starts Qwen Orchestrator  
- Creates test file
- Shows results
- Takes 40 seconds

---

## ✅ Method 2: Manual (3 Terminals)

### Terminal 1: File Watcher

```bash
cd "D:\Agentic AI\AI Employee FTE"
python src/watchers/filesystem_watcher.py
```

**Keep this open!** It watches for new files.

---

### Terminal 2: Qwen Orchestrator

```bash
cd "D:\Agentic AI\AI Employee FTE"
python src/orchestration/qwen_cli_orchestrator.py
```

**Keep this open!** It processes files every 30 seconds.

---

### Terminal 3: Drop Test File

```bash
cd "D:\Agentic AI\AI Employee FTE"
echo Invoice #123 - Amount $500 > vault\Inbox\test.txt
```

**Watch the magic happen!**

---

## 📊 What You'll See

### Terminal 1 (File Watcher):
```
File created: vault\Inbox\test.txt
Copied file to processing: vault\_Processing\test_...txt
Created action file: vault\Needs_Action\FILE_test_...md
```

### Terminal 2 (Orchestrator):
```
Found 1 items in Needs_Action
Processing: FILE_test_...md
Moved FILE_test_...md to In_Progress
Calling Ollama for analysis...
Created plan file: vault\Plans\PLAN_FILE_test_...md
Dashboard updated
```

---

## 📁 Check Results

```bash
# View action file
type vault\Needs_Action\FILE_test_*.md

# View plan file (AI analysis)
type vault\Plans\PLAN_FILE_test_*.md

# View audit log
type vault\Logs\*.jsonl

# View dashboard
type vault\Dashboard.md
```

---

## 🛑 Stop Processes

**Close the terminal windows** or press `Ctrl+C` in each.

---

## 🎯 Complete Workflow

```
1. Run Terminal 1: File Watcher
   ↓
2. Run Terminal 2: Qwen Orchestrator  
   ↓
3. Run Terminal 3: Drop test file
   ↓
4. Watch Terminal 1: File detected!
   ↓
5. Wait 30 seconds
   ↓
6. Watch Terminal 2: AI processing!
   ↓
7. Check vault/Plans/: Plan created!
```

---

## 🐛 Troubleshooting

### "No plan file created"

**Wait longer** - Orchestrator checks every 30 seconds.

### "File not detected"

**Check File Watcher terminal** - Should show "File created: ..."

### "Ollama not responding"

**Test Ollama:**
```bash
ollama run qwen2.5-coder:7b "Hello"
```

### "Module not found"

**Install dependencies:**
```bash
pip install pyyaml watchdog python-dotenv
```

---

## 📋 Checklist

```
□ Terminal 1: File Watcher running
□ Terminal 2: Orchestrator running
□ Terminal 3: Test file created
□ vault/In_Progress/: Has action file
□ vault/Plans/: Has AI-generated plan
□ vault/Logs/: Has audit entries
□ Dashboard.md: Updated with status
```

---

## 🎬 For Demo Video

**Record this sequence:**

1. Show Terminal 1 running (File Watcher)
2. Show Terminal 2 running (Orchestrator)
3. Create test file
4. Show File Watcher detecting it
5. Wait 30 seconds
6. Show Orchestrator processing
7. Open plan file and show AI analysis
8. Show Dashboard update

**Total time: 2 minutes**

---

**That's it! Three commands, three terminals, full automation! 🚀**
