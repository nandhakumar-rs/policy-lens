from pydantic import BaseModel, Field


class ExtractedPage(BaseModel):
    page_number: int = Field(ge=1)
    markdown: str


class PDFExtractionResponse(BaseModel):
    filename: str
    total_pages: int = Field(ge=0)
    pages: list[ExtractedPage]