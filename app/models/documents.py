from __future__ import annotations

from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class Block(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    id: str = Field(..., alias="_id", description="Convex block ID")
    creation_time_ms: float = Field(
        ...,
        alias="_creationTime",
        description="Unix epoch time in milliseconds",
    )
    content: str
    gallery_id: Optional[str] = Field(None, alias="galleryId")
    kind: str = Field(..., alias="type")

    @property
    def creation_time(self) -> datetime:
        """Creation time as a timezone-naive datetime (local interpretation left to caller)."""
        return datetime.fromtimestamp(self.creation_time_ms / 1000.0)


class Document(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    id: str = Field(..., alias="_id", description="Convex document ID")
    title: str
    blocks: List[Block] = Field(
        default_factory=list, description="Ordered content blocks"
    )


class UsageMetadata(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    input_tokens: int
    output_tokens: int
    total_tokens: int


class Message(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    content: str
    type: str
    usage_metadata: UsageMetadata


def make_document(data: Dict) -> List[Document]:
    return [Document.model_validate(item) for item in data]


__all__ = ["Block", "Document", "make_document", "Message", "UsageMetadata"]
