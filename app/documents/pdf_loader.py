from pathlib import Path

import pymupdf
import pymupdf4llm

from app.schemas.documents import ExtractedPage, PDFExtractionResponse


class PDFLoader:
    def extract(self, file_path: Path) -> PDFExtractionResponse:
        if not file_path.exists():
            raise FileNotFoundError(f"PDF not found: {file_path}")

        if file_path.suffix.lower() != ".pdf":
            raise ValueError("Only PDF files are supported")

        pages: list[ExtractedPage] = []

        with pymupdf.open(file_path) as document:
            total_pages = document.page_count

        for page_index in range(total_pages):
            markdown = pymupdf4llm.to_markdown(
                file_path,
                pages=[page_index],
                write_images=False,
            ).strip()

            pages.append(
                ExtractedPage(
                    page_number=page_index + 1,
                    markdown=markdown,
                )
            )

        return PDFExtractionResponse(
            filename=file_path.name,
            total_pages=total_pages,
            pages=pages,
        )