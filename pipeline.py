"""Step 5: the document pipeline.

Load a file -> cut it into small pieces -> turn each piece into numbers
-> save in the search database.

Run from the terminal:
    python pipeline.py            # add everything in the docs/ folder
    python pipeline.py --reset    # empty the database first, then add
"""
import argparse
from pathlib import Path

from docx import Document
from pypdf import PdfReader

import config
import models
import store

SUPPORTED = {".pdf", ".docx", ".txt", ".md"}


def read_pages(path):
    """Return a list of (page_number, text). Page 0 means 'no page numbers'."""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        reader = PdfReader(str(path))
        return [(i, page.extract_text() or "") for i, page in enumerate(reader.pages, start=1)]
    if suffix == ".docx":
        document = Document(str(path))
        return [(0, "\n".join(p.text for p in document.paragraphs))]
    if suffix in (".txt", ".md"):
        return [(0, path.read_text(encoding="utf-8", errors="ignore"))]
    raise ValueError(f"Unsupported file type: {suffix}")


def split_text(text, size=config.CHUNK_SIZE, overlap=config.CHUNK_OVERLAP):
    """Cut text into pieces of about `size` characters that overlap a little."""
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")
    text = " ".join(text.split())  # tidy up spaces and line breaks
    pieces = []
    start = 0
    while start < len(text):
        piece = text[start : start + size].strip()
        if piece:
            pieces.append(piece)
        start += size - overlap
    return pieces


def ingest_file(path, display_name=None, notebook="default"):
    """Add one file to the notebook. Returns the number of pieces added."""
    name = display_name or Path(path).name
    store.delete_source(name, notebook)  # avoids duplicates if you add it twice

    chunks = []
    for page, text in read_pages(path):
        for n, piece in enumerate(split_text(text)):
            chunks.append(
                {"id": f"{name}-p{page}-c{n}", "text": piece, "source": name, "page": page}
            )
    if not chunks:
        return 0  # for example a scanned PDF with no readable text

    embeddings = []
    for i in range(0, len(chunks), 32):  # send 32 pieces at a time
        batch = chunks[i : i + 32]
        embeddings += models.embed_documents([c["text"] for c in batch])

    store.add_chunks(chunks, embeddings, notebook)
    return len(chunks)


def ingest_folder(folder=config.DOCS_DIR, notebook="default"):
    files = sorted(p for p in Path(folder).iterdir() if p.suffix.lower() in SUPPORTED)
    if not files:
        print(f"No documents found in {folder}. Add some PDF, DOCX, TXT or MD files.")
        return
    for path in files:
        count = ingest_file(path, notebook=notebook)
        note = "" if count else "  (no readable text found, is it a scanned PDF?)"
        print(f"{path.name}: {count} pieces{note}")
    print(f"Done. The notebook now holds {store.count(notebook)} pieces.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--reset", action="store_true", help="empty the database first")
    args = parser.parse_args()
    if args.reset:
        store.reset()
    ingest_folder()
