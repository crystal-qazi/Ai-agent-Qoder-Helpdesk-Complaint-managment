"""Models package initialization."""
from app.models.user import User, Role, Permission, UserProfile, LoginAttempt
from app.models.department import Department
from app.models.phone_contact import PhoneContact
from app.models.software import SoftwareCatalog
from app.models.category import Category
from app.models.priority import Priority
from app.models.status import Status
from app.models.complaint import (
    Complaint, ComplaintNumberSequence, ComplaintAssignment, ComplaintStatusHistory,
    ComplaintHistory, Comment, Attachment
)
from app.models.sla import SLAPolicy, SLAHistory, Holiday, WorkingSchedule
from app.models.notification import Notification
from app.models.audit import AuditLog
from app.models.settings import SystemSetting

__all__ = [
    'User', 'Role', 'Permission', 'UserProfile', 'LoginAttempt',
    'Department', 'PhoneContact', 'SoftwareCatalog', 'Category', 'Priority', 'Status',
    'Complaint', 'ComplaintNumberSequence', 'ComplaintAssignment', 'ComplaintStatusHistory',
    'ComplaintHistory', 'Comment', 'Attachment',
    'SLAPolicy', 'SLAHistory', 'Holiday', 'WorkingSchedule',
    'Notification', 'AuditLog', 'SystemSetting',
]