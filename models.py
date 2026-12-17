"""The ONLY file that talks to Ollama.

Keeping it in one place means the model is easy to swap later
(for example for a low-cost online AI service).
"""
import ollama

import config

_client = ollama.Client(host=config.OLLAMA_URL)

SYSTEM_PROMPT = (
    "You answer questions using ONLY the context given to you. "
    "Do not use outside knowledge. "
    f'If the context does not contain the answer, reply exactly: "{config.NOT_FOUND_TEXT}" '
    "Otherwise give a short, clear answer."
)


def _embed(texts):
    response = _client.embed(model=config.EMBED_MODEL, input=texts)
    return response["embeddings"]


def embed_documents(texts):
    """Turn document pieces into lists of numbers (embeddings)."""
    # nomic-embed-text works best when the text starts with a short label.
    return _embed([f"search_document: {t}" for t in texts])


def embed_query(question):
    """Turn a question into a list of numbers (embedding)."""
    return _embed([f"search_query: {question}"])[0]


def answer(question, chunks):
    """Ask the chat model to answer using only the given document pieces."""
    context = "\n\n".join(
        f"[{i}] (file: {c['source']}, page: {c['page']})\n{c['text']}"
        for i, c in enumerate(chunks, start=1)
    )
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
    ]
    response = _client.chat(
        model=config.CHAT_MODEL,
        messages=messages,
        options={"temperature": 0},  # 0 = more consistent answers
    )
    return response["message"]["content"].strip()
