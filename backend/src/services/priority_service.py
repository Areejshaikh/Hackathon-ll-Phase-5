"""
Service for managing task priorities in the Todo Pro application
"""

from typing import Optional
from datetime import datetime
import uuid
from sqlmodel import Session, select

from backend.src.models.task import Task, TaskPriority
from backend.src.database import get_session
from backend.src.utils.errors import ValidationError, ResourceNotFoundError, main_logger
from backend.src.kafka import send_task_event


class PriorityService:
    """
    Service class for handling task priority operations
    """
    
    def __init__(self, db_session: Session):
        self.db_session = db_session
    
    def set_task_priority(
        self,
        task_id: uuid.UUID,
        user_id: uuid.UUID,
        priority: TaskPriority
    ) -> Task:
        """
        Set the priority for a task
        """
        # Validate input data
        self._validate_priority(priority)
        
        # Get the task
        task = self.db_session.get(Task, task_id)
        
        if not task:
            raise ResourceNotFoundError("Task", str(task_id))
        
        if task.user_id != user_id:
            raise ValidationError("Access denied: Task does not belong to user")
        
        # Update the priority
        old_priority = task.priority
        task.priority = priority
        task.update_timestamp()
        
        # Save the task
        self.db_session.add(task)
        self.db_session.commit()
        self.db_session.refresh(task)
        
        # Publish event to Kafka
        send_task_event("TASK_PRIORITY_UPDATED", {
            "task_id": str(task.id),
            "user_id": str(user_id),
            "old_priority": old_priority,
            "new_priority": priority
        })
        
        main_logger.info(f"Updated priority for task: {task_id} from {old_priority} to {priority}")
        
        return task
    
    def get_task_with_priority(self, task_id: uuid.UUID, user_id: uuid.UUID) -> Optional[Task]:
        """
        Get a task with its priority
        """
        task = self.db_session.get(Task, task_id)
        
        if not task:
            raise ResourceNotFoundError("Task", str(task_id))
        
        if task.user_id != user_id:
            raise ValidationError("Access denied: Task does not belong to user")
        
        return task
    
    def _validate_priority(self, priority: TaskPriority):
        """
        Validate the priority value
        """
        valid_priorities = [TaskPriority.LOW, TaskPriority.MEDIUM, TaskPriority.HIGH, TaskPriority.URGENT]
        if priority not in valid_priorities:
            raise ValidationError(f"Invalid priority: {priority}. Valid priorities are: {valid_priorities}")