# app/policies/enforcer.py
from fastapi import HTTPException, status
from app.policies.rules import POLICY_RULES

def check_condition(condition: str, user_id: str, resource_dict: dict) -> bool:
    """Evaluates attribute-based conditions (ABAC)."""
    if condition == "is_not_creator":
        return resource_dict.get("creator_id") != user_id
    return False

def authorize(action: str, user_role: str, user_id: str, resource_dict: dict = None):
    """
    Central enforcer. Throws a 403 Forbidden if the user is not allowed.
    """
    rule = POLICY_RULES.get(action)
    
    if not rule:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Action not defined in policies.")
        
    if user_role not in rule["allowed_roles"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Role not authorized for this action.")
        
    if rule["conditions"] and resource_dict is not None:
        for condition in rule["conditions"]:
            if not check_condition(condition, user_id, resource_dict):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN, 
                    detail=f"Condition failed: {condition}"
                )
    
    return True