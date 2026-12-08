import io
import fitz  # PyMuPDF
from docx import Document


def extract_pdf(data: bytes) -> list[tuple[int, str]]:
    with fitz.open(stream=data, filetype="pdf") as doc:
        return [(i + 1, page.get_text()) for i, page in enumerate(doc)]


def extract_docx(data: bytes) -> list[tuple[int, str]]:
    doc = Document(io.BytesIO(data))
    return [(1, "\n".join(p.text for p in doc.paragraphs))]