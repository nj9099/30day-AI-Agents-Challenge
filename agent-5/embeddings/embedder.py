
from sentence_transformers import SentenceTransformer

from chunking.schemas import Chunk
from .schemas import ChunkEmbedding


class EmbeddingGenerator:
    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2"
    ):
        self.model = SentenceTransformer(model_name)

    def embed_chunks(self, chunks: list[Chunk]) -> list[ChunkEmbedding]:
        if not chunks:
            return []

        texts = [chunk.content for chunk in chunks]

        vectors = self.model.encode(
            texts,
            normalize_embeddings=True
        )

        embeddings = []

        for chunk, vector in zip(chunks, vectors):
            embeddings.append(
                ChunkEmbedding(
                    chunk_id=chunk.chunk_id,
                    vector=vector.tolist()
                )
            )

        return embeddings
