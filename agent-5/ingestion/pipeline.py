
from pathlib import Path

from .loaders import load_text_file
from .document_processor import process_document
from .schema import DocumentModel


def ingest_document(
    file_path: str,
    metadata: dict | None = None
) -> DocumentModel:
    file_path = Path(file_path)

    content = load_text_file(file_path)

    document = process_document(
        document_name=file_path.name,
        content=content,
        source=str(file_path),
        metadata=metadata
    )

    return document
