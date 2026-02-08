"""
Notification service for sending reminders and notifications in the Todo Pro application
"""

from typing import Dict, Any, Optional
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import asyncio
import aiohttp
import logging

from backend.src.models.reminder import ReminderMethod
from backend.src.services.audit_service import AuditService, AuditAction
from backend.src.services.websocket_service import websocket_service


class NotificationService:
    """
    Service class for sending notifications via different channels
    """
    
    def __init__(self, db_session=None):
        self.db_session = db_session
        self.audit_service = AuditService(db_session) if db_session else None
        self.logger = logging.getLogger(__name__)
    
    async def send_notification(
        self,
        method: ReminderMethod,
        recipient: str,
        subject: str,
        message: str,
        user_id: str,
        reminder_id: Optional[str] = None
    ) -> bool:
        """
        Send a notification using the specified method
        """
        success = False
        
        try:
            if method == ReminderMethod.EMAIL:
                success = await self._send_email(recipient, subject, message)
            elif method == ReminderMethod.PUSH_NOTIFICATION:
                success = await self._send_push_notification(recipient, subject, message)
            elif method == ReminderMethod.SMS:
                success = await self._send_sms(recipient, message)
            else:
                self.logger.error(f"Unsupported notification method: {method}")
                return False
            
            if success:
                self.logger.info(f"Notification sent successfully via {method} to {recipient}")
                
                # Log the action in audit trail if audit service is available
                if self.audit_service:
                    self.audit_service.log_action(
                        user_id=user_id,
                        action=AuditAction.REMINDER_CREATED,  # Using REMINDER_CREATED for sent notifications
                        reminder_id=reminder_id,
                        new_values={
                            "method": method.value,
                            "recipient": recipient,
                            "subject": subject,
                            "timestamp": datetime.utcnow().isoformat()
                        }
                    )
                
                # Send WebSocket notification if WebSocket service is available
                if websocket_service:
                    # Note: This is a simplified implementation
                    # In a real implementation, we would need to handle this asynchronously
                    pass
                
                return True
            else:
                self.logger.error(f"Failed to send notification via {method} to {recipient}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error sending notification via {method}: {str(e)}")
            return False
    
    async def _send_email(self, recipient: str, subject: str, message: str) -> bool:
        """
        Send an email notification
        """
        # In a real implementation, we would use proper email configuration
        # For now, we'll simulate the email sending
        try:
            # This is a simulation - in a real app, you'd configure SMTP properly
            print(f"EMAIL TO: {recipient}")
            print(f"SUBJECT: {subject}")
            print(f"MESSAGE: {message}")
            print("--- EMAIL SENT SIMULATION ---")
            
            # In a real implementation:
            # smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
            # smtp_port = int(os.getenv("SMTP_PORT", "587"))
            # sender_email = os.getenv("SENDER_EMAIL")
            # sender_password = os.getenv("SENDER_PASSWORD")
            #
            # msg = MIMEMultipart()
            # msg['From'] = sender_email
            # msg['To'] = recipient
            # msg['Subject'] = subject
            #
            # msg.attach(MIMEText(message, 'plain'))
            #
            # with smtplib.SMTP(smtp_server, smtp_port) as server:
            #     server.starttls()
            #     server.login(sender_email, sender_password)
            #     server.send_message(msg)
            
            return True
        except Exception as e:
            self.logger.error(f"Error sending email: {str(e)}")
            return False
    
    async def _send_push_notification(self, recipient: str, subject: str, message: str) -> bool:
        """
        Send a push notification
        """
        # In a real implementation, we would use a push notification service
        # like Firebase Cloud Messaging (FCM) or Apple Push Notification Service (APNs)
        try:
            # This is a simulation - in a real app, you'd use a push notification service
            print(f"PUSH NOTIFICATION TO: {recipient}")
            print(f"TITLE: {subject}")
            print(f"BODY: {message}")
            print("--- PUSH NOTIFICATION SENT SIMULATION ---")
            
            # In a real implementation:
            # Use a service like FCM or APNs
            # payload = {
            #     "to": recipient,  # Device token
            #     "notification": {
            #         "title": subject,
            #         "body": message
            #     }
            # }
            # headers = {
            #     "Authorization": f"key={server_key}",
            #     "Content-Type": "application/json"
            # }
            # async with aiohttp.ClientSession() as session:
            #     async with session.post("https://fcm.googleapis.com/fcm/send", 
            #                           json=payload, headers=headers) as resp:
            #         return resp.status == 200
            
            return True
        except Exception as e:
            self.logger.error(f"Error sending push notification: {str(e)}")
            return False
    
    async def _send_sms(self, recipient: str, message: str) -> bool:
        """
        Send an SMS notification
        """
        # In a real implementation, we would use an SMS service
        # like Twilio, AWS SNS, or similar
        try:
            # This is a simulation - in a real app, you'd use an SMS service
            print(f"SMS TO: {recipient}")
            print(f"MESSAGE: {message}")
            print("--- SMS SENT SIMULATION ---")
            
            # In a real implementation:
            # from twilio.rest import Client
            # account_sid = os.getenv("TWILIO_ACCOUNT_SID")
            # auth_token = os.getenv("TWILIO_AUTH_TOKEN")
            # client = Client(account_sid, auth_token)
            #
            # message = client.messages.create(
            #     body=message,
            #     from_="+1234567890",  # Your Twilio number
            #     to=recipient
            # )
            # return message.sid is not None
            
            return True
        except Exception as e:
            self.logger.error(f"Error sending SMS: {str(e)}")
            return False


# Global notification service instance
notification_service = NotificationService()