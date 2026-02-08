"""
Audit service for tracking task changes and history in the Todo Pro application
"""

from typing import Optional, List
from datetime import datetime
import uuid
from sqlmodel import Field, SQLModel, Session, select
from enum import Enum

from backend.src.database import get_session


class AuditAction(str, Enum):
    """
    Enum for different audit actions
    """
    TASK_CREATED = "TASK_CREATED"
    TASK_UPDATED = "TASK_UPDATED"
    TASK_DELETED = "TASK_DELETED"
    REMINDER_CREATED = "REMINDER_CREATED"
    REMINDER_UPDATED = "REMINDER_UPDATED"
    REMINDER_DELETED = "REMINDER_DELETED"


class AuditLog(SQLModel, table=True):
    """
    Model for storing audit logs
    """
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID
    task_id: Optional[uuid.UUID] = None
    reminder_id: Optional[uuid.UUID] = None
    action: AuditAction
    old_values: Optional[str] = None  # JSON string of old values
    new_values: Optional[str] = None  # JSON string of new values
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class AuditService:
    """
    Service class for handling audit operations
    """
    
    def __init__(self, db_session: Session):
        self.db_session = db_session

    def log_action(
        self,
        user_id: uuid.UUID,
        action: AuditAction,
        task_id: Optional[uuid.UUID] = None,
        reminder_id: Optional[uuid.UUID] = None,
        old_values: Optional[dict] = None,
        new_values: Optional[dict] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ):
        """
        Log an action to the audit trail
        """
        import json
        
        audit_log = AuditLog(
            user_id=user_id,
            task_id=task_id,
            reminder_id=reminder_id,
            action=action,
            old_values=json.dumps(old_values) if old_values else None,
            new_values=json.dumps(new_values) if new_values else None,
            ip_address=ip_address,
            user_agent=user_agent
        )
        
        self.db_session.add(audit_log)
        self.db_session.commit()
        
        return audit_log

    def get_audit_logs_for_user(
        self,
        user_id: uuid.UUID,
        action: Optional[AuditAction] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[AuditLog]:
        """
        Get audit logs for a specific user
        """
        query = select(AuditLog).where(AuditLog.user_id == user_id)
        
        if action:
            query = query.where(AuditLog.action == action)
            
        query = query.order_by(AuditLog.timestamp.desc()).offset(offset).limit(limit)
        
        audit_logs = self.db_session.exec(query).all()
        return audit_logs

    def get_audit_logs_for_task(
        self,
        task_id: uuid.UUID,
        limit: int = 50,
        offset: int = 0
    ) -> List[AuditLog]:
        """
        Get audit logs for a specific task
        """
        query = select(AuditLog).where(AuditLog.task_id == task_id)
        query = query.order_by(AuditLog.timestamp.desc()).offset(offset).limit(limit)
        
        audit_logs = self.db_session.exec(query).all()
        return audit_logs

    def get_recent_activity(
        self,
        user_id: uuid.UUID,
        days: int = 7
    ) -> List[AuditLog]:
        """
        Get recent activity for a user within the specified number of days
        """
        from datetime import timedelta
        
        since_date = datetime.utcnow() - timedelta(days=days)
        query = select(AuditLog).where(
            AuditLog.user_id == user_id,
            AuditLog.timestamp >= since_date
        ).order_by(AuditLog.timestamp.desc())
        
        audit_logs = self.db_session.exec(query).all()
        return audit_logs