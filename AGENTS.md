# AGENTS.md - Agent Skills & Capabilities Documentation

## Overview

This document defines all **Agent Skills**, **Agents**, and **Automated Capabilities** for the Personal AI Employee system. All AI functionality is implemented as [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) following the Claude Code augmentation framework.

---

## Agent Skills Ecosystem

### Skill Categories

| Category | Purpose | Skills |
|----------|---------|--------|
| **Perception Skills** | Monitor external inputs | Gmail Watcher, WhatsApp Watcher, File Watcher |
| **Reasoning Skills** | Analyze and plan | Task Analyzer, Plan Generator, Priority Assessor |
| **Action Skills** | Execute external actions | Email Sender, Social Poster, Payment Processor |
| **Governance Skills** | Security and oversight | Approval Manager, Audit Logger, Security Scanner |
| **Integration Skills** | External system connectivity | Odoo Connector, Calendar Sync, CRM Updater |

---

## Perception Skills (Watchers)

### 1. Gmail Watcher Skill

**Location:** `vault/Skills/gmail-watcher/SKILL.md`

```yaml
---
name: gmail-watcher
description: Monitors Gmail for unread/important emails and creates action files
triggers:
  - scheduled: "*/15 * * * *"  # Every 15 minutes
  - manual: "@gmail-check"
keywords:
  - urgent
  - asap
  - invoice
  - payment
  - help
output_folder: Needs_Action
file_prefix: EMAIL_
---

## Behavior

1. Poll Gmail API for unread messages marked as important
2. Extract headers (From, Subject, Date, Priority)
3. Check against keyword list for urgency detection
4. Create .md file in /Needs_Action with:
   - YAML frontmatter (type, from, subject, received, priority, status)
   - Email content snippet
   - Suggested actions checkboxes
5. Mark email as read after processing
6. Log action to /Logs/YYYY-MM-DD.json

## File Template

---
type: email
from: {sender}
subject: {subject}
received: {timestamp}
priority: {high/normal}
status: pending
---

## Email Content
{snippet}

## Suggested Actions
- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Archive after processing
```

**Implementation:** `src/watchers/gmail_watcher.py`

---

### 2. WhatsApp Watcher Skill

**Location:** `vault/Skills/whatsapp-watcher/SKILL.md`

```yaml
---
name: whatsapp-watcher
description: Monitors WhatsApp Web for urgent keywords using Playwright
triggers:
  - continuous: true
  - check_interval: 30  # seconds
keywords:
  - urgent
  - asap
  - invoice
  - payment
  - help
  - pricing
  - interested
output_folder: Needs_Action
file_prefix: WHATSAPP_
session_path: /secure/whatsapp/session
---

## Behavior

1. Launch headless Chromium with persistent WhatsApp Web session
2. Scan chat list for unread indicators
3. Extract message text and check against keyword list
4. For matching messages:
   - Capture sender, timestamp, message content
   - Create action file in /Needs_Action
5. Close browser (keep session alive for next check)
6. Handle session expiry gracefully

## File Template

---
type: whatsapp
from: {contact_name}
chat_id: {chat_identifier}
received: {timestamp}
keywords_matched: [{keywords}]
status: pending
---

## WhatsApp Message
{message_text}

## Suggested Actions
- [ ] Reply via WhatsApp
- [ ] Escalate to email/phone
- [ ] Create follow-up task
```

**Implementation:** `src/watchers/whatsapp_watcher.py`

**Note:** Be aware of WhatsApp's terms of service. Consider official WhatsApp Business API for production.

---

### 3. File System Watcher Skill

**Location:** `vault/Skills/filesystem-watcher/SKILL.md`

```yaml
---
name: filesystem-watcher
description: Monitors drop folders for new files and creates processing tasks
triggers:
  - file_created: "D:/Agentic AI/AI Employee FTE/vault/Inbox/*"
  - file_modified: "D:/Agentic AI/AI Employee FTE/vault/Inbox/*"
output_folder: Needs_Action
file_prefix: FILE_DROP_
---

## Behavior

1. Use watchdog library to monitor /Inbox folder
2. On file creation/modification:
   - Extract file metadata (name, size, type, created date)
   - Copy file to secure processing location
   - Create .md action file with metadata
3. Support multiple file types:
   - PDFs (invoices, receipts)
   - Images (screenshots, documents)
   - CSVs (bank statements, exports)
   - Documents (contracts, agreements)

## File Template

---
type: file_drop
original_name: {filename}
file_type: {extension}
size: {bytes}
created: {timestamp}
status: pending
---

## File Dropped for Processing

Original location: {source_path}
Copied to: {dest_path}

## Suggested Actions
- [ ] Analyze file content
- [ ] Extract relevant data
- [ ] Categorize and file appropriately
- [ ] Take required action
```

