import json
from pathlib import Path

from ingestion import DocumentModel


class DocumentRegistry:
    def __init__(
        self,
        registry_path: str = "data/processed/document_registry.json"
    ):
        self.registry_path = Path(registry_path)
        self.registry_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        if self.registry_path.exists():
            self.documents = json.loads(
                self.registry_path.read_text(encoding="utf-8")
            )
        else:
            self.documents = {}



    def register(self, document: DocumentModel) -> None:
        self.documents[document.version_id] = {
            "document_id": document.document_id,
            "version_id": document.version_id,
            "document_name": document.document_name,
            "source": document.source,
            "content_hash": document.content_hash,
            "metadata": document.metadata
        }

        self.registry_path.write_text(
            json.dumps(self.documents, indent=4),
            encoding="utf-8"
        )

    def get(self, version_id: str) -> dict | None:
        return self.documents.get(version_id)