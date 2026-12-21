
from ingestion.pipeline import ingest_document
from chunking.chunker import chunk_document
from chunking.schemas import Chunk


def test_chunk_document(tmp_path):
    sample_file = tmp_path / "sample.txt"

    content = (
        "This is the first paragraph. " * 30
        + "\n\n"
        + "This is the second paragraph. " * 30
    )

    sample_file.write_text(content, encoding="utf-8")

    document = ingest_document(sample_file)

    chunks = chunk_document(
        document,
        chunk_size=200,
        chunk_overlap=40
    )

    assert len(chunks) > 1
    assert all(isinstance(chunk, Chunk) for chunk in chunks)

    assert chunks[0].document_id == document.document_id
    assert chunks[0].version_id == document.version_id

    assert [chunk.chunk_index for chunk in chunks] == list(range(len(chunks)))

    assert all(chunk.content for chunk in chunks)
    assert all(chunk.metadata == document.metadata for chunk in chunks)
