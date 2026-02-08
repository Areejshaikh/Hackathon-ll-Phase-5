"""
API endpoints for priorities, tags, and search in the Todo Pro application
"""

from fastapi import APIRouter, Depends, HTTPException, status
from typing import Optional, List
from datetime import datetime
import uuid

from backend.src.api import app
from backend.src.database import get_session
from backend.src.models.task import Task, TaskPriority, TaskStatus
from backend.src.services.priority_service import PriorityService
from backend.src.services.tag_service import TagService
from backend.src.services.search_service import SearchService
from backend.src.auth import get_current_user
from backend.src.utils.errors import ValidationError, handle_exceptions, log_api_call
from backend.src.config.settings import settings


# Router for priority endpoints
priority_router = APIRouter(prefix="/priorities", tags=["priorities"])


@priority_router.put("/{task_id}", response_model=Task)
@handle_exceptions
@log_api_call("set_task_priority")
async def set_task_priority(
    task_id: uuid.UUID,
    priority: TaskPriority,
    current_user: str = Depends(get_current_user),
    db_session = Depends(get_session)
):
    """
    Set priority for a task
    """
    # Create the service instance
    service = PriorityService(db_session)
    
    # Set the task priority
    task = service.set_task_priority(
        task_id=task_id,
        user_id=uuid.UUID(int=1),  # In a real app, this would come from current_user
        priority=priority
    )
    
    return task


# Router for tag endpoints
tag_router = APIRouter(prefix="/tags", tags=["tags"])


@tag_router.put("/{task_id}", response_model=Task)
@handle_exceptions
@log_api_call("set_task_tags")
async def set_task_tags(
    task_id: uuid.UUID,
    tags: List[str],
    current_user: str = Depends(get_current_user),
    db_session = Depends(get_session)
):
    """
    Set tags for a task (replaces all existing tags)
    """
    # Create the service instance
    service = TagService(db_session)
    
    # Set the task tags
    task = service.set_task_tags(
        task_id=task_id,
        user_id=uuid.UUID(int=1),  # In a real app, this would come from current_user
        tags=tags
    )
    
    return task


@tag_router.post("/{task_id}/add", response_model=Task)
@handle_exceptions
@log_api_call("add_task_tags")
async def add_task_tags(
    task_id: uuid.UUID,
    tags: List[str],
    current_user: str = Depends(get_current_user),
    db_session = Depends(get_session)
):
    """
    Add tags to a task
    """
    # Create the service instance
    service = TagService(db_session)
    
    # Add tags to the task
    task = service.add_tags_to_task(
        task_id=task_id,
        user_id=uuid.UUID(int=1),  # In a real app, this would come from current_user
        tags=tags
    )
    
    return task


@tag_router.post("/{task_id}/remove", response_model=Task)
@handle_exceptions
@log_api_call("remove_task_tags")
async def remove_task_tags(
    task_id: uuid.UUID,
    tags: List[str],
    current_user: str = Depends(get_current_user),
    db_session = Depends(get_session)
):
    """
    Remove tags from a task
    """
    # Create the service instance
    service = TagService(db_session)
    
    # Remove tags from the task
    task = service.remove_tags_from_task(
        task_id=task_id,
        user_id=uuid.UUID(int=1),  # In a real app, this would come from current_user
        tags_to_remove=tags
    )
    
    return task


# Router for search endpoints
search_router = APIRouter(prefix="/search", tags=["search"])


@search_router.get("/", response_model=dict)
@handle_exceptions
@log_api_call("search_tasks")
async def search_tasks(
    query: Optional[str] = None,
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
    tag: Optional[str] = None,
    due_after: Optional[datetime] = None,
    due_before: Optional[datetime] = None,
    sort_by: Optional[str] = None,
    sort_order: Optional[str] = None,
    page: int = 1,
    limit: int = 20,
    current_user: str = Depends(get_current_user),
    db_session = Depends(get_session)
):
    """
    Search and filter tasks based on various criteria
    """
    # Create the service instance
    service = SearchService(db_session)
    
    # Search for tasks
    result = service.search_tasks(
        user_id=uuid.UUID(int=1),  # In a real app, this would come from current_user
        query=query,
        status=status,
        priority=priority,
        tag=tag,
        due_after=due_after,
        due_before=due_before,
        sort_by=sort_by,
        sort_order=sort_order,
        page=page,
        limit=limit
    )
    
    return result


@search_router.get("/stats", response_model=dict)
@handle_exceptions
@log_api_call("get_task_statistics")
async def get_task_statistics(
    current_user: str = Depends(get_current_user),
    db_session = Depends(get_session)
):
    """
    Get task statistics for the current user
    """
    # Create the service instance
    service = SearchService(db_session)
    
    # Get statistics
    stats = service.get_task_statistics(
        user_id=uuid.UUID(int=1)  # In a real app, this would come from current_user
    )
    
    return stats


# Mount the routers to the main app
app.include_router(priority_router)
app.include_router(tag_router)
app.include_router(search_router)