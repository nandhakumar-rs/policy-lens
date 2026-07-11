from dataclasses import dataclass

import numpy as np

from app.schemas.chunks import DocumentChunk


@dataclass
class VectorRecord:
    chunk: DocumentChunk
    embedding: list[float]


class InMemoryVectorIndex:
    def __init__(self) -> None:
        self.records: list[VectorRecord] = []

    def add(
        self,
        chunks: list[DocumentChunk],
        embeddings: list[list[float]],
    ) -> None:
        if len(chunks) != len(embeddings):
            raise ValueError("Chunks and embeddings count must match")

        for chunk, embedding in zip(chunks, embeddings):
            self.records.append(
                VectorRecord(
                    chunk=chunk,
                    embedding=embedding,
                )
            )

    def search(
        self,
        query_embedding: list[float],
        top_k: int = 5,
    ) -> list[tuple[DocumentChunk, float]]:
        if not self.records:
            return []

        query_vector = np.array(query_embedding)

        scored_results: list[tuple[DocumentChunk, float]] = []

        for record in self.records:
            chunk_vector = np.array(record.embedding)

            score = float(np.dot(query_vector, chunk_vector))

            scored_results.append(
                (record.chunk, score)
            )

        scored_results.sort(
            key=lambda item: item[1],
            reverse=True,
        )

        return scored_results[:top_k]