from fastapi import Request, Depends

def get_current_user_context(request: Request):
    """Retrieves the user context injected by our middleware from Phase 2."""
    return {
        "user_id": getattr(request.state, "user_id", None),
        "role": getattr(request.state, "role", None),
        "tenant_id": getattr(request.state, "tenant_id", None)
    }

class RequirePolicy:
    """
    A dependency class we can inject directly into our API endpoints.
    """
    def __init__(self, action: str):
        self.action = action

    def __call__(self, user_context: dict = Depends(get_current_user_context)):
        from app.policies.enforcer import authorize
        
        authorize(
            action=self.action, 
            user_role=user_context["role"], 
            user_id=user_context["user_id"]
        )
        return user_context