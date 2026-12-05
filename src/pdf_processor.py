import fitz

from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config import CHUNK_SIZE, CHUNK_OVERLAP


def extract_pdf_text(pdf_path):
    """
    Extract text from a PDF while preserving page numbers.

    Returns:
        List of LangChain Document objects.
    """

    pdf_path = Path(pdf_path)

    documents = []

    try:
        pdf = fitz.open(pdf_path)

        for page_index, page in enumerate(pdf):

            text = page.get_text("text")

            if not text.strip():
                continue

            document = Document(
                page_content=text,
                metadata={
                    "source": pdf_path.name,
                    "page": page_index + 1
                }
            )

            documents.append(document)

        pdf.close()

        return documents

    except Exception as error:

        raise RuntimeError(
            f"Unable to process PDF {pdf_path.name}: {error}"
        )


def split_documents(documents):
    """
    Split PDF pages into smaller chunks.

    Page metadata is preserved automatically.
    """

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ]
    )

    chunks = text_splitter.split_documents(documents)

    return chunks


def process_pdf(pdf_path):
    """
    Complete PDF processing pipeline.
    """

    documents = extract_pdf_text(pdf_path)

    chunks = split_documents(documents)

    return chunks