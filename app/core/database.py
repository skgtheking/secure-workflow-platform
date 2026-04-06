from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, Session, declarative_base, with_loader_criteria
from app.core.config import settings
from app.core.tenant_context import get_current_tenant

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

@event.listens_for(Session, "do_orm_execute")
def _add_tenant_filter(execute_state):
    if execute_state.is_select and not execute_state.is_column_load:
        tenant_id = get_current_tenant()
        
        if tenant_id:
            from app.models.base import TenantAwareModel
            
            execute_state.statement = execute_state.statement.options(
                with_loader_criteria(
                    TenantAwareModel,
                    lambda cls: cls.tenant_id == tenant_id,
                    include_aliases=True
                )
            )

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()