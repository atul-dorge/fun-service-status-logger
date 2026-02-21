# Setup Guide

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Gmail API Credentials Setup

#### Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a project" → "New Project"
3. Enter project name (e.g., "Status Logger")
4. Click "Create"

#### Step 2: Enable Gmail API

1. In your project, go to "APIs & Services" → "Library"
2. Search for "Gmail API"
3. Click on "Gmail API"
4. Click "Enable"

#### Step 3: Configure OAuth Consent Screen (IMPORTANT)

**This must be done BEFORE creating credentials:**

1. Go to "APIs & Services" → "OAuth consent screen"
2. Select **User Type**: 
   - Choose **External** (for personal Gmail accounts)
   - Or **Internal** (only if you have Google Workspace)
3. Click "Create"
4. Fill in the required fields:
   - **App name**: Status Logger
   - **User support email**: Your email address
   - **Developer contact information**: Your email address
5. Click "Save and Continue"
6. **Scopes** (Step 2):
   - Click "Add or Remove Scopes"
   - Search for: `https://www.googleapis.com/auth/gmail.readonly`
   - Check the box and click "Update"
   - Click "Save and Continue"
7. **Test users** (Step 3):
   - Click "Add Users"
   - Add your Gmail address (the one you'll use for the logger)
   - Click "Add"
   - Click "Save and Continue"
8. Review and click "Back to Dashboard"

#### Step 4: Create OAuth Credentials

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. **Application type**: Select **Desktop app**
4. **Name**: Status Logger Client
5. **Authorized redirect URIs**: 
   - Click "Add URI"
   - Add: `http://localhost`
   - Add: `http://localhost:8080` (optional, for web logger)
   - **Note**: For Desktop apps, `http://localhost` with any port should work, but adding these explicitly helps
6. Click "Create"
7. **IMPORTANT**: A dialog will appear with your Client ID and Client Secret
8. Click "Download JSON" (or "OK" and download later)
9. Save the file as `credentials.json` in the project root

**If you already created credentials without proper setup:**
- Edit the existing OAuth client
- Go to "APIs & Services" → "Credentials"
- Click on your OAuth 2.0 Client ID
- Under "Authorized redirect URIs", add `http://localhost`
- Click "Save"

### 3. Configure Your Email Label

1. In Gmail, create a label (e.g., "openai-errors")
2. Apply this label to test emails
3. Update `config/services.json` with your label name

### 4. Test Email Format

Your feed reader should send emails with JSON in the body like:

```
{"status_update": {
  "source": "OpenAI",
  "title": "Increased ChatGPT errors",
  "description": "Status: Resolved\n\nIssue has been resolved.\n\nAffected components\n- Conversations (Operational)",
  "published": "Tue, 25 Nov 2025 21:14:16 GMT"
}}
```

### 5. Run the Logger

```bash
python src/main.py
```

On first run:
- A browser window will open
- Sign in with your Google account
- Grant permissions
- A `token.json` file will be created (this stores your authentication)

### 6. Access Web Interface

- Open browser to: http://localhost:8080
- You should see the status updates dashboard

## Troubleshooting

### OAuth Redirect URI Error

**Error**: "You can't sign in to this app because it doesn't comply with Google's OAuth 2.0 policy"

**Solution**:

1. **Go to Google Cloud Console** → Your Project → "APIs & Services" → "Credentials"
2. **Click on your OAuth 2.0 Client ID** (the one you created)
3. **Under "Authorized redirect URIs"**, add:
   - `http://localhost`
   - `http://localhost:8080` (optional)
4. **Click "Save"**
5. **Wait 1-2 minutes** for changes to propagate
6. **Try running the app again**

**Additional checks**:
- Ensure OAuth consent screen is configured (see Step 3 above)
- Make sure your email is added as a test user (if app is in Testing mode)
- Verify the Gmail API is enabled
- Check that `credentials.json` is in the project root

**If still not working**:
- Delete `token.json` if it exists and try again
- Make sure you're using the correct Google account (the one added as test user)
- Check that the OAuth consent screen status is "Testing" or "In production"

### "Label not found" Error

- Ensure the label name in `config/services.json` matches exactly (case-sensitive)
- Labels must exist in Gmail before running

### "No unread emails found"

- Make sure emails have the correct label applied
- Emails must be unread
- Check label name spelling

### Authentication Issues

- Delete `token.json` and re-run to re-authenticate
- Ensure `credentials.json` is in the project root
- Check that Gmail API is enabled in Google Cloud Console

### JSON Parsing Errors

- Verify your email body contains valid JSON
- Check `json_path` in config matches your JSON structure
- Test JSON parsing manually with your email body

## Testing with Sample Email

1. Create a test email in Gmail
2. Add JSON body:
```json
{"status_update": {
  "title": "Test Incident",
  "description": "Status: Resolved\n\nTest description.\n\nAffected components\n- Test Component (Operational)",
  "published": "Tue, 25 Nov 2025 21:14:16 GMT",
  "source": "Test Service"
}}
```
3. Apply your configured label
4. Keep email unread
5. Run the logger
6. Check terminal and web interface for output
