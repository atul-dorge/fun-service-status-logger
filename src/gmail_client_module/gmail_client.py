"""Gmail API client for fetching emails."""
import logging
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from typing import List, Dict, Any
from pathlib import Path
import base64
import json

logger = logging.getLogger(__name__)


class GmailClient:
    """Client for interacting with Gmail API."""
    
    def __init__(self, credentials_file: str, token_file: str, scopes: List[str]):
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.scopes = scopes
        self.service = self._authenticate()
    
    def _authenticate(self):
        """Authenticate and return Gmail service."""
        creds = None
        token_path = Path(self.token_file)
        
        if token_path.exists():
            creds = Credentials.from_authorized_user_file(self.token_file, self.scopes)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, self.scopes)
                creds = flow.run_local_server(port=9090)
            
            with open(self.token_file, 'w') as token:
                token.write(creds.to_json())
        
        return build('gmail', 'v1', credentials=creds)
    
    def get_unread_emails_by_label(self, label: str) -> List[Dict[str, Any]]:
        """Get unread emails with a specific label."""
        try:
            # First, get the label ID from label name
            labels = self.service.users().labels().list(userId='me').execute()
            label_id = None
            for lbl in labels.get('labels', []):
                if lbl['name'] == label:
                    label_id = lbl['id']
                    break
            
            if not label_id:
                logger.warning(f"Label '{label}' not found")
                return []
            
            # List messages with label
            results = self.service.users().messages().list(
                userId='me',
                labelIds=[label_id],
                q='is:unread'
            ).execute()
            
            messages = results.get('messages', [])
            emails = []
            
            for msg in messages:
                email_data = self.service.users().messages().get(
                    userId='me', id=msg['id'], format='full').execute()
                parsed_email = self._parse_email(email_data)
                if parsed_email:
                    emails.append(parsed_email)
            
            return emails
        except Exception as e:
            logger.error(f"Error fetching emails: {e}")
            return []
    
    def _parse_email(self, email_data: Dict) -> Dict[str, Any]:
        """Parse email data into a structured format."""
        payload = email_data['payload']
        headers = payload.get('headers', [])
        
        subject = next((h['value'] for h in headers if h['name'] == 'Subject'), '')
        date = next((h['value'] for h in headers if h['name'] == 'Date'), '')
        
        body = self._extract_body(payload)
        
        return {
            'id': email_data['id'],
            'subject': subject,
            'date': date,
            'body': body,
            'thread_id': email_data.get('threadId')
        }
    
    def _extract_body(self, payload: Dict) -> str:
        """Extract text body from email payload."""
        body = ""
        
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    data = part['body']['data']
                    body = base64.urlsafe_b64decode(data).decode('utf-8')
                    break
                elif part['mimeType'] == 'text/html' and not body:
                    # Fallback to HTML if plain text not available
                    data = part['body']['data']
                    body = base64.urlsafe_b64decode(data).decode('utf-8')
        else:
            if payload['mimeType'] == 'text/plain':
                data = payload['body']['data']
                body = base64.urlsafe_b64decode(data).decode('utf-8')
            elif payload['mimeType'] == 'text/html':
                data = payload['body']['data']
                body = base64.urlsafe_b64decode(data).decode('utf-8')
        
        return body
    
    def mark_as_read(self, message_id: str):
        """Mark an email as read."""
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
        except Exception as e:
            logger.error(f"Error marking email as read: {e}")
