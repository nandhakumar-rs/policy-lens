from dataclasses import dataclass

from app.generation.prompts.rag_prompt import (
    RAG_PROMPT_VERSION,
    build_rag_prompt,
)
from app.generation.providers.ollama import OllamaGenerationProvider
from app.retrieval.semantic_search import SemanticSearchService


@dataclass
class RAGResult:
    answer: str
    prompt_version: str
    sources: list[dict[str, object]]


class RAGService:
    def __init__(
        self,
        search_service: SemanticSearchService,
        generation_provider: OllamaGenerationProvider,
    ) -> None:
        self.search_service = search_service
        self.generation_provider = generation_provider

    async def answer(
        self,
        question: str,
        top_k: int = 5,
    ) -> RAGResult:
        results = self.search_service.search(
            query=question,
            top_k=top_k,
        )

        if not results:
            return RAGResult(
                answer="The answer could not be found in the available documents.",
                prompt_version=RAG_PROMPT_VERSION,
                sources=[],
            )

        context_parts: list[str] = []
        sources: list[dict[str, object]] = []

        for chunk, score in results:
            context_parts.append(
                f"[Page {chunk.page_number}]\n{chunk.content}"
            )

            sources.append(
                {
                    "chunk_id": chunk.chunk_id,
                    "page_number": chunk.page_number,
                    "section_title": chunk.section_title,
                    "score": round(score, 4),
                }
            )

        context = "\n\n---\n\n".join(context_parts)

        prompt = build_rag_prompt(
            question=question,
            context=context,
        )

        answer = await self.generation_provider.generate(prompt)

        return RAGResult(
            answer=answer,
            prompt_version=RAG_PROMPT_VERSION,
            sources=sources,
        )