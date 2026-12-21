
from langchain_text_splitters import RecursiveCharacterTextSplitter

from ingestion import DocumentModel
from .schemas import Chunk


def chunk_document(
    document: DocumentModel,
    chunk_size: int = 500,
    chunk_overlap: int = 100
) -> list[Chunk]:

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    text_chunks = splitter.split_text(document.content)

    chunks = []

    for index, text in enumerate(text_chunks):
        chunk = Chunk(
            document_id=document.document_id,
            version_id=document.version_id,
            chunk_index=index,
            content=text,
            metadata=document.metadata.copy()
        )

        chunks.append(chunk)

    return chunks
