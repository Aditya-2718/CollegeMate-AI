
import requests
import numpy as np

from .vector_store import load_vector_store

OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "nomic-embed-text"

SIMILARITY_THRESHOLD = 0.65


def generate_query_embedding(query):

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "prompt": query
        },
        timeout=120
    )

    response.raise_for_status()

    return np.array(
        response.json()["embedding"],
        dtype=np.float32
    )


def retrieve_documents(
    query,
    top_k=3,
    college=None,
    similarity_threshold=SIMILARITY_THRESHOLD
):

    vectors, metadata = load_vector_store()

    query_vector = generate_query_embedding(query)

    # Calculate cosine similarity
    vector_norms = np.linalg.norm(vectors, axis=1)
    query_norm = np.linalg.norm(query_vector)

    if query_norm == 0:
        return []

    similarities = np.dot(vectors, query_vector) / (
        np.maximum(vector_norms, 1e-10) * query_norm
    )

    # Filter by college
    valid_indices = [
        i for i, item in enumerate(metadata)
        if college is None
        or item["metadata"]["college"] == college
    ]

    # Rank by similarity
    ranked_indices = sorted(
        valid_indices,
        key=lambda i: similarities[i],
        reverse=True
    )

    results = []
    seen_pages = set()

    for index in ranked_indices:

        score = float(similarities[index])

        # Ignore weak matches
        if score < similarity_threshold:
            continue

        item = metadata[index]
        item_metadata = item["metadata"]

        # Avoid duplicate pages
        page_key = (
            item_metadata["college"],
            item_metadata["source"],
            item_metadata["page"]
        )

        if page_key in seen_pages:
            continue

        seen_pages.add(page_key)

        results.append({
            "text": item["text"],
            "metadata": item_metadata,
            "similarity": score
        })

        if len(results) >= top_k:
            break

    return results


if __name__ == "__main__":

    question = input("\nAsk CollegeMate AI: ")

    results = retrieve_documents(question)

    print("\nRelevant documents found:\n")

    if not results:
        print("No sufficiently relevant documents found.")

    for i, result in enumerate(results, start=1):

        print(f"\n--- Result {i} ---")
        print("Similarity:", round(result["similarity"], 4))
        print("Source:", result["metadata"]["source"])
        print("College:", result["metadata"]["college"])
        print("Page:", result["metadata"]["page"])
        print("Content:", result["text"][:500])
