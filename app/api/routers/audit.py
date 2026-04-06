# app/api/routers/audit.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.dependencies import RequirePolicy
from app.services.audit import get_workflow_audit_trail

router = APIRouter(prefix="/audit", tags=["Audit Logs"])

@router.get("/workflows/{workflow_id}", dependencies=[Depends(RequirePolicy("audit:view"))])
def api_get_workflow_audit(
    workflow_id: str,
    db: Session = Depends(get_db)
):
    """
    Retrieves the append-only audit trail for a specific workflow.
    Protected by ABAC policy requiring 'audit:view' permission.
    """
    logs = get_workflow_audit_trail(db=db, workflow_id=workflow_id)
    return {"workflow_id": workflow_id, "audit_trail": logs}