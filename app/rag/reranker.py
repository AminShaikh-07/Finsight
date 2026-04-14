# app/rag/reranker.py

def rerank_documents(question, docs):
    """
    Simple semantic reranking placeholder.
    Replace later with cross-encoder.
    """

    # naive scoring
    scored = []

    for doc in docs:
        score = doc.page_content.lower().count(
            question.lower().split()[0]
        )
        scored.append((score, doc))

    scored.sort(key=lambda x: x[0], reverse=True)

    return [doc for _, doc in scored]