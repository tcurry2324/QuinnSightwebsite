# BOSS Programs Grant Alert Parser - n8n Workflow

## Overview

This n8n workflow automatically processes Google Alert emails for grant opportunities, extracts relevant information, checks for duplicates, and stores them in a Google Sheet while sending notifications to your team.

## Workflow Architecture

```
Schedule Trigger (Every 5 minutes)
    ↓
Gmail: Get Many (Fetch unread emails)
    ↓
Filter Node (Ensure only Google Alerts)
    ↓
Code Node (Parse grant information)
    ↓
Google Sheets: Check Duplicates
    ↓
IF Node (Is new grant?)
    ↓
Google Sheets: Append Row
    ↓
Gmail: Send Notification
```

## Setup Instructions

### Prerequisites

1. **Google Account** with access to:
   - Gmail (quinnsight23@gmail.com)
   - Google Sheets with "BOSS Grant Tracker" spreadsheet
2. **n8n instance** (cloud or self-hosted)
3. **Google Alerts** configured for grant searches

### Step 1: Configure Gmail Node (Get Many)

1. Add a **Gmail** node after your Schedule Trigger
2. Configure with these settings:
   - **Resource**: Message
   - **Operation**: Get Many
   - **Filters**:
     - From: `googlealerts-noreply@google.com`
     - Is Unread: `true`
   - **Limit**: `50` (adjust based on email volume)
   - **Mark as Read**: `true` (after processing)

### Step 2: Add Filter Node

1. Add a **Filter** node after the Gmail node
2. Configure the condition:
   - **Conditions**:
     - Condition 1:
       - Field: `{{ $json.from }}`
       - Operation: `contains`
       - Value: `googlealerts-noreply@google.com`
   - **Combine**: `AND` (if adding more conditions)

**Alternative Configuration** (more strict):
- Field: `{{ $json.labelIds }}`
- Operation: `contains`
- Value: `UNREAD`

AND

- Field: `{{ $json.snippet }}`
- Operation: `not equal`
- Value: `` (ensures email has content)

### Step 3: Add Code Node

1. Add a **Code** node after the Filter node
2. Select **Run Once for All Items** mode
3. Copy the entire contents of `google-alert-parser.js` into the code editor
4. The code will:
   - Extract email body from Gmail's payload structure
   - Parse HTML/plain text content
   - Extract the first valid grant URL (excluding Google tracking links)
   - Extract grant title from email content
   - Format data for Google Sheets insertion

**Code Node Settings**:
- **Mode**: Run Once for All Items
- **Language**: JavaScript
- **Code**: (paste contents from google-alert-parser.js)

### Step 4: Configure Google Sheets Nodes

#### Check Duplicates Node

1. Add **Google Sheets** node
2. Configure:
   - **Resource**: Sheet
   - **Operation**: Lookup
   - **Document**: BOSS Grant Tracker
   - **Sheet**: Sheet1 (or your sheet name)
   - **Lookup Column**: URL
   - **Lookup Value**: `{{ $json.URL }}`

#### IF Node

1. Add **IF** node after the lookup
2. Configure:
   - **Condition**: `{{ $json.URL }}` does not exist
   - This ensures we only add new grants

#### Append Row Node

