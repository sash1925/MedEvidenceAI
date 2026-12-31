from sentence_transformers import SentenceTransformer

from app.ingestion import load_documents
from app.chunking import chunk_text


# Load the embedding model
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

model = SentenceTransformer(MODEL_NAME)


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """Convert text chunks into numerical vectors."""
    vectors = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    return vectors.tolist()


if __name__ == "__main__":
    documents = load_documents()

    all_chunks = []

    for document in documents:
        chunks = chunk_text(document["text"])

        for index, chunk in enumerate(chunks):
            all_chunks.append({
                "document_id": document["document_id"],
                "source": document["source"],
                "chunk_index": index,
                "text": chunk,
            })

    texts = [chunk["text"] for chunk in all_chunks]
    embeddings = generate_embeddings(texts)

    print(f"Total chunks: {len(texts)}")
    print(f"Total embeddings: {len(embeddings)}")

    if embeddings:
        print(f"Vector dimensions: {len(embeddings[0])}")
        print(f"First 5 values: {embeddings[0][:5]}")