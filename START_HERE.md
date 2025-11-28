# 🚀 START HERE - Credentials Setup

Welcome! Follow these steps to get your credentials set up.

## 📚 Choose Your Guide

### Need step-by-step instructions?
👉 **Read: `STEP_BY_STEP_SETUP.md`**
- Very detailed, walks you through each screen
- Perfect if you're new to Google Cloud Console

### Want a quick reference?
👉 **Read: `SETUP_HELP.md`**
- Quick checklist
- Troubleshooting tips
- Fast setup commands

### Prefer comprehensive docs?
👉 **Read: `SETUP_CREDENTIALS.md`**
- Complete reference guide
- All options explained
- Security best practices

---

## ⚡ Quick Setup (5 Minutes)

### 1. Get Your Google Credentials

**You need**: Client ID and Client Secret from Google Cloud Console

**Where to get them**:
1. Go to: https://console.cloud.google.com/
2. Follow the steps in `STEP_BY_STEP_SETUP.md`
3. Or quick version:
   - Create project
   - Enable "Google Drive API"  
   - OAuth consent screen → Add scope: `drive.readonly`
   - Create OAuth client ID → Web application
   - Redirect URI: `http://localhost:7860/oauth/callback`
   - Copy Client ID and Client Secret

### 2. Create Your .env File

```bash
# Copy the template
cp .env.template .env

# Or use the helper script
./CREATE_ENV.sh
```

### 3. Fill In Your Credentials

Edit `.env` file and replace:
- `paste-your-client-id-here` → Your actual Client ID
- `paste-your-client-secret-here` → Your actual Client Secret

```bash
nano .env  # or code .env or open -a TextEdit .env
```

### 4. Test and Run

```bash
# Install auto-loader (optional but recommended)
pip install python-dotenv

# Test credentials
python3 -c "import os; from dotenv import load_dotenv; load_dotenv(); print('✅ Loaded!' if os.getenv('GOOGLE_CLIENT_ID') else '❌ Not found')"

# Run the app
python app.py
```

---

## 🎯 What You'll Get

After setup, you'll have:
- ✅ Google OAuth credentials configured
- ✅ `.env` file with your credentials
- ✅ App ready to authenticate
- ✅ Ready to analyze Google Drive folders!

---

## 🆘 Stuck?

### "I don't have credentials yet"
→ Read: `STEP_BY_STEP_SETUP.md` (detailed walkthrough)

### "I have credentials, what next?"
→ Use the Quick Setup above (steps 2-4)

### "Something's not working"
→ Read: `SETUP_HELP.md` (troubleshooting section)

### "I want to understand everything"
→ Read: `SETUP_CREDENTIALS.md` (comprehensive guide)

---

## 📋 Files Available

- `STEP_BY_STEP_SETUP.md` - Detailed step-by-step guide ⭐ START HERE
- `SETUP_HELP.md` - Quick help and troubleshooting
- `SETUP_CREDENTIALS.md` - Complete reference guide
- `QUICK_START.md` - Quick start guide
- `.env.template` - Template for your credentials
- `CREATE_ENV.sh` - Helper script to create .env

---

## ✅ Checklist

- [ ] Read `STEP_BY_STEP_SETUP.md`
- [ ] Created Google Cloud project
- [ ] Enabled Google Drive API
- [ ] Set up OAuth consent screen
- [ ] Created OAuth client ID
- [ ] Copied Client ID and Secret
- [ ] Created `.env` file from template
- [ ] Filled in credentials
- [ ] Installed python-dotenv
- [ ] Tested credentials load
- [ ] Started the app
- [ ] Authenticated successfully!

---

**You got this!** 🎉 Start with `STEP_BY_STEP_SETUP.md` and follow along.

Need help? All the guides are in this directory!
