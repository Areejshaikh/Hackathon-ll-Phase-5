"""
Task model for the Todo Pro application
"""

from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from typing import Optional
import uuid
from enum import Enum
from src.models.base import BaseModel


class TaskStatus(str, Enum):
    TO_DO = "to-do"
    IN_PROGRESS = "in-progress"
    COMPLETED = "completed"
    ARCHIVED = "archived"


class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class Task(BaseModel, table=True):
    """
    Represents a user task with properties like title, description, status, priority, tags, due date, recurrence pattern.
    """
    __tablename__ = "tasks"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="users.id", nullable=False)
    title: str = Field(nullable=False, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None)
    status: TaskStatus = Field(default=TaskStatus.TO_DO, nullable=False)
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM, nullable=False)
    due_date: Optional[datetime] = Field(default=None)
    completed_at: Optional[datetime] = Field(default=None)
    tags: Optional[str] = Field(default=None)  # JSON string for tags array
    recurrence_pattern: Optional[str] = Field(default=None)  # JSON string for recurrence pattern

    # Relationships
    # Note: Relationships are defined in the User model to avoid circular imports


class RecurringPattern(BaseModel, table=True):
    """
    Defines how often a task recurs (daily, weekly, monthly, etc.).
    """
    __tablename__ = "recurring_patterns"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    task_id: uuid.UUID = Field(foreign_key="tasks.id", nullable=False)
    pattern_type: str = Field(nullable=False)  # daily, weekly, monthly, yearly, custom
    interval: int = Field(default=1, ge=1)  # Interval multiplier (e.g., every 2 weeks)
    days_of_week: Optional[str] = Field(default=None)  # JSON string for days of week array
    day_of_month: Optional[int] = Field(default=None, ge=1, le=31)  # Day of month for monthly patterns
    occurrences: Optional[int] = Field(default=None, ge=1)  # Number of times to repeat (null for indefinite)
    end_date: Optional[datetime] = Field(default=None)  # Date when recurrence should end

    # Relationship
    # Note: Relationships are defined in the Task model to avoid circular imports