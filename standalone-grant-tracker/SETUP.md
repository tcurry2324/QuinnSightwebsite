# Setup Guide - Standalone Grant Tracker

## Overview

This is a **pure Python solution** that replaces n8n entirely. It's simpler, free, and runs anywhere Python runs.

## What You Need

- Python 3.7 or higher
- Google Account (quinnsight23@gmail.com)
- Google Cloud Project (free)
- 15 minutes

## Step-by-Step Setup

### 1. Install Python

**Check if Python is installed:**
```bash
python3 --version
```

**If not installed:**
- **Mac/Linux**: Usually pre-installed
- **Windows**: Download from https://www.python.org/downloads/

### 2. Install Dependencies

Navigate to the `standalone-grant-tracker` directory and run:

```bash
pip install -r requirements.txt
```

Or install individually:
```bash
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client beautifulsoup4 lxml
```

### 3. Set Up Google Cloud Project

#### A. Create Project

1. Go to https://console.cloud.google.com/
2. Click "Select a project" → "New Project"
3. Name it: "BOSS Grant Tracker"
4. Click "Create"

#### B. Enable APIs

1. In the Google Cloud Console, go to "APIs & Services" → "Enable APIs and Services"
2. Search for and enable:
   - **Gmail API**
   - **Google Sheets API**

#### C. Create OAuth Credentials

**For Gmail:**

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. If prompted, configure OAuth consent screen:
   - User Type: External
   - App name: BOSS Grant Tracker
   - User support email: quinnsight23@gmail.com
   - Developer email: quinnsight23@gmail.com
   - Scopes: Add Gmail and Sheets scopes
   - Test users: Add quinnsight23@gmail.com
   - Click "Save and Continue"
4. Back to "Create OAuth client ID":
   - Application type: **Desktop app**
   - Name: Gmail Access
   - Click "Create"
5. **Download the JSON file**
6. Rename it to: `gmail_credentials.json`

**For Google Sheets:**

1. Click "Create Credentials" → "OAuth client ID" again
2. Application type: **Desktop app**
3. Name: Sheets Access
4. Click "Create"
5. **Download the JSON file**
6. Rename it to: `sheets_credentials.json`

#### D. Place Credentials

1. Create a `.credentials` folder in your home directory:
   ```bash
   mkdir -p ~/.credentials
   ```

2. Move the credential files:
   ```bash
   mv gmail_credentials.json ~/.credentials/
   mv sheets_credentials.json ~/.credentials/
   ```

### 4. Configure the Script

Edit `grant_tracker.py` and update the `CONFIG` section:

```python
CONFIG = {
    'gmail_address': 'quinnsight23@gmail.com',
    'google_alert_sender': 'googlealerts-noreply@google.com',
    'spreadsheet_id': 'YOUR_SPREADSHEET_ID_HERE',  # ← CHANGE THIS
    'sheet_name': 'Sheet1',  # ← Change if different
    'notification_emails': ['team@example.com'],  # ← CHANGE THIS
    'excluded_domains': [
        'google.com',
        'feedburner.com',
        'feedproxy.google.com',
        'googlealerts',
        'accounts.google.com',
        'goo.gl'
    ]
}
```

#### How to Get Spreadsheet ID:

Your Google Sheet URL looks like:
```
https://docs.google.com/spreadsheets/d/1abc123XYZ456/edit
                                      ^^^^^^^^^^^^
                                      This is the ID
```

Copy everything between `/d/` and `/edit`.

### 5. Set Up Google Sheet

1. Create or open "BOSS Grant Tracker" in Google Sheets
2. Ensure first row has these headers **exactly**:

| Date Found | Grant Name | Funder | URL | Status |
|------------|------------|--------|-----|--------|

### 6. First Run (Authentication)

Run the script:

```bash
python3 grant_tracker.py
```

**What happens:**

1. A browser window will open
2. Select your Google account (quinnsight23@gmail.com)
3. Click "Allow" for Gmail access
4. Browser opens again
5. Click "Allow" for Sheets access
6. Script runs and processes emails

