"""
API endpoints for Rich Notes.
"""

import os
import shutil
import uuid
import io
from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Response
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.rich_note import RichNote
from app.models.user import User
from app.schemas.rich_note import RichNoteCreate, RichNoteResponse, RichNoteUpdate, ImageUploadResponse
from app.services.note_export import NoteExportService
from app.utils.auth_utils import get_current_user
from app.utils.logger import logger

router = APIRouter(prefix="/notes-rich", tags=["Rich Notes"])

# Ensure upload directory exists
UPLOAD_DIR = "app/static/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.get("/{video_id}", response_model=RichNoteResponse)
async def get_note(
    video_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """Get a rich note by video ID."""
    stmt = select(RichNote).where(
        RichNote.video_id == video_id,
        RichNote.user_id == current_user.id
    )
    note = db.execute(stmt).scalar_one_or_none()
    
    if not note:
        # Return empty note structure if not found, or 404?
        # Frontend expects a note to edit, so let's return 404 and let frontend decide to create
        raise HTTPException(status_code=404, detail="Note not found")
        
    return note


@router.post("/", response_model=RichNoteResponse)
async def create_note(
    note_data: RichNoteCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """Create a new rich note."""
    # Check if exists
    stmt = select(RichNote).where(
        RichNote.video_id == note_data.video_id,
        RichNote.user_id == current_user.id
    )
    existing = db.execute(stmt).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail="Note already exists for this video")

    new_note = RichNote(
        user_id=current_user.id,
        video_id=note_data.video_id,
        content=note_data.content
    )
    db.add(new_note)
    db.commit()
    db.refresh(new_note)
    return new_note


@router.put("/{video_id}", response_model=RichNoteResponse)
async def update_note(
    video_id: str,
    note_update: RichNoteUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """Update an existing note."""
    stmt = select(RichNote).where(
        RichNote.video_id == video_id,
        RichNote.user_id == current_user.id
    )
    note = db.execute(stmt).scalar_one_or_none()
    
    if not note:
        # Auto-create if not exists (upsert behavior is often nice for notes)
        note = RichNote(
            user_id=current_user.id,
            video_id=video_id,
            content=note_update.content
        )
        db.add(note)
    else:
        note.content = note_update.content
        note.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(note)
    return note


@router.delete("/{video_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note(
    video_id: str,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """Delete a note."""
    stmt = select(RichNote).where(
        RichNote.video_id == video_id,
        RichNote.user_id == current_user.id
    )
    note = db.execute(stmt).scalar_one_or_none()
    
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
        
    db.delete(note)
    db.commit()


@router.post("/upload-image", response_model=ImageUploadResponse)
async def upload_image(
    current_user: Annotated[User, Depends(get_current_user)],
    file: UploadFile = File(...),
):
    """Upload an image for the editor."""
    # Validate file type
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    # Generate unique filename
    ext = file.filename.split(".")[-1] if "." in file.filename else "png"
    filename = f"{uuid.uuid4()}.{ext}"
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        logger.error(f"Image upload failed: {e}")
        raise HTTPException(status_code=500, detail="Image upload failed")
        
    # Return URL (assuming static mount at /static)
    # In production, this should be a CDN or S3 URL
    return {"url": f"http://localhost:8000/static/uploads/{filename}", "filename": filename}


@router.post("/export/markdown", response_class=Response)
async def export_markdown(
    note_data: RichNoteCreate, # Reusing schema to get content
    current_user: Annotated[User, Depends(get_current_user)],
):
    """Export note to Markdown."""
    md_content = NoteExportService.to_markdown(note_data.content)
    return Response(
        content=md_content,
        media_type="text/markdown",
        headers={"Content-Disposition": f"attachment; filename=note_{note_data.video_id}.md"}
    )


@router.post("/export/pdf", response_class=StreamingResponse)
async def export_pdf(
    note_data: RichNoteCreate,
    current_user: Annotated[User, Depends(get_current_user)],
):
    """Export note to PDF."""
    try:
        pdf_bytes = NoteExportService.to_pdf(note_data.content)
        return StreamingResponse(
            io.BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=note_{note_data.video_id}.pdf"}
        )
    except ImportError:
        raise HTTPException(status_code=501, detail="PDF generation not available (ReportLab missing)")
    except Exception as e:
        logger.error(f"PDF export failed: {e}")
        raise HTTPException(status_code=500, detail="PDF generation failed")
