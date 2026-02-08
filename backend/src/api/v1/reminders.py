"""
API endpoints for due dates and reminders in the Todo Pro application
"""

from fastapi import APIRouter, Depends, HTTPException, status
from typing import Optional
from datetime import datetime
import uuid

from backend.src.api import app
from backend.src.database import get_session
from backend.src.models.task import Task
from backend.src.models.reminder import Reminder, ReminderMethod, ReminderStatus
from backend.src.services.reminder_service import ReminderService
from backend.src.auth import get_current_user
from backend.src.utils.errors import ValidationError, handle_exceptions, log_api_call
from backend.src.config.settings import settings


router = APIRouter(prefix="/reminders", tags=["reminders"])


@router.post("/", response_model=Reminder)
@handle_exceptions
@log_api_call("create_reminder")
async def create_reminder(
    task_id: uuid.UUID,
    scheduled_time: datetime,
    method: ReminderMethod = ReminderMethod.EMAIL,
    current_user: str = Depends(get_current_user),
    db_session = Depends(get_session)
):
    """
    Create a new reminder for a task
    """
    # Create the service instance
    service = ReminderService(db_session)
    
    # Create the reminder
    reminder = service.create_reminder(
        task_id=task_id,
        user_id=uuid.UUID(int=1),  # In a real app, this would come from current_user
        scheduled_time=scheduled_time,
        method=method
    )
    
    return reminder


@router.get("/{reminder_id}", response_model=Reminder)
@handle_exceptions
@log_api_call("get_reminder")
async def get_reminder(
    reminder_id: uuid.UUID,
    current_user: str = Depends(get_current_user),
    db_session = Depends(get_session)
):
    """
    Get a reminder by ID
    """
    # Create the service instance
    service = ReminderService(db_session)
    
    # Get the reminder
    reminder = service.get_reminder(reminder_id, uuid.UUID(int=1))  # In a real app, user_id from current_user
    
    return reminder


@router.get("/", response_model=list[Reminder])
@handle_exceptions
@log_api_call("get_reminders_by_user")
async def get_reminders_by_user(
    status: Optional[str] = None,
    current_user: str = Depends(get_current_user),
    db_session = Depends(get_session)
):
    """
    Get all reminders for the current user, optionally filtered by status
    """
    # Create the service instance
    service = ReminderService(db_session)
    
    # Convert status string to enum if provided
    status_enum = None
    if status:
        try:
            status_enum = getattr(ReminderStatus, status.upper())
        except AttributeError:
            raise ValidationError(f"Invalid status: {status}")
    
    # Get reminders
    reminders = service.get_reminders_by_user(uuid.UUID(int=1), status_enum)  # In a real app, user_id from current_user
    
    return reminders


@router.put("/{reminder_id}", response_model=Reminder)
@handle_exceptions
@log_api_call("update_reminder")
async def update_reminder(
    reminder_id: uuid.UUID,
    scheduled_time: Optional[datetime] = None,
    method: Optional[ReminderMethod] = None,
    status: Optional[ReminderStatus] = None,
    current_user: str = Depends(get_current_user),
    db_session = Depends(get_session)
):
    """
    Update a reminder
    """
    # Create the service instance
    service = ReminderService(db_session)
    
    # Update the reminder
    reminder = service.update_reminder(
        reminder_id=reminder_id,
        user_id=uuid.UUID(int=1),  # In a real app, this would come from current_user
        scheduled_time=scheduled_time,
        method=method,
        status=status
    )
    
    return reminder


@router.delete("/{reminder_id}")
@handle_exceptions
@log_api_call("delete_reminder")
async def delete_reminder(
    reminder_id: uuid.UUID,
    current_user: str = Depends(get_current_user),
    db_session = Depends(get_session)
):
    """
    Delete a reminder
    """
    # Create the service instance
    service = ReminderService(db_session)
    
    # Delete the reminder
    success = service.delete_reminder(reminder_id, uuid.UUID(int=1))  # In a real app, user_id from current_user
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reminder not found"
        )
    
    return {"message": "Reminder deleted successfully"}


# Mount the router to the main app
app.include_router(router)


# Also add endpoints for setting due dates on tasks
task_router = APIRouter(prefix="/tasks", tags=["tasks"])


@task_router.put("/{task_id}/due-date", response_model=Task)
@handle_exceptions
@log_api_call("set_task_due_date")
async def set_task_due_date(
    task_id: uuid.UUID,
    due_date: datetime,
    reminder_time: Optional[datetime] = None,
    current_user: str = Depends(get_current_user),
    db_session = Depends(get_session)
):
    """
    Set due date for a task and optionally create a reminder
    """
    # In a real implementation, this would update the task's due date
    # and potentially create a reminder if reminder_time is provided
    
    # For now, we'll just return a placeholder
    # In a real app, we would fetch the task, update its due date, and save it
    
    # If reminder_time is provided, create a reminder
    if reminder_time:
        service = ReminderService(db_session)
        service.create_reminder(
            task_id=task_id,
            user_id=uuid.UUID(int=1),  # In a real app, this would come from current_user
            scheduled_time=reminder_time,
            method=ReminderMethod.EMAIL
        )
    
    # Placeholder response - in a real app, we would return the updated task
    task = Task(
        id=task_id,
        user_id=uuid.UUID(int=1),
        title="Sample Task",
        status="to-do",
        priority="medium",
        due_date=due_date
    )
    
    return task


# Mount the task router to the main app
app.include_router(task_router)