**Implementation:** `src/watchers/filesystem_watcher.py`

---

## Reasoning Skills

### 4. Task Analyzer Skill

**Location:** `vault/Skills/task-analyzer/SKILL.md`

```yaml
---
name: task-analyzer
description: Analyzes incoming tasks and determines priority, category, and required actions
triggers:
  - file_created: "Needs_Action/*.md"
  - scheduled: "0 */2 * * *"  # Every 2 hours
  - manual: "@analyze-tasks"
---

## Behavior

1. Scan /Needs_Action folder for unprocessed items
2. For each item:
   - Read YAML frontmatter and content
   - Classify by type (email, whatsapp, file, etc.)
   - Extract entities (sender, amount, dates, keywords)
   - Determine urgency based on:
     - Keywords (urgent, asap → high priority)
     - Sender importance (from Company_Handbook.md)
     - Time sensitivity (invoice due dates)
   - Categorize:
     - Communication (reply needed)
     - Financial (payment/invoice)
     - Administrative (filing, organization)
     - Business (client work, projects)
3. Create Plan.md in /Plans with:
   - Objective
   - Step-by-step actions
   - Approval requirements
   - Estimated time
4. Move original to /In_Progress/{agent_name}/

## Output

Creates: /Plans/PLAN_{type}_{identifier}_{date}.md
```

**Implementation:** Built-in Claude Code reasoning with custom prompt in SKILL.md

---

### 5. Plan Generator Skill

**Location:** `vault/Skills/plan-generator/SKILL.md`

```yaml
---
name: plan-generator
description: Generates detailed action plans with checkboxes for multi-step tasks
triggers:
  - after: task-analyzer
  - manual: "@generate-plan"
---

## Plan Template

---
created: {timestamp}
status: pending_approval
objective: {clear_statement}
estimated_time: {duration}
requires_approval: {true/false}
approval_type: {email_send|payment|social_post|other}
---

## Objective
{Clear statement of what needs to be accomplished}

## Context
- Source: {original file reference}
- Related: {linked files, previous interactions}
- Constraints: {deadlines, limitations}

## Steps
- [ ] Step 1: {action}
- [ ] Step 2: {action}
- [ ] Step 3: {action}

## Approval Required
{If applicable: describe what needs human approval}

## Success Criteria
- {Measurable outcome 1}
- {Measurable outcome 2}

## Rollback Plan
{If something goes wrong, how to undo}
```

**Implementation:** Claude Code with structured prompt template

---

### 6. Priority Assessor Skill

**Location:** `vault/Skills/priority-assessor/SKILL.md`

```yaml
---
name: priority-assessor
description: Assesses and ranks tasks by urgency and importance
triggers:
  - scheduled: "0 8 * * *"  # Daily at 8 AM
  - manual: "@assess-priority"
---

## Priority Matrix

| Quadrant | Criteria | Action |
|----------|----------|--------|
| Q1: Urgent + Important | Due today, high value, crisis | Do immediately |
| Q2: Not Urgent + Important | Strategic, planning, relationships | Schedule |
| Q3: Urgent + Not Important | Interruptions, some calls/emails | Delegate to AI |
| Q4: Not Urgent + Not Important | Time wasters | Eliminate |

## Assessment Rules

1. Financial tasks:
   - Payments due within 48 hours → Q1
   - Invoice generation requests → Q2
   - Subscription renewals → Q2

2. Communication tasks:
   - Messages with "urgent", "asap" → Q1
   - Client inquiries → Q2
   - General newsletters → Q4

3. Business tasks:
   - Deadline within 24 hours → Q1
   - Client deliverables → Q2
   - Internal documentation → Q3

## Output

Updates Dashboard.md with priority-ranked task list
```

**Implementation:** Claude Code with Company_Handbook.md rules

---

## Action Skills (MCP Servers)

