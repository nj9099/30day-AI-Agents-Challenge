
import chromadb

from chunking.schemas import Chunk
from embeddings.schemas import ChunkEmbedding


class ChromaStore:
    def __init__(
        self,
        collection_name: str = "agent5_documents",
        persist_directory: str = "./data/chroma"
    ):
        self.client = chromadb.PersistentClient(
            path=persist_directory
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def add_chunks(
        self,
        chunks: list[Chunk],
        embeddings: list[ChunkEmbedding]
    ) -> None:
        if not chunks:
            return

        embedding_map = {
            embedding.chunk_id: embedding.vector
            for embedding in embeddings
        }

        if any(chunk.chunk_id not in embedding_map for chunk in chunks):
            raise ValueError("Missing embedding for one or more chunks")

        self.collection.upsert(
            ids=[chunk.chunk_id for chunk in chunks],
            embeddings=[
                embedding_map[chunk.chunk_id]
                for chunk in chunks
            ],
            documents=[chunk.content for chunk in chunks],
            metadatas=[
                {
                    "document_id": chunk.document_id,
                    "version_id": chunk.version_id,
                    "chunk_index": chunk.chunk_index,
                }
                for chunk in chunks
            ]
        )

    def search(
        self,
        query_embedding: list[float],
        top_k: int = 3
    ) -> list[dict]:
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )

        matches = []

        for index in range(len(results["ids"][0])):
            matches.append({
                "chunk_id": results["ids"][0][index],
                "content": results["documents"][0][index],
                "metadata": results["metadatas"][0][index],
                "distance": results["distances"][0][index],
            })

        return matches

    def count(self) -> int:
        return self.collection.count()
