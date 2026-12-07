from pathlib import Path
import pymupdf
import re

def extract_pdf_bytes(data: bytes):
    pages = []
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        if len(doc) == 0:
            raise ValueError("The PDF contains no pages.")
        for n, page in enumerate(doc, start=1):
            txt = page.get_text("text") or ""
            pages.append({"page": n, "text": txt})
    full_text = "\n".join(f"\n--- Page {p['page']} ---\n{p['text']}" for p in pages)
    if not full_text.strip():
        raise ValueError("No selectable text found. This may be a scanned PDF; OCR is not enabled in this prototype.")
    return full_text, pages

def clean_text(text):
    text = text.replace("\t", " ")
    text = re.sub(r"[ ]+", " ", text)
    text = re.sub(r"\n[ \t]*\n+", "\n", text)
    return text.strip()

def split_sentences(text):
    body = re.sub(r"--- Page \d+ ---", " ", text)
    body = re.sub(r"(?m)^\s*\d+(?:\.\d+)*[.)]?\s+[A-Z][^\n]{0,100}$", " ", body)
    body = re.sub(r"\s+", " ", body).strip()
    # Sentence boundaries; keep common legal abbreviations from causing some false splits.
    body = re.sub(r"\b(vs|v|no|mr|mrs|ms|dr|sec|art|hon|jr|sr)\.", r"\1<ABBR>", body, flags=re.I)
    parts = re.split(r'(?<=[.!?])\s+(?=[A-Z0-9("])', body)
    return [p.replace("<ABBR>", ".").strip() for p in parts if len(p.strip()) > 25]
