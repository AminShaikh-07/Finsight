from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import os

from app.rag.rag_pipeline import RAGPipeline
from app.utils.dependencies import get_current_user, require_roles
from app.models.user import User
from app.db.database import get_db
from app.models.document import Document

router = APIRouter(prefix="/rag", tags=["RAG"])

rag_pipeline = RAGPipeline()

UPLOAD_FOLDER = "uploads"


# =====================================================
# INDEX DOCUMENT (Admin + Analyst)
# =====================================================
@router.post("/index", summary="Generate embeddings for a document")
async def index_document(
    document_id: int,
    db: Session = Depends(get_db),

    # ✅ RBAC applied
    current_user: User = Depends(require_roles(["Admin", "Analyst"]))
):
    try:
        doc = db.query(Document).filter(
            Document.id == document_id,
            Document.owner_id == current_user.id
        ).first()

        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")

        file_path = os.path.join(UPLOAD_FOLDER, doc.filename)

        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found on disk")

        with open(file_path, "rb") as f:
            file_bytes = f.read()

        return rag_pipeline.ingest_document(
            file_name=doc.filename,
            file_bytes=file_bytes,
            user_id=current_user.id,
            document_id=doc.id
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =====================================================
# SEMANTIC SEARCH (ALL ROLES)
# =====================================================
@router.post("/search", summary="Semantic search on documents")
async def search_documents(
    query: str,

    # ✅ ALL ROLES ALLOWED
    current_user: User = Depends(
        require_roles(["Admin", "Analyst", "Auditor", "Client"])
    )
):
    try:
        return rag_pipeline.query(
            question=query,
            user_id=current_user.id
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =====================================================
# GET CONTEXT (Admin + Analyst + Auditor)
# =====================================================
@router.get("/context/{document_id}")
async def get_context(
    document_id: int,

    # ✅ NO CLIENT (optional decision)
    current_user: User = Depends(
        require_roles(["Admin", "Analyst", "Auditor"])
    )
):
    try:
        return rag_pipeline.get_document_context(
            document_id=document_id,
            user_id=current_user.id
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =====================================================
# DELETE DOCUMENT (Admin ONLY)
# =====================================================
@router.delete("/delete/{document_id}", summary="Delete document (Admin only)")
async def delete_document(
    document_id: int,
    db: Session = Depends(get_db),

    # 🔥 STRICT RBAC
    current_user: User = Depends(require_roles(["Admin"]))
):
    try:
        print("DELETE CALLED BY:", current_user.email)
        print("USER ROLES:", [r.role_name for r in current_user.roles])

        doc = db.query(Document).filter(
            Document.id == document_id,
            Document.owner_id == current_user.id
        ).first()

        if not doc:
            raise HTTPException(status_code=404, detail="Document not found")

        db.delete(doc)
        db.commit()

        rag_pipeline.delete_document(
            document_id=document_id,
            user_id=current_user.id
        )

        return {"message": "Document + embeddings deleted"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))