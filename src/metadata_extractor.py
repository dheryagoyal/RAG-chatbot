from pathlib import Path


def extract_metadata(
    file_path,
    document_type,
    page_number
):

    path = Path(file_path)

    return {
        "source": path.name,
        "file_path": str(path),
        "document_type": document_type,
        "title": path.stem.replace(
            "_", " "
        ).replace("-", " "),
        "page": page_number
    }