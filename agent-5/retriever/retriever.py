
from embeddings import EmbeddingGenerator
from vector_store import ChromaStore
from document_registry import DocumentRegistry


class Retriever:
    def __init__(
        self,
        embedding_generator: EmbeddingGenerator,
        vector_store: ChromaStore,
        document_registry: DocumentRegistry
    ):
        self.embedding_generator = embedding_generator
        self.vector_store = vector_store
        self.document_registry = document_registry

    def retrieve(
        self,
        query: str,
        top_k: int = 3
    ) -> list[dict]:

        if not query.strip():
            raise ValueError("Query cannot be empty")

        query_vector = self.embedding_generator.model.encode(
            query,
            normalize_embeddings=True
        ).tolist()

        results = self.vector_store.search(
            query_embedding=query_vector,
            top_k=top_k
        )

        enriched_results = []

        for result in results:
            version_id = result["metadata"]["version_id"]

            document = self.document_registry.get(version_id)

            enriched_results.append({
                "chunk_id": result["chunk_id"],
                "content": result["content"],
                "document": document,
                "distance": result["distance"]
            })

        return enriched_results
