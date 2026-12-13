
import numpy as np
import json
from pathlib import Path


VECTOR_DIR = Path("vectorstore")


def save_vector_store(embeddings, chunks):

    VECTOR_DIR.mkdir(parents=True, exist_ok=True)

    # Convert embeddings into a NumPy matrix
    vectors = np.array(embeddings, dtype=np.float32)

    # Save numerical vectors
    np.save(VECTOR_DIR / "vectors.npy", vectors)

    # Save original text and metadata
    with open(VECTOR_DIR / "metadata.json", "w", encoding="utf-8") as file:
        json.dump(chunks, file, ensure_ascii=False, indent=4)

    print("Vector store saved successfully!")
    print("Total vectors:", len(vectors))
    print("Vector dimensions:", vectors.shape[1])


def load_vector_store():

    vectors = np.load(VECTOR_DIR / "vectors.npy")

    with open(VECTOR_DIR / "metadata.json", "r", encoding="utf-8") as file:
        metadata = json.load(file)

    return vectors, metadata

