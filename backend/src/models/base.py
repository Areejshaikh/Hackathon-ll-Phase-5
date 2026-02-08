import uuid
from datetime import datetime
from typing import Optional, List, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship

# 1. Define the missing function first
def generate_uuid() -> str:
    return str(uuid.uuid4())

# 2. Use TYPE_CHECKING for the loop-heavy imports
if TYPE_CHECKING:
    from src.models.reminder import Reminder
    from src.models.task import Task

class BaseModel(SQLModel):
    """Base model with common fields."""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


    
    # Use the function we just defined
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    email: str = Field(unique=True, nullable=False)
    username: str = Field(unique=True, nullable=False)
    password_hash: str = Field(nullable=False)
    
    # Relationships (Using Strings to avoid crashes)
    tasks: List["Task"] = Relationship(back_populates="user")
    reminders: List["Reminder"] = Relationship(back_populates="user")