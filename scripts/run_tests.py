"""Run the five fiche tests (T1 to T5) from data/tests.json and save results.csv.

Usage:
    python scripts/run_tests.py             uses ENABLE_WEB_FALLBACK from src/config.py
    python scripts/run_tests.py --no-web    corpus only: a question the documents cannot answer is refused
    python scripts/run_tests.py --web       web fallback on: such a question is answered from a web search
"""
import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import config
from src.config import ROOT
from src.pipeline import answer_question

PLACEHOLDER = "À compléter"


def main() -> None:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--web", dest="web", action="store_true", help="enable the web fallback")
    group.add_argument("--no-web", dest="web", action="store_false", help="corpus only")
    parser.set_defaults(web=config.ENABLE_WEB_FALLBACK)
    args = parser.parse_args()
    print(f"Web fallback: {'ON' if args.web else 'OFF'} | MIN_SCORE={config.MIN_SCORE} | TOP_K={config.TOP_K} | PLACE_FILTER={config.PLACE_FILTER}")

    tests = json.loads((ROOT / "data" / "tests.json").read_text(encoding="utf-8"))
    rows = []
    for t in tests:
        if t["question"].strip() == PLACEHOLDER:
            print(f"{t['id']}: question not written yet, skipped.")
            continue
        result = answer_question(t["question"], allow_web=args.web)
        retrieved = "; ".join(f"{c['source']} p{c['page']} ({c['score']:.3f})" for c in result["chunks"])
        cited = "; ".join(
            f"{s['source']} p{s['page']}" if "page" in s else f"{s['source']} ({s['url']})" for s in result["sources"]
        ) or "none"
        generated = f"{result['web_notice']} {result['answer']}".strip() if result["from_web"] else result["answer"]
        origin = "web" if result["from_web"] else ("refusal" if result["refused"] else "corpus")
        rows.append(
            {
                "id": t["id"],
                "type": t["type"],
                "question": t["question"],
                "expected": t["expected"],
                "generated": generated,
                "origin": origin,
                "reason": result["reason"] or "",
                "web_fallback": args.web,
                "top_score": result["top_score"],
                "place_filter": ", ".join(result["place_filter"]) if result["place_filter"] else "",
                "retrieved_chunks": retrieved,
                "cited_sources": cited,
            }
        )
        print(f"\n[{t['id']}] {t['question']}")
        print(f"  expected : {t['expected']}")
        print(f"  generated: {generated}")
        print(f"  origin   : {origin}" + (f" (reason: {result['reason']})" if result["reason"] else ""))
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