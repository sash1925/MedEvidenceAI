
from pathlib import Path

import chromadb

from app.chunking import chunk_documents
from app.embeddings import generate_embeddings


PROJECT_DIR = Path(__file__).resolve().parent.parent
DATABASE_DIR = PROJECT_DIR / "chroma_db"

client = chromadb.PersistentClient(path=str(DATABASE_DIR))

collection = client.get_or_create_collection(
    name="medical_evidence",
    metadata={"hnsw:space": "cosine"},
)


def index_documents() -> None:
    all_chunks = chunk_documents()

    if not all_chunks:
        print("No chunks found. Nothing to index.")
        return

    texts = [chunk["text"] for chunk in all_chunks]
    ids = [chunk["chunk_id"] for chunk in all_chunks]

    metadatas = [
        {
            "document_id": chunk["document_id"],
            "source": chunk["source"],
            "page": chunk["page"] if chunk["page"] is not None else 0,
            "chunk_index": chunk["chunk_index"],
            "title": chunk["title"],
            "organization": chunk["organization"],
            "source_url": chunk["source_url"],
            "document_type": chunk["document_type"],
        }
        for chunk in all_chunks
    ]

    embeddings = generate_embeddings(texts)

    # Recreate the collection to remove all obsolete records.
    client.delete_collection(name="medical_evidence")

    global collection
    collection = client.create_collection(
        name="medical_evidence",
        metadata={"hnsw:space": "cosine"},
    )

    collection.add(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    print(f"Chunks indexed: {len(all_chunks)}")
    print(f"Total records in database: {collection.count()}")



def search_evidence(question: str, top_k: int = 2) -> list[dict]:
    total_records = collection.count()

    if total_records == 0:
        return []

    query_embedding = generate_embeddings([question])[0]

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, total_records),
        include=["documents", "metadatas", "distances"],
    )

    evidence = []

    for index, text in enumerate(results["documents"][0]):
        evidence.append({
            "text": text,
            "metadata": results["metadatas"][0][index],
            "distance": results["distances"][0][index],
        })

    return evidence


if __name__ == "__main__":
    index_documents()

    question = "Malaria is transmitted exclusively through the bites of Anopheles mosquitoes."
    print(f"\nSearch question: {question}")

    results = search_evidence(question, top_k=3)

    for index, result in enumerate(results, start=1):
        metadata = result["metadata"]

        print(f"\n--- Evidence {index} ---")
        print(f"Source: {metadata['source']}")
        print(f"Page: {metadata['page'] or 'N/A'}")
        print(f"Chunk: {metadata['chunk_index']}")
        print(f"Distance: {result['distance']:.4f}")
        print(result["text"])






















# from pathlib import Path
#
# import chromadb
#
# from app.ingestion import load_documents
# from app.chunking import chunk_text
# from app.embeddings import generate_embeddings
#
#
# # Save the database inside our project directory.
# PROJECT_DIR = Path(__file__).resolve().parent.parent
# DATABASE_DIR = PROJECT_DIR / "chroma_db"
#
# client = chromadb.PersistentClient(path=str(DATABASE_DIR))
#
# collection = client.get_or_create_collection(
#     name="medical_evidence",
#     metadata={"hnsw:space": "cosine"},
# )
#
#
# def index_documents() -> None:
#     documents = load_documents()
#
#     if not documents:
#         print("No documents found.")
#         return
#
#     all_chunks = []
#     all_ids = []
#     all_metadata = []
#
#     for document in documents:
#         chunks = chunk_text(document["text"])
#
#         for index, chunk in enumerate(chunks):
#             chunk_id = f"{document['document_id']}_{index}"
#
#             all_chunks.append(chunk)
#             all_ids.append(chunk_id)
#
#             all_metadata.append({
#                 "document_id": document["document_id"],
#                 "source": document["source"],
#                 "chunk_index": index,
#             })
#
#     embeddings = generate_embeddings(all_chunks)
#
#     collection.upsert(
#         ids=all_ids,
#         documents=all_chunks,
#         embeddings=embeddings,
#         metadatas=all_metadata,
#     )
#
#     print(f"Chunks indexed: {len(all_chunks)}")
#     print(f"Total records in database: {collection.count()}")
#
#
# def search_evidence(question: str, top_k: int = 2) -> list[dict]:
#     if collection.count() == 0:
#         return []
#
#     query_embedding = generate_embeddings([question])[0]
#
#     results = collection.query(
#         query_embeddings=[query_embedding],
#         n_results=min(top_k, collection.count()),
#         include=["documents", "metadatas", "distances"],
#     )
#
#     evidence = []
#
#     for index, text in enumerate(results["documents"][0]):
#         evidence.append({
#             "text": text,
#             "metadata": results["metadatas"][0][index],
#             "distance": results["distances"][0][index],
#         })
#
#     return evidence
#
#
# if __name__ == "__main__":
#     index_documents()
#
#     question = "What are the symptoms of malaria?"
#     print(f"\nSearch question: {question}")
#
#     results = search_evidence(question)
#
#     for index, result in enumerate(results, start=1):
#         print(f"\n--- Evidence {index} ---")
#         print(f"Source: {result['metadata']['source']}")
#         print(f"Chunk: {result['metadata']['chunk_index']}")
#         print(f"Distance: {result['distance']:.4f}")
#         print(result["text"])