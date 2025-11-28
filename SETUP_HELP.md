# 🆘 Credentials Setup Help

## Quick Setup (3 Steps)

### Step 1: Get Google Credentials

Open this link in your browser and follow along:
👉 **https://console.cloud.google.com/**

**Or follow the detailed guide**: See `STEP_BY_STEP_SETUP.md`

**Quick version**:
1. Create a project
2. Enable "Google Drive API"
3. Set up OAuth consent screen (add scope: `drive.readonly`)
4. Create OAuth client ID (Web application)
5. Add redirect URI: `http://localhost:7860/oauth/callback`
6. Copy Client ID and Client Secret

### Step 2: Create .env File

I've created a template for you! Here's what to do:

```bash
cd /Users/ruben/batchAclarador
cp .env.template .env
```

Then edit `.env` with your favorite text editor:
```bash
nano .env
# or
code .env
# or
open -a TextEdit .env
```

Replace the placeholder values with your actual credentials:
- `GOOGLE_CLIENT_ID` = your Client ID from Google
- `GOOGLE_CLIENT_SECRET` = your Client Secret from Google
- `GOOGLE_REDIRECT_URI` = already set correctly
- `GROQ_API_KEY` = optional (can leave as is)

Save the file.

### Step 3: Load and Test

Install python-dotenv (automatically loads .env):
```bash
pip install python-dotenv
```

Or manually load:
```bash
export $(cat .env | xargs)
```

Test:
```bash
echo $GOOGLE_CLIENT_ID
# Should show your Client ID
```

Start the app:
```bash
python app.py
```

---

## 🎯 What You Need

You need these two values from Google Cloud Console:

1. **Client ID**: Looks like `123456-abc.apps.googleusercontent.com`
2. **Client Secret**: Looks like `GOCSPX-abc123def456`

---

## 📝 Detailed Instructions

### Option A: Interactive Guide
Read: `STEP_BY_STEP_SETUP.md` (very detailed, step-by-step)

### Option B: Quick Guide
Read: `SETUP_CREDENTIALS.md` (comprehensive reference)

### Option C: Video Walkthrough Concept

1. **Google Cloud Console Setup** (5-10 minutes)
   - Go to console.cloud.google.com
   - Create project
   - Enable Drive API
   - Configure OAuth
   - Get credentials

2. **Local Setup** (2 minutes)
   - Copy `.env.template` to `.env`
   - Fill in credentials
   - Test

---

## 🔍 Where to Get Help

### Stuck on Google Cloud Console?
- Read: `STEP_BY_STEP_SETUP.md` (most detailed)
- Each step has "What you'll see" descriptions

### Having Trouble with OAuth?
- Check: Redirect URI is exactly `http://localhost:7860/oauth/callback`
- Make sure you added yourself as test user
- Verify scope `drive.readonly` is added

### App Not Starting?
- Run: `python3 test_basic.py` (check structure)
- Install dependencies: `pip install -r requirements.txt`
- Check: `echo $GOOGLE_CLIENT_ID` (should show your ID)

### Authentication Failing?
- Make sure `.env` file exists and has correct values
- Check credentials are loaded: `echo $GOOGLE_CLIENT_ID`
- Verify you're using the same email as test user

---

## 🚀 Quick Start Commands

```bash
# 1. Copy template
cp .env.template .env

# 2. Edit with your credentials
nano .env  # or your favorite editor

# 3. Install auto-loader
pip install python-dotenv

# 4. Test credentials are loaded
python3 -c "import os; from dotenv import load_dotenv; load_dotenv(); print('Client ID:', os.getenv('GOOGLE_CLIENT_ID')[:30] + '...' if os.getenv('GOOGLE_CLIENT_ID') else 'NOT SET')"

# 5. Run the app
python app.py
```

---

## 📋 Checklist

- [ ] Opened Google Cloud Console
- [ ] Created/selected a project
- [ ] Enabled Google Drive API
- [ ] Configured OAuth consent screen
- [ ] Added `drive.readonly` scope
- [ ] Added myself as test user
- [ ] Created OAuth client ID (Web application)
- [ ] Added redirect URI: `http://localhost:7860/oauth/callback`
- [ ] Copied Client ID
- [ ] Copied Client Secret
- [ ] Copied `.env.template` to `.env`
- [ ] Filled in credentials in `.env` file
- [ ] Installed python-dotenv
- [ ] Verified credentials loaded
- [ ] Started the app
- [ ] Successfully authenticated!

---

## 💡 Tips

1. **Save credentials safely**: Don't share them or commit to git
2. **Test user**: Must use the same email you added as test user
3. **Redirect URI**: Must match exactly (case-sensitive)
4. **API enable**: Drive API must be enabled in your project
5. **Scope**: Must include `drive.readonly` scope

---

## 🎬 What's Next?

After setup:
1. ✅ Credentials configured
2. ✅ App running
3. ✅ Authenticated with Google
4. 🚀 Ready to analyze folders!

Go to the "Connect & Select" tab and start analyzing your Google Drive folders!

