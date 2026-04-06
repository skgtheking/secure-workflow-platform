import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.core.database import Base, get_db
from app.core.tenant_context import set_current_tenant
from app.core.correlation_context import set_correlation_id

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db_session():
    """Creates a fresh database for each test"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(db_session):
    """Overrides the get_db dependency to use our test database"""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

def generate_mock_auth_headers(tenant_id: str, user_id: str, role: str):
    """
    Simulates the JWT middleware by injecting context directly into the request
    for testing purpposes, bypassing the actual token signature check.
    """
    return {
        "Authorization": f"Bearer mock_token",
        "X-Mock-Tenant-Id": tenant_id,
        "X-Mock-User-Id": user_id,
        "X-Mock-Role": role
    }