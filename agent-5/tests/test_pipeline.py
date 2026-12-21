
from ingestion import DocumentModel, ingest_document


def test_ingest_document(tmp_path):
    sample_file = tmp_path / "employee_handbook.md"

    content = "# Employee Handbook\n\nThis document contains HR policies."
    sample_file.write_text(content, encoding="utf-8")

    document = ingest_document(sample_file)

    assert isinstance(document, DocumentModel)
    assert document.document_name == "employee_handbook.md"
    assert document.content == content
    assert document.source == str(sample_file)
    assert document.content_hash
    assert document.metadata == {}
    assert document.document_id
    assert document.version_id


def test_ingest_document_with_metadata(tmp_path):
    sample_file = tmp_path / "employee_handbook.md"
    sample_file.write_text("HR policies", encoding="utf-8")

    metadata = {"department": "HR", "category": "policy"}

    document = ingest_document(sample_file, metadata=metadata)

    assert document.metadata == metadata
