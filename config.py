import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Project directories
BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
POLICY_DIR = DATA_DIR / "policies"

VECTORSTORE_DIR = BASE_DIR / "vectorstore"

# Create directories automatically
POLICY_DIR.mkdir(parents=True, exist_ok=True)
VECTORSTORE_DIR.mkdir(parents=True, exist_ok=True)

# Ollama configuration
OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "qwen2.5:7b"
)

OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434"
)

# Embedding model
EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "sentence-transformers/all-MiniLM-L6-v2"
)

# Text splitting configuration
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 1000))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 200))

# Retrieval configuration
TOP_K = int(os.getenv("TOP_K", 5))

# Supported document types
SUPPORTED_FILE_TYPES = ["pdf"]