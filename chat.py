"""Step 6: ask questions.

Run from the terminal:
    python chat.py
"""
import config
import models
import store


def ask(question, k=config.TOP_K, notebook="default"):
    """Find the best pieces, then ask the AI model to answer from them only.

    Returns {"answer": text, "sources": list of pieces used}.
    """
    query_embedding = models.embed_query(question)
    pieces = store.search(query_embedding, k, notebook)
    if not pieces:
        return {"answer": "The notebook is empty. Add documents first.", "sources": []}
    return {"answer": models.answer(question, pieces), "sources": pieces}


def format_source(piece):
    page = f", page {piece['page']}" if piece["page"] else ""
    return f"{piece['source']}{page}"


if __name__ == "__main__":
    print("AI Chatbot Notebook. Press Enter on an empty line to quit.")
    while True:
        question = input("\nQuestion: ").strip()
        if not question:
            break
        try:
            result = ask(question)
        except Exception as error:
            print(f"Something went wrong: {error}")
            print("Is Ollama running? Try 'ollama list' in another terminal.")
            continue
        print(f"\nAnswer: {result['answer']}")
        print("Sources:")
        for piece in result["sources"]:
            print(f"  - {format_source(piece)}")
