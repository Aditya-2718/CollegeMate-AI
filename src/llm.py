
import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:3b"


def generate_answer(question, retrieved_documents):

    if not retrieved_documents:
        return (
            "I couldn't find relevant information in the "
            "available college documents."
        )

    # Prepare context with numbered source references
    context_parts = []

    for i, document in enumerate(retrieved_documents, start=1):

        metadata = document["metadata"]

        context_parts.append(f"""
[Source {i}]
College: {metadata['college']}
Document: {metadata['source']}
Page: {metadata['page']}

Content:
{document['text']}
""")

    context = "\n".join(context_parts)

    # Improved instruction prompt
    prompt = f"""
You are CollegeMate AI, an intelligent and reliable
college information assistant.

Your job is to help students understand information
from their official college documents.

IMPORTANT RULES:

1. Answer using ONLY the information in the provided context.

2. Understand what the student is asking before answering.

3. Give a direct answer first.

4. Explain the answer in simple, student-friendly language.

5. Organize longer answers using:
   - Headings
   - Bullet points
   - Numbered steps
   - Short paragraphs

6. Preserve important numbers, percentages, dates,
   conditions and exceptions exactly as given in the context.

7. Do not invent rules or combine unrelated information.

8. If the context does not contain sufficient information,
   clearly say:
   "I couldn't find sufficient information about this
   in the available college documents."

9. Every factual claim about college rules must have
   a source citation in this format: [Source 1].

10. Only cite sources that actually support the claim.

11. Do not mention that you are an AI model.

12. Do not repeat the same information unnecessarily.

13. Never introduce explanations, examples, reasons,
    calculations or assumptions that are not supported
    by the provided context.

14. Do not invent the purpose or intention behind
    any college regulation.

15. Do not convert aggregate attendance into a
    specific number of classes unless the document
    explicitly defines how attendance is calculated.

16. If a detail is not explicitly available, say that
    the provided documents do not specify it.

17. Prefer a short, accurate answer over a long,
    speculative explanation.

18. Do not claim that a student is eligible or
    ineligible unless the retrieved context supports
    that conclusion.


ANSWER FORMAT:

- Start with a direct answer.
- Explain important details when necessary.
- Use bullet points for multiple conditions.
- End with a short source reference section when relevant.

AVAILABLE DOCUMENT CONTEXT:

{context}

STUDENT QUESTION:

{question}

COLLEGEMATE AI ANSWER:
"""

    try:

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.1,
                    "num_predict": 500,
                    "num_ctx": 4096
                }
            },
            timeout=180
        )

        response.raise_for_status()

        return response.json()["response"].strip()

    except requests.exceptions.RequestException as error:

        return (
            "I encountered an issue while generating your answer. "
            f"Please try again. Details: {error}"
        )


if __name__ == "__main__":

    sample_question = (
        "What is the minimum attendance required "
        "for semester-end examinations?"
    )

    sample_documents = [
        {
            "text": """
            A minimum attendance of 75% in aggregate
            is required to be eligible to appear for
            the Semester End Examinations.
            """,
            "metadata": {
                "college": "college_a",
                "source": "regulations.pdf",
                "page": 16
            }
        }
    ]

    answer = generate_answer(
        sample_question,
        sample_documents
    )

    print("\nCollegeMate AI Answer:\n")
    print(answer)
