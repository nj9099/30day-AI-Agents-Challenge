
from embeddings.embedder import EmbeddingGenerator
from vector_store.chroma_store import ChromaStore
from document_registry.registry import DocumentRegistry
from indexing.pipeline import DocumentIndexer
from retriever.retriever import Retriever


def test_retrieve_returns_document_source(tmp_path):
    document_path = tmp_path / "employee_handbook.md"

    document_path.write_text(
        """
        Employees are entitled to paid parental leave
        after the birth or adoption of a child.

        Employees receive dental and vision insurance.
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

    index_result = indexer.index_file(
        file_path=str(document_path),
        metadata={"department": "HR"},
        chunk_size=200,
        chunk_overlap=30
    )

    retriever = Retriever(
        embedding_generator=embedding_generator,
        vector_store=vector_store,
        document_registry=document_registry
    )

    results = retriever.retrieve(
        query="What is the parental leave policy?",
        top_k=1
    )

    assert len(results) == 1

    result = results[0]

    assert result["chunk_id"]
    assert result["content"]

    assert result["document"] is not None
    assert result["document"]["document_id"] == index_result["document_id"]
    assert result["document"]["version_id"] == index_result["version_id"]
    assert result["document"]["document_name"] == "employee_handbook.md"
    assert result["document"]["source"] == str(document_path)
    assert result["document"]["metadata"]["department"] == "HR"

    assert result["distance"] >= 0
