from app.embeddings.service import EmbeddingService
from app.retrieval.semantic_search import SemanticSearchService
from app.retrieval.vector_index import InMemoryVectorIndex
from app.schemas.chunks import DocumentChunk


chunks = [
    DocumentChunk(
        chunk_id="chunk-1",
        page_number=1,
        section_title="Leave",
        content_type="text",
        content="Employees may carry forward up to 30 days of earned leave.",
        character_count=63,
    ),
    DocumentChunk(
        chunk_id="chunk-2",
        page_number=2,
        section_title="Medical Claims",
        content_type="text",
        content="Medical claims must be submitted within 30 days.",
        character_count=48,
    ),
]

service = SemanticSearchService(
    embedding_service=EmbeddingService(),
    vector_index=InMemoryVectorIndex(),
)

service.index_chunks(chunks)

results = service.search(
    query="Can I move unused leave to next year?",
    top_k=2,
)

for chunk, score in results:
    print(score, chunk.content)