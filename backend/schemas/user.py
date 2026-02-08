from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class UserBase(BaseModel):
    email: str
    first_name: Optional[str] = None  # Ye add karein
    last_name: Optional[str] = None   # Ye add karein


class UserCreate(UserBase):
<<<<<<< HEAD
    password: str
=======
    password: str Field(..., max_length=72)
>>>>>>> 182b153 (phase-4)


class UserUpdate(BaseModel):
    email: Optional[str] = None


class UserResponse(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime