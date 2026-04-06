from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.middleware import TenantIdentityMiddleware, CorrelationIdMiddleware
from app.core.correlation_context import get_correlation_id
from app.logging.setup import logger
from app.api.routers import workflows, audit

app = FastAPI(title="Secure Multi-Tenant Workflow API")

app.add_middleware(TenantIdentityMiddleware)
app.add_middleware(CorrelationIdMiddleware)

app.include_router(workflows.router)
app.include_router(audit.router)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Catches all unhandled exceptions globally. 
    Logs the stack trace securely and returns a generic 500 error.
    """
    logger.error(f"Unhandled system exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal Server Error", 
            "correlation_id": get_correlation_id()
        }
    )

@app.get("/")
async def health_check(request: Request):
    return {"status": "healthy"}

@app.get("/metrics")
async def metrics_endpoint():
    return {
        "status": "operational",
        "service": "workflow_engine"
    }