from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.workflow import Workflow, WorkflowLog
from app.services.state_machine import validate_transition
from app.events.tasks import process_workflow_event

def create_workflow(db: Session, title: str, description: str, user_id: str, tenant_id: str):
    """Creates a new workflow."""
    new_workflow = Workflow(
        title=title,
        description=description,
        status="DRAFT",
        creator_id=user_id,
        tenant_id=tenant_id
    )
    db.add(new_workflow)
    db.commit()
    db.refresh(new_workflow)
    return new_workflow

def transition_workflow(db: Session, workflow_id: str, new_status: str, user_id: str, action_name: str):
    """
    Safely transitions a workflow to a new state. 
    Uses a database transaction to ensure atomicity.
    """
    workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
    
    if not workflow:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workflow not found")

    validate_transition(workflow.status, new_status)
    
    old_status = workflow.status
    workflow.status = new_status

    audit_log = WorkflowLog(
        workflow_id=workflow.id,
        previous_status=old_status,
        new_status=new_status,
        actor_id=user_id,
        action=action_name,
        tenant_id=workflow.tenant_id
    )
    db.add(audit_log)

    try:
        db.commit()
        db.refresh(workflow)
        
        process_workflow_event.delay(
            workflow_id=workflow.id,
            new_status=workflow.status,
            tenant_id=workflow.tenant_id,
            actor_id=user_id
        )
        
        return workflow
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Database transaction failed. Changes rolled back. Error: {str(e)}"
        )