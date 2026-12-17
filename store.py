"""The search database (Chroma). Each notebook is its own collection,
so later each user can have a private notebook."""
import chromadb

import config

_client = chromadb.PersistentClient(path=str(config.DB_DIR))


def _name(notebook):
    return f"notebook_{notebook}"


def get_collection(notebook="default"):
    return _client.get_or_create_collection(
        name=_name(notebook), metadata={"hnsw:space": "cosine"}
    )


def count(notebook="default"):
    return get_collection(notebook).count()


def reset(notebook="default"):
    """Delete everything in a notebook."""
    try:
        _client.delete_collection(_name(notebook))
    except Exception:
        pass  # it did not exist yet


def delete_source(source, notebook="default"):
    """Remove all pieces that came from one file."""
    get_collection(notebook).delete(where={"source": source})


def add_chunks(chunks, embeddings, notebook="default"):
    get_collection(notebook).upsert(
        ids=[c["id"] for c in chunks],
        documents=[c["text"] for c in chunks],
        embeddings=embeddings,
        metadatas=[{"source": c["source"], "page": c["page"]} for c in chunks],
    )


def search(query_embedding, k=config.TOP_K, notebook="default"):
    """Return the k pieces closest in meaning to the question."""
    collection = get_collection(notebook)
    total = collection.count()
    if total == 0:
        return []
    result = collection.query(
        query_embeddings=[query_embedding], n_results=min(k, total)
    )
    pieces = []
    for text, meta, distance in zip(
        result["documents"][0], result["metadatas"][0], result["distances"][0]
    ):
        pieces.append(
            {
                "text": text,
                "source": meta["source"],
                "page": meta["page"],
                "distance": distance,
            }
        )
    return pieces
