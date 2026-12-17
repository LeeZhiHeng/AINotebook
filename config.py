"""
Settings:
Swap AI model, change CHAT_MODEL (or set the environment variable).
To point at a different Ollama server (for cloud later),
set OLLAMA_URL.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).parent
DOCS_DIR = BASE_DIR / "docs"          # put your documents here
DB_DIR = BASE_DIR / "chroma_db"       # the search database is saved here

# Ollama settings
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
CHAT_MODEL = os.getenv("CHAT_MODEL", "llama3.2")
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")

# How documents are cut into pieces
CHUNK_SIZE = 1000      # characters per piece
CHUNK_OVERLAP = 200    # characters shared between neighbouring pieces

# How many pieces are sent to the AI model for each question
TOP_K = 4

# What the chatbot says when the documents do not contain the answer
NOT_FOUND_TEXT = "Not found in the documents."
