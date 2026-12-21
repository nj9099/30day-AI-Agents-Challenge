
from ingestion.pipeline import ingest_document
from chunking.chunker import chunk_document
from embeddings.embedder import EmbeddingGenerator
from vector_store.chroma_store import ChromaStore
from document_registry.registry import DocumentRegistry


class DocumentIndexer:
    def __init__(
        self,
        embedding_generator: EmbeddingGenerator,
        vector_store: ChromaStore,
        document_registry: DocumentRegistry
    ):
        self.embedding_generator = embedding_generator
        self.vector_store = vector_store
        self.document_registry = document_registry

    def index_file(
        self,
        file_path: str,
        metadata: dict | None = None,
        chunk_size: int = 500,
        chunk_overlap: int = 100
    ) -> dict:

        document = ingest_document(
            file_path=file_path,
            metadata=metadata
        )

        chunks = chunk_document(
            document=document,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )

        embeddings = self.embedding_generator.embed_chunks(chunks)

        self.vector_store.add_chunks(
            chunks=chunks,
            embeddings=embeddings
        )

        self.document_registry.register(document)

        return {
            "document_id": document.document_id,
            "version_id": document.version_id,
            "document_name": document.document_name,
            "chunk_count": len(chunks),
            "status": "indexed"
        }
