import os
import json
import base64
import logging
from typing import List, Dict, Any, Optional
from email.mime.text import MIMEText
from email.utils import parsedate_to_datetime
from datetime import datetime

logger = logging.getLogger("gmail_service")

class GmailService:
    def __init__(self, client_id: str = "", client_secret: str = "", token_json: str = ""):
        self.client_id = client_id
        self.client_secret = client_secret
        self.token_json = token_json
        self.service = None
        self._init_service()

    def _init_service(self):
        if not self.token_json:
            logger.info("No OAuth token provided for Gmail API.")
            return

        try:
            from google.oauth2.credentials import Credentials
            from googleapiclient.discovery import build

            token_data = json.loads(self.token_json)
            creds = Credentials.from_authorized_user_info(token_data)

            if creds and creds.valid:
                self.service = build('gmail', 'v1', credentials=creds)
                logger.info("Gmail API service built successfully.")
            else:
                logger.warning("Stored Gmail OAuth credentials are invalid or expired.")
        except Exception as e:
            logger.error(f"Failed to initialize Gmail API service: {e}")

    def is_connected(self) -> bool:
        return self.service is not None

    def fetch_recent_emails(self, max_results: int = 250) -> List[Dict[str, Any]]:
        """
        Fetches up to max_results emails using Gmail API pagination across past days/weeks.
        """
        if not self.service:
            logger.info("Gmail service not connected. Returning empty list.")
            return []

        try:
            messages = []
            next_page_token = None
            
            # Retrieve messages across multiple pages up to max_results limit
            while len(messages) < max_results:
                kwargs = {'userId': 'me', 'maxResults': min(100, max_results - len(messages))}
                if next_page_token:
                    kwargs['pageToken'] = next_page_token
                
                res = self.service.users().messages().list(**kwargs).execute()
                page_msgs = res.get('messages', [])
                if not page_msgs:
                    break
                
                messages.extend(page_msgs)
                next_page_token = res.get('nextPageToken')
                if not next_page_token:
                    break

            logger.info(f"Retrieved {len(messages)} total message IDs from Gmail API.")

            email_list = []
            for msg in messages:
                msg_id = msg['id']
                detail = self.service.users().messages().get(
                    userId='me', id=msg_id, format='full'
                ).execute()

                parsed = self._parse_message_detail(detail)
                if parsed:
                    email_list.append(parsed)

            return email_list
        except Exception as e:
            logger.error(f"Error fetching emails from Gmail API: {e}")
            return []

    def send_reply(self, to_email: str, subject: str, body_text: str, thread_id: Optional[str] = None) -> bool:
        if not self.service:
            logger.error("Gmail service not connected. Cannot send reply.")
            return False

        try:
            message = MIMEText(body_text)
            message['to'] = to_email
            message['subject'] = f"Re: {subject}" if not subject.lower().startswith("re:") else subject

            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
            body = {'raw': raw_message}
            if thread_id:
                body['threadId'] = thread_id

            self.service.users().messages().send(
                userId='me', body=body
            ).execute()
            logger.info(f"Successfully sent Gmail reply to {to_email}")
            return True
        except Exception as e:
            logger.error(f"Failed to send email via Gmail API: {e}")
            return False

    def create_draft(self, to_email: str, subject: str, body_text: str, thread_id: Optional[str] = None) -> bool:
        if not self.service:
            logger.error("Gmail service not connected. Cannot create draft.")
            return False

        try:
            message = MIMEText(body_text)
            message['to'] = to_email
            message['subject'] = f"Re: {subject}" if not subject.lower().startswith("re:") else subject

            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
            draft_body = {
                'message': {
                    'raw': raw_message,
                    'threadId': thread_id
                }
            }

            self.service.users().drafts().create(
                userId='me', body=draft_body
            ).execute()
            logger.info(f"Successfully created draft in Gmail for {to_email}")
            return True
        except Exception as e:
            logger.error(f"Failed to create draft in Gmail: {e}")
            return False

    def _parse_message_detail(self, detail: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        try:
            msg_id = detail.get("id")
            thread_id = detail.get("threadId")
            snippet = detail.get("snippet", "")
            headers = detail.get("payload", {}).get("headers", [])

            subject = "No Subject"
            sender = "Unknown Sender"
            date_str = ""
            parsed_dt = datetime.utcnow()

            for h in headers:
                name = h.get("name", "").lower()
                if name == "subject":
                    subject = h.get("value", "")
                elif name == "from":
                    sender = h.get("value", "")
                elif name == "date":
                    date_str = h.get("value", "")
                    try:
                        parsed_dt = parsedate_to_datetime(date_str).replace(tzinfo=None)
                    except Exception:
                        pass

            body = self._extract_body(detail.get("payload", {})) or snippet

            return {
                "message_id": msg_id,
                "thread_id": thread_id,
                "subject": subject,
                "sender": sender,
                "sender_email": sender.split("<")[-1].replace(">", "").strip() if "<" in sender else sender,
                "recipient": "me",
                "date_str": date_str,
                "timestamp": parsed_dt,
                "body": body,
                "snippet": snippet
            }
        except Exception as e:
            logger.error(f"Error parsing Gmail detail: {e}")
            return None

    def _extract_body(self, payload: Dict[str, Any]) -> str:
        if "body" in payload and "data" in payload["body"]:
            return base64.urlsafe_b64decode(payload["body"]["data"]).decode('utf-8', errors='ignore')
        
        parts = payload.get("parts", [])
        for part in parts:
            if part.get("mimeType") == "text/plain" and "data" in part.get("body", {}):
                return base64.urlsafe_b64decode(part["body"]["data"]).decode('utf-8', errors='ignore')
        
        for part in parts:
            if part.get("mimeType") == "text/html" and "data" in part.get("body", {}):
                return base64.urlsafe_b64decode(part["body"]["data"]).decode('utf-8', errors='ignore')

        return ""
