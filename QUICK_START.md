# Quick Start Guide - Batch Aclarador

Get up and running in 5 minutes!

## Prerequisites

- Python 3.8 or higher
- Google account
- (Optional) Groq API key for full analysis features

## Step 1: Install Dependencies

```bash
cd batchAclarador
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Step 2: Set Up Google OAuth Credentials

### Option A: Interactive Setup (Easiest)

```bash
python3 setup_credentials.py
```

Follow the prompts to enter your credentials.

### Option B: Manual Setup

1. **Get credentials from Google Cloud Console**:
   - See detailed instructions in `SETUP_CREDENTIALS.md`
   - Or follow the quick guide below

2. **Quick steps**:
   - Go to https://console.cloud.google.com/
   - Create project → Enable Google Drive API
   - OAuth consent screen → Add scope: `drive.readonly`
   - Create OAuth client ID (Web application)
   - Add redirect URI: `http://localhost:7860/oauth/callback`
   - Copy Client ID and Client Secret

3. **Create .env file**:
   ```bash
   python3 setup_credentials.py
   ```
   Or manually create `.env`:
   ```
   GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=GOCSPX-your-secret
   GOOGLE_REDIRECT_URI=http://localhost:7860/oauth/callback
   GROQ_API_KEY=your-groq-key  # Optional
   ```

## Step 3: Install python-dotenv (Optional but Recommended)

This automatically loads `.env` file:

```bash
pip install python-dotenv
```

If not installed, manually load environment variables:
```bash
export $(cat .env | xargs)
```

## Step 4: Run the App

```bash
python app.py
```

The app will start at: http://localhost:7860

## Step 5: Authenticate

1. Go to **"Connect & Select"** tab
2. Click **"Get Authorization URL"**
3. Copy the URL and open in your browser
4. Sign in and authorize the app
5. Copy the authorization code from the browser
6. Paste it in the app and click **"Submit Authorization Code"**
7. You should see: ✅ Successfully authenticated!

## Step 6: Analyze a Folder

1. In **"Connect & Select"** tab:
   - Enter a Google Drive folder URL or ID
   - Click **"List Files"**
   - Select processing mode (Batch or On-demand)
   - Click **"Analyze Folder"**

2. Wait for processing to complete

3. Check **"Dashboard"** tab for results

4. Browse analyzed files in **"Browse Files"** tab

5. View analytics in **"Analytics"** tab

## Troubleshooting

### "Module not found" errors
```bash
pip install -r requirements.txt
```

### "Google OAuth not configured"
- Check environment variables: `echo $GOOGLE_CLIENT_ID`
- Or ensure `.env` file exists and is loaded

### "No valid credentials found"
- Make sure you've authenticated via the UI
- Check that credentials are in `.credentials/google_drive_credentials.json`

### "Invalid folder URL"
- Use full URL: `https://drive.google.com/drive/folders/FOLDER_ID`
- Or just the folder ID: `FOLDER_ID`
- Ensure folder is accessible with your Google account

## Quick Reference

| Command | Purpose |
|---------|---------|
| `python3 setup_credentials.py` | Interactive credential setup |
| `python3 test_basic.py` | Verify app structure |
| `python app.py` | Start the application |
| `source load_env.sh` | Load environment variables (if created) |

## File Structure

```
batchAclarador/
├── .env                    # Your credentials (not in git)
├── .credentials/           # OAuth tokens (auto-created)
├── data/                   # Database files (auto-created)
├── app.py                  # Main application
├── setup_credentials.py    # Credential setup helper
└── ...
```

## Next Steps

- Read `SETUP_CREDENTIALS.md` for detailed OAuth setup
- Read `TESTING.md` for comprehensive testing guide
- Customize the app settings as needed

## Need Help?

- Check `SETUP_CREDENTIALS.md` for OAuth issues
- Check `TESTING.md` for testing scenarios
- Review error messages in the app logs

---

**You're all set!** 🎉

Start analyzing your Google Drive folders for plain language usage!

