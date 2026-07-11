from app.embeddings.service import EmbeddingService

service = EmbeddingService()

vectors = service.embed_documents(
    [
        "Employees may carry forward 30 leave days.",
        "Medical claims must be submitted within 30 days.",
    ]
)

query_vector = service.embed_query(
    "Can I move unused leave to next year?"
)

print(len(vectors))
print(len(query_vector))


print(vectors)
print(query_vector)