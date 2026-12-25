import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

OLLAMA_HOST = os.getenv(
    "OLLAMA_HOST",
    "http://localhost:11434"
)

OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "qwen2.5:3b"
)

DATA_DIR = BASE_DIR / "data"

LESSON_PLANS_DIR = DATA_DIR / "lesson_plans"
NOTES_DIR = DATA_DIR / "notes"

STORAGE_DIR = BASE_DIR / "storage"

FAISS_INDEX_PATH = STORAGE_DIR / "faiss_index"
METADATA_PATH = STORAGE_DIR / "metadata.json"
CHECKPOINT_DB_PATH = STORAGE_DIR / "checkpoints.db"
DOCUMENT_MANIFEST_PATH = DATA_DIR / "document_manifest.json"

MIN_SIMILARITY_SCORE = float(
    os.getenv("MIN_SIMILARITY_SCORE", "0.30")
)

MAX_CONTEXT_CHUNKS = 8

FALLBACK_RESPONSE = "I don't know."

SKILLS_DIR = BASE_DIR / "skills"

EDUCATIONAL_SKILL_DIR = (
    SKILLS_DIR / "educational_response"
)

TONE_SKILL_PATH = (
    EDUCATIONAL_SKILL_DIR / "SKILL.md"
)

TONE_RULES_PATH = (
    EDUCATIONAL_SKILL_DIR / "rules.json"
)