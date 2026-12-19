from pathlib import Path

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

from app.rag.document_loader import (
    load_policy_documents,
    split_policy_documents,
)


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHROMA_DIRECTORY = PROJECT_ROOT / "chroma_db"

# Vector database collection
COLLECTION_NAME = "hr_it_policies"

# Lightweight local embedding model
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def get_embeddings():
    """Load the local sentence-transformer embedding model."""

    return HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )


def build_vector_store():
    """Load policy documents, split them, and store their embeddings."""

    print("Loading policy documents...")

    documents = load_policy_documents()
    chunks = split_policy_documents(documents)

    print(f"Loaded {len(documents)} policy documents.")
    print(f"Created {len(chunks)} searchable chunks.")

    print("Generating embeddings and creating vector database...")

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=get_embeddings(),
        collection_name=COLLECTION_NAME,
        persist_directory=str(CHROMA_DIRECTORY),
    )

    print("Vector database created successfully!")

    return vector_store


def get_vector_store():
    """Load an existing vector database."""

    if not CHROMA_DIRECTORY.exists():
        raise FileNotFoundError(
            "Vector database not found. Run build_vector_store() first."
        )

    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=get_embeddings(),
        persist_directory=str(CHROMA_DIRECTORY),
    )





def search_policies(question: str, k: int = 3, threshold: float = 0.49):
    vector_store = get_vector_store()

    # Try the original question first.
    query_variants = [question]

    # Add a useful alternative for VPN-related questions.
    if "vpn" in question.lower():
        query_variants.append("company VPN")

    best_results = {}

    for query in query_variants:
        results = vector_store.similarity_search_with_score(
            query=query,
            k=k,
        )

        for document, distance in results:
            relevance = 1 / (1 + max(distance, 0))

            document_key = (
                document.metadata.get("source"),
                document.metadata.get("chunk_id"),
            )

            if (
                document_key not in best_results
                or distance < best_results[document_key][1]
            ):
                best_results[document_key] = (document, distance)

    # Keep only sufficiently relevant results.
    relevant_documents = [
        (document, distance)
        for document, distance in best_results.values()
        if 1 / (1 + max(distance, 0)) >= threshold
    ]

    relevant_documents.sort(key=lambda item: item[1])

    return [
        document
        for document, distance in relevant_documents[:k]
    ]

