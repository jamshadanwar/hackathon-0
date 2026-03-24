# 🎬 Demo Video Script

**Personal AI Employee FTE - Gold Tier Submission**  
**Duration:** 5-7 minutes  
**Hackathon:** Personal AI Employee Hackathon 0

---

## 📋 Pre-Recording Checklist

### Setup (Do Before Recording)

- [ ] Close unnecessary applications
- [ ] Set terminal to light theme (better visibility)
- [ ] Clear desktop of sensitive files
- [ ] Open project folder: `D:\Agentic AI\AI Employee FTE`
- [ ] Test all commands work
- [ ] Disable notifications
- [ ] Set microphone volume

### Files to Have Ready

- [ ] `test_gold_tier.bat` - Main test script
- [ ] `vault/Briefings/` - Sample CEO briefing
- [ ] `vault/Logs/security_scan_*.md` - Security report
- [ ] LinkedIn profile (for posting demo)

---

## 🎥 Video Script

### Section 1: Introduction (0:00 - 0:45)

**Visual:** Title slide with project name

**Audio:**
> "Hi, I'm [Your Name], and this is my Personal AI Employee FTE - a Gold Tier submission for Hackathon 0.
>
> This is an autonomous AI employee that manages your life and business 24/7. It's local-first, agent-driven, and always has a human-in-the-loop for important decisions.
>
> Let me show you what it can do."

**Action:** Switch to project folder view

---

### Section 2: Project Overview (0:45 - 1:30)

**Visual:** Show folder structure

**Audio:**
> "The project has three tiers:
>
> **Bronze Tier** provides the foundation with file monitoring, Qwen AI orchestrator, and audit logging.
>
> **Silver Tier** adds Gmail and WhatsApp watchers, email sending, and LinkedIn auto-posting.
>
> **Gold Tier** - which I've completed - adds accounting integration, web automation, CEO briefings, and autonomous task persistence.
>
> Let me demonstrate the Gold Tier features."

**Action:** Open `QWEN.md` briefly to show architecture

---

### Section 3: CEO Briefing Generator (1:30 - 2:30)

**Visual:** Terminal window

**Audio:**
> "First, let's generate a CEO Briefing. This is an executive report that summarizes the week's activity.
>
> I'll run the CEO Briefing Generator..."

**Action:** Type and run:
```bash
python src/orchestration/ceo_briefing.py --weekly
```

**Audio (while running):**
> "The briefing includes revenue summary, completed tasks, key metrics, and proactive suggestions.
>
> It reads from the vault, analyzes completed tasks, and if connected to Odoo, pulls financial data.
>
> The report is saved to the Briefings folder."

**Action:** Show generated briefing in `vault/Briefings/`

---

### Section 4: Security Scanner (2:30 - 3:15)

**Visual:** Terminal window

**Audio:**
> "Security is critical. The AI Employee has a built-in security scanner that detects credential leaks.
>
> Let me run a security scan..."

**Action:** Type and run:
```bash
python src/utils/security.py --scan
```

**Audio (while running):**
> "It scans for API keys, passwords, tokens, and other sensitive data.
>
> The scan found zero issues - all credentials are properly stored in environment variables.
>
> Reports are saved to the Logs folder."

**Action:** Show security report in `vault/Logs/`

---

### Section 5: Ralph Wiggum Persistence Loop (3:15 - 4:00)

**Visual:** Terminal window

**Audio:**
> "For autonomous operation, I've implemented the Ralph Wiggum Persistence Loop.
>
> This keeps the AI working on tasks until they're complete.
>
> Let me demonstrate..."

**Action:** Type and run:
```bash
python src/orchestration/ralph_wiggum.py --task "Process all files" --max-iterations 2
```

**Audio (while running):**
> "Ralph creates a task file, tracks progress, and keeps working through iterations.
>
> It only stops when the task is marked complete or max iterations reached.
>
> This enables true autonomous operation."

**Action:** Show task file in `vault/In_Progress/ralph/`

---

### Section 6: LinkedIn Automation (4:00 - 5:00)

**Visual:** Terminal window

