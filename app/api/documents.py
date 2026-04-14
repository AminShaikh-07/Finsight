# app/api/documents.py

from fastapi import APIRouter, UploadFile, File, Depends, Form, HTTPException
from sqlalchemy.orm import Session
import os

from app.db.database import get_db
from app.models.document import Document
from app.models.user import User
from app.utils.dependencies import get_current_user
from app.utils.dependencies import require_roles

router = APIRouter(prefix="/documents", tags=["Documents"])

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# =====================================================
# UPLOAD DOCUMENT WITH METADATA + SAVE FILE
# =====================================================
@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),

    title: str = Form(...),
    company_name: str = Form(...),
    document_type: str = Form(...),

    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["Admin", "Analyst"]))
):
    try:
        # ✅ READ FILE
        file_bytes = await file.read()

        # ✅ SAFE FILE NAME
        safe_name = file.filename.replace("'", "")

        # ✅ SAVE FILE LOCALLY
        file_path = os.path.join(UPLOAD_FOLDER, safe_name)

        with open(file_path, "wb") as f:
            f.write(file_bytes)

        # ✅ SAVE METADATA IN DB
        new_doc = Document(
            title=title,
            company_name=company_name,
            document_type=document_type,
            filename=safe_name,
            owner_id=current_user.id
        )

        db.add(new_doc)
        db.commit()
        db.refresh(new_doc)

        return {
            "message": "Document uploaded successfully",
            "document_id": new_doc.id,
            "title": new_doc.title,
            "company_name": new_doc.company_name,
            "document_type": new_doc.document_type
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =====================================================
# GET ALL DOCUMENTS
# =====================================================
@router.get("/")
def get_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["Admin", "Analyst", "Auditor"])
)
):
    docs = db.query(Document).filter(
        Document.owner_id == current_user.id
    ).all()

    return docs


# =====================================================
# SEARCH DOCUMENTS (METADATA SEARCH)
# =====================================================
@router.get("/search")
def search_documents(
    title: str = None,
    company_name: str = None,
    document_type: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Document).filter(
        Document.owner_id == current_user.id
    )

    if title:
        query = query.filter(Document.title.contains(title))

    if company_name:
        query = query.filter(Document.company_name.contains(company_name))

    if document_type:
        query = query.filter(Document.document_type == document_type)

    return query.all()


# =====================================================
# GET DOCUMENT BY ID
# =====================================================
@router.get("/{doc_id}")
def get_document(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    doc = db.query(Document).filter(
        Document.id == doc_id,
        Document.owner_id == current_user.id
    ).first()

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    return doc

