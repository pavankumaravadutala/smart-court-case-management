
import pymupdf
from pathlib import Path


def extract_pdf_text(file_path):
    """Extract text from a PDF document."""

    extracted_text = []

    with pymupdf.open(file_path) as pdf:

        for page_number, page in enumerate(pdf, start=1):

            page_text = page.get_text("text")

            extracted_text.append(
                f"\n--- Page {page_number} ---\n"
            )

            extracted_text.append(page_text)

    return "\n".join(extracted_text)


def extract_document(file_path):
    """Accept PDF files only."""

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    if file_path.suffix.lower() != ".pdf":
        raise ValueError(
            "Only PDF files are supported."
        )

    return extract_pdf_text(file_path)
