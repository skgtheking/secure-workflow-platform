from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.dependencies import RequirePolicy, get_current_user_context
from app.services.workflow import create_workflow, transition_workflow
from pydantic import BaseModel

router = APIRouter(prefix="/workflows", tags=["Workflows"])

class WorkflowCreate(BaseModel):
    title: str
    description: str

class WorkflowTransition(BaseModel):
    new_status: str

@router.post("/", dependencies=[Depends(RequirePolicy("workflow:create"))])
def api_create_workflow(
    workflow_data: WorkflowCreate,
    db: Session = Depends(get_db),
    user_ctx: dict = Depends(get_current_user_context)
):
    """Endpoint to create a workflow. Protected by ABAC policy."""
    return create_workflow(
        db=db, 
        title=workflow_data.title, 
        description=workflow_data.description, 
        user_id=user_ctx["user_id"],
        tenant_id=user_ctx["tenant_id"]
    )

@router.post("/{workflow_id}/transition", dependencies=[Depends(RequirePolicy("workflow:approve"))])
def api_transition_workflow(
    workflow_id: str,
    transition_data: WorkflowTransition,
    db: Session = Depends(get_db),
    user_ctx: dict = Depends(get_current_user_context)
):
    """Endpoint to transition a workflow. Protected by ABAC policy."""
    return transition_workflow(
        db=db,
        workflow_id=workflow_id,
        new_status=transition_data.new_status,
        user_id=user_ctx["user_id"],
        action_name="status_update"
    )