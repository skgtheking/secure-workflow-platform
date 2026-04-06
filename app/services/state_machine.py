from fastapi import HTTPException, status

ALLOWED_TRANSITIONS = {
    "DRAFT": ["PENDING_REVIEW"],
    "PENDING_REVIEW": ["APPROVED", "REJECTED"],
    "APPROVED": ["PUBLISHED", "ARCHIVED"],
    "REJECTED": ["DRAFT", "ARCHIVED"],
    "PUBLISHED": ["ARCHIVED"],
    "ARCHIVED": []
}

def validate_transition(current_status: str, new_status: str):
    """Ensures a workflow cannot jump to an invalid state."""
    allowed_next_states = ALLOWED_TRANSITIONS.get(current_status, [])
    
    if new_status not in allowed_next_states:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid transition. Cannot move from {current_status} to {new_status}. Allowed: {allowed_next_states}"
        )