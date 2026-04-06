from app.core.database import engine, Base
from app.models.workflow import Workflow, WorkflowLog

print("Creating database tables...")
Base.metadata.create_all(bind=engine)
print("Tables created successfully!")