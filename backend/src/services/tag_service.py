"""
Service for managing task tags in the Todo Pro application
"""

from typing import Optional, List
from datetime import datetime
import uuid
from sqlmodel import Session, select
import json

from backend.src.models.task import Task
from backend.src.database import get_session
from backend.src.utils.errors import ValidationError, ResourceNotFoundError, main_logger
from backend.src.kafka import send_task_event


class TagService:
    """
    Service class for handling task tag operations
    """
    
    def __init__(self, db_session: Session):
        self.db_session = db_session
    
    def add_tags_to_task(
        self,
        task_id: uuid.UUID,
        user_id: uuid.UUID,
        tags: List[str]
    ) -> Task:
        """
        Add tags to a task
        """
        # Validate input data
        self._validate_tags(tags)
        
        # Get the task
        task = self.db_session.get(Task, task_id)
        
        if not task:
            raise ResourceNotFoundError("Task", str(task_id))
        
        if task.user_id != user_id:
            raise ValidationError("Access denied: Task does not belong to user")
        
        # Get existing tags and add new ones
        existing_tags = self._deserialize_tags(task.tags) if task.tags else []
        new_tags = list(set(existing_tags + tags))  # Remove duplicates
        
        # Validate total tag count
        if len(new_tags) > 50:
            raise ValidationError("Maximum 50 tags allowed per task")
        
        # Update the tags
        old_tags = existing_tags[:]
        task.tags = self._serialize_tags(new_tags)
        task.update_timestamp()
        
        # Save the task
        self.db_session.add(task)
        self.db_session.commit()
        self.db_session.refresh(task)
        
        # Publish event to Kafka
        send_task_event("TASK_TAGS_ADDED", {
            "task_id": str(task.id),
            "user_id": str(user_id),
            "added_tags": tags,
            "all_tags": new_tags
        })
        
        main_logger.info(f"Added tags to task: {task_id}. Old tags: {old_tags}, New tags: {new_tags}")
        
        return task
    
    def remove_tags_from_task(
        self,
        task_id: uuid.UUID,
        user_id: uuid.UUID,
        tags_to_remove: List[str]
    ) -> Task:
        """
        Remove tags from a task
        """
        # Validate input data
        self._validate_tags(tags_to_remove)
        
        # Get the task
        task = self.db_session.get(Task, task_id)
        
        if not task:
            raise ResourceNotFoundError("Task", str(task_id))
        
        if task.user_id != user_id:
            raise ValidationError("Access denied: Task does not belong to user")
        
        # Get existing tags and remove specified ones
        existing_tags = self._deserialize_tags(task.tags) if task.tags else []
        new_tags = [tag for tag in existing_tags if tag not in tags_to_remove]
        
        # Update the tags
        old_tags = existing_tags[:]
        task.tags = self._serialize_tags(new_tags)
        task.update_timestamp()
        
        # Save the task
        self.db_session.add(task)
        self.db_session.commit()
        self.db_session.refresh(task)
        
        # Publish event to Kafka
        send_task_event("TASK_TAGS_REMOVED", {
            "task_id": str(task.id),
            "user_id": str(user_id),
            "removed_tags": tags_to_remove,
            "remaining_tags": new_tags
        })
        
        main_logger.info(f"Removed tags from task: {task_id}. Old tags: {old_tags}, New tags: {new_tags}")
        
        return task
    
    def set_task_tags(
        self,
        task_id: uuid.UUID,
        user_id: uuid.UUID,
        tags: List[str]
    ) -> Task:
        """
        Set tags for a task (replaces all existing tags)
        """
        # Validate input data
        self._validate_tags(tags)
        
        # Get the task
        task = self.db_session.get(Task, task_id)
        
        if not task:
            raise ResourceNotFoundError("Task", str(task_id))
        
        if task.user_id != user_id:
            raise ValidationError("Access denied: Task does not belong to user")
        
        # Update the tags
        old_tags = self._deserialize_tags(task.tags) if task.tags else []
        task.tags = self._serialize_tags(tags)
        task.update_timestamp()
        
        # Save the task
        self.db_session.add(task)
        self.db_session.commit()
        self.db_session.refresh(task)
        
        # Publish event to Kafka
        send_task_event("TASK_TAGS_SET", {
            "task_id": str(task.id),
            "user_id": str(user_id),
            "old_tags": old_tags,
            "new_tags": tags
        })
        
        main_logger.info(f"Set tags for task: {task_id}. Old tags: {old_tags}, New tags: {tags}")
        
        return task
    
    def get_task_with_tags(self, task_id: uuid.UUID, user_id: uuid.UUID) -> Optional[Task]:
        """
        Get a task with its tags
        """
        task = self.db_session.get(Task, task_id)
        
        if not task:
            raise ResourceNotFoundError("Task", str(task_id))
        
        if task.user_id != user_id:
            raise ValidationError("Access denied: Task does not belong to user")
        
        return task
    
    def _validate_tags(self, tags: List[str]):
        """
        Validate the tags list
        """
        if len(tags) > 50:
            raise ValidationError("Maximum 50 tags allowed in a single operation")
        
        for tag in tags:
            if len(tag) > 30:
                raise ValidationError(f"Tag '{tag}' exceeds 30 character limit")
            if not tag.replace('-', '').replace('_', '').isalnum():
                raise ValidationError(f"Tag '{tag}' contains invalid characters. Only alphanumeric, hyphens, and underscores allowed.")
    
    def _serialize_tags(self, tags: List[str]) -> str:
        """
        Serialize tags list to JSON string
        """
        return json.dumps(tags)
    
    def _deserialize_tags(self, tags_str: str) -> List[str]:
        """
        Deserialize tags JSON string to list
        """
        if not tags_str:
            return []
        return json.loads(tags_str)