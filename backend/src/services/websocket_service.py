"""
WebSocket service for real-time synchronization in the Todo Pro application
"""

import asyncio
import json
from typing import Dict, List, Set
from uuid import UUID
from datetime import datetime

from fastapi import WebSocket, WebSocketDisconnect
from loguru import logger

from ..models.task import Task


class ConnectionManager:
    """
    Manages active WebSocket connections
    """
    
    def __init__(self):
        # Dictionary to store connections: {user_id: [websocket_connections]}
        self.active_connections: Dict[str, List[WebSocket]] = {}
        
    async def connect(self, websocket: WebSocket, user_id: str):
        """
        Accept WebSocket connection and add to active connections
        """
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)
        logger.info(f"User {user_id} connected. Total connections: {len(self.active_connections[user_id])}")
        
    def disconnect(self, websocket: WebSocket, user_id: str):
        """
        Remove WebSocket connection from active connections
        """
        if user_id in self.active_connections:
            self.active_connections[user_id].remove(websocket)
            if len(self.active_connections[user_id]) == 0:
                del self.active_connections[user_id]
            logger.info(f"User {user_id} disconnected. Remaining connections: {len(self.active_connections.get(user_id, []))}")
            
    async def send_personal_message(self, message: str, websocket: WebSocket):
        """
        Send a message to a specific WebSocket connection
        """
        await websocket.send_text(message)
        
    async def broadcast_to_user(self, message: str, user_id: str):
        """
        Broadcast a message to all connections of a specific user
        """
        if user_id in self.active_connections:
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_text(message)
                except WebSocketDisconnect:
                    # Handle disconnection during broadcast
                    self.disconnect(connection, user_id)


# Global connection manager instance
manager = ConnectionManager()


class WebSocketService:
    """
    Service class for handling WebSocket operations and real-time synchronization
    """
    
    def __init__(self):
        self.manager = manager
        
    async def handle_websocket_connection(self, websocket: WebSocket, user_id: str):
        """
        Handle incoming WebSocket connection
        """
        await self.manager.connect(websocket, user_id)
        try:
            # Keep the connection alive and listen for messages
            while True:
                # In a real implementation, we might receive messages from the client
                # For now, we'll just keep the connection alive
                data = await websocket.receive_text()
                # Process any received data if needed
                message_data = json.loads(data)
                
                # Echo back the message or process it as needed
                response = {
                    "type": "echo",
                    "data": message_data,
                    "timestamp": datetime.utcnow().isoformat()
                }
                await self.manager.send_personal_message(json.dumps(response), websocket)
                
        except WebSocketDisconnect:
            self.manager.disconnect(websocket, user_id)
            
    async def notify_task_created(self, task: Task):
        """
        Notify user about a newly created task
        """
        message = {
            "type": "task_created",
            "task": task.dict(),
            "timestamp": datetime.utcnow().isoformat()
        }
        await self.manager.broadcast_to_user(json.dumps(message), str(task.user_id))
        logger.info(f"Notified user {task.user_id} about new task {task.id}")
        
    async def notify_task_updated(self, task: Task):
        """
        Notify user about a task update
        """
        message = {
            "type": "task_updated",
            "task": task.dict(),
            "timestamp": datetime.utcnow().isoformat()
        }
        await self.manager.broadcast_to_user(json.dumps(message), str(task.user_id))
        logger.info(f"Notified user {task.user_id} about updated task {task.id}")
        
    async def notify_task_deleted(self, task_id: UUID, user_id: UUID):
        """
        Notify user about a task deletion
        """
        message = {
            "type": "task_deleted",
            "task_id": str(task_id),
            "timestamp": datetime.utcnow().isoformat()
        }
        await self.manager.broadcast_to_user(json.dumps(message), str(user_id))
        logger.info(f"Notified user {user_id} about deleted task {task_id}")
        
    async def notify_reminder_created(self, reminder_data: Dict):
        """
        Notify user about a new reminder
        """
        message = {
            "type": "reminder_created",
            "reminder": reminder_data,
            "timestamp": datetime.utcnow().isoformat()
        }
        await self.manager.broadcast_to_user(json.dumps(message), reminder_data["user_id"])
        logger.info(f"Notified user {reminder_data['user_id']} about new reminder {reminder_data['id']}")
        
    async def notify_reminder_sent(self, reminder_data: Dict):
        """
        Notify user that a reminder has been sent
        """
        message = {
            "type": "reminder_sent",
            "reminder": reminder_data,
            "timestamp": datetime.utcnow().isoformat()
        }
        await self.manager.broadcast_to_user(json.dumps(message), reminder_data["user_id"])
        logger.info(f"Notified user {reminder_data['user_id']} that reminder {reminder_data['id']} was sent")


# Global WebSocket service instance
websocket_service = WebSocketService()