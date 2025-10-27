/**
 * n8n Code Node - Google Alert Grant Parser
 *
 * This code extracts grant information from Google Alert emails
 * and formats them for insertion into Google Sheets.
 *
 * Input: Gmail message items from n8n Gmail node
 * Output: Structured grant data with Date Found, Grant Name, Funder, URL, Status
 */

// Helper function to decode base64
function decodeBase64(data) {
  try {
    return Buffer.from(data, 'base64').toString('utf-8');
  } catch (error) {
    console.error('Error decoding base64:', error);
    return '';
  }
}

// Helper function to extract email body from Gmail payload
function extractEmailBody(payload) {
  let body = '';

  // Check if body is directly in payload
  if (payload.body && payload.body.data) {
    body = decodeBase64(payload.body.data);
    return body;
  }

  // Check if body is in parts (multipart email)
  if (payload.parts && Array.isArray(payload.parts)) {
    for (const part of payload.parts) {
      // Prefer HTML content
      if (part.mimeType === 'text/html' && part.body && part.body.data) {
        body = decodeBase64(part.body.data);
        return body;
      }

      // Fallback to plain text
      if (part.mimeType === 'text/plain' && part.body && part.body.data && !body) {
        body = decodeBase64(part.body.data);
      }

      // Check nested parts (for complex multipart emails)
      if (part.parts && Array.isArray(part.parts)) {
        const nestedBody = extractEmailBody(part);
        if (nestedBody) {
          return nestedBody;
        }
      }
    }
  }

  return body;
}

// Helper function to extract URLs from HTML or plain text
function extractUrls(content) {
  const urls = [];

  // Extract URLs from HTML anchor tags
  const htmlLinkRegex = /<a[^>]+href=["']([^"']+)["'][^>]*>/gi;
  let match;
  while ((match = htmlLinkRegex.exec(content)) !== null) {
    urls.push(match[1]);
  }

  // Also extract plain text URLs
  const plainUrlRegex = /https?:\/\/[^\s<>"]+/gi;
  const plainMatches = content.match(plainUrlRegex);
  if (plainMatches) {
    urls.push(...plainMatches);
  }

  return urls;
}

// Helper function to filter out Google tracking URLs
function filterValidGrantUrl(urls) {
  const excludedDomains = [
    'google.com',
    'feedburner.com',
    'feedproxy.google.com',
    'googlealerts',
    'accounts.google.com'
  ];

  for (const url of urls) {
    const isExcluded = excludedDomains.some(domain => url.toLowerCase().includes(domain));
    if (!isExcluded && url.startsWith('http')) {
      return url;
    }
  }

  return null;
}

// Helper function to extract grant title from email
function extractGrantTitle(content, subject) {
  // Try to extract title from HTML
  const titlePatterns = [
    /<b>([^<]+)<\/b>/i,  // Bold text
    /<strong>([^<]+)<\/strong>/i,  // Strong text
    /<h[1-6][^>]*>([^<]+)<\/h[1-6]>/i,  // Headers
  ];

  for (const pattern of titlePatterns) {
    const match = content.match(pattern);
    if (match && match[1]) {
      const title = match[1].trim();
      // Make sure it's not just "Google Alert" or similar
      if (title.length > 10 && !title.toLowerCase().includes('google alert')) {
        return title;
      }
    }
  }

  // Try to extract from plain text (first non-empty line after Google Alert header)
  const lines = content.split('\n');
  for (let i = 0; i < Math.min(lines.length, 20); i++) {
    const line = lines[i].replace(/<[^>]+>/g, '').trim();
    if (line.length > 10 &&
        !line.toLowerCase().includes('google alert') &&
        !line.toLowerCase().includes('unsubscribe') &&
        !line.toLowerCase().includes('http')) {
      return line;
    }
  }

  // Fallback to subject line
  if (subject && subject.includes('Google Alert')) {
    return subject.replace(/Google Alert[:\-\s]*/i, '').trim();
  }

  return 'Grant Opportunity';
}

// Helper function to clean up URLs (remove tracking parameters)
function cleanUrl(url) {
  try {
    const urlObj = new URL(url);
    // Remove common tracking parameters
    const trackingParams = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'];
    trackingParams.forEach(param => urlObj.searchParams.delete(param));
    return urlObj.toString();
  } catch (error) {
    return url;
  }
}

// Main processing logic
const items = $input.all();
const results = [];

for (const item of items) {
  try {
    const data = item.json;

    // Extract email body
    const emailBody = extractEmailBody(data.payload || data);

    if (!emailBody) {
      console.log('No email body found, skipping item');
      continue;
    }

    // Extract URLs from email
    const urls = extractUrls(emailBody);

    // Filter to get valid grant URL
    const grantUrl = filterValidGrantUrl(urls);

    if (!grantUrl) {
      console.log('No valid grant URL found, skipping item');
      continue;
    }

    // Extract grant title
    const grantTitle = extractGrantTitle(emailBody, data.subject || '');

    // Clean the URL
    const cleanedUrl = cleanUrl(grantUrl);

    // Get current date in MM/DD/YYYY format
    const now = new Date();
    const dateFound = `${(now.getMonth() + 1).toString().padStart(2, '0')}/${now.getDate().toString().padStart(2, '0')}/${now.getFullYear()}`;

    // Create output object matching Google Sheet columns
    results.push({
      json: {
        'Date Found': dateFound,
        'Grant Name': grantTitle,
        'Funder': 'Google Alert',
        'URL': cleanedUrl,
        'Status': 'New'
      }
    });

  } catch (error) {
    console.error('Error processing item:', error);
    // Continue processing other items even if one fails
    continue;
  }
}

// Return results or empty array if no valid grants found
return results.length > 0 ? results : [];
