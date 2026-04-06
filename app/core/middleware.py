import uuid
import time
import os
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi.responses import JSONResponse

from app.core.security import verify_token_and_extract_context
from app.core.tenant_context import set_current_tenant
from app.core.correlation_context import set_correlation_id
from app.logging.setup import logger

class CorrelationIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
        set_correlation_id(correlation_id)
        start_time = time.time()
        
        response = await call_next(request)
        
        process_time = time.time() - start_time
        response.headers["X-Correlation-ID"] = correlation_id
        response.headers["X-Process-Time"] = str(process_time)
        return response

class TenantIdentityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path in ["/docs", "/openapi.json", "/auth/login", "/metrics"]:
            return await call_next(request)

        if os.getenv("TESTING") == "True":
            tenant_id = request.headers.get("X-Mock-Tenant-Id")
            user_id = request.headers.get("X-Mock-User-Id")
            role = request.headers.get("X-Mock-Role")
            
            if tenant_id and user_id and role:
                set_current_tenant(tenant_id)
                request.state.tenant_id = tenant_id
                request.state.user_id = user_id
                request.state.role = role
                return await call_next(request)

        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return JSONResponse(status_code=401, content={"detail": "Missing authorization"})
        
        token = auth_header.split(" ")[1]
        try:
            context = verify_token_and_extract_context(token)
            set_current_tenant(context["tenant_id"])
            request.state.tenant_id = context["tenant_id"]
            request.state.user_id = context["user_id"]
            request.state.role = context["role"]
        except Exception as e:
            return JSONResponse(status_code=401, content={"detail": str(e)})

        return await call_next(request)