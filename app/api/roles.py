from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.user import User
from app.models.role import Role

router = APIRouter(prefix="/roles", tags=["Roles"])


# ===============================
# CREATE ROLE
# ===============================
@router.post("/create")
def create_role(role_name: str, db: Session = Depends(get_db)):

    role = Role(role_name=role_name)

    db.add(role)
    db.commit()
    db.refresh(role)

    return {"message": f"{role_name} role created"}


# ===============================
# ASSIGN ROLE TO USER
# ===============================
@router.post("/assign")
def assign_role(
    user_id: int,
    role_name: str,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    role = Role(
        role_name=role_name.lower(),
        user_id=user.id
    )

    db.add(role)
    db.commit()

    return {"message": "Role assigned successfully"}


# ===============================
# GET USER ROLES
# ===============================
@router.get("/user/{user_id}")
def get_user_roles(user_id: int, db: Session = Depends(get_db)):

    roles = db.query(Role).filter(Role.user_id == user_id).all()

    return roles
