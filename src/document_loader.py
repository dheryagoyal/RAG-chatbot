import pymupdf

from src.config import (
    LESSON_PLANS_DIR,
    NOTES_DIR
)

from src.metadata_extractor import extract_metadata


def load_pdf(file_path, document_type):

    documents = []

    with pymupdf.open(file_path) as pdf:

        for page_number, page in enumerate(
            pdf,
            start=1
        ):

            text = page.get_text(
                sort=True
            ).strip()

            if not text:
                continue

            metadata = extract_metadata(
                file_path,
                document_type,
                page_number
            )

            documents.append({
                "text": text,
                "metadata": metadata
            })

    return documents


def load_documents():

    documents = []

    directories = [
        (LESSON_PLANS_DIR, "lesson_plan"),
        (NOTES_DIR, "notes")
    ]

    for directory, document_type in directories:

        directory.mkdir(
            parents=True,
            exist_ok=True
        )

        for file_path in sorted(
            directory.rglob("*")
        ):

            if not file_path.is_file():
                continue

            if file_path.suffix.lower() != ".pdf":
                continue

            print(f"Loading: {file_path.name}")

            documents.extend(
                load_pdf(
                    file_path,
                    document_type
                )
            )

    return documents