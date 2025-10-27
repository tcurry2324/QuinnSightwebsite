# Quick Start Guide - BOSS Grant Alert Parser

## Overview

Get your n8n grant tracking workflow up and running in under 15 minutes.

## Prerequisites Checklist

- [ ] n8n instance (cloud or self-hosted)
- [ ] Google account connected to n8n
- [ ] Gmail: quinnsight23@gmail.com
- [ ] Google Sheet: "BOSS Grant Tracker" created
- [ ] Google Alerts configured and sending emails

## 5-Step Setup

### Step 1: Create New Workflow

1. Open n8n
2. Click **"New Workflow"**
3. Name it: "BOSS Grant Alert Parser"

### Step 2: Add Nodes (in order)

1. **Schedule Trigger**
   - Every 5 minutes

2. **Gmail** (Get Many)
   - From: `googlealerts-noreply@google.com`
   - Is Unread: `true`
   - Mark as Read: `true`

3. **Filter**
   - Field: `{{ $json.from }}`
   - Operation: contains
   - Value: `googlealerts-noreply@google.com`

4. **Code** (Run Once for All Items)
   - Copy all code from `google-alert-parser.js`
   - Paste into code editor

5. **Google Sheets** (Lookup)
   - Document: BOSS Grant Tracker
   - Operation: Lookup
   - Lookup Column: URL
   - Lookup Value: `{{ $json.URL }}`

6. **IF**
   - Condition: `{{ $json.URL }}` does not exist

7. **Google Sheets** (Append)
   - Connect to IF "true" output
   - Document: BOSS Grant Tracker
   - Map columns:
     - Date Found → `{{ $json["Date Found"] }}`
     - Grant Name → `{{ $json["Grant Name"] }}`
     - Funder → `{{ $json.Funder }}`
     - URL → `{{ $json.URL }}`
     - Status → `{{ $json.Status }}`

8. **Gmail** (Send)
   - To: (team emails)
   - Subject: `New Grant: {{ $json["Grant Name"] }}`
   - Body: (customize notification message)

### Step 3: Configure Google Sheet

Open "BOSS Grant Tracker" and create these column headers:

| Date Found | Grant Name | Funder | URL | Status |
|------------|------------|--------|-----|--------|

### Step 4: Test Workflow

1. Click **"Execute Workflow"** (test mode)
2. Check each node's output
3. Verify data appears in Google Sheet
4. Confirm notification email is sent

### Step 5: Activate

1. Toggle **"Active"** switch
2. Monitor executions in workflow history
3. Check Google Sheet for new entries

## Google Sheet Setup (Details)

```
Column A: Date Found (format: MM/DD/YYYY)
Column B: Grant Name (text)
Column C: Funder (text - will be "Google Alert")
Column D: URL (text - clickable links)
Column E: Status (text - default "New")
```

## Code Node - Quick Copy

The complete code is in `google-alert-parser.js`. Key functions:

- Decodes base64 email content
- Extracts grant URLs (filters out Google tracking)
- Parses grant titles from email HTML
- Formats dates as MM/DD/YYYY
- Handles errors gracefully

## Filter Node - Quick Copy

**Simple Configuration**:
```
{{ $json.from }} contains googlealerts-noreply@google.com
```

## Common Issues & Fixes

### No emails fetched
→ Check Gmail credentials and "From" filter

### Code returns empty
→ Verify email body extraction in code logs

### All items marked duplicate
→ Check Google Sheet "URL" column name matches exactly

### Wrong date format
→ Modify date formatting in code (line ~130)

## Workflow Diagram

```
Schedule ──→ Gmail ──→ Filter ──→ Code ──→ Lookup ──→ IF ──→ Append ──→ Notify
  (5min)     (Get)    (Alerts)  (Parse)   (Sheet)    (New?)  (Sheet)   (Email)
```

## Testing Checklist

- [ ] Gmail node fetches unread emails
- [ ] Filter passes only Google Alerts
- [ ] Code extracts grant name and URL
- [ ] Lookup finds duplicates correctly
- [ ] IF node routes new vs. duplicate
- [ ] Append adds row to Google Sheet
- [ ] Gmail sends notification email

## Monitoring

Daily:
- Check workflow execution history
- Review Google Sheet for accuracy

Weekly:
- Verify all Google Alerts are active
- Review any failed executions

Monthly:
- Optimize Google Alert search terms
- Archive old grants

## Key Files

- `README.md` - Full documentation
- `google-alert-parser.js` - Code node implementation
- `FILTER-NODE-CONFIG.md` - Filter node details
- `QUICK-START.md` - This file

## Need More Help?

- **Full Documentation**: See README.md
- **Filter Details**: See FILTER-NODE-CONFIG.md
- **n8n Docs**: https://docs.n8n.io
- **Contact**: quinnsight23@gmail.com

---

**Estimated Setup Time**: 10-15 minutes
**Difficulty**: Beginner to Intermediate
**Cost**: Free (with n8n cloud free tier or self-hosted)
