# 🚀 Quick Start Guide - Personal AI Employee

## 5-Minute Setup for Bronze Tier

### Step 1: Verify Prerequisites (2 minutes)

```bash
# Check Python version (need 3.13+)
python --version

# Check pip
pip --version
```

If Python is not installed, download from: https://www.python.org/downloads/

### Step 2: Install Dependencies (2 minutes)

```bash
# Navigate to project
cd "D:\Agentic AI\AI Employee FTE"

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Install base + watchers
pip install -r requirements/base.txt
pip install -r requirements/watchers.txt
```

### Step 3: Run Setup Script (1 minute)

```bash
# Copy environment file
copy .env.example .env

# Run setup
python scripts/setup_vault.py
```

### Step 4: Test File Watcher (30 seconds)

```bash
# Start file watcher (in one terminal)
python src/watchers/filesystem_watcher.py

# In another terminal or file explorer:
# Drop a test file in: vault/Inbox/test.txt
```

You should see the watcher detect the file and create an action file in `vault/Needs_Action/`.

### Step 5: Start Claude Code (Optional)

```bash
# Navigate to vault
cd vault

# Start Claude Code
claude

# Ask Claude to:
"Check the Needs_Action folder and process any pending items"
```

---

## What's Next?

### Bronze Tier Complete ✓

You now have:
- ✅ Working vault structure
- ✅ File system watcher monitoring Inbox
- ✅ Action file generation
- ✅ Claude Code integration ready

### Upgrade to Silver Tier

To add Gmail monitoring and email capabilities:

1. **Set up Gmail API** (15 minutes):
   - Go to https://console.cloud.google.com/
   - Create project → Enable Gmail API
   - Create OAuth credentials
   - Download credentials.json
   - Set in .env: `GMAIL_CREDENTIALS_PATH=D:/path/to/credentials.json`

2. **Authenticate Gmail**:
   ```bash
   python src/watchers/gmail_watcher.py --auth
   ```

3. **Install MCP dependencies**:
   ```bash
   pip install -r requirements/mcp.txt
   ```

4. **Test Email MCP**:
   ```bash
   fastmcp run src/mcp_servers/email_mcp.py
   ```

---

## Common Issues

### "Module not found" error
```bash
# Make sure virtual environment is activated
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Reinstall dependencies
pip install -r requirements/base.txt
pip install -r requirements/watchers.txt
```

### "Gmail credentials not found"
```bash
# Check .env file exists
ls .env  # Should show the file

# Verify GMAIL_CREDENTIALS_PATH points to correct location
# Path should be absolute, e.g., D:/path/to/credentials.json
```

### Watcher exits immediately
```bash
# Check logs in vault/Logs/
# Run with verbose output:
python src/watchers/filesystem_watcher.py
```

---

## Daily Usage Workflow

### Morning
1. Open Obsidian vault → Check `Dashboard.md`
2. Review `Needs_Action/` folder
3. Process any pending items

### Throughout Day
1. Drop files in `vault/Inbox/` for AI to process
2. Emails automatically create action items (if Gmail watcher running)
3. Check `Pending_Approval/` for items needing your decision

### Evening
1. Review `Done/` folder for completed tasks
2. Check `Logs/` for activity summary
3. Approve/reject pending items

---

## Commands Reference

### Watchers
```bash
# Gmail watcher
python src/watchers/gmail_watcher.py

# File watcher
python src/watchers/filesystem_watcher.py

# With PM2 (24/7)
pm2 start src/watchers/gmail_watcher.py --interpreter python --name gmail
pm2 start src/watchers/filesystem_watcher.py --interpreter python --name files
pm2 save
```

### MCP Servers
```bash
# Email MCP
fastmcp run src/mcp_servers/email_mcp.py

# Run in background
pm2 start "fastmcp run src/mcp_servers/email_mcp.py" --name email_mcp
```

### Orchestrator
```bash
# Main orchestrator
python src/orchestration/orchestrator.py

# With PM2
pm2 start src/orchestration/orchestrator.py --interpreter python --name orchestrator
```

### Security
```bash
# Run security scan
python src/utils/security.py

# Check audit logs
cat vault/Logs/audit_YYYY-MM-DD.jsonl
```

---

## Getting Help

- **Documentation:** See `README.md`, `QWEN.md`, `AGENTS.md`
- **Vault Templates:** Check `vault/Dashboard.md`, `vault/Company_Handbook.md`
- **Wednesday Meetings:** Join Zoom call for live help
- **GitHub Issues:** Report bugs and request features

---

*For detailed setup instructions, see [README.md](./README.md)*  
*For complete configuration, see [QWEN.md](./QWEN.md)*
