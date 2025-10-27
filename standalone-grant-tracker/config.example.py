"""
Example Configuration File
Copy this to config.py and update with your values
"""

CONFIG = {
    # Gmail settings
    'gmail_address': 'quinnsight23@gmail.com',
    'google_alert_sender': 'googlealerts-noreply@google.com',

    # Google Sheets settings
    # Get spreadsheet_id from your Google Sheet URL:
    # https://docs.google.com/spreadsheets/d/YOUR_SPREADSHEET_ID/edit
    'spreadsheet_id': 'YOUR_SPREADSHEET_ID_HERE',
    'sheet_name': 'Sheet1',

    # Notification settings
    # Add all email addresses that should receive notifications
    'notification_emails': [
        'director@bossprograms.org',
        'grants@bossprograms.org',
    ],

    # URL filtering
    # URLs containing these domains will be ignored
    'excluded_domains': [
        'google.com',
        'feedburner.com',
        'feedproxy.google.com',
        'googlealerts',
        'accounts.google.com',
        'goo.gl',
        'bit.ly',  # Add more URL shorteners as needed
    ],

    # Optional: Custom settings
    'max_emails_per_run': 50,  # Maximum emails to process per run
    'mark_as_read': True,  # Mark processed emails as read
    'send_notifications': True,  # Send email notifications for new grants
}

# How to get your spreadsheet ID:
# 1. Open your Google Sheet
# 2. Look at the URL in your browser
# 3. Copy the ID between /d/ and /edit
# Example: https://docs.google.com/spreadsheets/d/1abc123XYZ456/edit
#          The ID is: 1abc123XYZ456
