
def split_documents(documents, chunk_size=1000, overlap=200):

    chunks = []

    for document in documents:

        text = document["text"]
        metadata = document["metadata"]

        start = 0
        chunk_number = 1

        while start < len(text):

            end = min(start + chunk_size, len(text))

            # Avoid cutting a word in half
            if end < len(text):
                last_space = text.rfind(" ", start, end)

                if last_space > start:
                    end = last_space

            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append({
                    "text": chunk_text,
                    "metadata": {
                        **metadata,
                        "chunk_id": chunk_number
                    }
                })

                chunk_number += 1

            if end >= len(text):
                break

            start = max(start + 1, end - overlap)

    return chunks


if __name__ == "__main__":

    from document_loader import load_pdfs

    documents = load_pdfs("data/documents")

    chunks = split_documents(documents)

    print("Total pages:", len(documents))
    print("Total chunks:", len(chunks))

    for chunk in chunks[:3]:
        print("\nMetadata:", chunk["metadata"])
        print("Text:", chunk["text"][:200])
