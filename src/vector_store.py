from pathlib import Path

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from config import (
    EMBEDDING_MODEL,
    VECTORSTORE_DIR
)


def get_embedding_model():
    """
    Load Sentence Transformer embedding model.
    """

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={
            "device": "cpu",
            "local_files_only": True
        },
        encode_kwargs={
            "normalize_embeddings": True
        }
    )

    return embeddings


def create_vector_store(documents):
    """
    Create FAISS vector database from documents.
    """

    if not documents:
        raise ValueError("No documents available for indexing.")

    embeddings = get_embedding_model()

    vector_store = FAISS.from_documents(
        documents=documents,
        embedding=embeddings
    )

    return vector_store


def save_vector_store(vector_store):
    """
    Save FAISS database to local storage.
    """

    vector_store.save_local(
        str(VECTORSTORE_DIR)
    )


def load_vector_store():
    """
    Load an existing FAISS database.
    """

    index_file = VECTORSTORE_DIR / "index.faiss"

    if not index_file.exists():
        return None

    embeddings = get_embedding_model()

    try:

        vector_store = FAISS.load_local(
            str(VECTORSTORE_DIR),
            embeddings,
            allow_dangerous_deserialization=True
        )

        return vector_store

    except Exception as error:

        raise RuntimeError(
            f"Could not load FAISS database: {error}"
        )


def build_vector_store_from_pdfs(pdf_files):
    """
    Process multiple PDF files and build
    one combined FAISS database.
    """

    from src.pdf_processor import process_pdf

    all_chunks = []

    for pdf_path in pdf_files:

        chunks = process_pdf(pdf_path)

        all_chunks.extend(chunks)

    if not all_chunks:
        raise ValueError(
            "No readable text found in uploaded PDFs."
        )

    vector_store = create_vector_store(all_chunks)

    save_vector_store(vector_store)

    return vector_store, all_chunks