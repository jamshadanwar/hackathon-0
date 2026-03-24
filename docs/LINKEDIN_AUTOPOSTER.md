# LinkedIn Auto Poster - Fully Automated

**Silver Tier Feature** - Browser-based LinkedIn automation using Playwright

---

## Overview

This module provides **fully automated LinkedIn posting** using browser automation. No LinkedIn API credentials required!

### Workflow

```
┌─────────────────────────────────────────────────────────────┐
│  STEP 1: One-Time Login (Manual)                            │
│  - Browser opens (visible)                                  │
│  - You log in normally (email, password, 2FA)               │
│  - Session saved to vault/.linkedin_session                 │
└─────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────┐
│  STEP 2: Automated Posting (Headless)                       │
│  - Browser runs in background                               │
│  - Opens LinkedIn (uses saved session)                      │
│  - Types post content                                       │
│  - Clicks Post button                                       │
│  - Closes browser                                           │
└─────────────────────────────────────────────────────────────┘
```

---

## Quick Start

### Step 1: Login (First Time Only)

```bash
# Run the batch file (Windows)
test_linkedin_automated.bat

# Or use Python directly
python src/mcp_servers/linkedin_auto_poster.py --login
```

**What happens:**
- A Chromium browser window opens
- You log in to LinkedIn normally
- Complete any 2FA/CAPTCHA if required
- Wait until you see your feed
- Browser closes automatically
- Session saved to `vault/.linkedin_session`

### Step 2: Post to LinkedIn (Fully Automated)

```bash
# Post text only
python src/mcp_servers/linkedin_auto_poster.py --post "Your post content here"

# Post with image
python src/mcp_servers/linkedin_auto_poster.py --post "Your post" --image "path/to/image.png"

# Post with visible browser (for debugging)
python src/mcp_servers/linkedin_auto_poster.py --post "Your post" --visible
```

---

## Usage Examples

### Example 1: Simple Text Post

```bash
python src/mcp_servers/linkedin_auto_poster.py --post "Excited to share my latest project! 🚀 #AI #Automation"
```

### Example 2: Post with Image

```bash
python src/mcp_servers/linkedin_auto_poster.py \
  --post "Check out my new AI employee project!" \
  --image "D:/Projects/AI_Employee/screenshot.png"
```

### Example 3: Scheduled Posts (via Task Scheduler)

```bash
# Windows Task Scheduler - Post every Monday at 9 AM
python src/mcp_servers/linkedin_auto_poster.py --post "Monday motivation! Starting the week strong. 💪 #MondayMotivation"
```

---

## Command Line Options

| Option | Description |
|--------|-------------|
| `--login` | Manual login (visible browser) |
| `--post "text"` | Post content to LinkedIn |
| `--image "path"` | Attach image to post |
| `--visible` | Show browser window (debugging) |

---

## Batch File Menu

Run `test_linkedin_automated.bat` for an interactive menu:

```
╔══════════════════════════════════════════════════════════╗
║  MAIN MENU                                               ║
╚══════════════════════════════════════════════════════════╝

1. LOGIN to LinkedIn (First time only - visible browser)
2. POST text to LinkedIn (Automated - headless)
3. POST with image (Automated - headless)
4. TEST POST (Demo - automated)
5. Check session status
6. Exit
```

---

## Session Management

### Session Location
```
vault/.linkedin_session
```

### Check Session Status
```bash
# Batch file option 5
# Or check manually:
if exist "vault\.linkedin_session" echo Session found!
```

### Reset Session
```bash
# Delete the session file
del vault\.linkedin_session

# Login again
python src/mcp_servers/linkedin_auto_poster.py --login
```

---

## Troubleshooting

### Issue: "Not logged in!"

**Solution:**
```bash
python src/mcp_servers/linkedin_auto_poster.py --login
```

### Issue: "Could not find post button"

**Possible causes:**
- LinkedIn UI changed
- Not fully logged in
- Page didn't load completely

**Solution:**
```bash
# Try with visible browser to see what's happening
python src/mcp_servers/linkedin_auto_poster.py --post "test" --visible

# Check Logs/ folder for screenshots
```

