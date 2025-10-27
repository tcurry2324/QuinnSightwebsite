# Troubleshooting Guide - BOSS Grant Alert Parser

## Common Issues and Solutions

### 1. Gmail Node Issues

#### Issue: No emails are being fetched

**Symptoms**:
- Gmail node returns 0 items
- Workflow runs but processes nothing

**Solutions**:

✓ **Check Gmail Credentials**
1. Go to Gmail node settings
2. Click "Credentials" dropdown
3. Re-authenticate if necessary
4. Test connection

✓ **Verify Filter Settings**
1. From: `googlealerts-noreply@google.com`
2. Is Unread: `true`
3. Check spelling carefully

✓ **Confirm Google Alerts Are Sending**
1. Log into quinnsight23@gmail.com
2. Check for unread Google Alert emails
3. If none, verify Google Alerts are active at https://www.google.com/alerts

✓ **Check Gmail API Quota**
1. Google has daily API limits
2. If running frequently (every 5 min), you may hit limits
3. Consider reducing frequency to every 15 minutes

#### Issue: Emails fetched but not marked as read

**Solution**:
- Gmail node → Options → Mark as Read: `true`
- Check Gmail API permissions include "modify" scope

---

### 2. Filter Node Issues

#### Issue: Filter blocks all emails

**Symptoms**:
- Gmail node shows items
- Filter node outputs 0 items

**Solutions**:

✓ **Check Field Reference**
```javascript
Correct: {{ $json.from }}
Wrong: {{ $json.sender }} or {{ from }}
```

✓ **Check Operation Type**
- Use "contains" not "equals"
- "contains" is more forgiving of email formatting

✓ **Debug the From Field**
1. Temporarily remove Filter node
2. Check Code node or add a debug output
3. Inspect actual `from` field value
4. It might be formatted as: `"Google Alerts <googlealerts-noreply@google.com>"`

✓ **Simplified Filter**
```javascript
{{ $json.from }} contains googlealerts
```

#### Issue: Filter passes non-Google Alert emails

**Solution**:
Add more specific conditions or use exact match:
```javascript
{{ $json.from }} contains googlealerts-noreply@google.com
```

---

### 3. Code Node Issues

#### Issue: Code node returns empty results

**Symptoms**:
- Code executes without errors
- Returns `[]` (empty array)

**Solutions**:

✓ **Add Debug Logging**

Add this at the start of the code:
```javascript
console.log('Input items count:', items.length);
console.log('First item:', JSON.stringify(items[0], null, 2));
```

Check execution logs to see what's being passed in.

✓ **Check Email Body Extraction**

Add debug logging in `extractEmailBody`:
```javascript
function extractEmailBody(payload) {
  console.log('Payload structure:', JSON.stringify(payload, null, 2));
  // ... rest of function
}
```

✓ **Verify URL Extraction**

The code might be filtering out all URLs. Check excludedDomains:
```javascript
const excludedDomains = [
  'google.com',
  'feedburner.com',
  // Temporarily comment these out to see if URLs are found
];
```

#### Issue: Code node error - "Cannot read property 'payload' of undefined"

**Solution**:
The Gmail node output format might be different. Update extraction:
```javascript
const data = item.json;
const emailBody = extractEmailBody(data.payload || data.body || data);
```

#### Issue: Grant titles are incorrect or generic

**Solutions**:

✓ **Improve Title Extraction**

Modify the `extractGrantTitle` function to be more specific:
```javascript
function extractGrantTitle(content, subject) {
  // Add custom patterns for your specific grant alert formats
  const customPattern = /<title>([^<]+)<\/title>/i;
  const match = content.match(customPattern);
  if (match && match[1]) {
    return match[1].trim();
  }

  // Continue with existing logic...
}
```

✓ **Use Subject Line as Fallback**

The subject line often contains the search query:
```javascript
// Better fallback
if (subject) {
  const cleaned = subject.replace(/Google Alert[:\-\s]*/i, '').trim();
  if (cleaned.length > 5) {
    return cleaned;
  }
}
```

#### Issue: Wrong URLs being extracted (Google tracking links)

**Solution**:

Add more excluded domains:
```javascript
const excludedDomains = [
  'google.com',
  'feedburner.com',
  'feedproxy.google.com',
  'googlealerts',
  'accounts.google.com',
  'goo.gl',  // Google shortener
  'bit.ly',  // Other shorteners (optional)
];
```

Or be more specific about what URLs to accept:
```javascript
function filterValidGrantUrl(urls) {
  for (const url of urls) {
    // Only accept URLs from likely grant domains
    if (url.includes('foundation') ||
        url.includes('grant') ||
        url.includes('.org') ||
        url.includes('.gov')) {
      return url;
    }
  }
  return null;
}
```

---

### 4. Google Sheets Issues

#### Issue: Lookup node can't find duplicates

**Symptoms**:
- All grants are added as new, even duplicates
- IF node always evaluates to "true"

**Solutions**:

✓ **Check Column Names**
- Google Sheet column must be exactly "URL" (case-sensitive)
- No extra spaces
- Column header in Row 1

✓ **Check Lookup Configuration**
```
Lookup Column: URL
Lookup Value: {{ $json.URL }}
```

✓ **Test Lookup Manually**
1. Add a test grant URL to your sheet
2. Run workflow with that URL
3. Check if lookup finds it

