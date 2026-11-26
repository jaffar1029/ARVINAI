"""
PDF parsing utilities.
"""

from io import BytesIO

import pypdf

from app.utils.logger import logger


def extract_text_from_pdf(pdf_bytes: bytes) -> str | None:
    """
    Extract text content from PDF file.

    Args:
        pdf_bytes: PDF file as bytes

    Returns:
        Extracted text or None if extraction fails
    """
    try:
        pdf_reader = pypdf.PdfReader(BytesIO(pdf_bytes))
        text = ""

        for page_num, page in enumerate(pdf_reader.pages):
            try:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n\n"
            except Exception as e:
                logger.warning(f"Error extracting text from page {page_num}: {e}")
                continue

        return text.strip() if text else None

    except Exception as e:
        logger.error(f"PDF extraction error: {e}")
        return None


def validate_pdf(pdf_bytes: bytes) -> bool:
    """
    Validate if file is a valid PDF.

    Args:
        pdf_bytes: File bytes to validate

    Returns:
        True if valid PDF, False otherwise
    """
    try:
        pdf_reader = pypdf.PdfReader(BytesIO(pdf_bytes))
        # Try to access first page
        if len(pdf_reader.pages) > 0:
            return True
        return False
    except Exception:
        return False


def get_pdf_metadata(pdf_bytes: bytes) -> dict:
    """
    Extract metadata from PDF.

    Args:
        pdf_bytes: PDF file bytes

    Returns:
        Dictionary with PDF metadata
    """
    try:
        pdf_reader = pypdf.PdfReader(BytesIO(pdf_bytes))
        metadata = pdf_reader.metadata

        return {
            "page_count": len(pdf_reader.pages),
            "title": metadata.get("/Title", "") if metadata else "",
            "author": metadata.get("/Author", "") if metadata else "",
            "subject": metadata.get("/Subject", "") if metadata else "",
        }
    except Exception as e:
        logger.error(f"Error extracting PDF metadata: {e}")
        return {"page_count": 0}
