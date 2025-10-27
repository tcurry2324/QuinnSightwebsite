#!/usr/bin/env python3
"""
BOSS Programs - Automated Grant Tracker
Fetches Google Alert emails, extracts grant info, updates Google Sheet, sends notifications
"""

import os
import re
import base64
from datetime import datetime
from email.mime.text import MIMEText
from typing import List, Dict, Optional
import pickle
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from bs4 import BeautifulSoup

# Gmail API scopes
GMAIL_SCOPES = ['https://www.googleapis.com/auth/gmail.modify']
# Google Sheets API scopes
SHEETS_SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

# Configuration
CONFIG = {
    'gmail_address': 'quinnsight23@gmail.com',
    'google_alert_sender': 'googlealerts-noreply@google.com',
    'spreadsheet_id': 'YOUR_SPREADSHEET_ID_HERE',  # Get from Google Sheet URL
    'sheet_name': 'Sheet1',
    'notification_emails': ['team@example.com'],  # List of emails to notify
    'excluded_domains': [
        'google.com',
        'feedburner.com',
        'feedproxy.google.com',
        'googlealerts',
        'accounts.google.com',
        'goo.gl'
    ]
}


class GrantTracker:
    """Main class for automated grant tracking"""

    def __init__(self):
        self.gmail_service = None
        self.sheets_service = None
        self.credentials_dir = Path.home() / '.credentials'
        self.credentials_dir.mkdir(exist_ok=True)

    def authenticate_gmail(self):
        """Authenticate with Gmail API"""
        creds = None
        token_path = self.credentials_dir / 'gmail_token.pickle'

        # Load existing credentials
        if token_path.exists():
            with open(token_path, 'rb') as token:
                creds = pickle.load(token)

        # Refresh or get new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not (self.credentials_dir / 'gmail_credentials.json').exists():
                    raise FileNotFoundError(
                        "gmail_credentials.json not found. "
                        "Please download from Google Cloud Console."
                    )
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_dir / 'gmail_credentials.json',
                    GMAIL_SCOPES
                )
                creds = flow.run_local_server(port=0)

            # Save credentials for next run
            with open(token_path, 'wb') as token:
                pickle.dump(creds, token)

        self.gmail_service = build('gmail', 'v1', credentials=creds)
        print("✓ Gmail authenticated")

    def authenticate_sheets(self):
        """Authenticate with Google Sheets API"""
        creds = None
        token_path = self.credentials_dir / 'sheets_token.pickle'

        # Load existing credentials
        if token_path.exists():
            with open(token_path, 'rb') as token:
                creds = pickle.load(token)

        # Refresh or get new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not (self.credentials_dir / 'sheets_credentials.json').exists():
                    raise FileNotFoundError(
                        "sheets_credentials.json not found. "
                        "Please download from Google Cloud Console."
                    )
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_dir / 'sheets_credentials.json',
                    SHEETS_SCOPES
                )
                creds = flow.run_local_server(port=0)

            # Save credentials for next run
            with open(token_path, 'wb') as token:
                pickle.dump(creds, token)

        self.sheets_service = build('sheets', 'v4', credentials=creds)
        print("✓ Google Sheets authenticated")

    def fetch_google_alerts(self) -> List[Dict]:
        """Fetch unread Google Alert emails"""
        try:
            # Search for unread emails from Google Alerts
            query = f'from:{CONFIG["google_alert_sender"]} is:unread'
            results = self.gmail_service.users().messages().list(
                userId='me',
                q=query,
                maxResults=50
            ).execute()

            messages = results.get('messages', [])
            print(f"Found {len(messages)} unread Google Alert emails")

            return messages
        except HttpError as error:
            print(f"Error fetching emails: {error}")
            return []

    def get_message_details(self, message_id: str) -> Optional[Dict]:
        """Get full message details"""
        try:
            message = self.gmail_service.users().messages().get(
                userId='me',
                id=message_id,
                format='full'
            ).execute()
            return message
        except HttpError as error:
            print(f"Error getting message {message_id}: {error}")
            return None

    def extract_email_body(self, payload: Dict) -> str:
        """Extract email body from Gmail payload"""
        body = ""

        # Check if body is directly in payload
        if 'body' in payload and 'data' in payload['body']:
            body = base64.urlsafe_b64decode(payload['body']['data']).decode('utf-8')
            return body

        # Check multipart email
        if 'parts' in payload:
            for part in payload['parts']:
                # Prefer HTML content
                if part['mimeType'] == 'text/html' and 'data' in part['body']:
                    body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                    return body

                # Fallback to plain text
                if part['mimeType'] == 'text/plain' and 'data' in part['body'] and not body:
                    body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')

                # Check nested parts
                if 'parts' in part:
                    nested_body = self.extract_email_body(part)
                    if nested_body:
                        return nested_body

        return body

    def extract_urls(self, html_content: str) -> List[str]:
        """Extract all URLs from HTML content"""
        urls = []

        # Parse HTML
        soup = BeautifulSoup(html_content, 'html.parser')

        # Find all anchor tags
        for link in soup.find_all('a', href=True):
            urls.append(link['href'])

        # Also find plain text URLs
        url_pattern = r'https?://[^\s<>"\']+|www\.[^\s<>"\']+'
        text_urls = re.findall(url_pattern, html_content)
        urls.extend(text_urls)

        return urls

    def filter_valid_grant_url(self, urls: List[str]) -> Optional[str]:
        """Filter to get first valid grant URL (not Google tracking)"""
        for url in urls:
            url_lower = url.lower()

            # Check if URL should be excluded
            is_excluded = any(domain in url_lower for domain in CONFIG['excluded_domains'])

            if not is_excluded and url.startswith('http'):
                # Clean tracking parameters
                return self.clean_url(url)

        return None

    def clean_url(self, url: str) -> str:
        """Remove tracking parameters from URL"""
        # Remove common tracking parameters
        tracking_params = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term']

        for param in tracking_params:
            url = re.sub(f'[?&]{param}=[^&]*', '', url)

        # Clean up any leftover ? or &
        url = re.sub(r'\?&', '?', url)
        url = re.sub(r'\?$', '', url)
        url = re.sub(r'&$', '', url)

        return url

    def extract_grant_title(self, html_content: str, subject: str) -> str:
        """Extract grant title from email content"""
        soup = BeautifulSoup(html_content, 'html.parser')

        # Try bold/strong tags
        for tag in soup.find_all(['b', 'strong', 'h1', 'h2', 'h3']):
            text = tag.get_text().strip()
            if len(text) > 10 and 'google alert' not in text.lower():
                return text

        # Try first non-empty paragraph
        for p in soup.find_all('p'):
            text = p.get_text().strip()
            if (len(text) > 10 and
                'google alert' not in text.lower() and
                'unsubscribe' not in text.lower() and
                'http' not in text.lower()):
                return text

        # Fallback to subject line
        if subject:
            cleaned = re.sub(r'Google Alert[:\-\s]*', '', subject, flags=re.IGNORECASE)
            if len(cleaned) > 5:
                return cleaned.strip()

        return 'Grant Opportunity'

    def parse_grant_email(self, message: Dict) -> Optional[Dict]:
        """Parse email to extract grant information"""
        try:
            payload = message.get('payload', {})
            headers = payload.get('headers', [])

            # Get subject
            subject = ''
            for header in headers:
                if header['name'] == 'Subject':
                    subject = header['value']
                    break

            # Extract email body
            body = self.extract_email_body(payload)

            if not body:
                print(f"  ✗ No body found in email")
                return None

            # Extract URLs
            urls = self.extract_urls(body)
            grant_url = self.filter_valid_grant_url(urls)

            if not grant_url:
                print(f"  ✗ No valid grant URL found")
                return None

            # Extract grant title
            grant_title = self.extract_grant_title(body, subject)

            # Format date
            date_found = datetime.now().strftime('%m/%d/%Y')

            grant_data = {
                'Date Found': date_found,
                'Grant Name': grant_title,
                'Funder': 'Google Alert',
                'URL': grant_url,
                'Status': 'New',
                'message_id': message['id']
            }

            print(f"  ✓ Parsed: {grant_title[:50]}...")
            return grant_data

        except Exception as e:
            print(f"  ✗ Error parsing email: {e}")
            return None

    def get_existing_urls(self) -> List[str]:
        """Get list of existing URLs from Google Sheet"""
        try:
            # Read URL column (column D)
            result = self.sheets_service.spreadsheets().values().get(
                spreadsheetId=CONFIG['spreadsheet_id'],
                range=f"{CONFIG['sheet_name']}!D:D"
            ).execute()

            values = result.get('values', [])

            # Skip header row and extract URLs
            urls = [row[0] for row in values[1:] if row]

            print(f"✓ Loaded {len(urls)} existing URLs from sheet")
            return urls

        except HttpError as error:
            print(f"Error reading sheet: {error}")
            return []

    def add_grant_to_sheet(self, grant: Dict) -> bool:
        """Add new grant to Google Sheet"""
        try:
            # Prepare row data
            row = [
                grant['Date Found'],
                grant['Grant Name'],
                grant['Funder'],
                grant['URL'],
                grant['Status']
            ]

            # Append to sheet
            self.sheets_service.spreadsheets().values().append(
                spreadsheetId=CONFIG['spreadsheet_id'],
                range=f"{CONFIG['sheet_name']}!A:E",
                valueInputOption='RAW',
                body={'values': [row]}
            ).execute()

            print(f"  ✓ Added to sheet: {grant['Grant Name'][:50]}...")
            return True

        except HttpError as error:
            print(f"  ✗ Error adding to sheet: {error}")
            return False

    def send_notification(self, grant: Dict):
        """Send email notification for new grant"""
        try:
            for recipient in CONFIG['notification_emails']:
                # Create message
                subject = f"New Grant Found: {grant['Grant Name']}"
                body = f"""
A new grant opportunity has been found and added to the BOSS Grant Tracker:

Grant Name: {grant['Grant Name']}
Date Found: {grant['Date Found']}
URL: {grant['URL']}
Status: {grant['Status']}

Please review and update the tracker accordingly.

---
Automated by BOSS Grant Tracker
                """

                message = MIMEText(body)
                message['to'] = recipient
                message['subject'] = subject

                # Encode message
                raw = base64.urlsafe_b64encode(message.as_bytes()).decode()

                # Send email
                self.gmail_service.users().messages().send(
                    userId='me',
                    body={'raw': raw}
                ).execute()

            print(f"  ✓ Notification sent to {len(CONFIG['notification_emails'])} recipients")

        except HttpError as error:
            print(f"  ✗ Error sending notification: {error}")

    def mark_as_read(self, message_id: str):
        """Mark email as read"""
        try:
            self.gmail_service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
        except HttpError as error:
            print(f"  ✗ Error marking as read: {error}")

    def run(self):
        """Main execution flow"""
        print("\n=== BOSS Grant Tracker ===\n")

        # Authenticate
        print("Authenticating...")
        self.authenticate_gmail()
        self.authenticate_sheets()

        # Fetch Google Alert emails
        print("\nFetching Google Alert emails...")
        messages = self.fetch_google_alerts()

        if not messages:
            print("No new Google Alerts found.")
            return

        # Get existing URLs to check duplicates
        print("\nLoading existing grants from sheet...")
        existing_urls = self.get_existing_urls()

        # Process each message
        print(f"\nProcessing {len(messages)} emails...")
        new_grants_count = 0

        for i, message in enumerate(messages, 1):
            print(f"\n[{i}/{len(messages)}] Processing email...")

            # Get full message details
            full_message = self.get_message_details(message['id'])
            if not full_message:
                continue

            # Parse grant information
            grant = self.parse_grant_email(full_message)
            if not grant:
                # Mark as read even if we couldn't parse it
                self.mark_as_read(message['id'])
                continue

            # Check if URL already exists
            if grant['URL'] in existing_urls:
                print(f"  ⊘ Duplicate (already in sheet)")
                self.mark_as_read(message['id'])
                continue

            # Add to sheet
            if self.add_grant_to_sheet(grant):
                existing_urls.append(grant['URL'])
                new_grants_count += 1

                # Send notification
                self.send_notification(grant)

            # Mark email as read
            self.mark_as_read(message['id'])

        print(f"\n=== Complete ===")
        print(f"Processed: {len(messages)} emails")
        print(f"New grants added: {new_grants_count}")
        print(f"Duplicates skipped: {len(messages) - new_grants_count}")


def main():
    """Main entry point"""
    tracker = GrantTracker()
    tracker.run()


if __name__ == '__main__':
    main()
