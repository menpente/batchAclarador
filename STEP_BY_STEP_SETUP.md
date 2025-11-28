# Step-by-Step Credentials Setup Guide

Follow these steps carefully. Screenshots would help, but we'll describe each screen clearly.

## 🎯 Goal
Get these two values:
- **Client ID** (looks like: `123456789-abcdefg.apps.googleusercontent.com`)
- **Client Secret** (looks like: `GOCSPX-abc123def456`)

---

## Step 1: Go to Google Cloud Console

1. Open your web browser
2. Go to: **https://console.cloud.google.com/**
3. Sign in with your Google account

**What you'll see**: Google Cloud Console dashboard

---

## Step 2: Create or Select a Project

### If you see "Select a project" at the top:

1. Click the **project dropdown** (shows current project name or "Select a project")
2. Click **"NEW PROJECT"** button
3. Enter project name: `Batch Aclarador` (or any name you like)
4. Click **"CREATE"**
5. Wait 10-30 seconds for project to be created
6. Select your new project from the dropdown

### If you already have a project:

1. Click the **project dropdown** at the top
2. Select your project from the list

**What you'll see**: Your project selected in the top bar

---

## Step 3: Enable Google Drive API

1. In the left sidebar, click **"APIs & Services"**
2. Click **"Library"** (under APIs & Services)
3. In the search box at the top, type: **"Google Drive API"**
4. Click on **"Google Drive API"** (it should be the first result)
5. Click the blue **"ENABLE"** button
6. Wait 10-20 seconds

**What you'll see**: A green checkmark and "API enabled" message

**Troubleshooting**: 
- If you see "API not found", make sure you're in the correct project
- If it says "Billing required", don't worry - Drive API is free to use

---

## Step 4: Configure OAuth Consent Screen

1. In the left sidebar, click **"OAuth consent screen"** (still under APIs & Services)
2. You'll see a form. Fill it out:

   **User Type**: 
   - Choose **"External"** (unless you have Google Workspace)
   - Click **"CREATE"**

   **App Information**:
   - **App name**: `Batch Aclarador` (or any name)
   - **User support email**: Select your email from dropdown
   - **App logo**: (Leave blank - optional)
   - Click **"SAVE AND CONTINUE"**

   **Scopes**:
   - Click **"ADD OR REMOVE SCOPES"**
   - In the filter box, type: `drive`
   - Find and check: **`../auth/drive.readonly`**
   - (It should say "View and download all your Google Drive files")
   - Click **"UPDATE"**
   - Click **"SAVE AND CONTINUE"**

   **Test users** (if using External app):
   - Click **"+ ADD USERS"**
   - Enter your email address
   - Click **"ADD"**
   - Click **"SAVE AND CONTINUE"**

   **Summary**:
   - Review the information
   - Click **"BACK TO DASHBOARD"**

**What you'll see**: OAuth consent screen configured

---

## Step 5: Create OAuth Credentials

1. In the left sidebar, click **"Credentials"** (under APIs & Services)
2. At the top, click **"+ CREATE CREDENTIALS"** button
3. Select **"OAuth client ID"** from the dropdown

   **If you see a warning about consent screen**:
   - It means you need to complete Step 4 first
   - Go back and finish the OAuth consent screen setup

4. Fill out the form:

   **Application type**: 
   - Select **"Web application"**

   **Name**:
   - Enter: `Batch Aclarador Web Client`

   **Authorized redirect URIs**:
   - Click **"+ ADD URI"**
   - Type exactly: `http://localhost:7860/oauth/callback`
   - Click **"CREATE"**

5. **IMPORTANT POPUP** will appear with:
   - **Your Client ID** - Copy this!
   - **Your Client Secret** - Copy this too!
   
   ⚠️ **You won't see the secret again** - save it now!

**What you'll see**: A popup with your credentials

---

## Step 6: Save Your Credentials

**Copy these two values somewhere safe:**

1. **Client ID**: `xxxxx-xxxxx.apps.googleusercontent.com`
2. **Client Secret**: `GOCSPX-xxxxxxxxxxxx`

**Tips**:
- Save them in a text file temporarily
- Or copy to clipboard
- Don't share them publicly!

---

## Step 7: Enter Credentials in Batch Aclarador

Now run the setup script:

```bash
cd /Users/ruben/batchAclarador
python3 setup_credentials.py
```

When prompted:
1. Paste your **Client ID**
2. Paste your **Client Secret**
3. Press Enter for redirect URI (default is correct)
4. (Optional) Enter Groq API key if you have one

The script will create a `.env` file automatically.

---

## Step 8: Test Your Setup

1. Install python-dotenv (recommended):
   ```bash
   pip install python-dotenv
   ```

2. Start the app:
   ```bash
   python app.py
   ```

3. In the browser, go to: http://localhost:7860

4. Click **"Connect & Select"** tab

5. Click **"Get Authorization URL"**

6. Copy the URL and open it in your browser

7. Sign in with your Google account

8. Click **"Allow"** or **"Continue"** to authorize

9. You'll be redirected - copy the `code=...` part from the URL

10. Paste it in the app and click **"Submit Authorization Code"**

11. You should see: ✅ Successfully authenticated!

---

## 🆘 Troubleshooting

### "OAuth consent screen not configured"
- Go back to Step 4
- Make sure you completed ALL steps including adding test users

### "Redirect URI mismatch"
- Make sure redirect URI is exactly: `http://localhost:7860/oauth/callback`
- Check for typos or extra spaces

### "Access blocked"
- Make sure you added yourself as a test user in Step 4
- Make sure you're signing in with the same email

### "Invalid Client ID"
- Check that you copied the entire Client ID
- Make sure there are no extra spaces

### "Module not found"
- Run: `pip install -r requirements.txt`
- Make sure you're in the virtual environment

---

## ✅ Checklist

Use this to track your progress:

- [ ] Created Google Cloud project
- [ ] Enabled Google Drive API
- [ ] Configured OAuth consent screen
- [ ] Added drive.readonly scope
- [ ] Added test user (your email)
- [ ] Created OAuth client ID
- [ ] Copied Client ID and Secret
- [ ] Ran setup_credentials.py
- [ ] Installed python-dotenv
- [ ] Started the app
- [ ] Got authorization URL
- [ ] Authorized the app
- [ ] Successfully authenticated!

---

## 🎉 You're Done!

Once you see the success message, you can:
- List files in Google Drive folders
- Analyze documents for plain language
- View results in the dashboard

Need more help? Check the other guides or let me know where you're stuck!

