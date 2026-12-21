
from chunking.schemas import Chunk
from embeddings.embedder import EmbeddingGenerator
from embeddings.schemas import ChunkEmbedding


def test_embed_chunks():
    chunks = [
        Chunk(
            document_id="doc-1",
            version_id="ver-1",
            chunk_index=0,
            content="Employees are entitled to parental leave.",
        ),
        Chunk(
            document_id="doc-1",
            version_id="ver-1",
            chunk_index=1,
            content="The company provides health insurance.",
        ),
    ]

    generator = EmbeddingGenerator()
    embeddings = generator.embed_chunks(chunks)

    assert len(embeddings) == len(chunks)
    assert all(isinstance(item, ChunkEmbedding) for item in embeddings)

    assert [item.chunk_id for item in embeddings] == [
        chunk.chunk_id for chunk in chunks
    ]

    assert all(len(item.vector) == 384 for item in embeddings)
    assert all(all(isinstance(value, float) for value in item.vector)
               for item in embeddings)


def test_embed_empty_chunks():
    generator = EmbeddingGenerator()

    embeddings = generator.embed_chunks([])

    assert embeddings == []
