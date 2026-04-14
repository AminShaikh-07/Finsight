from app.db.database import Base

# Import models here so Alembic/FastAPI detects them
from app.models.user import User
from app.models.role import Role
from app.models.document import Document