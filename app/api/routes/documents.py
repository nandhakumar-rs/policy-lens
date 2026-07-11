from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.chunking.markdown_normalizer import MarkdownNormalizer
from app.chunking.markdown_splitter import MarkdownSplitter
from app.documents.pdf_loader import PDFLoader
from app.schemas.chunks import ChunkingResponse, DocumentChunk
from app.schemas.documents import PDFExtractionResponse

router = APIRouter(prefix="/documents", tags=["Documents"])

pdf_loader = PDFLoader()
normalizer = MarkdownNormalizer()
splitter = MarkdownSplitter(max_characters=1200)


@router.post("/extract", response_model=PDFExtractionResponse)
async def extract_pdf(
    file: UploadFile = File(...),
) -> PDFExtractionResponse:
    temp_path = await _save_temp_pdf(file)

    try:
        result = pdf_loader.extract(temp_path)
        result.filename = file.filename or "uploaded.pdf"
        return result
    finally:
        temp_path.unlink(missing_ok=True)


@router.post("/chunk", response_model=ChunkingResponse)
async def chunk_pdf(
    file: UploadFile = File(...),
) -> ChunkingResponse:
    temp_path = await _save_temp_pdf(file)

    try:
        extraction = pdf_loader.extract(temp_path)
        chunks: list[DocumentChunk] = []

        for page in extraction.pages:
            normalized_markdown = normalizer.normalize(page.markdown)

            page_chunks = splitter.split(
                markdown=normalized_markdown,
                page_number=page.page_number,
            )

            chunks.extend(page_chunks)

        return ChunkingResponse(
            filename=file.filename or "uploaded.pdf",
            total_chunks=len(chunks),
            chunks=chunks,
        )
    finally:
        temp_path.unlink(missing_ok=True)


async def _save_temp_pdf(file: UploadFile) -> Path:
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported",
        )

    try:
        content = await file.read()

        with NamedTemporaryFile(
            suffix=".pdf",
            delete=False,
        ) as temp_file:
            temp_file.write(content)
            return Path(temp_file.name)

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Could not save uploaded PDF: {exc}",
        ) from exc