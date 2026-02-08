"""
Dapr-based job scheduler for recurring tasks and reminders
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, Callable
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.jobstores.memory import MemoryJobStore
from apscheduler.executors.pool import ThreadPoolExecutor
import uuid

from backend.src.utils.errors import main_logger
from backend.src.database import get_session
from backend.src.models.task import Task, RecurringPattern
from backend.src.models.reminder import Reminder, ReminderMethod
from backend.src.kafka import send_task_event
from backend.src.services.notification_service import notification_service


class JobScheduler:
    """
    Dapr-based job scheduler for managing recurring tasks and reminders
    """

    def __init__(self):
        self.scheduler = AsyncIOScheduler(
            jobstores={'default': MemoryJobStore()},
            executors={'default': ThreadPoolExecutor(20)},
            job_defaults={'coalesce': False, 'max_instances': 3}
        )
        self.logger = main_logger
        self.started = False

    def start(self):
        """Start the scheduler"""
        if not self.started:
            self.scheduler.start()
            self.started = True
            self.logger.info("Job scheduler started")

    def shutdown(self):
        """Shutdown the scheduler"""
        if self.started:
            self.scheduler.shutdown()
            self.started = False
            self.logger.info("Job scheduler shut down")

    def schedule_recurring_task(self, pattern_id: str, pattern_data: Dict[str, Any]):
        """
        Schedule a recurring task based on the recurrence pattern
        """
        # Determine the cron expression based on the pattern
        cron_expr = self._get_cron_expression(pattern_data)

        if cron_expr:
            job_id = f"recurring_task_{pattern_id}"

            # Add the job to the scheduler
            self.scheduler.add_job(
                func=self._execute_recurring_task,
                trigger=CronTrigger.from_crontab(cron_expr),
                id=job_id,
                name=f"Recurring task for pattern {pattern_id}",
                args=[pattern_id, pattern_data],
                replace_existing=True
            )

            self.logger.info(f"Scheduled recurring task job: {job_id} with cron: {cron_expr}")

    def schedule_reminder(self, reminder_id: str, scheduled_time: datetime):
        """
        Schedule a reminder to be sent at the specified time
        """
        job_id = f"reminder_{reminder_id}"

        # Calculate the time to run (subtracting a small buffer)
        run_time = scheduled_time - timedelta(seconds=1)

        if run_time > datetime.now():
            self.scheduler.add_job(
                func=self._send_reminder,
                trigger='date',
                run_date=run_time,
                id=job_id,
                name=f"Reminder {reminder_id}",
                args=[reminder_id],
                replace_existing=True
            )

            self.logger.info(f"Scheduled reminder job: {job_id} for time: {scheduled_time}")
        else:
            self.logger.warning(f"Cannot schedule past reminder: {scheduled_time}")

    def _get_cron_expression(self, pattern_data: Dict[str, Any]) -> str:
        """
        Convert recurrence pattern to cron expression
        """
        pattern_type = pattern_data.get('pattern_type', '').lower()
        interval = pattern_data.get('interval', 1)

        # Default to daily at midnight if no valid pattern
        cron_expr = "0 0 * * *"

        if pattern_type == 'daily':
            # Daily at midnight: 0 0 * * *
            cron_expr = f"0 0 */{interval} * *"
        elif pattern_type == 'weekly':
            # Weekly on Sunday at midnight: 0 0 * * 0
            days_of_week = pattern_data.get('days_of_week', [0])  # Default to Sunday
            days_str = ','.join(map(str, days_of_week))
            cron_expr = f"0 0 * * {days_str}/{interval}"
        elif pattern_type == 'monthly':
            # Monthly on the 1st at midnight: 0 0 1 * *
            day_of_month = pattern_data.get('day_of_month', 1)
            cron_expr = f"0 0 {day_of_month}/{interval} * *"
        elif pattern_type == 'yearly':
            # Yearly on Jan 1st at midnight: 0 0 1 1 *
            cron_expr = f"0 0 {interval} 1 *"
        elif pattern_type == 'custom':
            # Custom pattern - use provided cron expression
            cron_expr = pattern_data.get('cron_expression', cron_expr)

        return cron_expr

    async def _execute_recurring_task(self, pattern_id: str, pattern_data: Dict[str, Any]):
        """
        Execute a recurring task based on the pattern
        """
        try:
            self.logger.info(f"Executing recurring task for pattern: {pattern_id}")

            # In a real implementation, this would:
            # 1. Create a new task instance based on the pattern
            # 2. Save it to the database
            # 3. Publish an event about the new task

            # For now, we'll just log the execution
            new_task_data = {
                "pattern_id": pattern_id,
                "execution_time": datetime.now().isoformat(),
                "pattern_data": pattern_data
            }

            # Publish event to Kafka
            send_task_event("TASK_RECURRING_EXECUTED", new_task_data)

            self.logger.info(f"Completed recurring task execution for pattern: {pattern_id}")
        except Exception as e:
            self.logger.error(f"Error executing recurring task for pattern {pattern_id}: {str(e)}")

    async def _send_reminder(self, reminder_id: str):
        """
        Send a reminder notification
        """
        try:
            self.logger.info(f"Sending reminder: {reminder_id}")

            # In a real implementation, this would:
            # 1. Fetch the reminder details from the database
            # 2. Send the notification via the specified method (email, push, etc.)
            # 3. Update the reminder status to 'sent'

            # For now, we'll simulate sending the notification
            # In a real implementation, we would fetch the reminder from the database
            # and use the notification service to send the actual notification
            reminder_details = {
                "id": reminder_id,
                "method": ReminderMethod.EMAIL,  # Default to email
                "recipient": "user@example.com",  # Would come from user profile
                "subject": "Task Reminder",
                "message": f"This is a reminder for your task. Reminder ID: {reminder_id}",
                "user_id": "user-123",  # Would come from the reminder record
            }

            # Send the notification using the notification service
            success = await notification_service.send_notification(
                method=reminder_details["method"],
                recipient=reminder_details["recipient"],
                subject=reminder_details["subject"],
                message=reminder_details["message"],
                user_id=reminder_details["user_id"],
                reminder_id=reminder_id
            )

            if success:
                self.logger.info(f"Reminder sent successfully: {reminder_id}")
                
                # Publish event to Kafka
                reminder_data = {
                    "reminder_id": reminder_id,
                    "sent_time": datetime.now().isoformat(),
                    "status": "sent"
                }
                send_task_event("REMINDER_SENT", reminder_data)
            else:
                self.logger.error(f"Failed to send reminder: {reminder_id}")
                
                # Publish event to Kafka indicating failure
                reminder_data = {
                    "reminder_id": reminder_id,
                    "sent_time": datetime.now().isoformat(),
                    "status": "failed"
                }
                send_task_event("REMINDER_FAILED", reminder_data)

            self.logger.info(f"Completed sending reminder: {reminder_id}")
        except Exception as e:
            self.logger.error(f"Error sending reminder {reminder_id}: {str(e)}")

    def reschedule_all(self):
        """
        Reschedule all recurring tasks and reminders
        This would typically be called when the application starts
        """
        try:
            # In a real implementation, this would:
            # 1. Fetch all active recurring patterns from the database
            # 2. Schedule jobs for each pattern
            # 3. Fetch all pending reminders from the database
            # 4. Schedule jobs for each reminder

            self.logger.info("Rescheduling all recurring tasks and reminders")

            # Placeholder implementation
            # Actual implementation would query the database for active patterns and reminders
            pass
        except Exception as e:
            self.logger.error(f"Error rescheduling jobs: {str(e)}")


# Global scheduler instance
job_scheduler = JobScheduler()


def get_job_scheduler() -> JobScheduler:
    """
    Get the global job scheduler instance
    """
    return job_scheduler