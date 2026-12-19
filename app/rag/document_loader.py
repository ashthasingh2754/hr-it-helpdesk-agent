
from pathlib import Path
from typing import List

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Policy document directories
POLICY_DIRECTORIES = [
    PROJECT_ROOT / "data" / "hr_policies",
    PROJECT_ROOT / "data" / "it_policies",
]


def load_policy_documents() -> List[Document]:
    """Load all Markdown policy documents."""

    documents = []

    for directory in POLICY_DIRECTORIES:
        if not directory.exists():
            continue

        for file_path in sorted(directory.glob("*.md")):
            content = file_path.read_text(encoding="utf-8").strip()

            if not content:
                continue

            documents.append(
                Document(
                    page_content=content,
                    metadata={
                        "source": file_path.name,
                        "file_path": str(file_path.relative_to(PROJECT_ROOT)),
                        "category": directory.name,
                    },
                )
            )

    if not documents:
        raise FileNotFoundError(
            "No policy documents found. "
            "Check the files inside data/hr_policies and data/it_policies."
        )

    return documents


def split_policy_documents(
    documents: List[Document],
    chunk_size: int = 700,
    chunk_overlap: int = 100,
) -> List[Document]:
    """Split policy documents into smaller searchable chunks."""

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n## ", "\n### ", "\n\n", "\n", " ", ""],
    )

    chunks = splitter.split_documents(documents)

    for index, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = index

    return chunks
