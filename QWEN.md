# QWEN.md - Personal AI Employee Project Configuration

## Project Overview

**Project Name:** Personal AI Employee (Digital FTE)  
**Version:** 0.1.0  
**Description:** A local-first, agent-driven, human-in-the-loop autonomous AI employee that manages personal and business affairs 24/7  
**Tagline:** Your life and business on autopilot

---

## Architecture Summary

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

---

## Tech Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| **Reasoning Engine** | Claude Code | Primary AI agent with Ralph Wiggum loop |
| **Memory/GUI** | Obsidian v1.10.6+ | Local Markdown knowledge base & dashboard |
| **Watchers** | Python 3.13+ | Gmail, WhatsApp, File System monitors |
| **MCP Servers** | Python (FastMCP) / Node.js | External system integrations |
| **Orchestration** | Python + cron/Task Scheduler | Scheduling & process management |
| **Process Management** | PM2 / supervisord | Keep watchers alive 24/7 |
| **Version Control** | GitHub Desktop | Vault versioning |

---

## Project Structure

```
AI_Employee_FTE/
├── QWEN.md                    # This file - project configuration
├── AGENTS.md                  # Agent skills and capabilities documentation
├── README.md                  # Setup instructions & quick start
├── .env                       # Environment variables (NEVER commit)
├── .gitignore                 # Git ignore rules
│
├── vault/                     # Obsidian Vault
│   ├── Dashboard.md           # Real-time summary & status
│   ├── Company_Handbook.md    # Rules of engagement
│   ├── Business_Goals.md      # Q1/Q2 objectives & metrics
│   ├── Inbox/                 # Raw incoming items
│   ├── Needs_Action/          # Items requiring processing
│   ├── In_Progress/           # Items being worked on
│   ├── Plans/                 # Generated action plans
│   ├── Pending_Approval/      # Awaiting human approval
│   ├── Approved/              # Approved actions ready to execute
│   ├── Rejected/              # Rejected actions
│   ├── Done/                  # Completed items
│   ├── Logs/                  # Audit logs (YYYY-MM-DD.json)
│   ├── Accounting/            # Bank transactions, invoices
│   ├── Briefings/             # CEO briefings (weekly/monthly)
│   └── Skills/                # Custom Agent Skills (SKILL.md files)
│
├── src/
│   ├── watchers/
│   │   ├── __init__.py
│   │   ├── base_watcher.py    # Abstract base class for all watchers
│   │   ├── gmail_watcher.py   # Gmail API monitor
│   │   ├── whatsapp_watcher.py # WhatsApp Web (Playwright)
│   │   └── filesystem_watcher.py # Watchdog-based file monitor
│   │
│   ├── mcp_servers/
│   │   ├── __init__.py
│   │   ├── email_mcp.py       # Gmail send/draft/search
│   │   ├── browser_mcp.py     # Playwright web automation
│   │   ├── odoo_mcp.py        # Odoo 19 JSON-2 API (Gold tier)
│   │   └── social_mcp.py      # LinkedIn/FB/Instagram/Twitter
│   │
│   ├── orchestration/
│   │   ├── __init__.py
│   │   ├── orchestrator.py    # Master process
│   │   ├── watchdog.py        # Health monitor & auto-restart
│   │   └── ralph_wiggum.py    # Persistence loop plugin
│   │
│   └── utils/
│       ├── __init__.py
│       ├── logger.py          # Centralized logging
│       ├── security.py        # Credential management
│       └── retry_handler.py   # Exponential backoff
│
├── scripts/
│   ├── setup_vault.py         # Initialize Obsidian structure
│   ├── install_watcher.ps1  # Windows service installer
│   ├── install_watcher.sh   # Linux/Mac systemd installer
│   └── backup_vault.py      # Vault backup utility
│
├── tests/
│   ├── __init__.py
│   ├── test_gmail_watcher.py
│   ├── test_whatsapp_watcher.py
│   ├── test_mcp_servers.py
│   └── test_orchestrator.py
│
├── docs/
│   ├── architecture.md        # Detailed architecture
│   ├── security.md            # Security best practices
│   ├── deployment.md          # Production deployment guide
│   └── troubleshooting.md     # Common issues & solutions
│
└── requirements/
    ├── base.txt               # Core dependencies
    ├── watchers.txt           # Watcher-specific deps
    ├── mcp.txt                # MCP server deps
    └── dev.txt                # Development dependencies
```

---

## Development Tiers

### Bronze Tier (Foundation - 8-12 hours)
- [ ] Obsidian vault with Dashboard.md and Company_Handbook.md
- [ ] One working Watcher script (Gmail OR File System)
- [ ] Claude Code reading/writing to vault
- [ ] Basic folder structure: /Inbox, /Needs_Action, /Done
- [ ] All AI functionality as Agent Skills

### Silver Tier (Functional Assistant - 20-30 hours)
- [ ] All Bronze requirements
- [ ] Two or more Watcher scripts
- [ ] LinkedIn auto-posting for business
- [ ] Claude reasoning loop creating Plan.md files
- [ ] One working MCP server (Email)
- [ ] Human-in-the-loop approval workflow
- [ ] Basic scheduling via cron/Task Scheduler

### Gold Tier (Autonomous Employee - 40+ hours)
- [ ] All Silver requirements
- [ ] Full cross-domain integration (Personal + Business)
- [ ] Odoo Community accounting integration via MCP
- [ ] Facebook, Instagram, Twitter (X) integration
- [ ] Multiple MCP servers
- [ ] Weekly Business & Accounting Audit with CEO Briefing
- [ ] Error recovery & graceful degradation
- [ ] Comprehensive audit logging
- [ ] Ralph Wiggum loop for autonomous completion

