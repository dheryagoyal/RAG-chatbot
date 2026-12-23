import pymupdf

from src.document_loader import load_pdf
from src.metadata_extractor import extract_metadata
from src.chunker import chunk_documents


def test_metadata():

    metadata = extract_metadata(
        "sample.pdf",
        "notes",
        1
    )

    assert metadata["source"] == "sample.pdf"
    assert metadata["page"] == 1
    assert metadata["document_type"] == "notes"


def test_pdf_loading(tmp_path):

    file_path = tmp_path / "sample.pdf"

    with pymupdf.open() as pdf:

        page = pdf.new_page()

        page.insert_text(
            (72, 72),
            "Photosynthesis uses sunlight."
        )

        pdf.save(file_path)

    documents = load_pdf(file_path, "notes")

    assert len(documents) == 1
    assert "Photosynthesis" in documents[0]["text"]
    assert documents[0]["metadata"]["page"] == 1


def test_chunking():

    documents = [
        {
            "text": "Chemical reactions produce new substances. " * 100,
            "metadata": {
                "source": "sample.pdf",
                "file_path": "sample.pdf",
                "document_type": "notes",
                "page": 1
            }
        }
    ]

    chunks = chunk_documents(documents)

    assert len(chunks) > 1

    assert all(
        len(chunk["text"]) <= 800
        for chunk in chunks
    )

    assert all(
        "chunk_id" in chunk["metadata"]
        for chunk in chunks
    )

    assert len({
        chunk["metadata"]["chunk_id"]
        for chunk in chunks
    }) == len(chunks)