1. Add **Google Sheets** node (connected to IF node's "true" output)
2. Configure:
   - **Resource**: Sheet
   - **Operation**: Append
   - **Document**: BOSS Grant Tracker
   - **Sheet**: Sheet1 (or your sheet name)
   - **Columns**:
     - Date Found: `{{ $json["Date Found"] }}`
     - Grant Name: `{{ $json["Grant Name"] }}`
     - Funder: `{{ $json.Funder }}`
     - URL: `{{ $json.URL }}`
     - Status: `{{ $json.Status }}`

### Step 5: Configure Gmail Notification Node

1. Add **Gmail** node (after Append Row)
2. Configure:
   - **Resource**: Message
   - **Operation**: Send
   - **To**: (your team email addresses)
   - **Subject**: `New Grant Opportunity Found: {{ $json["Grant Name"] }}`
   - **Message**:
     ```
     A new grant opportunity has been found and added to the BOSS Grant Tracker:

     Grant Name: {{ $json["Grant Name"] }}
     Date Found: {{ $json["Date Found"] }}
     URL: {{ $json.URL }}
     Status: {{ $json.Status }}

     Please review and update the tracker accordingly.
     ```
   - **Format**: HTML or Text

## Google Sheet Structure

Ensure your "BOSS Grant Tracker" Google Sheet has these columns (in order):

1. **Date Found** - Format: MM/DD/YYYY
2. **Grant Name** - Text
3. **Funder** - Text (will be "Google Alert" for automated entries)
4. **URL** - Text (clickable link)
5. **Status** - Text (default: "New")

## Testing the Workflow

### Test Mode

1. **Activate** the workflow
2. Send yourself a test Google Alert or wait for a real one
3. Check the execution log in n8n:
   - Verify Gmail node fetches the email
   - Check Filter node passes the email
   - Review Code node output for extracted data
   - Confirm Google Sheets nodes work correctly

### Common Test Scenarios

1. **Empty Email**: Code should skip and return empty array
2. **Multiple Alerts**: Should process each one separately
3. **Duplicate URL**: IF node should block duplicate from being added
4. **No Valid URL**: Code should skip the email

## Troubleshooting

### Issue: No emails fetched

**Solution**:
- Check Gmail node credentials
- Verify Google Alerts are sending to quinnsight23@gmail.com
- Check "From" filter is correctly set

### Issue: Code node returns empty results

**Solutions**:
- Check email body is being extracted (add console.log in code)
- Verify email contains valid URLs (not just Google links)
- Check for base64 encoding issues

### Issue: All items marked as duplicates

**Solution**:
- Verify "URL" column name in Google Sheet matches exactly
- Check Google Sheets lookup node configuration
- Ensure lookup is searching the correct column

### Issue: Date format wrong

**Solution**:
- Code uses MM/DD/YYYY format by default
- Modify date formatting in code if needed:
  ```javascript
  const dateFound = `${now.getFullYear()}-${(now.getMonth() + 1).toString().padStart(2, '0')}-${now.getDate().toString().padStart(2, '0')}`;
  ```

## Customization Options

### Modify Excluded Domains

In `google-alert-parser.js`, update the `excludedDomains` array:

```javascript
const excludedDomains = [
  'google.com',
  'feedburner.com',
  'feedproxy.google.com',
  'googlealerts',
  'accounts.google.com',
  // Add more domains to exclude
];
```

### Change Date Format

Modify the date formatting section in the code:

```javascript
// Current: MM/DD/YYYY
const dateFound = `${(now.getMonth() + 1).toString().padStart(2, '0')}/${now.getDate().toString().padStart(2, '0')}/${now.getFullYear()}`;

// Alternative: YYYY-MM-DD
const dateFound = `${now.getFullYear()}-${(now.getMonth() + 1).toString().padStart(2, '0')}-${now.getDate().toString().padStart(2, '0')}`;
```

### Adjust Schedule

Modify the Schedule Trigger:
- **Every 5 minutes**: Current setting (12 times/hour)
- **Every 15 minutes**: More conservative (4 times/hour)
- **Every hour**: Low volume (24 times/day)

Consider Gmail API quota limits when choosing frequency.

## Google Alert Search Queries

Your current 12 Google Alert searches:

1. "STEAM grants" OR "STEM grants" nonprofit youth California
2. "youth development grants" California "middle school" OR "high school"
3. foundation grants "Los Angeles" OR "Long Beach" youth nonprofit RFP
4. (Plus 9 more configured alerts)

## Workflow Maintenance

### Weekly Tasks

- Review Google Sheets for any parsing errors
- Check n8n execution logs for failures
- Verify all Google Alerts are still active

### Monthly Tasks

- Review and refine Google Alert search terms
- Archive old grants in Google Sheets
- Update team notification list if needed

### Quarterly Tasks

- Analyze grant success rates
- Optimize search terms based on quality of results
- Review and update excluded domains list

## Support and Resources

- **n8n Documentation**: https://docs.n8n.io
- **Gmail Node**: https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.gmail
- **Google Sheets Node**: https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.googlesheets
- **Code Node**: https://docs.n8n.io/code-examples/

## License

This workflow is created for BOSS Programs and is intended for nonprofit use.

---

**Questions or Issues?**
Contact: quinnsight23@gmail.com
