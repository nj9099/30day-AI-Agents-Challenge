
from chunking.schemas import Chunk
from embeddings.schemas import ChunkEmbedding
from vector_store.chroma_store import ChromaStore


def test_add_and_count_chunks(tmp_path):
    store = ChromaStore(
        persist_directory=str(tmp_path / "chroma")
    )

    chunks = [
        Chunk(
            document_id="doc-1",
            version_id="ver-1",
            chunk_index=0,
            content="Employees receive parental leave.",
        ),
        Chunk(
            document_id="doc-1",
            version_id="ver-1",
            chunk_index=1,
            content="The company offers health insurance.",
        ),
    ]

    embeddings = [
        ChunkEmbedding(chunk_id=chunks[0].chunk_id, vector=[1.0, 0.0, 0.0]),
        ChunkEmbedding(chunk_id=chunks[1].chunk_id, vector=[0.0, 1.0, 0.0]),
    ]

    store.add_chunks(chunks, embeddings)

    assert store.count() == 2


def test_search_returns_relevant_chunk(tmp_path):
    store = ChromaStore(
        persist_directory=str(tmp_path / "chroma")
    )

    chunk = Chunk(
        document_id="doc-1",
        version_id="ver-1",
        chunk_index=0,
        content="Employees receive parental leave.",
    )

    embedding = ChunkEmbedding(
        chunk_id=chunk.chunk_id,
        vector=[1.0, 0.0, 0.0],
    )

    store.add_chunks([chunk], [embedding])

    results = store.search(
        query_embedding=[1.0, 0.0, 0.0],
        top_k=1,
    )

    assert len(results) == 1
    assert results[0]["chunk_id"] == chunk.chunk_id
    assert results[0]["content"] == chunk.content
    assert results[0]["metadata"]["document_id"] == "doc-1"
    assert results[0]["metadata"]["version_id"] == "ver-1"
