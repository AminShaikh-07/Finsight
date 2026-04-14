from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.db.database import Base


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    role_name = Column(String, nullable=False)

    # ✅ ONE USER → MANY ROLES
    user_id = Column(Integer, ForeignKey("users.id"))

    user = relationship("User", back_populates="roles")
