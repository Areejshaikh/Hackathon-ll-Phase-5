"""
Service for searching and filtering tasks in the Todo Pro application
"""

from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid
from sqlmodel import Session, select, and_, or_
from sqlalchemy.sql import func

from backend.src.models.task import Task, TaskStatus, TaskPriority
from backend.src.models.user import User
from backend.src.database import get_session
from backend.src.utils.errors import ValidationError, ResourceNotFoundError, main_logger


class SearchService:
    """
    Service class for handling task search and filtering operations
    """
    
    def __init__(self, db_session: Session):
        self.db_session = db_session
    
    def search_tasks(
        self,
        user_id: uuid.UUID,
        query: Optional[str] = None,
        status: Optional[TaskStatus] = None,
        priority: Optional[TaskPriority] = None,
        tag: Optional[str] = None,
        due_after: Optional[datetime] = None,
        due_before: Optional[datetime] = None,
        sort_by: Optional[str] = None,
        sort_order: Optional[str] = None,
        page: int = 1,
        limit: int = 20
    ) -> Dict[str, Any]:
        """
        Search and filter tasks based on various criteria
        """
        # Build the query
        stmt = select(Task).where(Task.user_id == user_id)
        
        # Apply filters
        if query:
            stmt = stmt.where(
                or_(
                    Task.title.contains(query),
                    Task.description.contains(query) if Task.description else False
                )
            )
        
        if status:
            stmt = stmt.where(Task.status == status)
        
        if priority:
            stmt = stmt.where(Task.priority == priority)
        
        if tag:
            # For tag search, we need to check if the tag exists in the tags JSON
            # This is a simplified approach - in a real application, you might want to normalize tags into a separate table
            stmt = stmt.where(Task.tags.like(f'%{tag}%'))
        
        if due_after:
            stmt = stmt.where(Task.due_date >= due_after)
        
        if due_before:
            stmt = stmt.where(Task.due_date <= due_before)
        
        # Apply sorting
        if sort_by == "created_at":
            if sort_order == "desc":
                stmt = stmt.order_by(Task.created_at.desc())
            else:
                stmt = stmt.order_by(Task.created_at)
        elif sort_by == "due_date":
            if sort_order == "desc":
                stmt = stmt.order_by(Task.due_date.desc())
            else:
                stmt = stmt.order_by(Task.due_date)
        elif sort_by == "priority":
            if sort_order == "desc":
                stmt = stmt.order_by(Task.priority.desc())
            else:
                stmt = stmt.order_by(Task.priority)
        elif sort_by == "title":
            if sort_order == "desc":
                stmt = stmt.order_by(Task.title.desc())
            else:
                stmt = stmt.order_by(Task.title)
        else:
            # Default sort by creation date, newest first
            stmt = stmt.order_by(Task.created_at.desc())
        
        # Calculate pagination
        offset = (page - 1) * limit
        
        # Get total count for pagination info
        count_stmt = select(func.count()).select_from(stmt.subquery())
        total_count = self.db_session.exec(count_stmt).one()
        
        # Apply pagination
        stmt = stmt.offset(offset).limit(limit)
        
        # Execute query
        tasks = self.db_session.exec(stmt).all()
        
        # Prepare result
        result = {
            "tasks": tasks,
            "total_count": total_count,
            "page": page,
            "limit": limit,
            "has_more": (page * limit) < total_count
        }
        
        main_logger.info(f"Search returned {len(tasks)} tasks out of {total_count} total for user: {user_id}")
        
        return result
    
    def get_task_statistics(self, user_id: uuid.UUID) -> Dict[str, Any]:
        """
        Get task statistics for a user
        """
        # Count tasks by status
        status_counts = {}
        for status in TaskStatus:
            stmt = select(func.count(Task.id)).where(
                and_(Task.user_id == user_id, Task.status == status)
            )
            count = self.db_session.exec(stmt).one()
            status_counts[status.value] = count
        
        # Count tasks by priority
        priority_counts = {}
        for priority in TaskPriority:
            stmt = select(func.count(Task.id)).where(
                and_(Task.user_id == user_id, Task.priority == priority)
            )
            count = self.db_session.exec(stmt).one()
            priority_counts[priority.value] = count
        
        # Count overdue tasks
        stmt = select(func.count(Task.id)).where(
            and_(
                Task.user_id == user_id,
                Task.due_date < datetime.now(),
                Task.status != TaskStatus.COMPLETED
            )
        )
        overdue_count = self.db_session.exec(stmt).one()
        
        # Count tasks due today
        today_start = datetime.combine(datetime.today().date(), datetime.min.time())
        today_end = datetime.combine(datetime.today().date(), datetime.max.time())
        stmt = select(func.count(Task.id)).where(
            and_(
                Task.user_id == user_id,
                Task.due_date >= today_start,
                Task.due_date <= today_end,
                Task.status != TaskStatus.COMPLETED
            )
        )
        due_today_count = self.db_session.exec(stmt).one()
        
        stats = {
            "total_tasks": sum(status_counts.values()),
            "status_breakdown": status_counts,
            "priority_breakdown": priority_counts,
            "overdue_tasks": overdue_count,
            "due_today": due_today_count
        }
        
        main_logger.info(f"Retrieved statistics for user: {user_id}")
        
        return stats