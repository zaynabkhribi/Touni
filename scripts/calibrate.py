"""Help choose MIN_SCORE: print the best similarity score for questions the corpus can answer
and for questions it cannot. Edit data/calibration.json first.

Usage: python scripts/calibrate.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import ROOT
from src.retriever import retrieve


def best_score(question: str) -> float:
    chunks = retrieve(question, k=1)
    return chunks[0]["score"] if chunks else 0.0


def main() -> None:
    data = json.loads((ROOT / "data" / "calibration.json").read_text(encoding="utf-8"))
    scores = {}
    for group in ("in_corpus", "out_of_corpus"):
        print(f"\n{group}")
        scores[group] = []
        for q in data[group]:
            s = best_score(q)
            scores[group].append(s)
            print(f"  {s:.3f}  {q}")

    low_in = min(scores["in_corpus"])
    high_out = max(scores["out_of_corpus"])
    print(f"\nLowest score among answerable questions: {low_in:.3f}")
    print(f"Highest score among unanswerable questions: {high_out:.3f}")
    if low_in > high_out:
        print(f"Suggested MIN_SCORE (middle of the gap): {(low_in + high_out) / 2:.3f}")
    else:
        print("The two groups overlap. Pick a value just below the lowest answerable score and rely on the LLM guard for the rest.")


if __name__ == "__main__":
    main()