**Audio:**
> "For Silver Tier, I built fully automated LinkedIn posting.
>
> First-time login is manual - you authenticate in a visible browser.
>
> After that, all posting is automated in headless mode.
>
> Let me show you the test script..."

**Action:** Run:
```bash
test_linkedin_post.bat
```

**Audio:**
> "The session is saved and reused. Posts are fully automated.
>
> I've already posted 2 test posts to my LinkedIn profile.
>
> This is perfect for business social media automation."

**Action:** Briefly show LinkedIn profile with test posts (if possible)

---

### Section 7: Gold Tier MCP Servers (5:00 - 5:45)

**Visual:** Show file list

**Audio:**
> "Gold Tier includes two powerful MCP servers:
>
> **Browser MCP** - Automates web tasks like payment portals, form filling, and data extraction.
>
> **Odoo 19 MCP** - Integrates with Odoo accounting for invoices, payments, and financial reports.
>
> Both expose tools that Claude Code can call autonomously."

**Action:** Show `browser_mcp.py` and `odoo_mcp.py` files

---

### Section 8: Security & Approval Workflow (5:45 - 6:15)

**Visual:** Show vault folders

**Audio:**
> "All sensitive actions require human approval.
>
> The AI creates approval requests in Pending_Approval folder.
>
> Humans review and move to Approved or Rejected.
>
> Everything is logged for audit.
>
> This ensures safety and accountability."

**Action:** Show `Pending_Approval/`, `Approved/`, `Logs/` folders

---

### Section 9: Conclusion (6:15 - 7:00)

**Visual:** Return to project root

**Audio:**
> "To summarize, my Gold Tier submission includes:
>
> - Complete Bronze and Silver tiers
> - CEO Briefing Generator
> - Security Scanner
> - Ralph Wiggum Persistence Loop
> - Browser and Odoo MCP servers
> - Full documentation and test suite
>
> All code is on GitHub, with comprehensive documentation.
>
> This is a production-ready AI employee that can manage your life and business autonomously.
>
> Thank you for watching!"

**Action:** Show `README.md` or GitHub repo

---

## 🎬 Recording Tips

### Screen Recording Software

- **OBS Studio** (Free, recommended)
- **Loom** (Easy, cloud-based)
- **Windows Game Bar** (Built-in, Win+G)

### Settings

- **Resolution:** 1920x1080 (1080p)
- **Frame Rate:** 30 fps
- **Format:** MP4
- **Audio:** Enable microphone

### Best Practices

1. **Speak clearly** - Use a microphone if possible
2. **Go slow** - Pause between sections
3. **Show, don't tell** - Demonstrate features working
4. **Keep it tight** - 5-7 minutes max
5. **Edit if needed** - Cut long pauses

---

## 📊 Demo Flow Summary

| Time | Section | Command |
|------|---------|---------|
| 0:00-0:45 | Introduction | - |
| 0:45-1:30 | Project Overview | - |
| 1:30-2:30 | CEO Briefing | `ceo_briefing.py --weekly` |
| 2:30-3:15 | Security Scan | `security.py --scan` |
| 3:15-4:00 | Ralph Wiggum | `ralph_wiggum.py --task "..."` |
| 4:00-5:00 | LinkedIn | `test_linkedin_post.bat` |
| 5:00-5:45 | MCP Servers | - |
| 5:45-6:15 | Security Workflow | - |
| 6:15-7:00 | Conclusion | - |

---

## 🔗 Submission Links

After recording:

1. **Upload to YouTube** (unlisted) or Google Drive
2. **Add to GitHub README** - Embed video link
3. **Include in submission form** - Paste video URL

---

## 📝 Script Notes

### If Something Goes Wrong

- **Command fails:** "Let me try that again..." (pause, fix, retry)
- **Wrong folder:** "Let me navigate to..." (stay calm)
- **Audio issue:** Stop, fix, re-record section

### Improvisation Tips

- If a demo is too fast, explain what's happening
- If too slow, skip to the result
- Point out key files/folders as you navigate

---

**Good luck with your submission!** 🎉

---

*Personal AI Employee FTE - Demo Video Script*  
*Hackathon 0 - Building Autonomous FTEs in 2026*
