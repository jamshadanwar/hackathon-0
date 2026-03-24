# LinkedIn Automation - Quick Start Guide

## 🚀 Setup (One Time)

### Step 1: Install Dependencies

```bash
# Make sure Playwright is installed
pip install playwright
playwright install chromium
```

### Step 2: Login to LinkedIn

Run the batch file:
```bash
test_linkedin_automated.bat
```

Then select option **1. LOGIN to LinkedIn**

**What happens:**
- A browser window opens
- You log in to LinkedIn normally
- Session is saved automatically
- Browser closes

---

## 📝 Posting to LinkedIn (Fully Automated)

### Option A: Using Batch File (Recommended)

```bash
test_linkedin_automated.bat
```

Then select:
- **Option 2**: Post text only
- **Option 3**: Post with image
- **Option 4**: Test post (demo)

### Option B: Command Line

```bash
# Text post
python src/mcp_servers/linkedin_auto_poster.py --post "Your post content here"

# With image
python src/mcp_servers/linkedin_auto_poster.py --post "Your post" --image "image.png"

# Visible browser (debugging)
python src/mcp_servers/linkedin_auto_poster.py --post "Your post" --visible
```

---

## ✅ Workflow Summary

```
┌─────────────────────────────────────────────────────────┐
│  1. First Time Login (Manual)                           │
│     → Run: test_linkedin_automated.bat → Option 1       │
│     → Browser opens → You log in → Session saved        │
└─────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────┐
│  2. All Future Posts (Fully Automated)                  │
│     → Run: test_linkedin_automated.bat → Option 2       │
│     → Or use Python command                             │
│     → Posts automatically in background (headless)      │
└─────────────────────────────────────────────────────────┘
```

---

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| "Not logged in" | Run option 1 to login |
| Post failed | Check `vault/Logs/` for screenshots |
| Can't find post button | Try with `--visible` flag to debug |
| Login timeout | Complete 2FA/CAPTCHA in browser |

---

## 📂 Files Created

- `vault/.linkedin_session` - Saved session (keep secure!)
- `vault/Logs/linkedin_*.png` - Debug screenshots (if errors)

---

## 🔒 Security Notes

- Session file contains authentication cookies
- Keep `vault/.linkedin_session` secure
- Do not share or commit this file
- Enable 2FA on your LinkedIn account

---

## 📖 Full Documentation

See `docs/LINKEDIN_AUTOPOSTER.md` for complete documentation.

---

*Part of Personal AI Employee FTE - Silver Tier*
