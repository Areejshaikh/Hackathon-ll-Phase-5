"""
Validation and error handling for recurring tasks
"""

from datetime import datetime
from typing import Dict, Any, List, Optional
import uuid


def validate_recurring_task_data(
    title: str, 
    description: Optional[str], 
    status: str, 
    priority: str, 
    due_date: Optional[datetime], 
    tags: Optional[List[str]], 
    recurrence_pattern: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Validate recurring task data and return cleaned data
    """
    errors = []
    
    # Validate title
    if not title or len(title.strip()) == 0:
        errors.append("Title is required")
    elif len(title) > 200:
        errors.append("Title must be 200 characters or less")
    
    # Validate description
    if description and len(description) > 1000:
        errors.append("Description must be 1000 characters or less")
    
    # Validate status
    valid_statuses = ["to-do", "in-progress", "completed", "archived"]
    if status not in valid_statuses:
        errors.append(f"Status must be one of: {', '.join(valid_statuses)}")
    
    # Validate priority
    valid_priorities = ["low", "medium", "high", "urgent"]
    if priority not in valid_priorities:
        errors.append(f"Priority must be one of: {', '.join(valid_priorities)}")
    
    # Validate due date
    if due_date and due_date < datetime.now():
        errors.append("Due date must be in the future")
    
    # Validate tags
    if tags:
        if len(tags) > 50:
            errors.append("Maximum 50 tags allowed per task")
        else:
            for tag in tags:
                if len(tag) > 30:
                    errors.append(f"Tag '{tag}' exceeds 30 character limit")
                if not tag.replace('-', '').replace('_', '').isalnum():
                    errors.append(f"Tag '{tag}' contains invalid characters. Only alphanumeric, hyphens, and underscores allowed.")
    
    # Validate recurrence pattern
    if not recurrence_pattern:
        errors.append("Recurrence pattern is required")
    else:
        pattern_errors = validate_recurrence_pattern(recurrence_pattern)
        errors.extend(pattern_errors)
    
    if errors:
        raise ValueError(f"Validation errors: {'; '.join(errors)}")
    
    # Return cleaned data
    return {
        "title": title.strip(),
        "description": description.strip() if description else None,
        "status": status,
        "priority": priority,
        "due_date": due_date,
        "tags": tags,
        "recurrence_pattern": recurrence_pattern
    }


def validate_recurrence_pattern(pattern: Dict[str, Any]) -> List[str]:
    """
    Validate recurrence pattern and return list of errors
    """
    errors = []
    
    if not isinstance(pattern, dict):
        return ["Recurrence pattern must be a dictionary"]
    
    pattern_type = pattern.get('pattern_type')
    if not pattern_type:
        errors.append("Pattern type is required")
    else:
        valid_types = ["daily", "weekly", "monthly", "yearly", "custom"]
        if pattern_type not in valid_types:
            errors.append(f"Invalid pattern type: {pattern_type}. Valid types are: {', '.join(valid_types)}")
    
    interval = pattern.get('interval', 1)
    if not isinstance(interval, int) or interval < 1:
        errors.append("Interval must be a positive integer")
    
    if pattern_type == "weekly":
        days_of_week = pattern.get('days_of_week', [])
        if not isinstance(days_of_week, list):
            errors.append("Days of week must be a list")
        else:
            for day in days_of_week:
                if not isinstance(day, int) or day < 0 or day > 6:
                    errors.append("Days of week must be integers between 0 and 6 (0=Sunday, 6=Saturday)")
    
    if pattern_type == "monthly":
        day_of_month = pattern.get('day_of_month')
        if day_of_month is not None:
            if not isinstance(day_of_month, int) or day_of_month < 1 or day_of_month > 31:
                errors.append("Day of month must be an integer between 1 and 31")
    
    occurrences = pattern.get('occurrences')
    if occurrences is not None:
        if not isinstance(occurrences, int) or occurrences < 1:
            errors.append("Occurrences must be a positive integer")
    
    end_date = pattern.get('end_date')
    if end_date and isinstance(end_date, datetime) and end_date < datetime.now():
        errors.append("End date must be in the future")
    
    return errors


def validate_task_update_data(
    title: Optional[str] = None,
    description: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    due_date: Optional[datetime] = None,
    tags: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Validate task update data and return cleaned data
    """
    errors = []
    
    # Validate title if provided
    if title is not None:
        if len(title.strip()) == 0:
            errors.append("Title cannot be empty")
        elif len(title) > 200:
            errors.append("Title must be 200 characters or less")
    
    # Validate description if provided
    if description is not None and len(description) > 1000:
        errors.append("Description must be 1000 characters or less")
    
    # Validate status if provided
    if status is not None:
        valid_statuses = ["to-do", "in-progress", "completed", "archived"]
        if status not in valid_statuses:
            errors.append(f"Status must be one of: {', '.join(valid_statuses)}")
    
    # Validate priority if provided
    if priority is not None:
        valid_priorities = ["low", "medium", "high", "urgent"]
        if priority not in valid_priorities:
            errors.append(f"Priority must be one of: {', '.join(valid_priorities)}")
    
    # Validate due date if provided
    if due_date is not None and due_date < datetime.now():
        errors.append("Due date must be in the future")
    
    # Validate tags if provided
    if tags is not None:
        if len(tags) > 50:
            errors.append("Maximum 50 tags allowed per task")
        else:
            for tag in tags:
                if len(tag) > 30:
                    errors.append(f"Tag '{tag}' exceeds 30 character limit")
                if not tag.replace('-', '').replace('_', '').isalnum():
                    errors.append(f"Tag '{tag}' contains invalid characters. Only alphanumeric, hyphens, and underscores allowed.")
    
    if errors:
        raise ValueError(f"Validation errors: {'; '.join(errors)}")
    
    # Return cleaned data
    cleaned_data = {}
    if title is not None:
        cleaned_data["title"] = title.strip()
    if description is not None:
        cleaned_data["description"] = description.strip()
    if status is not None:
        cleaned_data["status"] = status
    if priority is not None:
        cleaned_data["priority"] = priority
    if due_date is not None:
        cleaned_data["due_date"] = due_date
    if tags is not None:
        cleaned_data["tags"] = tags
    
    return cleaned_data