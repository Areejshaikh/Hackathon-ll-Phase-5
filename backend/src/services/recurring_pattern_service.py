"""
Service for managing recurring patterns in the Todo Pro application
"""

from typing import Optional, Dict, Any
from datetime import datetime
import uuid
from sqlmodel import Session, select

from backend.src.models.task import RecurringPattern
from backend.src.database import get_session
from backend.src.utils.errors import ValidationError, ResourceNotFoundError, main_logger
from backend.src.services.job_scheduler import get_job_scheduler


class RecurringPatternService:
    """
    Service class for handling recurring pattern operations
    """
    
    def __init__(self, db_session: Session):
        self.db_session = db_session
        self.job_scheduler = get_job_scheduler()
    
    def create_pattern(
        self,
        task_id: uuid.UUID,
        pattern_type: str,
        interval: int = 1,
        days_of_week: Optional[list] = None,
        day_of_month: Optional[int] = None,
        occurrences: Optional[int] = None,
        end_date: Optional[datetime] = None
    ) -> RecurringPattern:
        """
        Create a new recurring pattern
        """
        # Validate the pattern
        self._validate_pattern_data(
            pattern_type, interval, days_of_week, day_of_month, occurrences, end_date
        )
        
        # Create the pattern
        pattern = RecurringPattern(
            task_id=task_id,
            pattern_type=pattern_type,
            interval=interval,
            days_of_week=self._serialize_days_of_week(days_of_week) if days_of_week else None,
            day_of_month=day_of_month,
            occurrences=occurrences,
            end_date=end_date
        )
        
        # Add to session and commit
        self.db_session.add(pattern)
        self.db_session.commit()
        self.db_session.refresh(pattern)
        
        # Schedule the recurring task job
        self.job_scheduler.schedule_recurring_task(
            str(pattern.id),
            {
                "pattern_type": pattern_type,
                "interval": interval,
                "days_of_week": days_of_week,
                "day_of_month": day_of_month,
                "occurrences": occurrences,
                "end_date": end_date.isoformat() if end_date else None
            }
        )
        
        main_logger.info(f"Created recurring pattern: {pattern.id} for task: {task_id}")
        
        return pattern
    
    def get_pattern(self, pattern_id: uuid.UUID) -> Optional[RecurringPattern]:
        """
        Get a recurring pattern by ID
        """
        pattern = self.db_session.get(RecurringPattern, pattern_id)
        
        if not pattern:
            raise ResourceNotFoundError("RecurringPattern", str(pattern_id))
        
        return pattern
    
    def update_pattern(
        self,
        pattern_id: uuid.UUID,
        pattern_type: Optional[str] = None,
        interval: Optional[int] = None,
        days_of_week: Optional[list] = None,
        day_of_month: Optional[int] = None,
        occurrences: Optional[int] = None,
        end_date: Optional[datetime] = None
    ) -> RecurringPattern:
        """
        Update a recurring pattern
        """
        pattern = self.db_session.get(RecurringPattern, pattern_id)
        
        if not pattern:
            raise ResourceNotFoundError("RecurringPattern", str(pattern_id))
        
        # Update fields if provided
        if pattern_type is not None:
            self._validate_pattern_type(pattern_type)
            pattern.pattern_type = pattern_type
        if interval is not None:
            self._validate_interval(interval)
            pattern.interval = interval
        if days_of_week is not None:
            self._validate_days_of_week(days_of_week)
            pattern.days_of_week = self._serialize_days_of_week(days_of_week)
        if day_of_month is not None:
            self._validate_day_of_month(day_of_month)
            pattern.day_of_month = day_of_month
        if occurrences is not None:
            self._validate_occurrences(occurrences)
            pattern.occurrences = occurrences
        if end_date is not None:
            self._validate_end_date(end_date)
            pattern.end_date = end_date
        
        pattern.update_timestamp()
        
        self.db_session.add(pattern)
        self.db_session.commit()
        self.db_session.refresh(pattern)
        
        # Reschedule the recurring task job with updated pattern
        self.job_scheduler.schedule_recurring_task(
            str(pattern.id),
            {
                "pattern_type": pattern.pattern_type,
                "interval": pattern.interval,
                "days_of_week": self._deserialize_days_of_week(pattern.days_of_week),
                "day_of_month": pattern.day_of_month,
                "occurrences": pattern.occurrences,
                "end_date": pattern.end_date.isoformat() if pattern.end_date else None
            }
        )
        
        main_logger.info(f"Updated recurring pattern: {pattern.id}")
        
        return pattern
    
    def delete_pattern(self, pattern_id: uuid.UUID) -> bool:
        """
        Delete a recurring pattern
        """
        pattern = self.db_session.get(RecurringPattern, pattern_id)
        
        if not pattern:
            raise ResourceNotFoundError("RecurringPattern", str(pattern_id))
        
        self.db_session.delete(pattern)
        self.db_session.commit()
        
        main_logger.info(f"Deleted recurring pattern: {pattern_id}")
        
        return True
    
    def get_patterns_by_task(self, task_id: uuid.UUID) -> list[RecurringPattern]:
        """
        Get all recurring patterns for a specific task
        """
        statement = select(RecurringPattern).where(RecurringPattern.task_id == task_id)
        patterns = self.db_session.exec(statement).all()
        
        return patterns
    
    def _validate_pattern_data(
        self,
        pattern_type: str,
        interval: int,
        days_of_week: Optional[list],
        day_of_month: Optional[int],
        occurrences: Optional[int],
        end_date: Optional[datetime]
    ):
        """
        Validate all pattern data
        """
        self._validate_pattern_type(pattern_type)
        self._validate_interval(interval)
        if days_of_week is not None:
            self._validate_days_of_week(days_of_week)
        if day_of_month is not None:
            self._validate_day_of_month(day_of_month)
        if occurrences is not None:
            self._validate_occurrences(occurrences)
        if end_date is not None:
            self._validate_end_date(end_date)
    
    def _validate_pattern_type(self, pattern_type: str):
        """
        Validate pattern type
        """
        valid_types = ["daily", "weekly", "monthly", "yearly", "custom"]
        if pattern_type not in valid_types:
            raise ValidationError(f"Invalid pattern type: {pattern_type}. Valid types are: {valid_types}")
    
    def _validate_interval(self, interval: int):
        """
        Validate interval
        """
        if not isinstance(interval, int) or interval < 1:
            raise ValidationError("Interval must be a positive integer")
    
    def _validate_days_of_week(self, days_of_week: list):
        """
        Validate days of week
        """
        if not isinstance(days_of_week, list):
            raise ValidationError("Days of week must be a list")
        
        for day in days_of_week:
            if not isinstance(day, int) or day < 0 or day > 6:
                raise ValidationError("Days of week must be integers between 0 and 6 (0=Sunday, 6=Saturday)")
    
    def _validate_day_of_month(self, day_of_month: int):
        """
        Validate day of month
        """
        if not isinstance(day_of_month, int) or day_of_month < 1 or day_of_month > 31:
            raise ValidationError("Day of month must be an integer between 1 and 31")
    
    def _validate_occurrences(self, occurrences: int):
        """
        Validate occurrences
        """
        if not isinstance(occurrences, int) or occurrences < 1:
            raise ValidationError("Occurrences must be a positive integer")
    
    def _validate_end_date(self, end_date: datetime):
        """
        Validate end date
        """
        if end_date < datetime.now():
            raise ValidationError("End date must be in the future")
    
    def _serialize_days_of_week(self, days_of_week: list) -> str:
        """
        Serialize days of week list to JSON string
        """
        import json
        return json.dumps(days_of_week)
    
    def _deserialize_days_of_week(self, days_of_week_str: Optional[str]) -> Optional[list]:
        """
        Deserialize days of week JSON string to list
        """
        if not days_of_week_str:
            return None
        import json
        return json.loads(days_of_week_str)