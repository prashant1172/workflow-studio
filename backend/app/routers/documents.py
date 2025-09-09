# backend/app/routers/documents.py
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from app.schemas import UploadResponse
from app.models import Document
from app.deps import get_db
from app.services import text_extract, vectorstore
import uuid

router = APIRouter()

@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if file.content_type not in ("application/pdf", "text/plain"):
        raise HTTPException(status_code=400, detail="Only PDF or plain text allowed.")
    text = await text_extract.extract_text(file)
    doc_id = str(uuid.uuid4())
    ids = vectorstore.add_texts_and_embed([text], [{"filename": file.filename, "doc_id": doc_id}])
    # store doc metadata in DB
    doc = Document(filename=file.filename, doc_id=doc_id, metadata={"length": len(text)})
    db.add(doc); db.commit(); db.refresh(doc)
    return {"filename": file.filename, "text_length": len(text), "doc_id": doc_id}

