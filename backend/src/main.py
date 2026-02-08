"""
Main application entry point for Todo Pro backend
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from backend.src.api import app  # This is the main app instance
from backend.src.database import create_db_and_tables
from backend.src.services.job_scheduler import job_scheduler
from backend.src.kafka.task_consumer import start_task_event_consumer


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Starting up Todo Pro backend...")
    create_db_and_tables()
    job_scheduler.start()

    # Start the Kafka consumer
    start_task_event_consumer()

    # Initialize any other startup tasks here
    # For example: connecting to external services, loading configuration, etc.

    yield  # This is where the application runs

    # Shutdown
    print("Shutting down Todo Pro backend...")
    job_scheduler.shutdown()
    # Add any cleanup tasks here


# Update the app instance with the lifespan
app.router.lifespan_context = lifespan

# Include API routes
from backend.src.api.v1 import recurring_tasks  # This will register the routes
from backend.src.api.v1 import reminders  # This will register the reminder routes
from backend.src.api.v1 import task_management  # This will register the task management routes

# The app instance is now ready to be used by uvicorn