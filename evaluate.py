"""
Evaluation harness: pipeline smoke tests + optional parser regressions (--strict).

Usage:
  python3 evaluate.py
  python3 evaluate.py --strict
"""

from __future__ import annotations

import argparse
from typing import Callable, List, Tuple

from src.agent import run_pipeline
from src.parser import parse_query
from src.recommender import load_songs
from src.retriever import retrieve_candidates


def _contains_high_energy(results: List[Tuple[dict, float, str]], threshold: float = 0.75) -> bool:
    return any(song["energy"] >= threshold for song, _, _ in results)


def _contains_chill_signal(results: List[Tuple[dict, float, str]]) -> bool:
    return any(song["mood"] in {"chill", "calm", "focused", "relaxed"} for song, _, _ in results)


def _parser_checks() -> List[Tuple[str, Callable[[], bool]]]:
    def uplift() -> bool:
        p = parse_query("I want to uplift my life")
        return p.get("mood") == "hopeful" and p.get("valence", 0) >= 0.7

    def breakup() -> bool:
        p = parse_query("I just went through a break up")
        return p.get("mood") == "sad" and p.get("valence", 1) < 0.5

    def nostalgic() -> bool:
        p = parse_query("throwback nostalgic songs from childhood")
        return p.get("mood") == "nostalgic"

    return [
        ("parser uplift → hopeful", uplift),
        ("parser breakup → sad", breakup),
        ("parser nostalgic intent", nostalgic),
    ]


def evaluate(*, strict: bool = False) -> int:
    songs = load_songs("data/songs.csv")
    if not songs:
        print("Evaluation aborted: could not load songs.")
        return 2

    exit_code = 0

    print("\n=== Pipeline smoke tests ===")
    smoke = [
        ("chill songs", lambda: _contains_chill_signal(run_pipeline("chill songs", songs, k=3)[1])),
        ("workout music", lambda: _contains_high_energy(run_pipeline("workout music", songs, k=3)[1])),
        ("songs like Drake", lambda: len(run_pipeline("songs like Drake", songs, k=3)[1]) > 0),
        ("unknown input", lambda: len(run_pipeline("blorpy zigzag tunes", songs, k=3)[1]) > 0),
    ]
    for label, fn in smoke:
        ok = fn()
        status = "PASS" if ok else "FAIL"
        if not ok:
            exit_code = 1
        print(f"Query: {label} -> {status}")

    if strict:
        print("\n=== Parser regression checks ===")
        for label, fn in _parser_checks():
            ok = fn()
            status = "PASS" if ok else "FAIL"
            if not ok:
                exit_code = 1
            print(f"{label} -> {status}")

        print("\n=== Retrieval pool guardrail ===")
        p = parse_query("chill songs")
        pool = retrieve_candidates(p, songs, limit=12)
        # With ~100 songs, we expect a full shortlist unless data is tiny.
        if len(songs) >= 20 and len(pool) < min(12, len(songs)):
            print(f"WARN: candidate pool smaller than limit ({len(pool)} < {min(12, len(songs))})")
        if len(songs) >= 20 and len(pool) < 5:
            print("FAIL: candidate pool unexpectedly small")
            exit_code = 1
        else:
            print(f"PASS: retrieved {len(pool)} candidates for 'chill songs'")

    return exit_code


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()
    raise SystemExit(evaluate(strict=args.strict))
