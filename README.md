# Secure Multi-Tenant Event-Driven Workflow Platform

## System Overview
This project is a production-grade backend system designed to manage state-machine-driven workflows for multiple distinct organizations (tenants). It features strict data isolation, Attribute-Based Access Control (ABAC), asynchronous event processing, and immutable audit logging.

## Architecture Explanation
The system follows a layered, modular architecture:
* **API Layer (FastAPI):** Exposes endpoints and handles HTTP request/response lifecycles.
* **Security & Identity Layer:** Middleware extracts `tenant_id` and user roles from JWTs, injecting them into context variables (`contextvars`). The API strictly operates on a "Zero-Trust" model and never accepts tenant identifiers from client input.
* **Policy Engine:** A declarative ABAC engine intercepts requests via dependency injection before they reach the router, preventing inline role-checks and centralizing authorization logic.
* **Database Layer (PostgreSQL & SQLAlchemy):** Utilizes SQLAlchemy's `with_loader_criteria` for global query filtering, ensuring every database operation is automatically scoped to the authenticated tenant.
* **Event System (Celery & Redis):** Non-blocking background workers process complex post-transition events with built-in retry mechanisms for external system failures.
* **Observability:** A custom logging formatter injects Correlation IDs and Tenant IDs into structured JSON logs for distributed tracing.

## Threat Model
The system architecture was explicitly designed to mitigate the following attack vectors:
1.  **Broken Object Level Authorization (BOLA) & Cross-Tenant Snooping:** Prevented structurally via Global ORM Filtering. Even if an endpoint explicitly attempts to query another tenant's workflow by ID, the database interceptor forces a `tenant_id` match, resulting in a 404 Not Found.
2.  **Privilege Escalation:** Mitigated by the centralized Policy Engine. Users cannot perform actions outside their predefined ABAC roles or specific resource conditions (e.g., a creator cannot approve their own workflow).
3.  **Audit Log Tampering:** Prevented at the database driver level. SQLAlchemy `before_update` and `before_delete` events strictly enforce an append-only architecture for the `workflow_logs` table.

## Setup Instructions

1.  **Start Infrastructure:**
    `docker-compose up -d`
2.  **Install Dependencies:**
    `pip install -r requirements.txt`
3.  **Initialize Database:**
    `python -m app.init_db`
4.  **Run Tests:**
    `python -m pytest app/tests/ -v`
5.  **Start Background Worker:**
    `celery -A app.events.celery_app worker --loglevel=info --pool=solo`
6.  **Start API Server:**
    `uvicorn app.main:app --reload`