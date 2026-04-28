from typing import Dict, List

from src.matching import retrieval_relevance_score


def retrieve_candidates(user_prefs: Dict, songs: List[Dict], limit: int = 12) -> List[Dict]:
    """
    Retrieval step for RAG pipeline.

    Ranks the full catalog by a soft relevance score (genre overlap, mood clusters,
    numeric proximity, light danceability/acoustic cues) instead of strict boolean
    filters — avoids dropping strong matches like 'indie pop' when the user asks for 'pop'.
    """
    if not songs:
        return []

    safe_limit = max(1, min(int(limit), len(songs)))
    ranked = sorted(
        songs,
        key=lambda song: retrieval_relevance_score(user_prefs, song),
        reverse=True,
    )
    return ranked[:safe_limit]
