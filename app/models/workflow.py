from sqlalchemy import Column, String, ForeignKey, event
from app.models.base import TenantAwareModel
from fastapi import HTTPException, status

class Workflow(TenantAwareModel):
    __tablename__ = "workflows"

    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    status = Column(String, default="DRAFT", nullable=False)
    creator_id = Column(String, nullable=False)

class WorkflowLog(TenantAwareModel):
    __tablename__ = "workflow_logs"

    workflow_id = Column(String, ForeignKey("workflows.id"), nullable=False)
    previous_status = Column(String, nullable=True)
    new_status = Column(String, nullable=False)
    actor_id = Column(String, nullable=False)
    action = Column(String, nullable=False)


@event.listens_for(WorkflowLog, 'before_update')
def block_audit_log_update(mapper, connection, target):
    """Prevents any modifications to an existing audit log."""
    raise Exception("Audit logs are append-only. Updates are strictly forbidden.")

@event.listens_for(WorkflowLog, 'before_delete')
def block_audit_log_delete(mapper, connection, target):
    """Prevents any deletions of an existing audit log."""
    raise Exception("Audit logs are append-only. Deletions are strictly forbidden.")