"""
PDF reading helper for ResumeIQ.
Extracts plain text from an uploaded PDF file using pypdf.
"""

from pypdf import PdfReader
from pypdf.errors import EmptyFileError, FileNotDecryptedError, PyPdfError


def extract_text_from_pdf(uploaded_file) -> tuple[str, int, str | None]:
    """
    Extract text from all pages of an uploaded PDF file.

    Returns a tuple of (extracted_text, page_count, error_message):
    - extracted_text: Combined text from all pages, or "" if none/error.
    - page_count: Total number of pages found in the PDF.
    - error_message: Friendly error description if reading failed, else None.
    """
    try:
        # Rewind the file stream to the start so pypdf reads from byte 0
        uploaded_file.seek(0)
        reader = PdfReader(uploaded_file)

        # Stop early if the PDF requires a password to open
        if reader.is_encrypted:
            return (
                "",
                0,
                "This PDF is password-protected. Please upload an unlocked PDF.",
            )

        page_count = len(reader.pages)
        pages_text = []

        # Read text from each page one by one
        for page in reader.pages:
            # extract_text() can return None on blank/image-only pages
            text = page.extract_text() or ""
            if text.strip():
                pages_text.append(text.strip())

        full_text = "\n\n".join(pages_text)
        return full_text, page_count, None

    except EmptyFileError:
        return "", 0, "The uploaded file is empty. Please upload a valid PDF resume."
    except FileNotDecryptedError:
        return "", 0, "This PDF is password-protected. Please upload an unlocked PDF."
    except PyPdfError:
        return (
            "",
            0,
            "Could not read this file. It may be corrupted or not a valid PDF.",
        )
    except Exception as exc:
        return "", 0, f"Unexpected error while reading the PDF: {exc}"
