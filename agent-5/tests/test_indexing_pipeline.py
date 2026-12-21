
from embeddings.embedder import EmbeddingGenerator
from indexing.pipeline import DocumentIndexer
from vector_store.chroma_store import ChromaStore
from document_registry.registry import DocumentRegistry


def test_index_file_and_register_document(tmp_path):
    document_path = tmp_path / "employee_handbook.md"

    document_path.write_text(
        """
        # Employee Handbook

        Employees are entitled to paid parental leave
        after the birth or adoption of a child.

        Employees also receive health, dental, and vision insurance.
        """,
        encoding="utf-8"
    )

    embedding_generator = EmbeddingGenerator()

    vector_store = ChromaStore(
        persist_directory=str(tmp_path / "chroma")
    )

    document_registry = DocumentRegistry(
        registry_path=str(tmp_path / "document_registry.json")
    )

    indexer = DocumentIndexer(
        embedding_generator=embedding_generator,
        vector_store=vector_store,
        document_registry=document_registry
    )

    result = indexer.index_file(
        file_path=str(document_path),
        metadata={"department": "HR"},
        chunk_size=100,
        chunk_overlap=20
    )

    assert result["status"] == "indexed"
    assert result["document_name"] == "employee_handbook.md"
    assert result["chunk_count"] > 0

    assert vector_store.count() == result["chunk_count"]

    registered_document = document_registry.get(
        result["version_id"]
    )

    assert registered_document is not None
    assert registered_document["document_id"] == result["document_id"]
    assert registered_document["document_name"] == "employee_handbook.md"
    assert registered_document["source"] == str(document_path)
    assert registered_document["metadata"] == {"department": "HR"}
