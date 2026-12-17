"""Step 7: score the chatbot with your test questions.

1. Fill in test_questions.csv (see the README).
2. Run:  python evaluate.py
3. Open results.csv and fill the 'manual_check' column yourself (yes/no),
   because the automatic check below is only a rough guide.
"""
import csv
import time

import chat

QUESTIONS_FILE = "test_questions.csv"
RESULTS_FILE = "results.csv"


def run():
    with open(QUESTIONS_FILE, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    results = []
    for row in rows:
        start = time.time()
        result = chat.ask(row["question"])
        seconds = round(time.time() - start, 1)

        expected_file = (row.get("source_file") or "").strip()
        expected_page = (row.get("page") or "").strip()
        source_ok = any(
            p["source"] == expected_file and (not expected_page or str(p["page"]) == expected_page)
            for p in result["sources"]
        ) if expected_file else ""

        keywords = [k.strip().lower() for k in (row.get("expected_keywords") or "").split(";") if k.strip()]
        answer_lower = result["answer"].lower()
        keywords_ok = all(k in answer_lower for k in keywords) if keywords else ""

        results.append(
            {
                "question": row["question"],
                "expected_answer": row.get("expected_answer", ""),
                "answer": result["answer"],
                "right_source_found": source_ok,
                "keywords_in_answer": keywords_ok,
                "seconds": seconds,
                "manual_check": "",
            }
        )
        print(f"[{len(results)}/{len(rows)}] {seconds}s  source={source_ok}  keywords={keywords_ok}")

    with open(RESULTS_FILE, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)

    total = len(results)
    src = [r for r in results if r["right_source_found"] != ""]
    kw = [r for r in results if r["keywords_in_answer"] != ""]
    print("\n--- Summary ---")
    print(f"Questions: {total}")
    if src:
        print(f"Right source found: {sum(r['right_source_found'] is True for r in src)}/{len(src)}")
    if kw:
        print(f"Keywords in answer: {sum(r['keywords_in_answer'] is True for r in kw)}/{len(kw)}")
    print(f"Average time: {round(sum(r['seconds'] for r in results) / total, 1)}s")
    print(f"Details saved to {RESULTS_FILE}")


if __name__ == "__main__":
    run()
