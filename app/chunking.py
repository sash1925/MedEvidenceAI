import re
from app.ingestion import load_documents


def chunk_text(
    text: str,
    chunk_size: int = 500,
    overlap: int = 50,
) -> list[str]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be between 0 and chunk_size")

    # Normalize irregular whitespace from extracted PDFs.
    text = re.sub(r"\s+", " ", text).strip()

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end == len(text):
            break

        start = end - overlap

    return chunks


def chunk_documents() -> list[dict]:
    all_chunks = []

    documents = load_documents()

    for document in documents:
        chunks = chunk_text(document["text"])

        for index, chunk in enumerate(chunks):
            all_chunks.append({
                "chunk_id": f"{document['document_id']}_chunk_{index}",
                "document_id": document["document_id"],
                "source": document["source"],
                "page": document["page"],
                "chunk_index": index,
                "text": chunk,
                "title": document.get("title", document["source"]),
                "organization": document.get("organization", "Unknown"),
                "source_url": document.get("source_url", ""),
                "document_type": document.get("document_type", "Unknown"),
            })

    return all_chunks


if __name__ == "__main__":
    all_chunks = chunk_documents()

    print(f"Total chunks created: {len(all_chunks)}")

    for chunk in all_chunks:
        print(
            f"\nSource: {chunk['source']} | "
            f"Page: {chunk['page']} | "
            f"Chunk: {chunk['chunk_index']}"
        )
        print(chunk["text"][:200])


























# from app.ingestion import load_documents
#
#
# def chunk_text(
#     text: str,
#     chunk_size: int = 500,
#     overlap: int = 50,
# ) -> list[str]:
#     if chunk_size <= 0:
#         raise ValueError("chunk_size must be positive")
#
#     if overlap < 0 or overlap >= chunk_size:
#         raise ValueError("overlap must be between 0 and chunk_size")
#
#     chunks = []
#     start = 0
#
#     while start < len(text):
#         end = min(start + chunk_size, len(text))
#         chunk = text[start:end].strip()
#
#         if chunk:
#             chunks.append(chunk)
#
#         if end == len(text):
#             break
#
#         start = end - overlap
#
#     return chunks
#
#
# if __name__ == "__main__":
#     documents = load_documents()
#
#     for document in documents:
#         chunks = chunk_text(document["text"])
#
#         print(f"Document: {document['source']}")
#         print(f"Total chunks: {len(chunks)}")
#
#         for index, chunk in enumerate(chunks, start=1):
#             print(f"\n--- Chunk {index} ---")
#             print(chunk)