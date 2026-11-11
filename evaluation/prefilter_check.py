"""Check that the two quick pre-filter tests never skip a pair that would reach the 75% threshold.

Run from the repository root (takes about two minutes):
    python evaluation/prefilter_check.py

It generates 10 base texts, each in six versions (unchanged and 5%, 10%, 20%, 30% and 50% edited),
compares all 1,770 pairs of these 60 texts with the full algorithm, and counts how many pairs the
pre-filter skips and whether any skipped pair would have scored 75% or more.
"""
import itertools
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

from conftest import edit_text, make_text                      # noqa: E402  (test helpers that generate text)
from near_duplicate_text import (SIMILARITY_THRESHOLD, _could_reach_threshold,  # noqa: E402
                                 _shingles, calculate_similarity)

EDIT_LEVELS = [0.0, 0.05, 0.10, 0.20, 0.30, 0.50]


def main():
    texts = []
    for s in range(10):
        base = make_text(250, seed=s)
        for j, fraction in enumerate(EDIT_LEVELS):
            texts.append(base if fraction == 0 else edit_text(base, fraction, seed=1000 + s * 10 + j))
    shingles = [_shingles(t) for t in texts]
    pairs = list(itertools.combinations(range(len(texts)), 2))

    reaching = skipped = wrongly_skipped = 0
    for a, b in pairs:
        kept = _could_reach_threshold(texts[a], texts[b], shingles[a], shingles[b], SIMILARITY_THRESHOLD)
        similar = calculate_similarity(texts[a], texts[b]) >= SIMILARITY_THRESHOLD
        reaching += similar
        skipped += not kept
        wrongly_skipped += similar and not kept

    print(f"{len(texts)} texts, {len(pairs)} pairs")
    print(f"pairs scoring {SIMILARITY_THRESHOLD:.0%} or more: {reaching}")
    print(f"pairs skipped by the pre-filter: {skipped}")
    print(f"skipped pairs that would have scored {SIMILARITY_THRESHOLD:.0%} or more: {wrongly_skipped}")


if __name__ == "__main__":
    main()
