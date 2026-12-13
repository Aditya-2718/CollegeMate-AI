
from pathlib import Path
import pymupdf


def load_pdfs(folder_path):
    documents = []

    folder = Path(folder_path)

    for pdf_path in folder.rglob("*.pdf"):

        try:
            pdf = pymupdf.open(pdf_path)

            for page_number, page in enumerate(pdf, start=1):

                text = page.get_text("text").strip()

                if not text:
                    continue

                documents.append({
                    "text": text,
                    "metadata": {
                        "source": pdf_path.name,
                        "college": pdf_path.parent.name,
                        "page": page_number
                    }
                })

            pdf.close()

        except Exception as error:
            print(f"Error reading {pdf_path}: {error}")

    return documents


if __name__ == "__main__":

    data = load_pdfs("data/documents")

    print("Total pages extracted:", len(data))

    for document in data[:3]:
        print("\nSource:", document["metadata"]["source"])
        print("College:", document["metadata"]["college"])
        print("Page:", document["metadata"]["page"])
        print("Text preview:", document["text"][:300])
