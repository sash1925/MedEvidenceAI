# again modified


from fastapi import FastAPI, HTTPException

from app.llm.gemini import generate_response
from app.vector_store import search_evidence

app = FastAPI(
    title="MedEvidence AI",
    description="AI-powered clinical intelligence platform",
    version="0.1.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to MedEvidence AI",
        "status": "running"
    }


@app.get("/ask")
def ask_ai(question: str):
    answer = generate_response(question)

    return {
        "question": question,
        "answer": answer
    }


@app.get("/query")
def query_evidence(question: str):
    question = question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    evidence = search_evidence(question, top_k=5)

    # Provisional threshold; requires broader testing.
    MAX_DISTANCE = 0.65

    evidence = [
        item for item in evidence
        if item["distance"] <= MAX_DISTANCE
    ]

    if not evidence:
        raise HTTPException(
            status_code=404,
            detail=(
                "No sufficiently relevant medical evidence "
                "was found for this question."
            )
        )

    evidence_context = "\n\n".join(
        (
            f"Source: {item['metadata']['source']}\n"
            f"Page: {item['metadata']['page'] or 'N/A'}\n"
            f"Evidence: {item['text']}"
        )
        for item in evidence
    )

    prompt = f"""
You are MedEvidence AI, an evidence-grounded medical information assistant.

Answer the user's question using only the retrieved evidence.


Rules:
1. Answer the exact question asked before adding related background information.
2. Use only facts supported by the retrieved evidence.
3. Prioritize evidence that directly answers the question over indirectly related passages.
4. If the retrieved evidence does not directly answer the question, explicitly say that the available evidence is insufficient. Do not guess or fill gaps from general knowledge.
5. Do not diagnose the user or prescribe medication.
6. Explain the information in simple, clear language.
7. Do not invent source names, page numbers, URLs, or citations. The application attaches source metadata separately.
8. Remind users that this information is educational and does not replace advice from a qualified healthcare professional.

Retrieved evidence:
{evidence_context}

User question:
{question}

Provide a concise answer based on the retrieved evidence.
"""

    answer = generate_response(prompt)

    # Build citations from retrieved metadata, not model-generated text.
    sources = []
    seen_sources = set()

    for item in evidence:
        metadata = item["metadata"]
        page = metadata["page"] or None
        source_key = (metadata["source"], page)

        if source_key in seen_sources:
            continue

        seen_sources.add(source_key)

        sources.append({
            "source": metadata["source"],
            "title": metadata["title"],
            "organization": metadata["organization"],
            "source_url": metadata["source_url"],
            "document_type": metadata["document_type"],
            "page": page,
            "chunk_index": metadata["chunk_index"],
        })

    return {
        "question": question,
        "answer": answer,
        "sources": sources,
    }























# @app.get("/query")
# def query_evidence(question: str):
#     evidence = search_evidence(question, top_k=3)
#
#     # Provisional threshold for our current test dataset.
#     MAX_DISTANCE = 0.65
#
#     evidence = [
#         item for item in evidence
#         if item["distance"] <= MAX_DISTANCE
#     ]
#
#     if not evidence:
#         raise HTTPException(
#             status_code=404,
#             detail=(
#                 "No sufficiently relevant medical evidence "
#                 "was found for this question."
#             )
#         )
#
#     evidence_context = "\n\n".join(
#         (
#             f"Source: {item['metadata']['source']}\n"
#             f"Page: {item['metadata']['page'] or 'N/A'}\n"
#             f"Evidence: {item['text']}"
#         )
#         for item in evidence
#     )
#
#     prompt = f"""
# You are MedEvidence AI, an evidence-grounded medical information assistant.
#
# Answer the user's question using only the retrieved evidence.
#
# Rules:
# 1. Do not invent medical facts that are not supported by the evidence.
# 2. If the evidence is insufficient, clearly say so.
# 3. Do not diagnose the user or prescribe medication.
# 4. Explain the information in simple, clear language.
# 5. Cite the source filename and page number when available.
# 6. Remind users that this information is educational and does not replace
#    advice from a qualified healthcare professional.
#
# Retrieved evidence:
# {evidence_context}
#
# User question:
# {question}
#
# Provide a concise answer based on the retrieved evidence.
# """
#
#     answer = generate_response(prompt)
#
#     # Return each unique source-page pair once.
#     sources = []
#     seen_sources = set()
#
#     for item in evidence:
#         metadata = item["metadata"]
#         page = metadata["page"] or None
#         source_key = (metadata["source"], page)
#
#         if source_key in seen_sources:
#             continue
#
#         seen_sources.add(source_key)
#
#         sources.append({
#             "source": metadata["source"],
#             "page": page,
#             "chunk_index": metadata["chunk_index"],
#         })
#
#     return {
#         "question": question,
#         "answer": answer,
#         "sources": sources,
#     }
#
#
#
#
#
#
#
#




# @app.get("/query")
# def query_evidence(question: str):
#     evidence = search_evidence(question, top_k=3)
#
#     # Provisional threshold for our current test dataset.
#     MAX_DISTANCE = 0.65
#
#     evidence = [
#         item for item in evidence
#         if item["distance"] <= MAX_DISTANCE
#     ]
#
#     if not evidence:
#         raise HTTPException(
#             status_code=404,
#             detail= "No sufficiently relevant medical evidence was found for this question."
#         )
#
#     evidence_context = "\n\n".join(
#         [
#             (
#                 f"Source: {item['metadata']['source']}\n"
#                 f"Evidence: {item['text']}"
#             )
#             for item in evidence
#         ]
#     )
#
#     prompt = f"""
# You are MedEvidence AI, an evidence-grounded medical information assistant.
#
# Answer the user's question using only the evidence provided below.
#
# Rules:
# 1. Do not invent medical facts that are not supported by the evidence.
# 2. If the evidence is insufficient, clearly say so.
# 3. Do not diagnose the user or prescribe medication.
# 4. Explain the information in simple, clear language.
# 5. Mention the source filenames used.
# 6. Remind users that this information is educational and does not replace
#    advice from a qualified healthcare professional.
#
# Retrieved evidence:
# {evidence_context}
#
# User question:
# {question}
#
# Provide a concise answer based on the retrieved evidence.
# """
#
#     answer = generate_response(prompt)
#
#     return {
#         "question": question,
#         "answer": answer,
#         "sources": [
#             {
#                 "source": item["metadata"]["source"],
#                 "chunk_index": item["metadata"]["chunk_index"]
#             }
#             for item in evidence
#         ]
#     }
#
#
#



















# modified
# from fastapi import FastAPI
#
# from app.llm.gemini import generate_response
#
# app = FastAPI(
#     title="MedEvidence AI",
#     description="AI-powered clinical intelligence platform",
#     version="0.1.0"
# )
#
#
# @app.get("/")
# def home():
#     return {
#         "message": "Welcome to MedEvidence AI",
#         "status": "running"
#     }
#
#
# @app.get("/ask")
# def ask_ai(question: str):
#     answer = generate_response(question)
#
#     return {
#         "question": question,
#         "answer": answer
#     }
#


















# # first step
#
# from fastapi import FastAPI
#
# app = FastAPI(
#     title="MedEvidence AI",
#     description="AI-powered clinical intelligence platform",
#     version="0.1.0"
# )
#
#
# @app.get("/")
# def home():
#     return {
#         "message": "Welcome to MedEvidence AI",
#         "status": "running"
#     }