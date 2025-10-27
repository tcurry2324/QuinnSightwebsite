# BOSS Programs - Standalone Grant Tracker

## 🎯 Simple. Free. No n8n Required.

This is a **pure Python solution** that automatically tracks grant opportunities from Google Alerts without needing n8n or any paid services.

## What It Does

1. ✉️ Fetches Google Alert emails from Gmail
2. 🔍 Extracts grant name, URL, and details
3. 📊 Checks for duplicates in Google Sheets
4. ➕ Adds new grants to your tracker
5. 📧 Sends email notifications to your team
6. ✅ Marks processed emails as read

## Why This Instead of n8n?

| Feature | This Script | n8n |
|---------|-------------|-----|
| **Cost** | Free | $20-50/month for hosting |
| **Setup Time** | 15 minutes | 30-60 minutes |
| **Complexity** | Single Python file | Multiple nodes, workflows |
| **Debugging** | Add print statements | Check multiple nodes |
| **Hosting** | Run anywhere | Need server or cloud |
| **Dependencies** | Just Python | Docker, database, etc. |
| **Customization** | Edit code directly | Limited to node options |

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up Google Cloud
- Enable Gmail API and Google Sheets API
- Create OAuth credentials
- Download and save as `gmail_credentials.json` and `sheets_credentials.json`
- Place in `~/.credentials/` folder

### 3. Configure Script
Edit `grant_tracker.py`:
```python
CONFIG = {
    'spreadsheet_id': 'YOUR_SPREADSHEET_ID',  # From Google Sheet URL
    'notification_emails': ['your@email.com'],  # Who to notify
}
```

### 4. Run
```bash
python3 grant_tracker.py
```

**First run:** Browser opens for Google authentication (one-time only)

**Subsequent runs:** Runs automatically, no interaction needed

### 5. Automate
Set up automatic runs (every 5 minutes):
- **Mac/Linux:** Cron job
- **Windows:** Task Scheduler
- **Cloud:** Google Cloud Functions, AWS Lambda
- **Free:** GitHub Actions

See [SCHEDULING.md](SCHEDULING.md) for detailed instructions.

## Files

- **grant_tracker.py** - Main script (everything in one file)
- **requirements.txt** - Python dependencies
- **SETUP.md** - Detailed setup guide with screenshots
- **SCHEDULING.md** - How to automate (cron, cloud, etc.)
- **README.md** - This file

## How It Works

```
Google Alerts → Gmail → Python Script → Google Sheets → Email Notification
```

**Detailed Flow:**

1. Script connects to Gmail API
2. Fetches unread emails from `googlealerts-noreply@google.com`
3. Parses each email:
   - Decodes base64 content
   - Extracts URLs with BeautifulSoup
   - Filters out Google tracking links
   - Finds grant title from HTML
4. Connects to Google Sheets API
5. Loads existing URLs to check duplicates
6. For each new grant:
   - Adds row to Google Sheet
   - Sends notification email
   - Marks email as read

## System Requirements

- **Python:** 3.7 or higher
- **Internet:** For API access
- **Google Account:** With Gmail and Sheets
- **Disk Space:** <1 MB

**Works on:**
- Mac
- Linux
- Windows
- Raspberry Pi
- Cloud servers (AWS, GCP, Azure)
- Docker containers

## Configuration Options

### Change Date Format

```python
# Current: 01/15/2025
date_found = datetime.now().strftime('%m/%d/%Y')

# Alternative: 2025-01-15
date_found = datetime.now().strftime('%Y-%m-%d')
```

### Exclude More Domains

```python
'excluded_domains': [
    'google.com',
    'feedburner.com',
    'bit.ly',  # Add URL shorteners
    'tinyurl.com',
]
```

### Multiple Recipients

```python
'notification_emails': [
    'director@bossprograms.org',
    'grants@bossprograms.org',
    'team@bossprograms.org',
]
```

### Change Sheet Name

```python
'sheet_name': 'Grants 2025',  # If not "Sheet1"
```

## Output Example

```
=== BOSS Grant Tracker ===

Authenticating...
✓ Gmail authenticated
✓ Google Sheets authenticated

Fetching Google Alert emails...
Found 3 unread Google Alert emails

Loading existing grants from sheet...
✓ Loaded 45 existing URLs from sheet

Processing 3 emails...

[1/3] Processing email...
  ✓ Parsed: California Youth STEM Grant Opportunity - Due Apr...
  ✓ Added to sheet: California Youth STEM Grant Opportunity
  ✓ Notification sent to 2 recipients

[2/3] Processing email...
  ✓ Parsed: Los Angeles Foundation Grant for Nonprofits
  ⊘ Duplicate (already in sheet)

[3/3] Processing email...
  ✗ No valid grant URL found

=== Complete ===
Processed: 3 emails
New grants added: 1
Duplicates skipped: 2
```

