from pathlib import Path
from tempfile import NamedTemporaryFile

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field

from app.chunking.markdown_normalizer import MarkdownNormalizer
from app.chunking.markdown_splitter import MarkdownSplitter
from app.documents.pdf_loader import PDFLoader
from app.embeddings.service import EmbeddingService
from app.retrieval.semantic_search import SemanticSearchService
from app.retrieval.vector_index import InMemoryVectorIndex
from app.generation.providers.ollama import OllamaGenerationProvider
from app.generation.rag_service import RAGService


router = APIRouter(prefix="/search", tags=["Search"])

pdf_loader = PDFLoader()
normalizer = MarkdownNormalizer()
splitter = MarkdownSplitter(max_characters=600)

embedding_service = EmbeddingService()
vector_index = InMemoryVectorIndex()

search_service = SemanticSearchService(
    embedding_service=embedding_service,
    vector_index=vector_index,
)

generation_provider = OllamaGenerationProvider()

rag_service = RAGService(
    search_service=search_service,
    generation_provider=generation_provider,
)

class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)


class SourceResponse(BaseModel):
    chunk_id: str
    page_number: int
    section_title: str | None
    score: float


class AskResponse(BaseModel):
    question: str
    answer: str
    prompt_version: str
    sources: list[SourceResponse]


class IndexResponse(BaseModel):
    filename: str
    indexed_chunks: int = Field(ge=0)


class SearchResult(BaseModel):
    chunk_id: str
    page_number: int
    section_title: str | None
    content: str
    score: float


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResult]


@router.post("/index", response_model=IndexResponse)
async def index_pdf(
    file: UploadFile = File(...),
) -> IndexResponse:
    temp_path = await _save_temp_pdf(file)

    try:
        extraction = pdf_loader.extract(temp_path)
        chunks = []

        for page in extraction.pages:
            normalized = normalizer.normalize(page.markdown)

            chunks.extend(
                splitter.split(
                    markdown=normalized,
                    page_number=page.page_number,
                )
            )

        search_service.index_chunks(chunks)

        return IndexResponse(
            filename=file.filename or "uploaded.pdf",
            indexed_chunks=len(chunks),
        )
    finally:
        temp_path.unlink(missing_ok=True)


@router.post("/query", response_model=SearchResponse)
async def search_chunks(
    query: str = Form(...),
    top_k: int = Form(default=5, ge=1, le=20),
) -> SearchResponse:
    results = search_service.search(
        query=query,
        top_k=top_k,
    )

    return SearchResponse(
        query=query,
        results=[
            SearchResult(
                chunk_id=chunk.chunk_id,
                page_number=chunk.page_number,
                section_title=chunk.section_title,
                content=chunk.content,
                score=score,
            )
            for chunk, score in results
        ],
    )


async def _save_temp_pdf(file: UploadFile) -> Path:
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported",
        )

    content = await file.read()

    with NamedTemporaryFile(
        suffix=".pdf",
        delete=False,
    ) as temp_file:
        temp_file.write(content)
        return Path(temp_file.name)


@router.post("/ask", response_model=AskResponse)
async def ask_question(
    request: AskRequest,
) -> AskResponse:
    try:
        result = await rag_service.answer(
            question=request.question,
            top_k=request.top_k,
        )

        return AskResponse(
            question=request.question,
            answer=result.answer,
            prompt_version=result.prompt_version,
            sources=[
                SourceResponse(**source)
                for source in result.sources
            ],
        )

    except RuntimeError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc