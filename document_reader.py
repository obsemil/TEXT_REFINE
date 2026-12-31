from pathlib import Path
from docx import Document
from pypdf import PdfReader


def read_document(file_path):
    path = Path(file_path)
    extension = path.suffix.lower()

    if extension == ".txt":
        return path.read_text(encoding="utf-8")

    elif extension == ".docx":
        document = Document(file_path)

        content = []

        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                content.append(paragraph.text)

        for table in document.tables:
            for row in table.rows:
                content.append(" | ".join(cell.text for cell in row.cells))

        return "\n".join(content)

    elif extension == ".pdf":
        reader = PdfReader(file_path)

        content = []

        for page in reader.pages:
            content.append(page.extract_text() or "")

        result = "\n".join(content)

        if not result.strip():
            raise ValueError(
                "No readable text was found in this PDF. "
                "It may be a scanned document."
            )

        return result

    else:
        raise ValueError("Unsupported document format. Use TXT, DOCX or PDF.")