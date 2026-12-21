from typing import Any
from uuid import uuid4
from pydantic import BaseModel, Field

class DocumentModel(BaseModel):
    document_id: str = Field(default_factory=lambda: str(uuid4()))
    version_id: str = Field(default_factory=lambda: str(uuid4()))
    document_name: str
    content: str
    source: str
    metadata: dict[str, Any] = Field(default_factory=dict)
    content_hash: str