### 7. Email Sender Skill (Email MCP)

**Location:** `vault/Skills/email-sender/SKILL.md`

```yaml
---
name: email-sender
description: Sends emails via Gmail API with human-in-the-loop approval
triggers:
  - file_moved: "Approved/EMAIL_*.md"
  - manual: "@send-email"
mcp_server: email-mcp
requires_approval: true
approval_threshold:
  - new_recipient: always
  - bulk_send: always
  - known_contact: auto_if_under_$100
---

## MCP Tools Exposed

### send_email
```python
@mcp.tool()
def send_email(
    to: str,
    subject: str,
    body: str,
    cc: list[str] = None,
    bcc: list[str] = None,
    attachment_paths: list[str] = None,
    dry_run: bool = True
) -> dict:
    """Send an email via Gmail API."""
```

### draft_email
```python
@mcp.tool()
def draft_email(
    to: str,
    subject: str,
    body: str,
    attachment_paths: list[str] = None
) -> dict:
    """Create a draft email for review."""
```

### search_emails
```python
@mcp.tool()
def search_emails(
    query: str,
    max_results: int = 10
) -> list[dict]:
    """Search Gmail for messages matching query."""
```

## Approval Workflow

1. Claude creates: /Pending_Approval/EMAIL_{recipient}_{date}.md
2. File contains:
   - Recipient, subject, body preview
   - Attachment list
   - Risk assessment (new contact? bulk send?)
3. Human moves file to /Approved or /Rejected
4. Orchestrator detects approval, calls MCP send_email
5. Result logged to /Logs/YYYY-MM-DD.json

## Security Rules

- Never send to more than 10 recipients without explicit approval
- Never send attachments > 10MB without approval
- Always BCC for bulk sends
- Log all sent emails with full content
```

**Implementation:** `src/mcp_servers/email_mcp.py`

---

### 8. Browser Automation Skill (Browser MCP)

**Location:** `vault/Skills/browser-automation/SKILL.md`

```yaml
---
name: browser-automation
description: Navigates websites, clicks buttons, fills forms using Playwright
triggers:
  - file_moved: "Approved/BROWSER_*.md"
  - manual: "@browser-action"
mcp_server: browser-mcp
requires_approval: true
---

## MCP Tools Exposed

### navigate
```python
@mcp.tool()
def navigate(url: str, headless: bool = True) -> dict:
    """Navigate to a URL and return page content."""
```

### click
```python
@mcp.tool()
def click(selector: str) -> dict:
    """Click an element matching the selector."""
```

### fill_form
```python
@mcp.tool()
def fill_form(form_data: dict, submit: bool = False) -> dict:
    """Fill a form with provided data."""
```

### screenshot
```python
@mcp.tool()
def screenshot(name: str = "screenshot") -> str:
    """Take a screenshot and save to vault."""
```

## Use Cases

1. Payment Portals
   - Log in (credentials from secure store)
   - Navigate to payments
   - Draft payment (stop before submit)
   - Create approval file

2. Bank Statements
   - Download monthly statements
   - Save to /Accounting/
   - Trigger transaction parser

3. Client Portals
   - Check project status
   - Download invoices
   - Upload deliverables

## Security Rules

- Never submit payments without approval file
- Always run headless in production
- Clear cookies after each session
- Log all navigation URLs
```

**Implementation:** `src/mcp_servers/browser_mcp.py`

---

### 9. Social Media Poster Skill (Social MCP)

**Location:** `vault/Skills/social-poster/SKILL.md`

```yaml
---
name: social-poster
description: Posts to LinkedIn, Facebook, Instagram, Twitter/X
triggers:
  - file_moved: "Approved/SOCIAL_*.md"
  - scheduled: "0 9 * * 1,3,5"  # Mon/Wed/Fri 9 AM
  - manual: "@post-social"
mcp_server: social-mcp
platforms:
  - linkedin
  - facebook
  - instagram
  - twitter
requires_approval: true
---

## MCP Tools Exposed

### create_post
```python
@mcp.tool()
def create_post(
    platform: str,
    content: str,
    image_paths: list[str] = None,
    schedule_time: str = None,
    dry_run: bool = True
) -> dict:
    """Create a post on specified platform."""
