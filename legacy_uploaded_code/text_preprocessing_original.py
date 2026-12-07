
import re


def clean_text(text):
    """
    Clean extracted legal document text.
    Preserve names, dates, case numbers and legal terms.
    """

    # Replace tabs with spaces
    text = text.replace("\t", " ")

    # Remove unnecessary spaces
    text = re.sub(r"[ ]+", " ", text)

    # Remove excessive blank lines
    text = re.sub(r"\n\s*\n+", "\n", text)

    # Remove spaces at the beginning and end
    text = text.strip()

    return text





def split_sentences(text):

    # Start from the actual case background
    start_marker = "1. Background of the Case"

    start_index = text.find(start_marker)

    if start_index == -1:
        raise ValueError("Case background section not found.")

    # Exclude document title and metadata
    text = text[start_index + len(start_marker):]

    # Remove page markers
    text = re.sub(r"--- Page \d+ ---", "", text)

    # Remove numbered section headings
    text = re.sub(
        r"(?m)^\s*\d+\.\s+[A-Z][^\n]*$",
        "",
        text
    )

    # Join PDF-wrapped lines
    text = re.sub(r"\s+", " ", text).strip()

    # Split into sentences
    sentences = re.split(
        r'(?<=[.!?])\s+(?=[A-Z(])',
        text
    )

    # Keep meaningful sentence segments
    sentences = [
        sentence.strip()
        for sentence in sentences
        if sentence.strip() and sentence.strip()[-1] in ".!?"
    ]

    return sentences