✓ **Check Sheet Permissions**
- Google Sheets API must have read access
- Sheet must not be filtered or hidden

#### Issue: Append node fails with "Invalid range"

**Solutions**:

✓ **Check Sheet Name**
- Default: "Sheet1"
- Must match exactly (case-sensitive)

✓ **Check Column Mapping**
```javascript
Date Found: {{ $json["Date Found"] }}
Grant Name: {{ $json["Grant Name"] }}
Funder: {{ $json.Funder }}
URL: {{ $json.URL }}
Status: {{ $json.Status }}
```

✓ **Ensure Headers Exist**
- First row must have column headers
- Headers must match exactly

#### Issue: Data appears in wrong columns

**Solution**:

Check your column order in the sheet matches the append configuration:

**Google Sheet Column Order**:
1. Date Found
2. Grant Name
3. Funder
4. URL
5. Status

**Append Node Mapping** (must match):
```
Column A → Date Found
Column B → Grant Name
Column C → Funder
Column D → URL
Column E → Status
```

---

### 5. IF Node Issues

#### Issue: IF node always goes to "false" path

**Solution**:

The condition might be inverted. Check:
```javascript
Condition: {{ $json.URL }} is empty

// This means: if lookup found NOTHING, then it's NEW
// "is empty" = true when URL is NOT found = NEW grant
```

If using "is not empty", flip the logic or swap the connections.

---

### 6. Gmail Notification Issues

#### Issue: Notification emails not sending

**Solutions**:

✓ **Check Gmail API Permissions**
- Must have "send" permission
- Re-authenticate credentials if needed

✓ **Check Email Format**
```
To: recipient@example.com (not {{ email }})
Subject: Can use expressions: {{ $json["Grant Name"] }}
Message: HTML or plain text
```

✓ **Check Daily Send Limit**
- Gmail API has daily send limits
- Free tier: ~100 emails/day
- If exceeding, consider using a different service

#### Issue: Notification contains wrong data

**Solution**:

Ensure you're referencing the correct JSON fields:
```javascript
Correct: {{ $json["Grant Name"] }}
Wrong: {{ $json.grantName }} or {{ grantName }}
```

---

### 7. Workflow Execution Issues

#### Issue: Workflow doesn't run on schedule

**Solutions**:

✓ **Check Workflow is Active**
- Toggle switch at top should be ON (blue)

✓ **Check n8n Service Status**
- Self-hosted: Ensure n8n is running
- Cloud: Check status page

✓ **Check Execution Mode**
- Settings → Executions → Should be "Regular"

#### Issue: Workflow runs but skips items

**Symptoms**:
- Execution shows success
- But no items processed

**Solutions**:

✓ **Check Node Connections**
- All nodes should be connected in sequence
- No missing arrows

✓ **Check Continue On Fail**
- Nodes might be set to continue even if they fail
- Check each node's settings

✓ **Review Execution Logs**
1. Click workflow execution in history
2. Check each node's input/output
3. Look for empty arrays `[]`

---

### 8. Performance Issues

#### Issue: Workflow is slow

**Solutions**:

✓ **Reduce Gmail Fetch Limit**
```
Current: 50 emails
Reduce to: 10-20 emails
```

✓ **Increase Schedule Interval**
```
Current: Every 5 minutes
Change to: Every 15 minutes
```

✓ **Optimize Code Node**
- Remove unnecessary console.log statements
- Simplify regex patterns

---

## Debug Mode

### Enable Debug Logging

Add this to the top of the Code node:
```javascript
const DEBUG = true;

function debug(message, data) {
  if (DEBUG) {
    console.log(`[DEBUG] ${message}:`, JSON.stringify(data, null, 2));
  }
}

// Then use throughout code:
debug('Input items', items);
debug('Email body extracted', emailBody);
debug('URLs found', urls);
debug('Grant URL', grantUrl);
```

### Check Execution Logs

1. Click on workflow execution in history
2. Click on each node to see input/output
3. Look for errors or unexpected data

### Test with Known Data

1. Create a test Google Alert email
2. Mark it as unread
3. Run workflow manually (not on schedule)
4. Step through each node to verify output

---

## Getting Help

### Information to Provide

When asking for help, include:

1. **Error Message** (exact text)
2. **Node Configuration** (screenshots)
3. **Execution Logs** (relevant parts)
4. **Sample Data** (redacted if necessary)
5. **Steps to Reproduce**

### Where to Get Help

- **n8n Community**: https://community.n8n.io
- **n8n Documentation**: https://docs.n8n.io
- **GitHub Issues**: (for this specific workflow)
- **Email**: quinnsight23@gmail.com

---

## Prevention Best Practices

### Regular Maintenance

- **Weekly**: Check execution logs for errors
- **Monthly**: Review and update Google Alert queries
- **Quarterly**: Audit excluded domains list

### Monitoring

Set up additional notifications for workflow failures:
1. Add Error Trigger node
2. Send notification when workflow fails
3. Include error details in notification

### Backup

Regularly export your workflow:
1. Workflow → ... (menu) → Download
2. Save JSON file to safe location
3. Keep versioned backups

---

**Last Updated**: October 2025
**Version**: 1.0
**Contact**: quinnsight23@gmail.com