```

### schedule_post
```python
@mcp.tool()
def schedule_post(
    platform: str,
    content: str,
    schedule_time: str,
    image_paths: list[str] = None
) -> dict:
    """Schedule a post for future publishing."""
```

### get_analytics
```python
@mcp.tool()
def get_analytics(
    platform: str,
    days: int = 7
) -> dict:
    """Get engagement analytics for platform."""
```

## Content Templates

### LinkedIn Business Post
```
🚀 {Achievement/Announcement}

{Brief story/context}

{Key takeaway/value}

{Call to action}

#Hashtag1 #Hashtag2 #Hashtag3
```

### Twitter Thread
```
1/ Hook: {Attention-grabbing statement}

2/ {Supporting point 1}

3/ {Supporting point 2}

4/ {Conclusion + CTA}
```

## Approval Workflow

1. Claude drafts post in /Pending_Approval/SOCIAL_{platform}_{date}.md
2. Includes:
   - Full content
   - Image previews
   - Hashtag analysis
   - Best time to post recommendation
3. Human approves → moves to /Approved
4. Scheduled or posted immediately

## Analytics Tracking

- Weekly summary of:
  - Impressions
  - Engagement rate
  - Follower growth
  - Top performing posts
```

**Implementation:** `src/mcp_servers/social_mcp.py`

---

### 10. Odoo Accounting Skill (Odoo MCP - Gold Tier)

**Location:** `vault/Skills/odoo-accounting/SKILL.md`

```yaml
---
name: odoo-accounting
description: Integrates with Odoo 19 Community via JSON-2 API for accounting
triggers:
  - file_moved: "Approved/ODOO_*.md"
  - scheduled: "0 7 * * *"  # Daily 7 AM
  - manual: "@odoo-action"
mcp_server: odoo-mcp
odoo_version: json2  # Odoo 19+
requires_approval: true
---

## MCP Tools Exposed

### search_records
```python
@mcp.tool()
def search_records(
    model: str,
    domain: list,
    fields: list[str] = None,
    limit: int = 100
) -> list[dict]:
    """Search Odoo records using JSON-2 API."""
```

### create_record
```python
@mcp.tool()
def create_record(
    model: str,
    vals: dict,
    dry_run: bool = True
) -> dict:
    """Create a new record in Odoo."""
```

### update_record
```python
@mcp.tool()
def update_record(
    model: str,
    record_id: int,
    vals: dict,
    dry_run: bool = True
) -> dict:
    """Update an existing record."""
```

### create_invoice
```python
@mcp.tool()
def create_invoice(
    partner_id: int,
    invoice_lines: list[dict],
    invoice_type: str = "out_invoice",
    dry_run: bool = True
) -> dict:
    """Create a customer invoice."""
```

### get_unpaid_invoices
```python
@mcp.tool()
def get_unpaid_invoices(
    days_overdue: int = 0,
    min_amount: float = 0
) -> list[dict]:
    """Get list of unpaid invoices."""
```

## Odoo 19 JSON-2 API Format

```http
POST /json/2/account.move/search_read
Authorization: Bearer {api_key}
Content-Type: application/json
X-Odoo-Database: {database}
```

```json
{
  "domain": [
    ["payment_state", "=", "not_paid"],
    ["amount_total", ">", 5000]
  ],
  "fields": ["name", "partner_id", "amount_total", "invoice_date_due"],
  "limit": 100
}
```

## Use Cases

1. Invoice Generation
   - Read client info from vault
   - Calculate amount from rates
   - Create invoice in Odoo (draft)
   - Create approval file
   - On approval: post and email

2. Payment Reconciliation
   - Fetch bank transactions
   - Match with open invoices
   - Create reconciliation entries
   - Flag mismatches for review

3. Financial Reporting
   - Generate weekly revenue report
   - Track accounts receivable aging
   - Export to /Accounting/Reports/

## Security Rules

- All create/update operations require approval
- Never post payments without explicit approval
- Use read-only API key for queries
- Log all API calls with full request/response
```

**Implementation:** `src/mcp_servers/odoo_mcp.py`

**Reference:** https://github.com/pantalytics/odoo-mcp-pro

---

## Governance Skills

### 11. Approval Manager Skill

**Location:** `vault/Skills/approval-manager/SKILL.md`

