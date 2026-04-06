import contextvars

_tenant_id_ctx_var = contextvars.ContextVar("tenant_id", default=None)

def set_current_tenant(tenant_id: str):
    return _tenant_id_ctx_var.set(tenant_id)

def get_current_tenant() -> str:
    return _tenant_id_ctx_var.get()