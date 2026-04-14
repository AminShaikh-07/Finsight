from fastapi import Depends, HTTPException
from app.models.user import User
from app.utils.security import get_current_user


from fastapi import Depends, HTTPException
from app.models.user import User
from app.utils.security import get_current_user


def require_roles(allowed_roles: list):
    def role_checker(current_user: User = Depends(get_current_user)):

        user_roles = [r.role_name.lower() for r in current_user.roles]

        print("DEBUG USER ROLES:", user_roles)
        print("ALLOWED ROLES:", allowed_roles)

        if not user_roles:
            raise HTTPException(
                status_code=403,
                detail="No role assigned"
            )

        if not any(role in [r.lower() for r in allowed_roles] for role in user_roles):
            raise HTTPException(
                status_code=403,
                detail="Access denied"
            )

        return current_user

    return role_checker


# from fastapi import Depends, HTTPException, status
# from fastapi.security import OAuth2PasswordBearer
# from jose import jwt, JWTError
# from sqlalchemy.orm import Session

# from app.db.database import get_db
# from app.models.user import User
# import os
# from dotenv import load_dotenv

# load_dotenv()

# SECRET_KEY = os.getenv("SECRET_KEY")
# ALGORITHM = os.getenv("ALGORITHM")

# # tells FastAPI where login endpoint is
# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


# def get_current_user(
#     token: str = Depends(oauth2_scheme),
#     db: Session = Depends(get_db)
# ):

#     credentials_exception = HTTPException(
#         status_code=status.HTTP_401_UNAUTHORIZED,
#         detail="Could not validate credentials",
#     )

#     try:
#         payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
#         email: str = payload.get("sub")

#         if email is None:
#             raise credentials_exception

#     except JWTError:
#         raise credentials_exception

#     user = db.query(User).filter(User.email == email).first()

#     if user is None:
#         raise credentials_exception

#     return user


# from fastapi import Depends, HTTPException
# from app.utils.dependencies import get_current_user
# from app.models.user import User


# def require_roles(allowed_roles: list):
#     def role_checker(current_user: User = Depends(get_current_user)):

#         # ✅ normalize to lowercase
#         user_roles = [role.role_name.lower() for role in current_user.roles]
#         allowed_roles_lower = [r.lower() for r in allowed_roles]

#         print("DEBUG USER ROLES:", user_roles)

#         if not any(role in allowed_roles_lower for role in user_roles):
#             raise HTTPException(
#                 status_code=403,
#                 detail=f"Access denied. Required roles: {allowed_roles}"
#             )

#         return current_user

#     return role_checker