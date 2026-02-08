"""
Dapr service invocation for inter-service communication in the Todo Pro application
"""

from backend.src.dapr import invoke_service
from typing import Dict, Any, Optional
import json


def invoke_notification_service(notification_data: Dict[str, Any]) -> Optional[Any]:
    """
    Invoke the notification service to send a notification
    """
    service_url = "http://notification-service:8080/send"
    return invoke_service("POST", service_url, notification_data)


def invoke_user_service_get_user(user_id: str) -> Optional[Dict[str, Any]]:
    """
    Invoke the user service to get user details
    """
    service_url = f"http://user-service:8080/users/{user_id}"
    return invoke_service("GET", service_url, None)


def invoke_analytics_service_track_event(event_data: Dict[str, Any]) -> Optional[Any]:
    """
    Invoke the analytics service to track an event
    """
    service_url = "http://analytics-service:8080/events/track"
    return invoke_service("POST", service_url, event_data)


def invoke_authentication_service_validate_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Invoke the authentication service to validate a token
    """
    service_url = "http://auth-service:8080/validate"
    auth_data = {"token": token}
    return invoke_service("POST", service_url, auth_data)


def invoke_email_service_send_email(email_data: Dict[str, Any]) -> Optional[Any]:
    """
    Invoke the email service to send an email
    """
    service_url = "http://email-service:8080/send"
    return invoke_service("POST", service_url, email_data)


def invoke_sms_service_send_sms(sms_data: Dict[str, Any]) -> Optional[Any]:
    """
    Invoke the SMS service to send an SMS
    """
    service_url = "http://sms-service:8080/send"
    return invoke_service("POST", service_url, sms_data)