from pydantic import BaseModel, EmailStr


class UserRegister(BaseModel):
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str
    
# from pydantic import BaseModel, EmailStr


# # -----------------------------
# # REGISTER SCHEMA
# # -----------------------------
# class UserCreate(BaseModel):
#     email: EmailStr
#     password: str


# # -----------------------------
# # LOGIN SCHEMA
# # -----------------------------
# class UserLogin(BaseModel):
#     email: EmailStr
#     password: str


# # -----------------------------
# # TOKEN RESPONSE
# # -----------------------------
# class Token(BaseModel):
#     access_token: str
#     token_type: str
    
    