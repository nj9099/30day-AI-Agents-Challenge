
from rag.context_builder import ContextBuilder


def test_build_context_with_retrieval_results():
    retrieval_results = [
        {
            "chunk_id": "chunk-1",
            "content": "Employees receive 12 weeks of paid parental leave.",
            "document": {
                "document_id": "doc-1",
                "version_id": "ver-1",
                "document_name": "employee_handbook.md",
                "source": "data/raw/hr/employee_handbook.md",
                "metadata": {"department": "HR"}
            },
            "distance": 0.15
        }
    ]

    builder = ContextBuilder()

    result = builder.build_context(retrieval_results)

    assert "12 weeks of paid parental leave" in result["context"]
    assert "employee_handbook.md" in result["context"]

    assert len(result["sources"]) == 1
    assert result["sources"][0]["document_id"] == "doc-1"
    assert result["sources"][0]["version_id"] == "ver-1"
    assert result["sources"][0]["metadata"]["department"] == "HR"


def test_build_context_with_multiple_sources():
    retrieval_results = [
        {
            "chunk_id": "chunk-1",
            "content": "Employees receive paid parental leave.",
            "document": {
                "document_id": "doc-1",
                "version_id": "ver-1",
                "document_name": "employee_handbook.md",
                "source": "data/raw/hr/employee_handbook.md",
                "metadata": {}
            },
            "distance": 0.15
        },
        {
            "chunk_id": "chunk-2",
            "content": "Employees receive health insurance.",
            "document": {
                "document_id": "doc-2",
                "version_id": "ver-1",
                "document_name": "benefits_policy.md",
                "source": "data/raw/hr/benefits_policy.md",
                "metadata": {}
            },
            "distance": 0.20
        }
    ]

    builder = ContextBuilder()

    result = builder.build_context(retrieval_results)

    assert len(result["sources"]) == 2
    assert "[Source 1]" in result["context"]
    assert "[Source 2]" in result["context"]


def test_build_context_with_empty_results():
    builder = ContextBuilder()

    result = builder.build_context([])

    assert result["context"] == ""
    assert result["sources"] == []