```yaml
---
name: approval-manager
description: Manages human-in-the-loop approval workflow
triggers:
  - file_created: "Pending_Approval/*.md"
  - scheduled: "0 12 * * *"  # Daily noon reminder
  - manual: "@check-approvals"
---

## Approval Categories

| Category | Auto-Approve | Always Require Approval |
|----------|--------------|------------------------|
| Email replies | Known contacts | New contacts, bulk sends |
| Payments | < $50 recurring | All new payees, > $100 |
| Social media | Scheduled posts | Replies, DMs |
| File operations | Create, read | Delete, move outside vault |

## Workflow

1. Claude creates approval request file with:
   - Action type and details
   - Risk assessment
   - Deadline (if time-sensitive)
   - Recommended action

2. File format:
```markdown
---
type: approval_request
action: {action_type}
created: {timestamp}
expires: {timestamp + 24 hours}
status: pending
risk_level: low/medium/high
---

## Action Details
{Full description of what will happen}

## To Approve
Move this file to /Approved folder

## To Reject
Move this file to /Rejected folder

## To Modify
Edit this file and move to /Approved
```

3. Orchestrator monitors /Approved and /Rejected folders
4. On approval: execute action, log result
5. On rejection: notify Claude, create follow-up task
6. On expiry: escalate to human, create urgent task

## Daily Summary

At 12 PM daily:
- List pending approvals
- Highlight expired items
- Send summary email/WhatsApp
```

**Implementation:** `src/orchestration/approval_manager.py`

---

### 12. Audit Logger Skill

**Location:** `vault/Skills/audit-logger/SKILL.md`

```yaml
---
name: audit-logger
description: Logs all AI actions for accountability and review
triggers:
  - after_any_action: true
  - scheduled: "0 20 * * *"  # Daily 8 PM summary
---

## Log Format

```json
{
  "timestamp": "2026-01-07T10:30:00Z",
  "action_type": "email_send",
  "actor": "claude_code",
  "skill": "email-sender",
  "target": "client@example.com",
  "parameters": {
    "subject": "Invoice #123",
    "body_preview": "Please find attached..."
  },
  "approval_status": "approved",
  "approved_by": "human",
  "approval_file": "Approved/EMAIL_client_2026-01-07.md",
  "result": "success",
  "error": null,
  "duration_ms": 1250
}
```

## Log Storage

- Daily logs: /Logs/YYYY-MM-DD.json
- Retention: 90 days minimum
- Format: JSON (machine-readable)
- Backup: Sync to cloud storage

## Weekly Audit Report

Generated every Sunday:
- Total actions by category
- Approval rate
- Error rate
- Time distribution
- Anomalies detected

## Monthly Security Review

- Credential usage audit
- Permission boundary violations
- Failed authentication attempts
- Unusual action patterns
```

**Implementation:** `src/utils/logger.py`

---

### 13. Security Scanner Skill

**Location:** `vault/Skills/security-scanner/SKILL.md`

```yaml
---
name: security-scanner
description: Scans for security issues and credential leaks
triggers:
  - scheduled: "0 6 * * *"  # Daily 6 AM
  - file_save: "*.md"
  - manual: "@security-scan"
---

## Scan Targets

1. Credential Leaks
   - Search for patterns: API keys, passwords, tokens
   - Check .env file not in vault
   - Verify no screenshots of sensitive data

2. Permission Audit
   - Review API token permissions
   - Check OAuth scopes
   - Verify minimum necessary access

3. File Permissions
   - Vault folder access
   - Log file permissions
   - Script execution rights

4. Network Security
   - HTTPS for all API calls
   - Certificate validation
   - No plaintext credential transmission

## Output

Creates: /Logs/security_scan_YYYY-MM-DD.md

## Issues Found

| Severity | Issue | Remediation |
|----------|-------|-------------|
| Critical | API key in vault file | Delete immediately, rotate key |
| High | Plaintext password | Move to credential manager |
| Medium | Over-permissive token | Regenerate with limited scope |
| Low | Missing HTTPS | Update endpoint URL |

## Auto-Remediation

- Quarantine files with detected credentials
- Notify human immediately for critical issues
- Create remediation task in /Needs_Action
```

**Implementation:** `src/utils/security.py`

---

## Integration Skills

### 14. Calendar Sync Skill

**Location:** `vault/Skills/calendar-sync/SKILL.md`

