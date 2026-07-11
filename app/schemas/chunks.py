from pydantic import BaseModel, Field


class DocumentChunk(BaseModel):
    chunk_id: str
    page_number: int = Field(ge=1)
    section_title: str | None = None
    content_type: str = "text"
    content: str
    character_count: int = Field(ge=0)


class ChunkingResponse(BaseModel):
    filename: str
    total_chunks: int = Field(ge=0)
    chunks: list[DocumentChunk]