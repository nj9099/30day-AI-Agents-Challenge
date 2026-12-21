
from ingestion import load_text_file, process_document, DocumentModel, generate_content_hash


def test_document_processor(tmp_path):
    sample_file = tmp_path / "sample.txt"
    content = (
        "This is a sample text file for testing document loading.\n\n"
        "It has multiple lines so loaders can exercise plain .txt ingestion.\n"
    )
    sample_file.write_text(content, encoding="utf-8")

    loaded_content = load_text_file(sample_file)

    document = process_document(
        document_name="sample.txt",
        content=loaded_content,
        source=str(sample_file),
    )

    assert isinstance(document, DocumentModel)
    assert document.document_name == "sample.txt"
    assert document.content == content
    assert document.source == str(sample_file)
    assert document.content_hash == generate_content_hash(content)
    assert document.metadata == {}
    assert document.document_id
    assert document.version_id
