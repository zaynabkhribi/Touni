"""Run the five fiche tests (T1 to T5) from data/tests.json and save results.csv.

Usage: python scripts/run_tests.py
"""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import ROOT
from src.pipeline import answer_question

PLACEHOLDER = "À compléter"


def main() -> None:
    tests = json.loads((ROOT / "data" / "tests.json").read_text(encoding="utf-8"))
    rows = []
    for t in tests:
        if t["question"].strip() == PLACEHOLDER:
            print(f"{t['id']}: question not written yet, skipped.")
            continue
        result = answer_question(t["question"])
        retrieved = "; ".join(f"{c['source']} p{c['page']} ({c['score']:.3f})" for c in result["chunks"])
        cited = "; ".join(f"{s['source']} p{s['page']}" for s in result["sources"]) or "none"
        rows.append(
            {
                "id": t["id"],
                "type": t["type"],
                "question": t["question"],
                "expected": t["expected"],
                "generated": result["answer"],
                "refused": result["refused"],
                "top_score": result["top_score"],
                "retrieved_chunks": retrieved,
                "cited_sources": cited,
            }
        )
        print(f"\n[{t['id']}] {t['question']}")
        print(f"  expected : {t['expected']}")
        print(f"  generated: {result['answer']}")
        print(f"  retrieved: {retrieved}")
        print(f"  cited    : {cited}")

    if rows:
        out = ROOT / "results.csv"
        with open(out, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print(f"\nSaved {len(rows)} results to {out.name}")


if __name__ == "__main__":
    main()