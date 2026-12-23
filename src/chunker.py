import hashlib

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)


def chunk_documents(
    documents,
    chunk_size=800,
    chunk_overlap=150
):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ]
    )

    chunks = []

    for document in documents:

        text_chunks = splitter.split_text(
            document["text"]
        )

        for index, text in enumerate(text_chunks):

            metadata = document["metadata"].copy()

            identifier = (
                f"{metadata['document_type']}:"
                f"{metadata['file_path']}:"
                f"{metadata['page']}:"
                f"{index}"
            )

            metadata["chunk_id"] = hashlib.sha256(
                identifier.encode("utf-8")
            ).hexdigest()

            metadata["chunk_index"] = index

            chunks.append({
                "text": text,
                "metadata": metadata
            })

    return chunks