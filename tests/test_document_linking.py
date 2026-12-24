import json
import numpy as np

from unittest.mock import Mock

from src import metadata_extractor
from src.document_loader import load_text
from src.retriever import Retriever
from src.vector_store import VectorStore


def test_manifest_linking(tmp_path, monkeypatch):

    manifest_path = tmp_path / "document_manifest.json"

    manifest = {
        "notes/chapter1.pdf": {
            "chapter_id": "SCI10_CH01",
            "class": 10,
            "subject": "Science"
        },
        "lesson_plans/chapter1.txt": {
            "chapter_id": "SCI10_CH01",
            "class": 10,
            "subject": "Science"
        }
    }

    manifest_path.write_text(
        json.dumps(manifest),
        encoding="utf-8"
    )

    monkeypatch.setattr(
        metadata_extractor,
        "DATA_DIR",
        tmp_path
    )

    monkeypatch.setattr(
        metadata_extractor,
        "DOCUMENT_MANIFEST_PATH",
        manifest_path
    )

    notes = metadata_extractor.extract_metadata(
        tmp_path / "notes" / "chapter1.pdf",
        "notes",
        1
    )

    plan = metadata_extractor.extract_metadata(
        tmp_path / "lesson_plans" / "chapter1.txt",
        "lesson_plan",
        None
    )

    assert notes["chapter_id"] == plan["chapter_id"]
    assert notes["chapter_id"] == "SCI10_CH01"
    assert notes["document_type"] == "notes"
    assert plan["document_type"] == "lesson_plan"


def test_text_loading(tmp_path):

    file_path = tmp_path / "lesson_plan.txt"

    file_path.write_text(
        "Learning objective: Understand acids.",
        encoding="utf-8"
    )

    documents = load_text(
        file_path,
        "lesson_plan"
    )

    assert len(documents) == 1

    assert "Understand acids" in documents[0]["text"]

    assert (
        documents[0]["metadata"]["document_type"]
        == "lesson_plan"
    )


def test_linked_retrieval():

    retriever = Retriever.__new__(Retriever)

    retriever.embedding_engine = Mock()

    retriever.embedding_engine.embed_query.return_value = (
        np.array([[1, 0, 0]], dtype=np.float32)
    )

    retriever.vector_store = VectorStore(dimension=3)

    documents = [
        {
            "text": "Chapter 1 textbook",
            "metadata": {
                "chapter_id": "SCI10_CH01",
                "document_type": "notes"
            }
        },
        {
            "text": "Chapter 1 lesson plan",
            "metadata": {
                "chapter_id": "SCI10_CH01",
                "document_type": "lesson_plan"
            }
        },
        {
            "text": "Chapter 2 lesson plan",
            "metadata": {
                "chapter_id": "SCI10_CH02",
                "document_type": "lesson_plan"
            }
        }
    ]

    embeddings = np.array(
        [
            [1, 0, 0],
            [0, 1, 0],
            [0, 0, 1]
        ],
        dtype=np.float32
    )

    retriever.vector_store.add_documents(
        embeddings,
        documents
    )

    results = retriever.retrieve_linked(
        "Teaching objectives",
        chapter_id="SCI10_CH01",
        document_type="lesson_plan"
    )

    assert len(results) == 1

    assert results[0]["text"] == "Chapter 1 lesson plan"