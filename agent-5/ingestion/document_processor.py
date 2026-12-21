import hashlib

from .schema import DocumentModel
from .loaders import load_text_file


def generate_content_hash(content: str) -> str:
    content_hash = hashlib.sha256()
    content_hash.update(content.encode('utf-8'))
    return content_hash.hexdigest()

def process_document(
    content: str,
    document_name: str,
    source: str,
    metadata: dict | None = None
) -> DocumentModel:
    # document_name: str
    # content: str
    # source: str
    # metadata: dict[str, Any] = Field(default_factory=dict)
    # content_hash: str
    if metadata is None:
        metadata = {}
    
    content_hash = generate_content_hash(content)
    
    # return {
    #     "document_name": document_name,
    #     "content": content,
    #     "source": source,
    #     "metadata": metadata,
    #     "content_hash": content_hash
    # }

    return DocumentModel(
        document_name=document_name,
        content=content,
        source=source,
        metadata=metadata,
        content_hash=content_hash
    )


def main():
    document = process_document(
        content="Employee handbook content",
        document_name="employee_handbook.md",
        source="data/raw/hr/employee_handbook.md"
    )

    print(document)
    print(type(document))

if __name__ == "__main__":
    main()