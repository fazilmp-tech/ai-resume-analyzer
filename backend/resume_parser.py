import fitz  # PyMuPDF
import logging

logger = logging.getLogger(__name__)


def extract_text(file_path: str) -> str:
    """
    Extract all text from a PDF resume.
    Returns cleaned, stripped text string.
    Raises ValueError if file cannot be opened or is empty.
    """
    try:
        doc = fitz.open(file_path)
        pages = []

        for page_num, page in enumerate(doc, start=1):
            page_text = page.get_text("text")
            if page_text.strip():
                pages.append(page_text)
            logger.debug(f"Page {page_num}: {len(page_text)} chars extracted.")

        doc.close()

        full_text = "\n".join(pages).strip()

        if not full_text:
            raise ValueError("No readable text found in the PDF. It may be a scanned image.")

        logger.info(f"Extracted text from {len(pages)} pages ({len(full_text)} chars).")
        return full_text

    except fitz.FileDataError:
        raise ValueError("Invalid or corrupted PDF file.")

    except Exception as e:
        logger.error(f"PDF extraction error: {e}")
        raise


def extract_metadata(file_path: str) -> dict:
    """
    Extract basic metadata from a PDF.
    Returns dict with page count, title, author if available.
    """
    try:
        doc = fitz.open(file_path)
        meta = doc.metadata or {}
        page_count = doc.page_count
        doc.close()

        return {
            "pages": page_count,
            "title": meta.get("title", "Unknown"),
            "author": meta.get("author", "Unknown"),
        }
    except Exception as e:
        logger.warning(f"Could not read metadata: {e}")
        return {"pages": 0, "title": "Unknown", "author": "Unknown"}