**Authentication is only needed once.** Credentials are saved in `~/.credentials/` for future runs.

### 7. Test

After first run, check:

- ✓ Script completes without errors
- ✓ New grants appear in Google Sheet
- ✓ Notification emails are sent
- ✓ Google Alert emails are marked as read

## Running the Script

### Manual Run

```bash
python3 grant_tracker.py
```

### Schedule Automatic Runs

See [SCHEDULING.md](SCHEDULING.md) for detailed instructions on:
- **Cron** (Mac/Linux) - Run every 5 minutes
- **Task Scheduler** (Windows) - Run on schedule
- **Cloud Functions** (AWS/Google Cloud) - Serverless
- **Always-on server** (Raspberry Pi, VPS)

## Troubleshooting

### "Credentials not found" error

**Solution:**
- Ensure credential files are in `~/.credentials/`
- Check filenames: `gmail_credentials.json` and `sheets_credentials.json`

### "Access denied" error

**Solution:**
- Check OAuth consent screen has your email as a test user
- Re-authenticate by deleting token files:
  ```bash
  rm ~/.credentials/gmail_token.pickle
  rm ~/.credentials/sheets_token.pickle
  ```
  Then run script again

### "Spreadsheet not found" error

**Solution:**
- Verify spreadsheet ID in CONFIG
- Ensure Google account has access to the sheet
- Check sheet name matches CONFIG

### No emails fetched

**Solution:**
- Verify Google Alerts are sending to quinnsight23@gmail.com
- Check for unread emails from googlealerts-noreply@google.com
- Ensure Gmail API is enabled in Google Cloud Console

### Script runs but no grants added

**Solution:**
- Check if URLs are being filtered (excluded domains)
- Verify email body is being parsed (add debug prints)
- Ensure Google Sheet headers match exactly

## Configuration Options

### Change Schedule Frequency

In your scheduler (cron, Task Scheduler):
- Every 5 minutes: Aggressive, checks frequently
- Every 15 minutes: Balanced
- Every hour: Conservative

### Change Date Format

In `grant_tracker.py`, modify the date line:

```python
# Current: MM/DD/YYYY
date_found = datetime.now().strftime('%m/%d/%Y')

# Alternative: YYYY-MM-DD
date_found = datetime.now().strftime('%Y-%m-%d')

# Alternative: Month DD, YYYY
date_found = datetime.now().strftime('%B %d, %Y')
```

### Add More Excluded Domains

In CONFIG:
```python
'excluded_domains': [
    'google.com',
    'feedburner.com',
    'bit.ly',  # Add shorteners
    'ow.ly',   # Add more as needed
]
```

### Multiple Notification Recipients

In CONFIG:
```python
'notification_emails': [
    'director@bossprograms.org',
    'grants@bossprograms.org',
    'team@bossprograms.org'
]
```

## Advantages Over n8n

✅ **Completely Free** - No hosting costs
✅ **Simple** - Single Python script
✅ **Portable** - Run anywhere Python runs
✅ **Debuggable** - Add print statements, use debugger
✅ **Version Control** - Track changes in git
✅ **No Dependencies** - No third-party services
✅ **Customizable** - Full control over logic
✅ **Offline Capable** - Can run on local machine

## Security Notes

- Credentials are stored locally in `~/.credentials/`
- Never commit credential files to git
- OAuth tokens expire and auto-refresh
- Only your Google account can access the APIs

## Next Steps

1. Complete setup (steps 1-6 above)
2. Test with manual run
3. Set up automation (see SCHEDULING.md)
4. Monitor for first few days
5. Customize as needed

## Support

- Check TROUBLESHOOTING section above
- Review error messages in terminal
- Contact: quinnsight23@gmail.com

---

**Estimated Setup Time:** 15 minutes
**Cost:** $0 (completely free)
**Difficulty:** Easy (if you can copy/paste commands)
