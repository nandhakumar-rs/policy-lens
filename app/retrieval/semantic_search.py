from app.embeddings.service import EmbeddingService
from app.retrieval.vector_index import InMemoryVectorIndex
from app.schemas.chunks import DocumentChunk


class SemanticSearchService:
    def __init__(
        self,
        embedding_service: EmbeddingService,
        vector_index: InMemoryVectorIndex,
    ) -> None:
        self.embedding_service = embedding_service
        self.vector_index = vector_index

    def index_chunks(
        self,
        chunks: list[DocumentChunk],
    ) -> None:
        texts = [chunk.content for chunk in chunks]

        embeddings = self.embedding_service.embed_documents(texts)

        self.vector_index.add(
            chunks=chunks,
            embeddings=embeddings,
        )

    def search(
        self,
        query: str,
        top_k: int = 5,
    ) -> list[tuple[DocumentChunk, float]]:
        query_embedding = self.embedding_service.embed_query(query)

        return self.vector_index.search(
            query_embedding=query_embedding,
            top_k=top_k,
        )