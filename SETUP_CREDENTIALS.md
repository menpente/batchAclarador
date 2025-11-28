# Google OAuth Credentials Setup Guide

This guide will walk you through setting up Google OAuth 2.0 credentials for Batch Aclarador.

## Step-by-Step Instructions

### Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click on the project dropdown at the top
3. Click "New Project"
4. Enter a project name (e.g., "Batch Aclarador")
5. Click "Create"
6. Wait for the project to be created and select it

### Step 2: Enable Google Drive API

1. In the Google Cloud Console, go to "APIs & Services" → "Library"
2. Search for "Google Drive API"
3. Click on "Google Drive API"
4. Click "Enable"
5. Wait for the API to be enabled

### Step 3: Create OAuth Consent Screen

1. Go to "APIs & Services" → "OAuth consent screen"
2. Select "External" (unless you have a Google Workspace account)
3. Click "Create"
4. Fill in the required information:
   - **App name**: Batch Aclarador (or your preferred name)
   - **User support email**: Your email address
   - **Developer contact information**: Your email address
5. Click "Save and Continue"
6. On "Scopes" page, click "Save and Continue" (we'll add scopes later)
7. On "Test users" page:
   - Add your Google account email as a test user (if using External app)
   - Click "Save and Continue"
8. Review and go back to dashboard

### Step 4: Configure OAuth Consent Screen Scopes

1. Still in "OAuth consent screen"
2. Click "Edit App"
3. Scroll down to "Scopes"
4. Click "Add or Remove Scopes"
5. Filter by "Google Drive API"
6. Select: `https://www.googleapis.com/auth/drive.readonly`
7. Click "Update"
8. Click "Save and Continue"

### Step 5: Create OAuth 2.0 Credentials

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. If prompted, configure the consent screen first (follow steps above)
4. Select application type: **Web application**
5. Name: "Batch Aclarador Web Client"
6. **Authorized redirect URIs**: Add:
   ```
   http://localhost:7860/oauth/callback
   ```
   (For production, add your production URL)
7. Click "Create"
8. **IMPORTANT**: A popup will appear with:
   - **Your Client ID** (looks like: `xxxxx.apps.googleusercontent.com`)
   - **Your Client Secret** (looks like: `GOCSPX-xxxxx`)
   
   **Copy both of these values!** You won't be able to see the secret again.

### Step 6: Set Up Credentials in Batch Aclarador

You have three options:

#### Option A: Environment Variables (Recommended for Development)

Create a file called `.env` in the batchAclarador directory:

```bash
GOOGLE_CLIENT_ID=your-client-id-here.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=GOCSPX-your-client-secret-here
GOOGLE_REDIRECT_URI=http://localhost:7860/oauth/callback
GROQ_API_KEY=your-groq-api-key-here  # Optional, for Aclarador analysis
```

Then load it before running:
```bash
export $(cat .env | xargs)
```

Or use python-dotenv (install with `pip install python-dotenv`)

#### Option B: Export Environment Variables Directly

```bash
export GOOGLE_CLIENT_ID="your-client-id-here.apps.googleusercontent.com"
export GOOGLE_CLIENT_SECRET="GOCSPX-your-client-secret-here"
export GOOGLE_REDIRECT_URI="http://localhost:7860/oauth/callback"
export GROQ_API_KEY="your-groq-api-key-here"  # Optional
```

#### Option C: System Environment Variables

Add to your `~/.bashrc` or `~/.zshrc`:

```bash
export GOOGLE_CLIENT_ID="your-client-id-here"
export GOOGLE_CLIENT_SECRET="GOCSPX-your-client-secret-here"
export GOOGLE_REDIRECT_URI="http://localhost:7860/oauth/callback"
```

Then reload: `source ~/.zshrc` (or `source ~/.bashrc`)

### Step 7: Verify Credentials

Run this to check if credentials are set:

```bash
echo $GOOGLE_CLIENT_ID
echo $GOOGLE_CLIENT_SECRET
```

Both should show your credentials.

## Quick Setup Script

I'll create a helper script to make this easier. Run:

```bash
python3 setup_credentials.py
```

## Troubleshooting

### Issue: "OAuth consent screen not configured"

**Solution**: Complete Step 3 above - the OAuth consent screen must be configured before creating credentials.

### Issue: "Redirect URI mismatch"

**Solution**: Make sure the redirect URI in Google Cloud Console exactly matches:
- `http://localhost:7860/oauth/callback` (for local development)
- The redirect URI must be in "Authorized redirect URIs" list

### Issue: "Access blocked: This app's request is invalid"

**Solution**: 
- Make sure you're using a test user account (for External apps)
- Check that all scopes are properly configured
- Verify the app is published or you're using a test user

### Issue: "Client ID or Secret not found"

**Solution**: 
- Verify environment variables are set: `echo $GOOGLE_CLIENT_ID`
- Make sure you copied both Client ID and Client Secret
- If you lost the secret, you'll need to create new credentials

## Security Notes

1. **Never commit credentials to git**: Add `.env` to `.gitignore`
2. **Keep Client Secret private**: Don't share it or commit it to version control
3. **Use different credentials for production**: Create separate OAuth credentials for production
4. **Rotate credentials periodically**: If compromised, create new ones

## Next Steps

After setting up credentials:

1. Start the app: `python app.py`
2. Go to "Connect & Select" tab
3. Click "Get Authorization URL"
4. Copy the URL and open in browser
5. Sign in and authorize the app
6. Copy the authorization code
7. Paste it in the app and submit

You should see "✅ Successfully authenticated with Google Drive!"

## Getting a Groq API Key (Optional, for Analysis)

The app can work without Groq API, but for full Aclarador analysis:

1. Go to [Groq Console](https://console.groq.com/)
2. Sign up or log in
3. Go to "API Keys"
4. Create a new API key
5. Copy it and add to environment variables as `GROQ_API_KEY`

Without Groq, the app will use a fallback analyzer with basic heuristics.

