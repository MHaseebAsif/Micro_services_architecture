import re
from uuid import uuid4


def extract_text(content: bytes, mime_type: str, filename: str) -> str:
    name = filename.lower()
    if mime_type.startswith("text/") or name.endswith((".txt", ".md", ".csv", ".json")):
        return content.decode("utf-8", errors="replace").strip()

    if mime_type == "application/pdf" or name.endswith(".pdf"):
        try:
            from pypdf import PdfReader
            from io import BytesIO

            reader = PdfReader(BytesIO(content))
            pages = [page.extract_text() or "" for page in reader.pages]
            text = "\n".join(pages).strip()
            if text:
                return text
        except Exception:
            pass

    raise ValueError("Unsupported file type. Upload a .txt, .md, or .pdf file.")


def chunk_text(text: str, chunk_size: int = 900, overlap: int = 120) -> list[str]:
    normalized = re.sub(r"\s+", " ", text).strip()
    if not normalized:
        return []

    chunks: list[str] = []
    start = 0
    length = len(normalized)
    while start < length:
        end = min(start + chunk_size, length)
        piece = normalized[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= length:
            break
        start = max(end - overlap, start + 1)

    return chunks or [normalized[:chunk_size]]


def estimate_token_count(text: str) -> int:
    return max(1, len(text.split()))
