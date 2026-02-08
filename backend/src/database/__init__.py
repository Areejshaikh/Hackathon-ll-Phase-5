"""
Database configuration and setup for Todo Pro backend
"""

from sqlmodel import SQLModel, create_engine, Session
from sqlalchemy import Engine
import os
from typing import Generator

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/todo_db")

# Create engine
engine = create_engine(DATABASE_URL, echo=True)


def create_db_and_tables():
    """Create database tables based on SQLModel definitions"""
    SQLModel.metadata.create_all(engine)


def get_session() -> Generator:
    """Get a database session"""
    with Session(engine) as session:
        yield session