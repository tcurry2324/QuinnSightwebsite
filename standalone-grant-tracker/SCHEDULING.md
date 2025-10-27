# Scheduling Guide - Automated Grant Tracker

## Overview

Once you've set up the script, you'll want it to run automatically. Here are several options depending on your setup.

## Option 1: Cron (Mac/Linux) ⭐ Recommended for Mac/Linux

### What is Cron?

Cron is a built-in scheduler on Mac and Linux that runs commands at specified times.

### Setup

1. **Find Python path:**
   ```bash
   which python3
   ```
   Example output: `/usr/bin/python3` or `/usr/local/bin/python3`

2. **Find script path:**
   ```bash
   cd standalone-grant-tracker
   pwd
   ```
   Example output: `/Users/yourname/QuinnSightwebsite/standalone-grant-tracker`

3. **Edit crontab:**
   ```bash
   crontab -e
   ```

4. **Add this line** (press `i` to insert, modify paths as needed):
   ```
   */5 * * * * /usr/bin/python3 /path/to/standalone-grant-tracker/grant_tracker.py >> /path/to/standalone-grant-tracker/logs.txt 2>&1
   ```

   Replace:
   - `/usr/bin/python3` with your Python path from step 1
   - `/path/to/standalone-grant-tracker/` with your path from step 2

5. **Save and exit:**
   - Press `ESC`
   - Type `:wq`
   - Press `ENTER`

6. **Verify cron job:**
   ```bash
   crontab -l
   ```

### Cron Schedule Examples

```bash
# Every 5 minutes
*/5 * * * * /usr/bin/python3 /path/to/grant_tracker.py

# Every 15 minutes
*/15 * * * * /usr/bin/python3 /path/to/grant_tracker.py

# Every hour
0 * * * * /usr/bin/python3 /path/to/grant_tracker.py

# Every day at 9 AM
0 9 * * * /usr/bin/python3 /path/to/grant_tracker.py

# Every weekday at 9 AM and 2 PM
0 9,14 * * 1-5 /usr/bin/python3 /path/to/grant_tracker.py
```

### View Logs

```bash
tail -f /path/to/standalone-grant-tracker/logs.txt
```

### Stop Cron Job

```bash
crontab -e
# Delete the line or comment it out with #
```

---

## Option 2: Task Scheduler (Windows) ⭐ Recommended for Windows

### Setup

1. **Open Task Scheduler:**
   - Press `Win + R`
   - Type: `taskschd.msc`
   - Press Enter

2. **Create Basic Task:**
   - Click "Create Basic Task" in right panel
   - Name: "BOSS Grant Tracker"
   - Description: "Automated grant tracking from Google Alerts"
   - Click "Next"

3. **Trigger:**
   - Select "Daily"
   - Click "Next"
   - Set start date and time
   - Click "Next"

4. **Action:**
   - Select "Start a program"
   - Click "Next"

5. **Program Settings:**
   - Program/script: Browse to `python.exe`
     - Usually: `C:\Python3\python.exe` or `C:\Users\YourName\AppData\Local\Programs\Python\Python311\python.exe`
   - Add arguments: Full path to `grant_tracker.py`
     - Example: `C:\Users\YourName\QuinnSightwebsite\standalone-grant-tracker\grant_tracker.py`
   - Start in: Directory containing the script
     - Example: `C:\Users\YourName\QuinnSightwebsite\standalone-grant-tracker`
   - Click "Next"

6. **Finish:**
   - Check "Open the Properties dialog"
   - Click "Finish"

7. **Configure for Repeat:**
   - In Properties → Triggers tab
   - Click "Edit"
   - Check "Repeat task every"
   - Select: 5 minutes
   - Duration: Indefinitely
   - Click "OK"

8. **Test:**
   - Right-click task → "Run"
   - Check if it runs successfully

### View Logs

Create a batch file `run_tracker.bat`:
```batch
@echo off
python C:\path\to\grant_tracker.py >> C:\path\to\logs.txt 2>&1
```

Update Task Scheduler to run this batch file instead.

---

## Option 3: Always-On Computer

### Raspberry Pi (Recommended for 24/7 operation)

**Advantages:**
- Low power consumption (~$5/year electricity)
- Always on
- Cheap (~$35 for Raspberry Pi Zero 2 W)
- Silent operation

**Setup:**

1. **Install Raspberry Pi OS**
2. **Install Python and dependencies:**
   ```bash
   sudo apt update
   sudo apt install python3 python3-pip
   pip3 install -r requirements.txt
   ```
3. **Copy script to Pi:**
   ```bash
   scp -r standalone-grant-tracker pi@raspberrypi.local:~/
   ```
4. **Set up cron** (same as Option 1)
5. **Done!** Runs 24/7 automatically

### Old Laptop/Desktop

- Install Linux or use existing OS
- Follow setup instructions
- Use cron (Linux/Mac) or Task Scheduler (Windows)
- Keep computer running 24/7

---

## Option 4: Cloud Functions (Serverless) ⭐ Most Reliable

### Google Cloud Functions

**Advantages:**
- No server to manage
- Scales automatically
- Free tier (2M invocations/month)
- Built-in monitoring

**Setup:**

1. **Create Cloud Function:**
   - Go to https://console.cloud.google.com/functions
   - Click "Create Function"
   - Name: `boss-grant-tracker`
   - Region: `us-central1`
   - Trigger: Cloud Scheduler (HTTP)
   - Memory: 256 MB
   - Runtime: Python 3.11

2. **Upload Code:**
   - Copy `grant_tracker.py` content
   - Paste into inline editor
   - Entry point: `main`

3. **Add requirements.txt:**
   - Add tab for `requirements.txt`
   - Copy contents from your local file

4. **Modify for Cloud Function:**

   Add this function at the end of `grant_tracker.py`:
   ```python
   def cloud_function_handler(request):
       """Entry point for Cloud Function"""
       tracker = GrantTracker()
       tracker.run()
       return 'Success', 200
   ```

5. **Set up Cloud Scheduler:**
   - Go to Cloud Scheduler
   - Create job
   - Name: `grant-tracker-schedule`
   - Frequency: `*/5 * * * *` (every 5 minutes)
   - Target: HTTP
   - URL: Your Cloud Function URL
   - Click "Create"

6. **Configure Secrets:**
   - Store credentials in Google Secret Manager
   - Grant Cloud Function access to secrets

**Cost:** Free for typical usage (within free tier)

### AWS Lambda

Similar to Google Cloud Functions:
- Use EventBridge for scheduling
- Deploy Python function
- Store credentials in AWS Secrets Manager
- Free tier: 1M requests/month

---

## Option 5: GitHub Actions (Free & Easy)

**Advantages:**
- Completely free
- No server needed
- Version controlled
- Easy setup

**Setup:**

1. **Create `.github/workflows/grant-tracker.yml`:**

```yaml
name: Grant Tracker

on:
  schedule:
    # Every 5 minutes
    - cron: '*/5 * * * *'
  workflow_dispatch:  # Manual trigger

jobs:
  track-grants:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v3

    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'

    - name: Install dependencies
      run: |
        cd standalone-grant-tracker
        pip install -r requirements.txt

    - name: Run tracker
      env:
        GMAIL_CREDS: ${{ secrets.GMAIL_CREDS }}
        SHEETS_CREDS: ${{ secrets.SHEETS_CREDS }}
      run: |
        echo "$GMAIL_CREDS" > ~/.credentials/gmail_credentials.json
        echo "$SHEETS_CREDS" > ~/.credentials/sheets_credentials.json
        cd standalone-grant-tracker
        python grant_tracker.py
```

2. **Add Secrets:**
   - Go to GitHub repo → Settings → Secrets
   - Add `GMAIL_CREDS` (contents of gmail_credentials.json)
   - Add `SHEETS_CREDS` (contents of sheets_credentials.json)

3. **Push to GitHub:**
   ```bash
   git add .github/workflows/grant-tracker.yml
   git commit -m "Add GitHub Actions workflow"
   git push
   ```

4. **Done!** Runs automatically every 5 minutes

**Limitations:**
- Maximum frequency: Every 5 minutes
- Must be public repo OR have GitHub Pro

---

## Comparison

| Option | Cost | Reliability | Ease of Setup | Best For |
|--------|------|-------------|---------------|----------|
| **Cron (Mac/Linux)** | Free | High (if computer on) | Easy | Personal computer |
| **Task Scheduler (Windows)** | Free | High (if computer on) | Easy | Personal computer |
| **Raspberry Pi** | ~$50 one-time | Very High | Medium | Dedicated 24/7 |
| **Cloud Functions** | Free tier | Very High | Medium | Production use |
| **GitHub Actions** | Free | High | Easy | Open source projects |

## Recommended Approach

### For Testing
→ **Cron** or **Task Scheduler** on your personal computer

### For Production
→ **Raspberry Pi** (reliable, cheap, local) or **Cloud Functions** (serverless, managed)

### For Open Source
→ **GitHub Actions** (free, version controlled)

---

## Monitoring

### Check if Script is Running

**Cron/Task Scheduler:**
```bash
# Check logs
tail -f logs.txt

# Check process
ps aux | grep grant_tracker.py
```

**Cloud Functions:**
- Check Cloud Console logs
- Set up monitoring alerts

**GitHub Actions:**
- View workflow runs in GitHub repo

### Set Up Alerts

**Email on Failure:**

Modify `grant_tracker.py` to send email if errors occur:

```python
import smtplib
from email.mime.text import MIMEText

def send_error_alert(error_message):
    msg = MIMEText(f"Grant tracker failed: {error_message}")
    msg['Subject'] = 'ALERT: Grant Tracker Failed'
    msg['From'] = 'quinnsight23@gmail.com'
    msg['To'] = 'admin@example.com'

    # Send via Gmail SMTP
    # (Configure SMTP settings)
```

**Monitoring Service:**
- Use a service like UptimeRobot to ping a health check endpoint
- Get notified if script hasn't run recently

---

## Troubleshooting Scheduling

### Cron Job Not Running

**Check cron service:**
```bash
# Mac
sudo launchctl list | grep cron

# Linux
sudo systemctl status cron
```

**Check logs:**
```bash
# Mac
tail -f /var/mail/$USER

# Linux
grep CRON /var/log/syslog
```

**Test manually:**
```bash
/usr/bin/python3 /full/path/to/grant_tracker.py
```

### Task Scheduler Not Running

- Check "Task Scheduler Library" for your task
- View "History" tab for execution logs
- Ensure "Run whether user is logged on or not" is checked
- Check "Conditions" tab (uncheck "Start only if on AC power")

### Cloud Function Errors

- Check Cloud Console logs
- Verify environment variables
- Test with manual trigger first
- Check IAM permissions

---

## Best Practices

1. **Start Simple** - Use cron or Task Scheduler first
2. **Monitor Logs** - Check regularly for first week
3. **Test Changes** - Run manually before deploying
4. **Keep Backups** - Export Google Sheet regularly
5. **Document Changes** - Note any customizations

---

**Questions?** Contact quinnsight23@gmail.com