### Platinum Tier (Always-On Cloud + Local - 60+ hours)
- [ ] All Gold requirements
- [ ] Cloud VM deployment (Oracle/AWS) 24/7
- [ ] Work-Zone Specialization:
  - [ ] Cloud: Email triage, draft replies, social post drafts
  - [ ] Local: Approvals, WhatsApp, payments, final send/post
- [ ] Delegation via Synced Vault (Git/Syncthing)
- [ ] Claim-by-move rule for multi-agent coordination
- [ ] Odoo on Cloud VM with HTTPS + backups
- [ ] A2A upgrade (Phase 2)

---

## Environment Variables (.env)

```bash
# NEVER commit this file - add to .gitignore immediately

# Claude Code Configuration
CLAUDE_API_KEY=your_claude_api_key
CLAUDE_MODEL=claude-sonnet-4-5-20260101

# Gmail API
GMAIL_CLIENT_ID=your_client_id
GMAIL_CLIENT_SECRET=your_client_secret
GMAIL_REDIRECT_URI=http://localhost:8080

# WhatsApp Session
WHATSAPP_SESSION_PATH=/secure/path/to/session

# Odoo 19 (Gold Tier)
ODOO_URL=https://your-odoo-instance.com
ODOO_DB=your_database
ODOO_API_KEY=your_odoo_api_key
ODOO_API_VERSION=json2

# Security
DRY_RUN=true  # Set to false for production
MAX_ACTIONS_PER_HOUR=10
PAYMENT_APPROVAL_THRESHOLD=100

# Vault Paths
VAULT_PATH=D:/Agentic AI/AI Employee FTE/vault
LOGS_PATH=D:/Agentic AI/AI Employee FTE/vault/Logs
```

---

## Dependencies

### Core (requirements/base.txt)
```
python-dotenv>=1.0.0
pathlib2>=2.3.7
pydantic>=2.0.0
pyyaml>=6.0.0
```

### Watchers (requirements/watchers.txt)
```
google-api-python-client>=2.0.0
google-auth-httplib2>=0.1.0
google-auth-oauthlib>=1.0.0
playwright>=1.40.0
watchdog>=3.0.0
```

### MCP Servers (requirements/mcp.txt)
```
fastmcp>=0.1.0
httpx>=0.25.0
aiohttp>=3.9.0
```

### Development (requirements/dev.txt)
```
pytest>=7.4.0
pytest-asyncio>=0.21.0
black>=23.0.0
ruff>=0.1.0
mypy>=1.7.0
```

---

## Quick Start Commands

### Initial Setup
```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements/base.txt
pip install -r requirements/watchers.txt
pip install -r requirements/mcp.txt

# Initialize vault structure
python scripts/setup_vault.py

# Install Playwright browsers
playwright install
```

### Running Watchers
```bash
# Individual watcher
python src/watchers/gmail_watcher.py

# With PM2 (production)
pm2 start src/watchers/gmail_watcher.py --interpreter python --name gmail_watcher
pm2 save
pm2 startup
```

### Running MCP Servers
```bash
# Email MCP
fastmcp run src/mcp_servers/email_mcp.py

# Odoo MCP (Gold tier)
fastmcp run src/mcp_servers/odoo_mcp.py
```

### Claude Code Integration
```bash
# Point Claude Code at vault
cd vault
claude

# Or use cwd flag
claude --cwd "D:/Agentic AI/AI Employee FTE/vault"
```

---

## Security Checklist

- [ ] .env file added to .gitignore
- [ ] Credentials stored in environment variables only
- [ ] DRY_RUN=true for development
- [ ] Rate limiting implemented (max actions/hour)
- [ ] Audit logging enabled
- [ ] Human-in-the-loop for sensitive actions
- [ ] Separate test accounts for development
- [ ] Credentials rotated monthly
- [ ] Vault encryption considered
- [ ] API permissions minimized

---

## Key URLs & Resources

| Resource | URL |
|----------|-----|
| Claude Code Docs | https://docs.anthropic.com/claude/docs/claude-code |
| Agent Skills Guide | https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview |
| MCP Protocol | https://modelcontextprotocol.io |
| FastMCP Python | https://machinelearningmastery.com/building-a-simple-mcp-server-in-python/ |
| Odoo 19 JSON-2 API | https://www.odoo.com/documentation/19.0/developer/reference/external_api.html |
| Obsidian Download | https://obsidian.md/download |
| Wednesday Research Meeting | Zoom: 871 8870 7642 / Passcode: 744832 |
| YouTube Channel | https://www.youtube.com/@panaversity |

---

## Meeting Schedule

**Weekly Research & Showcase Meeting**
- **When:** Every Wednesday at 10:00 PM PKT
- **First Meeting:** January 7th, 2026
- **Zoom:** https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1
- **YouTube Backup:** https://www.youtube.com/@panaversity

---

## Submission Requirements

- [ ] GitHub repository (public or private with judge access)
- [ ] README.md with setup instructions
- [ ] Demo video (5-10 minutes)
- [ ] Security disclosure document
- [ ] Tier declaration (Bronze/Silver/Gold/Platinum)
- [ ] Submit Form: https://forms.gle/JR9T1SJq5rmQyGkGA

---

## Judging Criteria

| Criterion | Weight | Description |
|-----------|--------|-------------|
| Functionality | 30% | Does it work? Are core features complete? |
| Innovation | 25% | Creative solutions, novel integrations |
| Practicality | 20% | Would you actually use this daily? |
| Security | 15% | Proper credential handling, HITL safeguards |
| Documentation | 10% | Clear README, setup instructions, demo |

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 0.1.0 | 2026-03-17 | Initial project configuration |

---

*Generated for Personal AI Employee Hackathon 0: Building Autonomous FTEs in 2026*
