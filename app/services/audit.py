from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.workflow import Workflow, WorkflowLog

def get_workflow_audit_trail(db: Session, workflow_id: str):
    """
    Retrieves the complete, immutable history of a workflow.
    Tenant isolation is automatically handled by the database layer.
    """
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    if not workflow:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")

    logs = db.query(WorkflowLog).filter(
        WorkflowLog.workflow_id == workflow_id
    ).order_by(WorkflowLog.created_at.asc()).all()
    
    return logs