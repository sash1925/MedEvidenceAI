from app.vector_store import search_evidence


TEST_CASES = [
    {
        "question": "What are the risk factors for hypertension?",
        "expected_source": "hypertension.txt",
    },
    {
        "question": "What causes malaria?",
        "expected_source": "Malaria_FactSheet.pdf",
    },
    {
        "question": "How is malaria transmitted?",
        "expected_source": "Malaria_FactSheet.pdf",
    },
    {
        "question": "What are the symptoms of malaria?",
        "expected_source": "Malaria_FactSheet.pdf",
    },
    {
        "question": "What is the treatment for diabetes?",
        "expected_source": None,
    },
]


def evaluate_retrieval():
    passed = 0

    for test in TEST_CASES:
        question = test["question"]
        expected_source = test["expected_source"]

        results = search_evidence(question, top_k=5)

        retrieved_sources = [
            result["metadata"]["source"]
            for result in results
        ]

        if expected_source is None:
            status = "MANUAL REVIEW"
        elif expected_source in retrieved_sources:
            status = "PASS"
            passed += 1
        else:
            status = "FAIL"

        print(f"\nQuestion: {question}")
        print(f"Expected source: {expected_source}")
        print(f"Retrieved sources: {retrieved_sources}")
        print(f"Status: {status}")

    print(f"\nSupported-question source matches: {passed}/4")


if __name__ == "__main__":
    evaluate_retrieval()