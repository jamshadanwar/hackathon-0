# 🤖 Personal AI Employee

> **Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.**

A comprehensive autonomous AI employee system built with Claude Code, Obsidian, and Python. This project implements a **Digital FTE (Full-Time Equivalent)** that proactively manages your personal and business affairs 24/7.

[![Hackathon](https://img.shields.io/badge/Hackathon-Personal%20AI%20Employee-blue)](https://forms.gle/JR9T1SJq5rmQyGkGA)
[![Tier](https://img.shields.io/badge/Tier-Bronze%20%7C%20Silver%20%7C%20Gold%20%7C%20Platinum-orange)](./QWEN.md)
[![Python](https://img.shields.io/badge/Python-3.13+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Architecture](#-architecture)
- [Quick Start](#-quick-start)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [Tiers](#-tiers)
- [Documentation](#-documentation)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🎯 Overview

This is a **Personal AI Employee Hackathon 0** project from Panaversity. It transforms Claude Code from a chatbot into a proactive business partner that:

- **Monitors** your Gmail, WhatsApp, and file systems 24/7
- **Analyzes** incoming messages and tasks
- **Creates** action plans with your approval
- **Executes** tasks via MCP servers (email, social media, accounting)
- **Logs** everything for audit and accountability

### Key Concepts

| Concept | Description |
|---------|-------------|
| **Watchers** | Lightweight Python scripts that monitor external inputs (Gmail, WhatsApp, files) |
| **Vault** | Obsidian Markdown folder structure serving as memory and GUI |
| **MCP Servers** | Model Context Protocol servers for external actions (email, browser, Odoo) |
| **Orchestrator** | Master process coordinating watchers, Claude, and MCP servers |
| **HITL** | Human-In-The-Loop approval for sensitive actions |
| **Ralph Wiggum** | Persistence loop keeping Claude working until tasks complete |

---

## ✨ Features

### Bronze Tier (Foundation) - ✅ COMPLETE
- ✅ Obsidian vault with Dashboard and templates
- ✅ File System Watcher for drop folder monitoring
- ✅ Qwen CLI Orchestrator for AI reasoning (local, no API key)
- ✅ Basic folder structure (`/Inbox`, `/Needs_Action`, `/Done`)
- ✅ Agent Skills implementation
- ✅ Audit logging

**Test:** `test_complete.bat`

### Silver Tier (Functional Assistant) - ✅ COMPLETE
- ✅ All Bronze features plus:
- ✅ **Gmail Watcher** - Monitors Gmail 24/7 with OAuth2
- ✅ **WhatsApp Watcher** - Monitors WhatsApp Web with Playwright
- ✅ **Email MCP** - Send and draft emails via Gmail API
- ✅ **LinkedIn MCP** - Auto-post to LinkedIn for business
- ✅ **Approval Workflow** - Human-in-the-loop for sensitive actions
- ✅ **Task Scheduler** - Scheduled operations via cron/Task Scheduler

**Test:** `test_silver.bat`  
**Setup:** See `docs/SILVER_SETUP.md`

### Gold Tier (Autonomous Employee) - ✅ COMPLETE
- ✅ All Silver features plus:
- ✅ **Odoo 19 MCP** - Accounting integration (invoices, payments, reports)
- ✅ **Browser MCP** - Web automation (payments, forms, screenshots)
- ✅ **CEO Briefing Generator** - Weekly executive reports
- ✅ **Ralph Wiggum Loop** - Autonomous task persistence
- ✅ **Security Scanner** - Credential leak detection
- ✅ **Retry Handler** - Exponential backoff for reliability

**Test:** `test_gold_tier.bat`
**Setup:** See `docs/GOLD_TIER.md`

### Platinum Tier (Always-On Cloud + Local) - 🟡 Coming Soon
- ⬜ All Gold features plus:
- ⬜ Cloud VM deployment (24/7 operation)
- ⬜ Work-Zone Specialization (Cloud vs Local)
- ⬜ Multi-agent coordination via synced vault
- ⬜ A2A (Agent-to-Agent) communication upgrade
- ⬜ Social Media MCP (Facebook, Instagram, Twitter/X)

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    PERSONAL AI EMPLOYEE                     │
├─────────────────────────────────────────────────────────────┤
│  Perception Layer  →  Reasoning Layer  →  Action Layer      │
│     (Watchers)         (Claude Code)       (MCP Servers)    │
├─────────────────────────────────────────────────────────────┤
│              Obsidian Vault (Local Memory/GUI)              │
│         /Inbox, /Needs_Action, /Plans, /Done, /Logs         │
├─────────────────────────────────────────────────────────────┤
│            Orchestration (Orchestrator.py + Watchdog)       │
└─────────────────────────────────────────────────────────────┘
```

### Component Flow

1. **Watcher** detects new Gmail message → creates file in `/Needs_Action/`
2. **Orchestrator** triggers **Claude Code** to process the file
3. **Claude** reads file, creates plan in `/Plans/`, requests approval
4. **Human** reviews and moves file to `/Approved/`
5. **MCP Server** executes the action (sends email, posts social, etc.)
6. **Logger** records action in `/Logs/YYYY-MM-DD.jsonl`
7. File moved to `/Done/`, **Dashboard.md** updated

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11 or higher
- Node.js v24+ LTS (for some MCP servers)
- Obsidian v1.10.6+ (free)
- **Qwen Code CLI** (optional, for AI analysis - see below)

### 5-Minute Setup

```bash
# 1. Clone or navigate to project
cd "D:\Agentic AI\AI Employee FTE"

# 2. Copy environment template
copy .env.example .env

# 3. Edit .env with your settings
#    - Set VAULT_PATH (already set by default)
#    - Qwen CLI settings (already configured for local mode)

# 4. Install dependencies
pip install -r requirements/base.txt
pip install -r requirements/watchers.txt

# 5. Run setup script
python scripts/setup_vault.py

# 6. Test file watcher
python src/watchers/filesystem_watcher.py

# 7. Drop a test file in vault/Inbox/ and watch it get processed!
```

### Quick Test (One Command)

**Recommended - Runs everything automatically:**

```bash
test_complete.bat
```

This runs a complete test showing:
- File watcher detecting files
- Orchestrator analyzing tasks
- Plan generation (AI-powered with Ollama)
- Dashboard updates

**Takes 40 seconds end-to-end!**

---

### Manual Test (3 Terminals)

For more control, run each component separately:

**Terminal 1 - File Watcher:**
```bash
python src/watchers/filesystem_watcher.py
```

**Terminal 2 - Orchestrator:**
```bash
python src/orchestration/qwen_cli_orchestrator.py
```

**Terminal 3 - Create test file:**
```bash
echo Invoice #123 - $500 > vault\Inbox\test.txt
```

See [docs/COMMANDS.md](docs/COMMANDS.md) for detailed instructions.

### Full Installation

See [Installation Guide](#-installation) below for detailed setup including Gmail API configuration.

---

## 📦 Installation

### Step 1: Install Python Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install base requirements
pip install -r requirements/base.txt

# Install watcher dependencies
pip install -r requirements/watchers.txt

# Install MCP dependencies (for Silver+ tier)
pip install -r requirements/mcp.txt

# Install dev dependencies (optional)
pip install -r requirements/dev.txt
```

### Step 2: Set Up Gmail API (Required for Gmail Watcher)

1. **Go to Google Cloud Console**: https://console.cloud.google.com/

2. **Create or select a project**

3. **Enable Gmail API**:
   - Go to "APIs & Services" → "Library"
   - Search for "Gmail API"
   - Click "Enable"

4. **Create OAuth 2.0 credentials**:
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "OAuth client ID"
   - Application type: "Desktop app"
   - Download the credentials JSON file

5. **Configure .env**:
   ```bash
   GMAIL_CREDENTIALS_PATH=D:/path/to/credentials.json
   GMAIL_TOKEN_PATH=./vault/.gmail_token.json
   ```

6. **Run authentication**:
   ```bash
   python src/watchers/gmail_watcher.py --auth
   ```

### Step 3: Install Playwright (for WhatsApp Watcher - Silver Tier)

```bash
# Install Playwright
pip install playwright

# Install browsers
playwright install
```

### Step 4: Install PM2 (Optional, for 24/7 Operation)

```bash
# Install PM2 globally
npm install -g pm2

# Start watchers with PM2
pm2 start src/watchers/gmail_watcher.py --interpreter python --name gmail_watcher
pm2 start src/watchers/filesystem_watcher.py --interpreter python --name file_watcher

# Save PM2 configuration
pm2 save

# Set up PM2 to start on boot
pm2 startup
```

---

## ⚙️ Configuration

### Environment Variables (.env)

Copy `.env.example` to `.env` and configure:

```bash
# Vault Configuration
VAULT_PATH=D:/Agentic AI/AI Employee FTE/vault
LOGS_PATH=D:/Agentic AI/AI Employee FTE/vault/Logs

# Claude Code (optional for local models)
CLAUDE_API_KEY=your_api_key
CLAUDE_MODEL=claude-sonnet-4-5-20260101

# Gmail API
GMAIL_CREDENTIALS_PATH=D:/path/to/credentials.json
GMAIL_TOKEN_PATH=./vault/.gmail_token.json

# Security
DRY_RUN=true  # Set to false for production
MAX_ACTIONS_PER_HOUR=10
PAYMENT_APPROVAL_THRESHOLD=100

# Watcher Intervals (seconds)
GMAIL_CHECK_INTERVAL=120
FILESYSTEM_CHECK_INTERVAL=60
```

### Security Best Practices

1. **Never commit `.env`** - It's in `.gitignore` for a reason
2. **Use DRY_RUN=true** during development
3. **Rotate credentials monthly**
4. **Review audit logs weekly** (`/vault/Logs/`)
5. **Start with low limits** (MAX_ACTIONS_PER_HOUR=5)

---

## 📖 Usage

### Running Watchers

#### Gmail Watcher
```bash
# Interactive authentication (first time only)
python src/watchers/gmail_watcher.py --auth

# Run watcher
python src/watchers/gmail_watcher.py

# With PM2 (production)
pm2 start src/watchers/gmail_watcher.py --interpreter python --name gmail_watcher
```

#### File System Watcher
```bash
# Run watcher
python src/watchers/filesystem_watcher.py

# With PM2
pm2 start src/watchers/filesystem_watcher.py --interpreter python --name file_watcher
```

### Using Claude Code

```bash
# Navigate to vault
cd vault

# Start Claude Code
claude

# Or specify working directory
claude --cwd "D:/Agentic AI/AI Employee FTE/vault"
```

### Manual Commands (in Claude Code)

Once Claude is running in the vault directory:

```
@gmail-check        # Check for new emails
@analyze-tasks      # Analyze pending tasks
@generate-plan      # Generate action plan
@security-scan      # Run security scan
@check-approvals    # Check pending approvals
```

### File Operations

1. **Drop a file** in `vault/Inbox/` → File Watcher creates action file
2. **Check `vault/Needs_Action/`** for new items to process
3. **Review `vault/Pending_Approval/`** for items needing your approval
4. **Move approved items** to `vault/Approved/` for execution
5. **Check `vault/Done/`** for completed items

---

## 🏅 Tiers

### Bronze Tier Checklist (8-12 hours)

```bash
□ Copy .env.example to .env
□ pip install -r requirements/base.txt
□ pip install -r requirements/watchers.txt
□ python scripts/setup_vault.py
□ Test filesystem_watcher.py
□ Configure Gmail API (optional)
□ Test gmail_watcher.py
□ Start Claude Code in vault directory
□ Process first task manually
```

### Silver Tier Checklist (20-30 hours)

```bash
□ All Bronze requirements
□ pip install -r requirements/mcp.txt
□ Set up Email MCP server
□ Configure approval workflow
□ Set up scheduled tasks (cron/Task Scheduler)
□ Implement LinkedIn posting
```

### Gold Tier Checklist (40+ hours)

```bash
□ All Silver requirements
□ Set up Odoo 19 Community (local or cloud)
□ Configure Odoo MCP server
□ Implement social media MCP
□ Set up CEO Briefing generation
□ Implement Ralph Wiggum loop
```

### Platinum Tier Checklist (60+ hours)

```bash
□ All Gold requirements
□ Deploy to cloud VM (Oracle/AWS)
□ Set up vault sync (Git/Syncthing)
□ Configure work-zone specialization
□ Implement multi-agent coordination
```

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| **[QWEN.md](./QWEN.md)** | Project configuration and setup |
| **[AGENTS.md](./AGENTS.md)** | Agent skills and capabilities |
| **[Dashboard.md](./vault/Dashboard.md)** | Real-time status and metrics |
| **[Company_Handbook.md](./vault/Company_Handbook.md)** | Rules of engagement |
| **[Business_Goals.md](./vault/Business_Goals.md)** | Objectives and KPIs |
| **[docs/](./docs/)** | Detailed guides and tutorials |

---

## 🤝 Contributing

This is a hackathon project. Contributions welcome!

### How to Contribute

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

### Development Guidelines

- Follow existing code style (Black + Ruff)
- Add docstrings to all public functions
- Write tests for new features
- Update documentation
- Keep security in mind (no hardcoded credentials)

---

## 📅 Meeting Schedule

**Weekly Research & Showcase Meeting**

- **When:** Every Wednesday at 10:00 PM PKT
- **First Meeting:** January 7th, 2026
- **Zoom:** [Join Meeting](https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1)
  - Meeting ID: 871 8870 7642
  - Passcode: 744832
- **YouTube:** [Panaversity Channel](https://www.youtube.com/@panaversity)

---

## 📝 Submission

**Hackathon Submission Form:** https://forms.gle/JR9T1SJq5rmQyGkGA

**Required:**
- [ ] GitHub repository link
- [ ] README.md with setup instructions
- [ ] Demo video (5-10 minutes)
- [ ] Security disclosure document
- [ ] Tier declaration (Bronze/Silver/Gold/Platinum)

---

## ⚖️ License

MIT License - See [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **Panaversity** for organizing the hackathon
- **Anthropic** for Claude Code and Agent Skills
- **Obsidian** for the local-first knowledge base
- **FastMCP** for the MCP server framework

---

## 📞 Support

- **Issues:** Open a GitHub issue
- **Discussions:** GitHub Discussions tab
- **Wednesday Meetings:** Join the Zoom call
- **Documentation:** Check `docs/` folder

---

*Built with ❤️ for the Personal AI Employee Hackathon 0*  
*Version: 0.1.0 (Bronze Tier)*  
*Last Updated: 2026-03-17*
