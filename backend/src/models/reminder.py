"""
Reminder model for the Todo Pro application
"""

from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from typing import Optional
import uuid
from enum import Enum
from src.models.base import BaseModel


class ReminderMethod(str, Enum):
    EMAIL = "email"
    PUSH_NOTIFICATION = "push_notification"
    SMS = "sms"


class ReminderStatus(str, Enum):
    SCHEDULED = "scheduled"
    SENT = "sent"
    FAILED = "failed"


class Reminder(BaseModel, table=True):
    """
    Represents a scheduled notification for a task due date.
    """
    __tablename__ = "reminders"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    task_id: uuid.UUID = Field(foreign_key="tasks.id", nullable=False)
    user_id: uuid.UUID = Field(foreign_key="users.id", nullable=False)
    scheduled_time: datetime = Field(nullable=False)  # Time when the reminder should be sent
    sent_time: Optional[datetime] = Field(default=None)  # Time when the reminder was actually sent
    method: ReminderMethod = Field(nullable=False)  # Method of delivery
    status: ReminderStatus = Field(default=ReminderStatus.SCHEDULED, nullable=False)  # Status of the reminder

    # Relationships
    task: "Task" = Relationship(back_populates="task_reminders")
    user: "User" = Relationship(back_populates="user_reminders")