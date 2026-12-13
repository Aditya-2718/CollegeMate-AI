
from src.retriever import retrieve_documents
from src.llm import generate_answer


def ask_collegemate(question, college=None):

    print("\nSearching college documents...")

    retrieved_documents = retrieve_documents(
        query=question,
        top_k=3,
        college=college
    )

    # Handle questions with no relevant results
    if not retrieved_documents:
        return {
            "answer": (
                "I couldn't find sufficient information "
                "about this in the available college documents."
            ),
            "sources": []
        }

    print("Generating answer...")

    answer = generate_answer(
        question,
        retrieved_documents
    )

    # Prepare unique source references
    sources = []
    seen_sources = set()

    for document in retrieved_documents:

        metadata = document["metadata"]

        source_key = (
            metadata["college"],
            metadata["source"],
            metadata["page"]
        )

        if source_key in seen_sources:
            continue

        seen_sources.add(source_key)

        sources.append({
            "college": metadata["college"],
            "document": metadata["source"],
            "page": metadata["page"],
            "similarity": round(
                document["similarity"], 4
            )
        })

    return {
        "answer": answer,
        "sources": sources
    }


if __name__ == "__main__":

    print("=" * 50)
    print("          COLLEGEMATE AI")
    print("   Your College Information Assistant")
    print("=" * 50)

    question = input("\nAsk your question: ")

    result = ask_collegemate(question)

    print("\nCollegeMate AI Answer:\n")
    print(result["answer"])

    print("\nSources:")

    if not result["sources"]:
        print("No sources available.")

    for source in result["sources"]:
        print(
            f"- {source['document']} | "
            f"College: {source['college']} | "
            f"Page: {source['page']}"
        )
