"""
WebSocket endpoints for real-time synchronization in Todo Pro
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from typing import Optional

from ..auth import get_current_user
from ..models.user import User
from ..services.websocket_service import websocket_service

router = APIRouter()


@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str, current_user: User = Depends(get_current_user)):
    """
    WebSocket endpoint for real-time synchronization
    """
    # Verify that the user ID in the path matches the authenticated user
    if str(current_user.id) != user_id:
        await websocket.close(code=1008, reason="Unauthorized")
        return
    
    await websocket_service.handle_websocket_connection(websocket, user_id)