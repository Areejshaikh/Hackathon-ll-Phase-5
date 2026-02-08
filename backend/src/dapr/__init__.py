"""
Dapr integration module for Todo Pro backend
Provides utilities for:
- Pub/Sub messaging
- State management
- Secret management
- Service invocation
"""

import os
from typing import Any, Dict, Optional
from dapr.ext.fastapi import DaprApp
from dapr.clients import DaprClient


def get_dapr_client() -> DaprClient:
    """Get a Dapr client instance"""
    return DaprClient()


def publish_event(pubsub_name: str, topic_name: str, data: Dict[str, Any]) -> None:
    """Publish an event to a Dapr pub/sub broker"""
    with DaprClient() as client:
        client.publish_event(
            pubsub_name=pubsub_name,
            topic_name=topic_name,
            data=data,
            data_content_type='application/json',
        )


def get_state(store_name: str, key: str) -> Optional[Any]:
    """Get state from a Dapr state store"""
    with DaprClient() as client:
        response = client.get_state(store_name, key)
        if response.data:
            return response.data.decode('utf-8')
        return None


def save_state(store_name: str, key: str, value: Any) -> None:
    """Save state to a Dapr state store"""
    with DaprClient() as client:
        client.save_state(store_name, key, value)


def get_secret(store_name: str, key: str) -> Optional[str]:
    """Get a secret from a Dapr secret store"""
    with DaprClient() as client:
        response = client.get_secret(store_name, key)
        return response.secrets.get(key, None)


def invoke_service(method: str, service_url: str, data: Optional[Dict[str, Any]] = None) -> Any:
    """Invoke another service using Dapr service invocation"""
    with DaprClient() as client:
        response = client.invoke_method(
            method=method,
            service_url=service_url,
            data=data
        )
        return response.text()