
import json
from pathlib import Path

from pypdf import PdfReader


PROJECT_DIR = Path(__file__).resolve().parent.parent
DOCUMENTS_DIR = PROJECT_DIR / "data" / "medical_documents"
SOURCES_FILE = PROJECT_DIR / "sources.json"


def load_source_metadata() -> dict:
    with SOURCES_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def load_documents() -> list[dict]:
    documents = []
    source_metadata = load_source_metadata()

    # Load text files
    for file_path in DOCUMENTS_DIR.glob("*.txt"):
        text = file_path.read_text(encoding="utf-8").strip()

        if not text:
            continue

        metadata = source_metadata.get(file_path.name, {})

        documents.append({
            "document_id": file_path.stem,
            "text": text,
            "source": file_path.name,
            "page": None,
            **metadata,
        })

    # Load PDF files, one page at a time
    for file_path in DOCUMENTS_DIR.glob("*.pdf"):
        reader = PdfReader(str(file_path))
        metadata = source_metadata.get(file_path.name, {})

        for page_number, pdf_page in enumerate(reader.pages, start=1):
            text = (pdf_page.extract_text() or "").strip()

            if not text:
                continue

            documents.append({
                "document_id": f"{file_path.stem}_page_{page_number}",
                "text": text,
                "source": file_path.name,
                "page": page_number,
                **metadata,
            })

    return documents


if __name__ == "__main__":
    documents = load_documents()

    print(f"Pages/documents loaded: {len(documents)}")

    print("\n--- Searching extracted text for transmission details ---")

    for document in documents:
        if document["source"] == "Malaria_FactSheet.pdf":
            for line in document["text"].splitlines():
                if "mosquito" in line.lower() or "spread" in line.lower():
                    print(line.strip())


    for document in documents:
        print(f"\nSource: {document['source']}")
        print(f"Title: {document.get('title')}")
        print(f"Organization: {document.get('organization')}")
        print(f"URL: {document.get('source_url')}")
        print(f"Page: {document['page']}")
        print(f"Characters: {len(document['text'])}")
        print(document["text"][:200])










# from pathlib import Path
#
# from pypdf import PdfReader
#
#
# DOCUMENTS_DIR = (
#     Path(__file__).resolve().parent.parent
#     / "data"
#     / "medical_documents"
# )
#
#
# def load_documents() -> list[dict]:
#     documents = []
#
#     # Load text files
#     for file_path in DOCUMENTS_DIR.glob("*.txt"):
#         text = file_path.read_text(encoding="utf-8").strip()
#
#         if not text:
#             continue
#
#         documents.append({
#             "document_id": file_path.stem,
#             "text": text,
#             "source": file_path.name,
#             "page": None,
#         })
#
#     # Load PDF files, one page at a time
#     for file_path in DOCUMENTS_DIR.glob("*.pdf"):
#         reader = PdfReader(str(file_path))
#
#         for page_number, pdf_page in enumerate(reader.pages, start=1):
#             text = (pdf_page.extract_text() or "").strip()
#
#             if not text:
#                 continue
#
#             documents.append({
#                 "document_id": f"{file_path.stem}_page_{page_number}",
#                 "text": text,
#                 "source": file_path.name,
#                 "page": page_number,
#             })
#
#     return documents
#
#
# if __name__ == "__main__":
#     documents = load_documents()
#
#     print(f"Pages/documents loaded: {len(documents)}")
#
#     for document in documents:
#         print(f"\nSource: {document['source']}")
#         print(f"Page: {document['page']}")
#         print(f"Characters: {len(document['text'])}")
#         print(document["text"][:200])
#






























# from pathlib import Path
#
# DOCUMENTS_DIR = (
#     Path(__file__).resolve().parent.parent
#     / "data"
#     / "medical_documents"
# )
#
#
# def load_documents() -> list[dict[str, str]]:
#     documents = []
#
#     for file_path in DOCUMENTS_DIR.glob("*.txt"):
#         text = file_path.read_text(encoding="utf-8").strip()
#
#         if not text:
#             continue
#
#         documents.append({
#             "document_id": file_path.stem,
#             "text": text,
#             "source": file_path.name,
#         })
#
#     return documents
#
#
# if __name__ == "__main__":
#     documents = load_documents()
#
#     print(f"Documents loaded: {len(documents)}")
#
#     for document in documents:
#         print(f"\nSource: {document['source']}")
#         print(f"Characters: {len(document['text'])}")
#         print(document["text"][:200])