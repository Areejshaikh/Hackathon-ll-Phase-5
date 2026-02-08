"""
Service for managing reminders in the Todo Pro application
"""

from typing import Optional, List
from datetime import datetime
import uuid
from sqlmodel import Session, select
import json

from backend.src.models.reminder import Reminder, ReminderStatus, ReminderMethod
from backend.src.models.task import Task
from backend.src.database import get_session
from backend.src.utils.errors import ValidationError, ResourceNotFoundError, main_logger
from backend.src.services.job_scheduler import get_job_scheduler
from backend.src.kafka import send_task_event
from backend.src.dapr.state import save_reminder_to_state, get_reminder_from_state, delete_reminder_from_state
from backend.src.services.audit_service import AuditService, AuditAction
from backend.src.services.websocket_service import websocket_service


class ReminderService:
    """
    Service class for handling reminder operations
    """

    def __init__(self, db_session: Session):
        self.db_session = db_session
        self.job_scheduler = get_job_scheduler()
        self.audit_service = AuditService(db_session)
    
    def create_reminder(
        self,
        task_id: uuid.UUID,
        user_id: uuid.UUID,
        scheduled_time: datetime,
        method: ReminderMethod = ReminderMethod.EMAIL
    ) -> Reminder:
        """
        Create a new reminder for a task
        """
        # Validate input data
        self._validate_reminder_data(scheduled_time, method)
        
        # Check if task exists and belongs to user
        task = self.db_session.get(Task, task_id)
        if not task:
            raise ResourceNotFoundError("Task", str(task_id))
        
        if task.user_id != user_id:
            raise ValidationError("Access denied: Task does not belong to user")
        
        # Check if a reminder already exists for this task and method
        existing_reminder = self._get_reminder_by_task_and_method(task_id, method)
        if existing_reminder:
            raise ValidationError(f"A reminder already exists for task {task_id} with method {method}")
        
        # Create the reminder
        reminder = Reminder(
            task_id=task_id,
            user_id=user_id,
            scheduled_time=scheduled_time,
            method=method,
            status=ReminderStatus.SCHEDULED
        )
        
        # Add to session and commit
        self.db_session.add(reminder)
        self.db_session.commit()
        self.db_session.refresh(reminder)
        
        # Schedule the reminder job
        self.job_scheduler.schedule_reminder(str(reminder.id), scheduled_time)
        
        # Save reminder to Dapr state store for caching
        reminder_dict = {
            "id": str(reminder.id),
            "task_id": str(reminder.task_id),
            "user_id": str(reminder.user_id),
            "scheduled_time": reminder.scheduled_time.isoformat(),
            "sent_time": reminder.sent_time.isoformat() if reminder.sent_time else None,
            "method": reminder.method.value,
            "status": reminder.status.value,
            "created_at": reminder.created_at.isoformat(),
            "updated_at": reminder.updated_at.isoformat()
        }
        save_reminder_to_state(str(reminder.id), reminder_dict)
        
        # Publish event to Kafka
        send_task_event("REMINDER_CREATED", {
            "reminder_id": str(reminder.id),
            "task_id": str(task_id),
            "user_id": str(user_id),
            "scheduled_time": scheduled_time.isoformat()
        })
        
        # Log the action in audit trail
        self.audit_service.log_action(
            user_id=user_id,
            action=AuditAction.REMINDER_CREATED,
            reminder_id=reminder.id,
            task_id=task_id,
            new_values={
                "scheduled_time": scheduled_time.isoformat(),
                "method": method.value,
                "status": ReminderStatus.SCHEDULED.value
            }
        )
        
        # Send WebSocket notification for reminder creation
        # Note: This is a synchronous method, so we can't use await here
        # For now, we'll skip the WebSocket notification in this synchronous context
        
        main_logger.info(f"Created reminder: {reminder.id} for task: {task_id}")
        
        return reminder
    
    def get_reminder(self, reminder_id: uuid.UUID, user_id: uuid.UUID) -> Optional[Reminder]:
        """
        Get a reminder by ID for a specific user
        """
        # First, try to get from Dapr state store (cache)
        reminder_dict = get_reminder_from_state(str(reminder_id))
        if reminder_dict:
            # Verify the user has access to this reminder
            if reminder_dict["user_id"] != str(user_id):
                raise ValidationError("Access denied: Reminder does not belong to user")
            
            # Convert dict back to Reminder object
            reminder = Reminder(
                id=uuid.UUID(reminder_dict["id"]),
                task_id=uuid.UUID(reminder_dict["task_id"]),
                user_id=uuid.UUID(reminder_dict["user_id"]),
                scheduled_time=datetime.fromisoformat(reminder_dict["scheduled_time"]),
                sent_time=datetime.fromisoformat(reminder_dict["sent_time"]) if reminder_dict["sent_time"] else None,
                method=ReminderMethod(reminder_dict["method"]),
                status=ReminderStatus(reminder_dict["status"]),
                created_at=datetime.fromisoformat(reminder_dict["created_at"]),
                updated_at=datetime.fromisoformat(reminder_dict["updated_at"])
            )
            
            return reminder
        
        # If not in cache, get from database
        reminder = self.db_session.get(Reminder, reminder_id)
        
        if not reminder:
            raise ResourceNotFoundError("Reminder", str(reminder_id))
        
        if reminder.user_id != user_id:
            raise ValidationError("Access denied: Reminder does not belong to user")
        
        # Save to cache for future requests
        reminder_dict = {
            "id": str(reminder.id),
            "task_id": str(reminder.task_id),
            "user_id": str(reminder.user_id),
            "scheduled_time": reminder.scheduled_time.isoformat(),
            "sent_time": reminder.sent_time.isoformat() if reminder.sent_time else None,
            "method": reminder.method.value,
            "status": reminder.status.value,
            "created_at": reminder.created_at.isoformat(),
            "updated_at": reminder.updated_at.isoformat()
        }
        save_reminder_to_state(str(reminder.id), reminder_dict)
        
        return reminder
    
    def get_reminders_by_user(self, user_id: uuid.UUID, status: Optional[ReminderStatus] = None) -> List[Reminder]:
        """
        Get all reminders for a specific user, optionally filtered by status
        """
        query = select(Reminder).where(Reminder.user_id == user_id)
        
        if status:
            query = query.where(Reminder.status == status)
        
        reminders = self.db_session.exec(query).all()
        
        return reminders
    
    def get_reminders_by_task(self, task_id: uuid.UUID) -> List[Reminder]:
        """
        Get all reminders for a specific task
        """
        query = select(Reminder).where(Reminder.task_id == task_id)
        reminders = self.db_session.exec(query).all()
        
        return reminders
    
    def update_reminder(
        self,
        reminder_id: uuid.UUID,
        user_id: uuid.UUID,
        scheduled_time: Optional[datetime] = None,
        method: Optional[ReminderMethod] = None,
        status: Optional[ReminderStatus] = None
    ) -> Reminder:
        """
        Update a reminder
        """
        reminder = self.db_session.get(Reminder, reminder_id)
        
        if not reminder:
            raise ResourceNotFoundError("Reminder", str(reminder_id))
        
        if reminder.user_id != user_id:
            raise ValidationError("Access denied: Reminder does not belong to user")
        
        # Store old values for audit purposes
        old_values = {
            "scheduled_time": reminder.scheduled_time.isoformat(),
            "method": reminder.method.value,
            "status": reminder.status.value
        }
        
        # Update fields if provided
        if scheduled_time is not None:
            self._validate_reminder_scheduled_time(scheduled_time)
            reminder.scheduled_time = scheduled_time
            
            # Reschedule the reminder job with the new time
            self.job_scheduler.schedule_reminder(str(reminder_id), scheduled_time)
        
        if method is not None:
            self._validate_reminder_method(method)
            reminder.method = method
        
        if status is not None:
            self._validate_reminder_status(status)
            reminder.status = status
        
        reminder.update_timestamp()
        
        self.db_session.add(reminder)
        self.db_session.commit()
        self.db_session.refresh(reminder)
        
        # Update the cached version in Dapr state store
        reminder_dict = {
            "id": str(reminder.id),
            "task_id": str(reminder.task_id),
            "user_id": str(reminder.user_id),
            "scheduled_time": reminder.scheduled_time.isoformat(),
            "sent_time": reminder.sent_time.isoformat() if reminder.sent_time else None,
            "method": reminder.method.value,
            "status": reminder.status.value,
            "created_at": reminder.created_at.isoformat(),
            "updated_at": reminder.updated_at.isoformat()
        }
        save_reminder_to_state(str(reminder.id), reminder_dict)
        
        # Publish event to Kafka
        send_task_event("REMINDER_UPDATED", {
            "reminder_id": str(reminder.id),
            "task_id": str(reminder.task_id),
            "user_id": str(user_id),
            "scheduled_time": reminder.scheduled_time.isoformat(),
            "status": reminder.status
        })
        
        # Log the action in audit trail
        new_values = {
            "scheduled_time": reminder.scheduled_time.isoformat(),
            "method": reminder.method.value,
            "status": reminder.status.value
        }
        self.audit_service.log_action(
            user_id=user_id,
            action=AuditAction.REMINDER_UPDATED,
            reminder_id=reminder.id,
            task_id=reminder.task_id,
            old_values=old_values,
            new_values=new_values
        )
        
        main_logger.info(f"Updated reminder: {reminder.id}")
        
        return reminder
    
    def delete_reminder(self, reminder_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        """
        Delete a reminder
        """
        reminder = self.db_session.get(Reminder, reminder_id)
        
        if not reminder:
            raise ResourceNotFoundError("Reminder", str(reminder_id))
        
        if reminder.user_id != user_id:
            raise ValidationError("Access denied: Reminder does not belong to user")
        
        # Store old values for audit purposes
        old_values = {
            "scheduled_time": reminder.scheduled_time.isoformat(),
            "method": reminder.method.value,
            "status": reminder.status.value
        }
        
        self.db_session.delete(reminder)
        self.db_session.commit()
        
        # Remove from Dapr state store cache
        delete_reminder_from_state(str(reminder_id))
        
        # Publish event to Kafka
        send_task_event("REMINDER_DELETED", {
            "reminder_id": str(reminder_id),
            "task_id": str(reminder.task_id),
            "user_id": str(user_id)
        })
        
        # Log the action in audit trail
        self.audit_service.log_action(
            user_id=user_id,
            action=AuditAction.REMINDER_DELETED,
            reminder_id=reminder.id,
            task_id=reminder.task_id,
            old_values=old_values
        )
        
        main_logger.info(f"Deleted reminder: {reminder_id}")
        
        return True
    
    def _validate_reminder_data(self, scheduled_time: datetime, method: ReminderMethod):
        """
        Validate reminder data
        """
        self._validate_reminder_scheduled_time(scheduled_time)
        self._validate_reminder_method(method)
    
    def _validate_reminder_scheduled_time(self, scheduled_time: datetime):
        """
        Validate reminder scheduled time
        """
        if scheduled_time < datetime.now():
            raise ValidationError("Scheduled time must be in the future")
    
    def _validate_reminder_method(self, method: ReminderMethod):
        """
        Validate reminder method
        """
        valid_methods = [ReminderMethod.EMAIL, ReminderMethod.PUSH_NOTIFICATION, ReminderMethod.SMS]
        if method not in valid_methods:
            raise ValidationError(f"Invalid reminder method: {method}. Valid methods are: {valid_methods}")
    
    def _validate_reminder_status(self, status: ReminderStatus):
        """
        Validate reminder status
        """
        valid_statuses = [ReminderStatus.SCHEDULED, ReminderStatus.SENT, ReminderStatus.FAILED]
        if status not in valid_statuses:
            raise ValidationError(f"Invalid reminder status: {status}. Valid statuses are: {valid_statuses}")
    
    def _get_reminder_by_task_and_method(self, task_id: uuid.UUID, method: ReminderMethod) -> Optional[Reminder]:
        """
        Get a reminder by task ID and method
        """
        query = select(Reminder).where(
            Reminder.task_id == task_id,
            Reminder.method == method
        )
        reminder = self.db_session.exec(query).first()
        
        return reminder