import json

from pathlib import Path

from src.config import DATA_DIR, DOCUMENT_MANIFEST_PATH


def load_manifest():

    if not DOCUMENT_MANIFEST_PATH.exists():
        return {}

    with open(
        DOCUMENT_MANIFEST_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def extract_metadata(file_path, document_type, page_number):

    path = Path(file_path)

    metadata = {
        "source": path.name,
        "file_path": str(path),
        "document_type": document_type,
        "title": path.stem.replace("_", " ").replace("-", " "),
        "page": page_number
    }

    manifest = load_manifest()

    try:

        relative_path = (
            path.resolve()
            .relative_to(DATA_DIR.resolve())
            .as_posix()
        )

    except ValueError:

        return metadata

    document_information = manifest.get(
        relative_path,
        {}
    )

    metadata.update(document_information)

    return metadata