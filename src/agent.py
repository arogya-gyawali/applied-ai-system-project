from typing import Dict, List, Tuple

from src.explainer import format_explanation
from src.parser import parse_query
from src.recommender import recommend_songs
from src.retriever import retrieve_candidates


def run_pipeline(query: str, songs: List[Dict], k: int = 5) -> Tuple[Dict, List[Tuple[Dict, float, str]]]:
    """
    Lightweight agentic pipeline with observable step-by-step logs.
    """
    print("[STEP 1] Parsing query...")
    prefs = parse_query(query)

    print("[STEP 2] Retrieving songs...")
    candidates = retrieve_candidates(prefs, songs, limit=max(10, k * 2))
    print(f"[INFO] Retrieved {len(candidates)} candidates out of {len(songs)} songs.")

    print("[STEP 3] Scoring songs...")
    ranked = recommend_songs(prefs, candidates, k=k)

    print("[STEP 4] Generating explanation...")
    enriched = []
    for song, score, explanation in ranked:
        reasons = explanation.split(" | ") if explanation else []
        enriched.append((song, score, format_explanation(song, reasons, prefs)))

    return prefs, enriched
