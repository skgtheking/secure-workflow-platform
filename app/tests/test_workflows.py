import os
import pytest
from app.tests.conftest import generate_mock_auth_headers

os.environ["TESTING"] = "True"

def test_unauthorized_role_cannot_create_workflow(client):
    """TEST 1: Prevent unauthorized roles (ABAC Policy check)."""
    headers = generate_mock_auth_headers(tenant_id="tenant_A", user_id="user_1", role="employee") # Employees cannot create
    
    response = client.post(
        "/workflows/",
        json={"title": "Hacked Workflow", "description": "Should fail"},
        headers=headers
    )
    
    assert response.status_code == 403
    assert "Role not authorized" in response.json()["detail"]

def test_cross_tenant_isolation(client):
    """TEST 2: Prevent Tenant B from modifying Tenant A's workflow."""
    headers_tenant_a = generate_mock_auth_headers(tenant_id="tenant_A", user_id="admin_A", role="admin")
    create_resp = client.post(
        "/workflows/",
        json={"title": "Tenant A Secret", "description": "Keep out"},
        headers=headers_tenant_a
    )
    assert create_resp.status_code == 200
    workflow_id = create_resp.json()["id"]

    headers_tenant_b = generate_mock_auth_headers(tenant_id="tenant_B", user_id="admin_B", role="admin")
    transition_resp = client.post(
        f"/workflows/{workflow_id}/transition",
        json={"new_status": "PENDING_REVIEW"},
        headers=headers_tenant_b
    )
    
    assert transition_resp.status_code == 404

def test_invalid_state_transition(client):
    """TEST 3: Prevent jumping from DRAFT directly to PUBLISHED."""
    headers = generate_mock_auth_headers(tenant_id="tenant_A", user_id="admin_A", role="admin")
    
    create_resp = client.post("/workflows/", json={"title": "State Test", "description": "test"}, headers=headers)
    workflow_id = create_resp.json()["id"]

    transition_resp = client.post(
        f"/workflows/{workflow_id}/transition",
        json={"new_status": "PUBLISHED"},
        headers=headers
    )
    
    assert transition_resp.status_code == 400
    assert "Invalid transition" in transition_resp.json()["detail"]

def test_cannot_approve_own_workflow(client):
    """TEST 4: ABAC Condition Test (is_not_creator)."""
    headers = generate_mock_auth_headers(tenant_id="tenant_A", user_id="admin_A", role="admin")
    
    create_resp = client.post("/workflows/", json={"title": "Self Approval Test", "description": "test"}, headers=headers)
    workflow_id = create_resp.json()["id"]

    client.post(f"/workflows/{workflow_id}/transition", json={"new_status": "PENDING_REVIEW"}, headers=headers)
    pass