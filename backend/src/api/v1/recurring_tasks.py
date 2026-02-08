"""
API endpoints for recurring tasks in the Todo Pro application
"""

from fastapi import APIRouter, Depends, HTTPException, status
from typing import Optional, List
from datetime import datetime
import uuid

from backend.src.api import app
from backend.src.database import get_session
from backend.src.models.task import Task
from backend.src.services.recurring_task_service import RecurringTaskService
from backend.src.auth import get_current_user
from backend.src.utils.errors import ValidationError, handle_exceptions, log_api_call
from backend.src.config.settings import settings


router = APIRouter(prefix="/recurring-tasks", tags=["recurring-tasks"])


@router.post("/", response_model=Task)
@handle_exceptions
@log_api_call("create_recurring_task")
async def create_recurring_task(
    title: str,
    description: Optional[str] = None,
    status: str = "to-do",
    priority: str = "medium",
    due_date: Optional[datetime] = None,
    tags: Optional[List[str]] = None,
    recurrence_pattern: dict = {},
    current_user: str = Depends(get_current_user),
    db_session = Depends(get_session)
):
    """
    Create a new recurring task with the specified pattern
    """
    # Validate required fields
    if not title or len(title.strip()) == 0:
        raise ValidationError("Task title is required")
    
    if not recurrence_pattern:
        raise ValidationError("Recurrence pattern is required")
    
    # Create the service instance
    service = RecurringTaskService(db_session)
    
    # Create the recurring task
    task = service.create_recurring_task(
        user_id=uuid.UUID(int=1),  # In a real app, this would come from current_user
        title=title,
        description=description,
        status=status,
        priority=priority,
        due_date=due_date,
        tags=tags,
        recurrence_pattern=recurrence_pattern
    )
    
    return task


@router.get("/{task_id}", response_model=Task)
@handle_exceptions
@log_api_call("get_recurring_task")
async def get_recurring_task(
    task_id: uuid.UUID,
    current_user: str = Depends(get_current_user),
    db_session = Depends(get_session)
):
    """
    Get a recurring task by ID
    """
    # Create the service instance
    service = RecurringTaskService(db_session)
    
    # Get the recurring task
    task = service.get_recurring_task(task_id, uuid.UUID(int=1))  # In a real app, user_id from current_user
    
    return task


@router.put("/{task_id}", response_model=Task)
@handle_exceptions
@log_api_call("update_recurring_task")
async def update_recurring_task(
    task_id: uuid.UUID,
    title: Optional[str] = None,
    description: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    due_date: Optional[datetime] = None,
    tags: Optional[List[str]] = None,
    current_user: str = Depends(get_current_user),
    db_session = Depends(get_session)
):
    """
    Update a recurring task
    """
    # Create the service instance
    service = RecurringTaskService(db_session)
    
    # Update the recurring task
    task = service.update_recurring_task(
        task_id=task_id,
        user_id=uuid.UUID(int=1),  # In a real app, this would come from current_user
        title=title,
        description=description,
        status=status,
        priority=priority,
        due_date=due_date,
        tags=tags
    )
    
    return task


@router.delete("/{task_id}")
@handle_exceptions
@log_api_call("delete_recurring_task")
async def delete_recurring_task(
    task_id: uuid.UUID,
    current_user: str = Depends(get_current_user),
    db_session = Depends(get_session)
):
    """
    Delete a recurring task
    """
    # Create the service instance
    service = RecurringTaskService(db_session)
    
    # Delete the recurring task
    success = service.delete_recurring_task(task_id, uuid.UUID(int=1))  # In a real app, user_id from current_user
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    return {"message": "Task deleted successfully"}


# Mount the router to the main app
app.include_router(router)