## Google Sheet Format

Ensure your sheet has these columns (Row 1):

| Date Found | Grant Name | Funder | URL | Status |
|------------|------------|--------|-----|--------|
| 01/15/2025 | CA STEM Grant | Google Alert | https://... | New |

The script automatically fills all columns.

## Troubleshooting

### "Credentials not found"
→ Check that `gmail_credentials.json` and `sheets_credentials.json` are in `~/.credentials/`

### "Access denied"
→ Re-authenticate by deleting token files:
```bash
rm ~/.credentials/gmail_token.pickle ~/.credentials/sheets_token.pickle
```

### No emails fetched
→ Verify Google Alerts are sending to quinnsight23@gmail.com

### Script runs but nothing added
→ Check excluded_domains aren't filtering valid URLs

### Full troubleshooting guide
→ See SETUP.md for comprehensive solutions

## Security

- **Credentials:** Stored locally in `~/.credentials/`
- **OAuth:** Industry-standard authentication
- **Tokens:** Auto-refresh when expired
- **No passwords:** Never stored in code
- **Local only:** No data sent to third parties

**Important:** Never commit credential files to git!

Add to `.gitignore`:
```
.credentials/
*_credentials.json
*_token.pickle
```

## Maintenance

**Weekly:**
- Check logs for errors
- Verify grants are being added

**Monthly:**
- Review and update Google Alert searches
- Archive old grants in sheet

**As Needed:**
- Update excluded_domains if new tracking URLs appear
- Adjust notification recipients
- Customize parsing if email format changes

## Advanced Usage

### Add Logging

```python
import logging

logging.basicConfig(
    filename='grant_tracker.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
```

### Run with Arguments

```python
import argparse

parser = argparse.ArgumentParser()
parser.add_argument('--dry-run', action='store_true', help='Test without modifying sheet')
args = parser.parse_args()
```

### Database Instead of Sheets

Replace Google Sheets calls with:
- SQLite (local database)
- PostgreSQL (production database)
- MongoDB (document database)

### Webhook Notifications

Instead of email, send to:
- Slack webhook
- Discord webhook
- Microsoft Teams webhook
- Custom API endpoint

## Performance

**Typical Run:**
- 3-5 seconds for authentication
- 1-2 seconds per email
- Total: <15 seconds for 10 emails

**API Quotas:**
- Gmail: 1 billion API calls/day (won't hit it)
- Sheets: 500 requests/100 seconds/user (plenty)

**Frequency:**
- Every 5 minutes: 288 runs/day
- Every 15 minutes: 96 runs/day
- Every hour: 24 runs/day

## Cost Analysis

### This Script
- **Hosting:** $0 (runs on your computer)
- **APIs:** $0 (Google free tier)
- **Dependencies:** $0 (open source)
- **Total:** **$0/month**

### n8n Alternative
- **Hosting:** $20-50/month (cloud) or $5/month (VPS)
- **Learning curve:** Higher
- **Maintenance:** More complex
- **Total:** **$20-50/month**

### Savings
**Annual:** $240-600 saved

## Support

- **Setup Guide:** [SETUP.md](SETUP.md)
- **Scheduling:** [SCHEDULING.md](SCHEDULING.md)
- **Issues:** Check error messages in terminal
- **Contact:** quinnsight23@gmail.com

## License

Created for BOSS Programs, a nonprofit serving economically disadvantaged youth in California.

Free to use and modify for nonprofit purposes.

## Credits

Built with:
- **Google APIs** - Gmail and Sheets access
- **BeautifulSoup** - HTML parsing
- **Python** - Simple, powerful scripting

---

## Next Steps

1. **Read [SETUP.md](SETUP.md)** for detailed setup
2. **Configure and test** the script
3. **Set up automation** via [SCHEDULING.md](SCHEDULING.md)
4. **Monitor for a few days** to ensure it works
5. **Customize** as needed

---

**Questions?** Start with SETUP.md, then reach out to quinnsight23@gmail.com

**Ready?** Run `python3 grant_tracker.py` now!
