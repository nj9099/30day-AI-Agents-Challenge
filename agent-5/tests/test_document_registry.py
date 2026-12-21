
from document_registry.registry import DocumentRegistry
from ingestion.document_processor import process_document


def test_register_and_get_document(tmp_path):
    registry_path = tmp_path / "document_registry.json"

    registry = DocumentRegistry(
        registry_path=str(registry_path)
    )

    document = process_document(
        content="Employee handbook content.",
        document_name="employee_handbook.md",
        source="data/raw/hr/employee_handbook.md",
        metadata={"department": "HR"}
    )

    registry.register(document)

    result = registry.get(document.version_id)

    assert result is not None
    assert result["document_id"] == document.document_id
    assert result["version_id"] == document.version_id
    assert result["document_name"] == document.document_name


def test_registry_loads_existing_data(tmp_path):
    registry_path = tmp_path / "document_registry.json"

    first_registry = DocumentRegistry(
        registry_path=str(registry_path)
    )

    document = process_document(
        content="Employee handbook content.",
        document_name="employee_handbook.md",
        source="data/raw/hr/employee_handbook.md"
    )

    first_registry.register(document)

    # Create a new registry instance using the same file
    second_registry = DocumentRegistry(
        registry_path=str(registry_path)
    )

    result = second_registry.get(document.version_id)

    assert result is not None
    assert result["document_id"] == document.document_id
