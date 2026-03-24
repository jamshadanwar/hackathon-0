# 🧪 Bronze Tier Testing Guide

## Quick Test (5 Minutes)

This guide shows you how to test the Bronze Tier with **Qwen Code** as the orchestrator.

---

## 📋 What You'll Test

1. ✅ File System Watcher - Detects new files
2. ✅ Action File Generation - Creates structured tasks
3. ✅ Qwen Code Analysis - AI analyzes and creates plans
4. ✅ Audit Logging - All actions are logged

---

## 🚀 Test 1: File Watcher (Already Working!)

You already tested this successfully! The watcher detected `test_document.txt` and created an action file.

**Result:** ✅ PASSED

---

## 🚀 Test 2: Manual Qwen Analysis

### Step 1: Open the Action File

```bash
# Navigate to Needs_Action folder
cd "D:\Agentic AI\AI Employee FTE\vault\Needs_Action"

# Open the file we created earlier
notepad FILE_test_document_20260317_060429.md
```

### Step 2: Copy the Content

Copy the entire content of the file.

### Step 3: Use Qwen Code

Go to Qwen Code (web interface or CLI):

**Option A: Web Interface (DashScope)**
1. Go to: https://dashscope.console.aliyun.com/
2. Open the playground/console
3. Paste this prompt:

```
You are an AI Employee assistant. Analyze this task and create an action plan.

## Task Details
File: FILE_test_document_20260317_060429.md
Type: file_drop
Priority: normal

## Content
---
type: file_drop
original_name: test_document.txt
file_type: Text File
extension: .txt
size: 44
size_human: 44.0 B
created: 2026-03-17T06:04:29.979787
modified: 2026-03-17T06:04:29.979787
status: pending
---

## File Dropped for Processing

**Original Name:** test_document.txt
**File Type:** Text File
**Size:** 44.0 B

**Original Location:** vault/Inbox/test_document.txt
**Processing Location:** vault/_Processing/test_document_20260317_060429.txt

## Content Summary
[AI to analyze file content and summarize]

## Suggested Actions
- [ ] Analyze file content
- [ ] Categorize and file appropriately
- [ ] Archive original if no longer needed

## Your Task
1. Analyze what needs to be done
2. Create a step-by-step action plan
3. Identify if human approval is needed
4. Suggest next actions

## Output Format
Provide your response in this format:

### Analysis
[Your understanding]

### Action Plan
- [ ] Step 1
- [ ] Step 2

### Approval Required
[Yes/No]

### Next Actions
[What to do next]
```

**Option B: Using Qwen CLI (if available)**
```bash
qwen --prompt "Analyze this task: [paste content]"
```

### Step 4: Save Qwen's Response

Copy Qwen's response and save it as a plan file:

```bash
# Create plan file
notepad "vault/Plans/PLAN_test_document_analysis.md"
```

Paste Qwen's response.

**Result:** ✅ You've manually used Qwen as the orchestrator!

---

## 🚀 Test 3: Automated Qwen Orchestrator (Optional)

If you have DashScope API access:

### Step 1: Get DashScope API Key

1. Go to: https://dashscope.console.aliyun.com/
2. Sign in / Create account
3. Get your API key
4. Add to `.env`:

```bash
DASHSCOPE_API_KEY=your_api_key_here
```

### Step 2: Install DashScope

```bash
pip install dashscope
```

### Step 3: Run Qwen Orchestrator

```bash
cd "D:\Agentic AI\AI Employee FTE"
python src/orchestration/qwen_orchestrator.py
```

### Step 4: Drop Another Test File

In another terminal:
```bash
echo "Test invoice - Amount $100" > "vault/Inbox/invoice_002.txt"
```

### Step 5: Watch the Magic

The Qwen Orchestrator will:
1. Detect the file in `Needs_Action/`
2. Call Qwen API to analyze it
3. Create a plan file in `Plans/`
4. Update the Dashboard

**Result:** ✅ Fully automated Qwen-powered AI Employee!

---

## 📊 Test Results Checklist

```
Test 1: File Watcher
□ Watcher started successfully
□ Detected test file
□ Created action file in Needs_Action/
□ Copied file to _Processing/
□ Logged action to Logs/

Test 2: Manual Qwen Analysis
□ Opened action file
□ Copied content to Qwen
□ Received analysis from Qwen
□ Saved plan file in Plans/

Test 3: Automated Qwen Orchestrator (Optional)
□ Set DASHSCOPE_API_KEY in .env
□ Installed dashscope package
□ Ran qwen_orchestrator.py
□ Dropped test file
□ Plan automatically created
□ Dashboard updated
```

---

## 🎯 What This Proves

✅ **Perception Layer**: File watcher detects new inputs  
✅ **Memory Layer**: Obsidian vault stores all state  
✅ **Reasoning Layer**: Qwen Code analyzes and plans  
✅ **Action Layer**: (Ready for MCP servers in Silver tier)  
✅ **Audit Layer**: All actions logged for accountability  

---

## 🔄 Complete Workflow Example

### Real-World Scenario: Invoice Processing

1. **Email arrives** with invoice attachment
   - Gmail Watcher detects it (Silver tier)
   - Creates action file in `Needs_Action/`

2. **Qwen Orchestrator processes it**
   - Reads the action file
   - Analyzes: "This is an invoice for $500"
   - Creates plan: "1. Review invoice, 2. Approve payment, 3. Log to accounting"

3. **Human approves**
   - Review plan in `Plans/`
   - Move approval request to `Approved/`

4. **MCP Server executes** (Silver/Gold tier)
   - Email MCP sends reply
   - Odoo MCP logs to accounting
   - File moved to `Done/`

---

## 🐛 Troubleshooting

### "Watcher not detecting files"
- Make sure watcher is running in a terminal
- Check that file is dropped in `vault/Inbox/` (not `Needs_Action/`)
- Verify watchdog is installed: `pip install watchdog`

### "Qwen API error"
- Check API key in `.env`
- Verify dashscope installed: `pip install dashscope`
- Check API quota at DashScope console

### "File already processed"
- The watcher tracks processed files to avoid duplicates
- Use a new filename each time for testing

---

## 📝 Next Steps

After Bronze Tier testing:

1. **Silver Tier**: Add Gmail Watcher + Email MCP
2. **Gold Tier**: Add Odoo + Social Media
3. **Platinum Tier**: Deploy to cloud 24/7

---

## 🎬 Demo Script for Hackathon

**Introduction (30 seconds)**
> "This is my Personal AI Employee - a Bronze Tier implementation that autonomously monitors files and uses Qwen Code for reasoning."

**Demo Part 1: File Watcher (1 minute)**
> "Watch as I drop a file in the Inbox folder... The File Watcher immediately detects it and creates an action file in Needs_Action."

**Demo Part 2: Qwen Analysis (1 minute)**
> "Now I'll use Qwen Code to analyze this task... Qwen creates an action plan with specific steps."

**Demo Part 3: Audit Trail (30 seconds)**
> "Every action is logged in the Logs folder for complete accountability."

**Conclusion (30 seconds)**
> "This Bronze Tier foundation supports Silver, Gold, and Platinum tier upgrades for Gmail, WhatsApp, Odoo, and social media automation."

---

*For more details, see README.md and QWEN.md*
