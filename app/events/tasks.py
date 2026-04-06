from app.events.celery_app import celery_app
import time
import random

@celery_app.task(bind=True, max_retries=3, default_retry_delay=5)
def process_workflow_event(self, workflow_id: str, new_status: str, tenant_id: str, actor_id: str):
    """
    Background worker task to handle heavy processing after a state change.
    """
    try:
        time.sleep(2)
        
        if random.random() < 0.2:
            raise ConnectionError("Simulated external service timeout")
            
        print(f"[SUCCESS] Processed event for Workflow {workflow_id} | New Status: {new_status} | Tenant: {tenant_id}")
        return {"status": "completed", "workflow_id": workflow_id}
        
    except Exception as exc:
        print(f"[WARNING] Event processing failed for Workflow {workflow_id}. Retrying... ({self.request.retries}/3)")
        raise self.retry(exc=exc)