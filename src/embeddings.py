
import requests

from src.text_splitter import split_documents
from src.document_loader import load_pdfs
from src.vector_store import save_vector_store


OLLAMA_URL = "http://localhost:11434/api/embeddings"
MODEL_NAME = "nomic-embed-text"


def generate_embedding(text):

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": text
            },
            timeout=120
        )

        response.raise_for_status()

        return response.json()["embedding"]

    except requests.exceptions.RequestException as error:
        print("Embedding error:", error)
        return None


if __name__ == "__main__":

    # Step 1: Load PDF documents
    documents = load_pdfs("data/documents")

    # Step 2: Split documents into chunks
    chunks = split_documents(documents)

    print("Total chunks:", len(chunks))

    # Step 3: Generate embeddings
    embeddings = []

    for index, chunk in enumerate(chunks):

        vector = generate_embedding(chunk["text"])

        if vector is None:
            raise RuntimeError(
                f"Embedding failed for chunk {index + 1}"
            )

        embeddings.append(vector)

        if (index + 1) % 10 == 0:
            print(f"Processed {index + 1}/{len(chunks)} chunks")

    # Step 4: Save everything
    save_vector_store(embeddings, chunks)

    print("Embedding and storage completed!")
