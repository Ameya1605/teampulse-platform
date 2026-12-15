# app/schemas/document.py
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

class DocumentBase(BaseModel):
    organization_id: int = Field(..., description="Reference to the owning organization")
    file_path: str = Field(..., max_length=1024, description="Path to the stored file")
    size_bytes: int = Field(..., ge=0, description="File size in bytes")

    model_config = ConfigDict(from_attributes=True)

class DocumentCreate(DocumentBase):
    pass

class DocumentRead(DocumentBase):
    id: int
    created_at: datetime

class DocumentUpdate(BaseModel):
    file_path: str | None = Field(None, max_length=1024)
    size_bytes: int | None = Field(None, ge=0)

    model_config = ConfigDict(extra="forbid")


# app/routers/document_storage.py
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List

from ..schemas.document import DocumentCreate, DocumentRead, DocumentUpdate
from ..dependencies.auth import get_current_user  # assume auth dependency exists

router = APIRouter(
    prefix="/document-storage",
    tags=["Document Storage"],
    dependencies=[Depends(get_current_user)],
    responses={401: {"description": "Unauthorized"}},
)

# Placeholder for DB session dependency
def get_db():
    # TODO: Replace with actual DB session (e.g., SQLAlchemy session, Prisma client, etc.)
    raise NotImplementedError("Database session dependency not implemented")

@router.post("/", response_model=DocumentRead, status_code=status.HTTP_201_CREATED)
async def create_document(
    payload: DocumentCreate,
    db=Depends(get_db)
):
    """
    Create a new document record.
    """
    # TODO: Insert payload into the database, set created_at, return the persisted record
    raise HTTPException(status_code=501, detail="Create document not implemented")

@router.get("/", response_model=List[DocumentRead])
async def list_documents(
    organization_id: int | None = None,
    db=Depends(get_db)
):
    """
    Retrieve a list of documents, optionally filtered by organization.
    """
    # TODO: Query documents, apply organization filter if provided, return list
    raise HTTPException(status_code=501, detail="List documents not implemented")

@router.get("/{document_id}", response_model=DocumentRead)
async def get_document(
    document_id: int,
    db=Depends(get_db)
):
    """
    Retrieve a single document by its ID.
    """
    # TODO: Fetch document by ID, raise 404 if not found, return document
    raise HTTPException(status_code=501, detail="Get document not implemented")

@router.put("/{document_id}", response_model=DocumentRead)
async def update_document(
    document_id: int,
    payload: DocumentUpdate,
    db=Depends(get_db)
):
    """
    Update an existing document's metadata.
    """
    # TODO: Apply updates to the document, persist changes, return updated document
    raise HTTPException(status_code=501, detail="Update document not implemented")

@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: int,
    db=Depends(get_db)
):
    """
    Delete a document record.
    """
    # TODO: Remove document from DB, handle cascade file deletion if needed
    raise HTTPException(status_code=501, detail="Delete document not implemented")


# app/main.py (snippet to include the router)
from fastapi import FastAPI
from .routers import document_storage

app = FastAPI(title="TeamPulse Platform API")

app.include_router(document_storage.router)