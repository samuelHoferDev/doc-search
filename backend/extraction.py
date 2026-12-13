import pdfplumber
from fastapi import UploadFile

def extract_text(file: UploadFile) -> str:
    """Liest eine hochgeladene PDF-Datei und gibt den reinen Text zurück."""
    text_parts: list[str] = []
    with pdfplumber.open(file.file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    return "\n".join(text_parts)

def chunk_text(text: str, chunk_size: int = 500) -> list[str]:
    """Zerlegt den Text in Stücke von ca. chunk_size Wörtern."""
    words = text.split()
    chunks: list[str] = []
    for start in range(0, len(words), chunk_size):
        chunk_words = words[start : start + chunk_size]
        chunks.append(" ".join(chunk_words))
    return chunks