```yaml
---
name: calendar-sync
description: Syncs tasks and deadlines with Google Calendar
triggers:
  - scheduled: "0 7 * * *"  # Daily 7 AM
  - task_created: "Plans/*.md"
  - manual: "@sync-calendar"
mcp_server: calendar-mcp
---

## MCP Tools

### create_event
```python
@mcp.tool()
def create_event(
    title: str,
    start_time: str,
    end_time: str,
    description: str = None,
    attendees: list[str] = None
) -> dict:
    """Create a calendar event."""
```

### get_events
```python
@mcp.tool()
def get_events(
    start_date: str,
    end_date: str
) -> list[dict]:
    """Get events in date range."""
```

## Sync Rules

1. Extract deadlines from Plan.md files
2. Create calendar events for:
   - Invoice due dates
   - Project deadlines
   - Scheduled meetings
   - Follow-up reminders
3. Update Dashboard.md with today's schedule
4. Send morning briefing with calendar summary
```

**Implementation:** `src/mcp_servers/calendar_mcp.py`

---

### 15. CRM Updater Skill

**Location:** `vault/Skills/crm-updater/SKILL.md`

```yaml
---
name: crm-updater
description: Updates CRM (Odoo/HubSpot) with client interactions
triggers:
  - after_email_sent: true
  - after_whatsapp_reply: true
  - manual: "@update-crm"
---

## Sync Events

1. Email Interactions
   - Log sent emails to client record
   - Update last_contact_date
   - Track email engagement

2. WhatsApp Messages
   - Log conversation summaries
   - Update communication preferences

3. Task Completion
   - Update project status
   - Log deliverables sent
   - Track payment status

## Data Model

```json
{
  "client_id": "client_001",
  "name": "Client A",
  "email": "client@example.com",
  "last_contact": "2026-01-07",
  "contact_type": "email",
  "status": "active",
  "total_revenue": 15000,
  "outstanding_invoices": 2,
  "notes": "Prefers morning communication"
}
```
```

**Implementation:** Via Odoo MCP or separate CRM MCP

---

## Ralph Wiggum Persistence Loop

### 16. Ralph Wiggum Skill

**Location:** `vault/Skills/ralph-wiggum/SKILL.md`

```yaml
---
name: ralph-wiggum
description: Keeps Claude working autonomously until task completion
triggers:
  - state_file_exists: "In_Progress/*.md"
  - manual: "@ralph-loop"
max_iterations: 10
completion_strategies:
  - promise_based: "Look for <promise>TASK_COMPLETE</promise>"
  - file_movement: "Detect when file moves to /Done"
---

## How It Works

1. **Orchestrator creates state file:**
   - /In_Progress/ralph/TASK_{description}.md
   - Contains: objective, context, constraints

2. **Claude processes the task:**
   - Reads state file
   - Takes actions via MCP servers
   - Writes results to state file

3. **Stop hook intercepts exit:**
   - Checks: Is task file in /Done?
   - YES → Allow exit (complete)
   - NO → Block exit, re-inject prompt

4. **Loop continues until:**
   - Task marked complete (moved to /Done)
   - Max iterations reached
   - Human intervention

## State File Format

```markdown
---
task_id: TASK_001
objective: Process all files in /Needs_Action
created: 2026-01-07T10:00:00Z
status: in_progress
iteration: 3
max_iterations: 10
last_action: Moved EMAIL_001 to Done
next_action: Process WHATSAPP_001
---

## Progress Log
- [x] Iteration 1: Processed 2 email files
- [x] Iteration 2: Created approval for payment
- [ ] Iteration 3: Waiting for approval...
```

## Completion Detection

**Strategy 1: Promise-based**
- Claude outputs: `<promise>TASK_COMPLETE</promise>`
- Simple but relies on Claude's self-assessment

**Strategy 2: File movement (Recommended)**
- Task complete when file moves to /Done
- Natural part of workflow
- More reliable

Reference: https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum
```

**Implementation:** `src/orchestration/ralph_wiggum.py`

---

## CEO Briefing Generator (Gold Tier)

### 17. CEO Briefing Skill

**Location:** `vault/Skills/ceo-briefing/SKILL.md`

