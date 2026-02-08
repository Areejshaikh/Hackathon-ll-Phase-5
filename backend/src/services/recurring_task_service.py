"""
Service for managing recurring tasks in the Todo Pro application
"""

from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid
from sqlmodel import Session, select

from backend.src.models.task import Task, RecurringPattern
from backend.src.models.user import User
from backend.src.database import get_session
from backend.src.utils.errors import ValidationError, ResourceNotFoundError, main_logger
from backend.src.services.job_scheduler import get_job_scheduler
from backend.src.kafka import send_task_event
from backend.src.utils.validation import validate_recurring_task_data, validate_task_update_data
from backend.src.dapr.state import save_task_to_state, get_task_from_state, delete_task_from_state
from backend.src.services.audit_service import AuditService, AuditAction
from backend.src.services.websocket_service import websocket_service


class RecurringTaskService:
    """
    Service class for handling recurring task operations
    """

    def __init__(self, db_session: Session):
        self.db_session = db_session
        self.job_scheduler = get_job_scheduler()
        self.audit_service = AuditService(db_session)
    
    def create_recurring_task(
        self, 
        user_id: uuid.UUID, 
        title: str, 
        description: Optional[str], 
        status: str, 
        priority: str, 
        due_date: Optional[datetime],
        tags: Optional[List[str]],
        recurrence_pattern: Dict[str, Any]
    ) -> Task:
        """
        Create a new recurring task with the specified pattern
        """
        # Validate input data using the centralized validation
        validated_data = validate_recurring_task_data(
            title, description, status, priority, due_date, tags, recurrence_pattern
        )
        
        # Create the base task
        task = Task(
            user_id=user_id,
            title=validated_data["title"],
            description=validated_data["description"],
            status=validated_data["status"],
            priority=validated_data["priority"],
            due_date=validated_data["due_date"],
            tags=self._serialize_tags(validated_data["tags"]) if validated_data["tags"] else None,
            recurrence_pattern=self._serialize_recurrence_pattern(validated_data["recurrence_pattern"])
        )
        
        # Add the task to the session
        self.db_session.add(task)
        self.db_session.flush()  # Get the ID without committing
        
        # Create the recurrence pattern
        recurring_pattern = RecurringPattern(
            task_id=task.id,
            pattern_type=validated_data["recurrence_pattern"]['pattern_type'],
            interval=validated_data["recurrence_pattern"].get('interval', 1),
            days_of_week=self._serialize_days_of_week(validated_data["recurrence_pattern"].get('days_of_week')),
            day_of_month=validated_data["recurrence_pattern"].get('day_of_month'),
            occurrences=validated_data["recurrence_pattern"].get('occurrences'),
            end_date=validated_data["recurrence_pattern"].get('end_date')
        )
        
        self.db_session.add(recurring_pattern)
        
        # Commit the transaction
        self.db_session.commit()
        self.db_session.refresh(task)
        
        # Schedule the recurring task job
        self.job_scheduler.schedule_recurring_task(
            str(recurring_pattern.id),
            validated_data["recurrence_pattern"]
        )
        
        # Save task to Dapr state store for caching
        task_dict = {
            "id": str(task.id),
            "user_id": str(task.user_id),
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "priority": task.priority,
            "due_date": task.due_date.isoformat() if task.due_date else None,
            "created_at": task.created_at.isoformat(),
            "updated_at": task.updated_at.isoformat(),
            "completed_at": task.completed_at.isoformat() if task.completed_at else None,
            "tags": self._deserialize_tags(task.tags) if task.tags else [],
            "recurrence_pattern": self._deserialize_recurrence_pattern(task.recurrence_pattern) if task.recurrence_pattern else None
        }
        save_task_to_state(str(task.id), task_dict)
        
        # Publish event to Kafka
        send_task_event("TASK_CREATED", {
            "task_id": str(task.id),
            "user_id": str(user_id),
            "title": validated_data["title"],
            "is_recurring": True
        })
        
        # Log the action in audit trail
        self.audit_service.log_action(
            user_id=user_id,
            action=AuditAction.TASK_CREATED,
            task_id=task.id,
            new_values={
                "title": validated_data["title"],
                "description": validated_data["description"],
                "status": validated_data["status"],
                "priority": validated_data["priority"],
                "due_date": validated_data["due_date"].isoformat() if validated_data["due_date"] else None,
                "tags": validated_data["tags"],
                "recurrence_pattern": validated_data["recurrence_pattern"]
            }
        )
        
        # Send WebSocket notification for task creation
        # Note: This is a synchronous method, so we can't use await here
        # In a real implementation, we would need to handle this differently
        # For now, we'll skip the WebSocket notification in this synchronous context
        
        main_logger.info(f"Created recurring task: {task.id} for user: {user_id}")
        
        return task
    
    def get_recurring_task(self, task_id: uuid.UUID, user_id: uuid.UUID) -> Optional[Task]:
        """
        Get a recurring task by ID for a specific user
        """
        # First, try to get from Dapr state store (cache)
        task_dict = get_task_from_state(str(task_id))
        if task_dict:
            # Verify the user has access to this task
            if task_dict["user_id"] != str(user_id):
                raise ValidationError("Access denied: Task does not belong to user")
            
            # Convert dict back to Task object
            task = Task(
                id=uuid.UUID(task_dict["id"]),
                user_id=uuid.UUID(task_dict["user_id"]),
                title=task_dict["title"],
                description=task_dict["description"],
                status=task_dict["status"],
                priority=task_dict["priority"],
                due_date=datetime.fromisoformat(task_dict["due_date"]) if task_dict["due_date"] else None,
                created_at=datetime.fromisoformat(task_dict["created_at"]),
                updated_at=datetime.fromisoformat(task_dict["updated_at"]),
                completed_at=datetime.fromisoformat(task_dict["completed_at"]) if task_dict["completed_at"] else None,
                tags=self._serialize_tags(task_dict["tags"]) if task_dict["tags"] else None,
                recurrence_pattern=self._serialize_recurrence_pattern(task_dict["recurrence_pattern"]) if task_dict["recurrence_pattern"] else None
            )
            
            return task
        
        # If not in cache, get from database
        task = self.db_session.get(Task, task_id)
        
        if not task:
            raise ResourceNotFoundError("Task", str(task_id))
        
        if task.user_id != user_id:
            raise ValidationError("Access denied: Task does not belong to user")
        
        # Also fetch the recurrence pattern
        recurring_pattern = self.db_session.get(RecurringPattern, task_id)
        if recurring_pattern:
            task.recurring_pattern_rel = recurring_pattern
        
        # Save to cache for future requests
        task_dict = {
            "id": str(task.id),
            "user_id": str(task.user_id),
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "priority": task.priority,
            "due_date": task.due_date.isoformat() if task.due_date else None,
            "created_at": task.created_at.isoformat(),
            "updated_at": task.updated_at.isoformat(),
            "completed_at": task.completed_at.isoformat() if task.completed_at else None,
            "tags": self._deserialize_tags(task.tags) if task.tags else [],
            "recurrence_pattern": self._deserialize_recurrence_pattern(task.recurrence_pattern) if task.recurrence_pattern else None
        }
        save_task_to_state(str(task.id), task_dict)
        
        return task
    
    def update_recurring_task(
        self, 
        task_id: uuid.UUID, 
        user_id: uuid.UUID, 
        title: Optional[str] = None, 
        description: Optional[str] = None, 
        status: Optional[str] = None, 
        priority: Optional[str] = None, 
        due_date: Optional[datetime] = None,
        tags: Optional[List[str]] = None
    ) -> Task:
        """
        Update a recurring task
        """
        task = self.db_session.get(Task, task_id)
        
        if not task:
            raise ResourceNotFoundError("Task", str(task_id))
        
        if task.user_id != user_id:
            raise ValidationError("Access denied: Task does not belong to user")
        
        # Store old values for audit purposes
        old_values = {
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "priority": task.priority,
            "due_date": task.due_date.isoformat() if task.due_date else None,
            "tags": self._deserialize_tags(task.tags) if task.tags else None
        }
        
        # Validate update data if any fields are provided
        if any([title, description, status, priority, due_date, tags]):
            validated_data = validate_task_update_data(
                title=title,
                description=description,
                status=status,
                priority=priority,
                due_date=due_date,
                tags=tags
            )
            
            # Update fields if provided
            if "title" in validated_data:
                task.title = validated_data["title"]
            if "description" in validated_data:
                task.description = validated_data["description"]
            if "status" in validated_data:
                task.status = validated_data["status"]
            if "priority" in validated_data:
                task.priority = validated_data["priority"]
            if "due_date" in validated_data:
                task.due_date = validated_data["due_date"]
            if "tags" in validated_data:
                task.tags = self._serialize_tags(validated_data["tags"])
        
        task.update_timestamp()
        
        self.db_session.add(task)
        self.db_session.commit()
        self.db_session.refresh(task)
        
        # Update the cached version in Dapr state store
        task_dict = {
            "id": str(task.id),
            "user_id": str(task.user_id),
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "priority": task.priority,
            "due_date": task.due_date.isoformat() if task.due_date else None,
            "created_at": task.created_at.isoformat(),
            "updated_at": task.updated_at.isoformat(),
            "completed_at": task.completed_at.isoformat() if task.completed_at else None,
            "tags": self._deserialize_tags(task.tags) if task.tags else [],
            "recurrence_pattern": self._deserialize_recurrence_pattern(task.recurrence_pattern) if task.recurrence_pattern else None
        }
        save_task_to_state(str(task.id), task_dict)
        
        # Publish event to Kafka
        send_task_event("TASK_UPDATED", {
            "task_id": str(task.id),
            "user_id": str(user_id),
            "title": task.title
        })
        
        # Log the action in audit trail
        new_values = {
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "priority": task.priority,
            "due_date": task.due_date.isoformat() if task.due_date else None,
            "tags": self._deserialize_tags(task.tags) if task.tags else None
        }
        self.audit_service.log_action(
            user_id=user_id,
            action=AuditAction.TASK_UPDATED,
            task_id=task.id,
            old_values=old_values,
            new_values=new_values
        )
        
        main_logger.info(f"Updated recurring task: {task.id}")
        
        return task
    
    def delete_recurring_task(self, task_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        """
        Delete a recurring task and its associated pattern
        """
        task = self.db_session.get(Task, task_id)
        
        if not task:
            raise ResourceNotFoundError("Task", str(task_id))
        
        if task.user_id != user_id:
            raise ValidationError("Access denied: Task does not belong to user")
        
        # Store old values for audit purposes
        old_values = {
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "priority": task.priority,
            "due_date": task.due_date.isoformat() if task.due_date else None,
            "tags": self._deserialize_tags(task.tags) if task.tags else None
        }
        
        # Remove the recurrence pattern first
        recurring_pattern = self.db_session.get(RecurringPattern, task_id)
        if recurring_pattern:
            self.db_session.delete(recurring_pattern)
        
        # Remove the task
        self.db_session.delete(task)
        self.db_session.commit()
        
        # Remove from Dapr state store cache
        delete_task_from_state(str(task_id))
        
        # Publish event to Kafka
        send_task_event("TASK_DELETED", {
            "task_id": str(task_id),
            "user_id": str(user_id)
        })
        
        # Log the action in audit trail
        self.audit_service.log_action(
            user_id=user_id,
            action=AuditAction.TASK_DELETED,
            task_id=task.id,
            old_values=old_values
        )
        
        main_logger.info(f"Deleted recurring task: {task_id}")
        
        return True
    
    def _serialize_tags(self, tags: List[str]) -> str:
        """
        Serialize tags list to JSON string
        """
        import json
        return json.dumps(tags)
    
    def _deserialize_tags(self, tags_str: str) -> List[str]:
        """
        Deserialize tags JSON string to list
        """
        import json
        if not tags_str:
            return []
        return json.loads(tags_str)
    
    def _serialize_recurrence_pattern(self, pattern: Dict[str, Any]) -> str:
        """
        Serialize recurrence pattern to JSON string
        """
        import json
        return json.dumps(pattern)
    
    def _deserialize_recurrence_pattern(self, pattern_str: str) -> Dict[str, Any]:
        """
        Deserialize recurrence pattern JSON string to dict
        """
        import json
        if not pattern_str:
            return {}
        return json.loads(pattern_str)
    
    def _serialize_days_of_week(self, days_of_week: Optional[List[int]]) -> Optional[str]:
        """
        Serialize days of week list to JSON string
        """
        if days_of_week is None:
            return None
        import json
        return json.dumps(days_of_week)