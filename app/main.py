from fastapi import FastAPI
from app.db.database import engine, Base
from app.db import base  # VERY IMPORTANT (register models)
from app.api.auth import router as auth_router


from app.utils.dependencies import get_current_user
from app.models.user import User
from fastapi import Depends
# Define FastAPI app first
app = FastAPI(title="Financial RAG System", lifespan=None)

# Include the auth router after defining the app
app.include_router(auth_router)

# Create tables automatically
Base.metadata.create_all(bind=engine)

@app.get("/")
def root():
    return {"message": "API Running"}

@app.get("/protected")
def protected_route(current_user: User = Depends(get_current_user)):
    return {
        "message": f"Hello {current_user.email}, you are authenticated!"
    }



from app.api.rag import router as rag_router

app.include_router(rag_router)


from app.api.documents import router as documents_router

app.include_router(documents_router)

from app.api.roles import router as role_router

app.include_router(role_router)
# from fastapi import FastAPI

# app = FastAPI()

# @app.get("/")
# def root():
#     return {"status": "working"}