```yaml
---
name: ceo-briefing
description: Generates weekly Monday Morning CEO Briefing
triggers:
  - scheduled: "0 7 * * 1"  # Monday 7 AM
  - manual: "@generate-briefing"
---

## Briefing Template

```markdown
# Monday Morning CEO Briefing
**Period:** {start_date} to {end_date}
**Generated:** {timestamp}

## Executive Summary
{One-paragraph overview of the week}

## Revenue
- **This Week:** ${amount}
- **MTD:** ${amount} ({percentage}% of ${goal} target)
- **Trend:** On track / Behind / Ahead

## Completed Tasks
- [x] Task 1
- [x] Task 2
- [x] Task 3

## Bottlenecks
| Task | Expected | Actual | Delay |
|------|----------|--------|-------|
| Task name | 2 days | 5 days | +3 days |

## Proactive Suggestions

### Cost Optimization
- **Subscription**: No activity in X days. Cost: $Y/month
  - [ACTION] Cancel? Move to /Pending_Approval

### Upcoming Deadlines
- Project deadline: Date (X days)
- Quarterly tax prep: Date (X days)

## Cash Flow Summary
- Accounts Receivable: ${amount}
- Overdue Invoices: ${amount} (X invoices)
- Expected This Week: ${amount}

## Key Metrics
| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| Client response time | < 24 hours | 18 hours | ✅ |
| Invoice payment rate | > 90% | 85% | ⚠️ |
| Software costs | < $500/month | $450 | ✅ |
```

## Data Sources

1. /Done/ folder (completed tasks)
2. /Accounting/Current_Month.md (transactions)
3. Odoo invoices (revenue data)
4. /Plans/ (active projects)
5. Calendar (upcoming deadlines)

## Distribution

- Save to /Briefings/YYYY-MM-DD_Monday_Briefing.md
- Email summary to human
- Post key metrics to Dashboard.md
```

**Implementation:** `src/orchestration/ceo_briefing.py`

---

## Agent Configuration for Claude Code

### Installing Skills

Skills are installed in `~/.claude/skills/` directory:

```bash
# Create skills directory
mkdir -p ~/.claude/skills

# Copy skills from vault
cp -r vault/Skills/* ~/.claude/skills/

# Verify installation
ls ~/.claude/skills/
```

### Skill Activation

Skills activate automatically based on triggers defined in YAML frontmatter:

```yaml
triggers:
  - file_created: "Needs_Action/*.md"
  - scheduled: "*/15 * * * *"
  - manual: "@skill-name"
```

### Manual Invocation

```bash
# In Claude Code
@gmail-check
@analyze-tasks
@generate-plan
@send-email
@security-scan
@ceo-briefing
```

---

## Skill Development Best Practices

### 1. Start Small
- Begin with 3-5 core skills
- Add complexity gradually
- Test each skill independently

### 2. Clear Triggers
- Define specific file patterns
- Use scheduled triggers sparingly
- Always provide manual invocation

### 3. Idempotent Operations
- Skills should be safe to run multiple times
- Check for existing state before acting
- Log all actions for debugging

### 4. Error Handling
- Catch and log all exceptions
- Graceful degradation on failures
- Notify human on critical errors

### 5. Security First
- Never store credentials in skills
- Use environment variables
- Implement approval workflows
- Audit all actions

### 6. Documentation
- Clear SKILL.md descriptions
- Usage examples
- Troubleshooting tips

---

## Testing Skills

### Unit Test Template

```python
# tests/test_skills.py
import pytest
from src.watchers.gmail_watcher import GmailWatcher

def test_gmail_watcher_creates_file():
    watcher = GmailWatcher(vault_path="/tmp/test_vault")
    message = {"id": "test_123", "snippet": "Test message"}
    
    filepath = watcher.create_action_file(message)
    
    assert filepath.exists()
    assert "EMAIL_test_123.md" in str(filepath)
    assert "type: email" in filepath.read_text()
```

### Integration Test

```python
# tests/test_integration.py
async def test_full_email_flow():
    # 1. Create test email file
    # 2. Run task analyzer
    # 3. Generate plan
    # 4. Create approval file
    # 5. Move to Approved
    # 6. Verify email sent (dry run)
    pass
```

---

## Skill Version History

| Version | Date | Skills Added |
|---------|------|--------------|
| 0.1.0 | 2026-03-17 | Initial 17 skills defined |

---

*Generated for Personal AI Employee Hackathon 0: Building Autonomous FTEs in 2026*