### Issue: "Post status unclear"

**Solution:**
1. Check `vault/Logs/` for screenshots
2. Verify you're not rate-limited by LinkedIn
3. Try again with `--visible` flag

### Issue: Login timeout

**Possible causes:**
- 2FA required
- CAPTCHA challenge
- Network issues

**Solution:**
- Complete the login manually in the browser
- Wait for feed to load before browser closes
- Try again if it fails

---

## Security Considerations

### Session Storage
- Session saved in `vault/.linkedin_session`
- Contains authentication cookies
- **Keep this file secure!**
- Do not share or commit to version control

### Best Practices
1. Use on secure, trusted machines only
2. Enable 2FA on your LinkedIn account
3. Monitor your LinkedIn for unusual activity
4. Rotate session periodically (delete and re-login)

### What's Stored
```json
{
  "cookies": [...],  // LinkedIn auth cookies
  "origins": [...]   // Local storage data
}
```

---

## Advanced Usage

### Integration with AI Employee

The LinkedIn auto poster integrates with the broader AI Employee system:

```python
# From orchestrator or MCP server
from src.mcp_servers.linkedin_auto_poster import LinkedInAutoPoster

async def post_to_linkedin(content: str):
    poster = LinkedInAutoPoster(headless=True)
    result = await poster.post(content)
    return result
```

### Custom Post Templates

Create templates in `vault/Skills/social-templates/`:

```markdown
# LinkedIn Post Templates

## Template 1: Project Announcement
🚀 Excited to announce {project_name}!

{description}

Key features:
- Feature 1
- Feature 2
- Feature 3

#Hashtag1 #Hashtag2 #Hashtag3

## Template 2: Thought Leadership
💡 Here's what I learned about {topic}...

{insights}

What's your experience? Share below! 👇

#ThoughtLeadership #Industry
```

### Scheduling with Windows Task Scheduler

```powershell
# Create scheduled task
$action = New-ScheduledTaskAction -Execute "python" `
  -Argument "src/mcp_servers/linkedin_auto_poster.py --post `"Monday motivation!`"" `
  -WorkingDirectory "D:\Agentic AI\AI Employee FTE"

$trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At 9am

Register-ScheduledTask -TaskName "LinkedIn Monday Post" `
  -Action $action -Trigger $trigger -RunLevel Highest
```

---

## File Structure

```
src/mcp_servers/
├── linkedin_auto_poster.py      # Main automation script
├── linkedin_playwright.py       # Original version (deprecated)
├── linkedin_playwright_auto.py  # Previous auto version (deprecated)
└── linkedin_mcp.py              # MCP server integration (future)

vault/
├── .linkedin_session            # Saved session (auto-created)
└── Logs/
    └── linkedin_*.png           # Debug screenshots
```

---

## Dependencies

Required Python packages:
```
playwright>=1.40.0
python-dotenv>=1.0.0
```

Install:
```bash
pip install playwright python-dotenv
playwright install chromium
```

---

## Limitations

1. **Rate Limits**: LinkedIn may limit automated posts (recommend max 3-5 posts/day)
2. **UI Changes**: LinkedIn UI updates may break selectors (check for updates)
3. **Images**: Only supports image attachments (no video/carousel yet)
4. **Scheduling**: No native scheduling (use OS task scheduler)

---

## Future Enhancements

- [ ] Support for carousel posts
- [ ] Video upload support
- [ ] Native post scheduling
- [ ] Analytics retrieval
- [ ] Comment automation
- [ ] Connection request automation

---

## Related Files

- `test_linkedin_automated.bat` - Interactive batch menu
- `.env.example` - Environment variables template
- `AGENTS.md` - Agent skills documentation
- `QWEN.md` - Project configuration

---

## Support

For issues or questions:
1. Check `vault/Logs/` for screenshots
2. Run with `--visible` flag to debug
3. Review error messages in console
4. Check LinkedIn for account restrictions

---

*Part of the Personal AI Employee FTE Project - Silver Tier*
