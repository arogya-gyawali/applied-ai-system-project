"""
Shared alignment helpers for retrieval and ranking.

Layers: exact → substring → shared tokens → curated genre pairs → mood clusters →
soft cross-cluster bridges. Retrieval adds numeric similarity plus synergy when both
genre and mood contribute positively.
"""

from __future__ import annotations

import re
from typing import Dict, FrozenSet, Optional, Tuple

_MOOD_CLUSTERS: Tuple[FrozenSet[str], ...] = (
    frozenset({"chill", "calm", "relaxed", "focused"}),
    frozenset({"happy", "hopeful", "energetic"}),
    frozenset({"intense", "energetic"}),
    frozenset({"sad", "emotional"}),
    frozenset({"romantic", "nostalgic"}),
    frozenset({"moody"}),
)

_MOOD_SOFT_BRIDGES: Tuple[Tuple[FrozenSet[str], float], ...] = (
    (frozenset({"sad", "moody"}), 0.62),
    (frozenset({"nostalgic", "chill", "calm"}), 0.52),
    (frozenset({"hopeful", "happy", "romantic"}), 0.52),
    (frozenset({"emotional", "romantic"}), 0.55),
)

_GENRE_RELATIONS: Tuple[Tuple[str, Tuple[str, ...]], ...] = (
    ("pop", ("indie pop", "indie", "hyperpop", "power pop")),
    ("indie pop", ("pop", "indie")),
    ("hip-hop", ("rap", "trap", "hip hop")),
    ("electronic", ("edm", "house", "techno", "synthwave")),
    ("rock", ("indie rock", "alt rock", "alternative")),
    ("jazz", ("bebop", "swing", "bossa")),
    ("classical", ("orchestral", "piano")),
    ("country", ("folk", "americana")),
    ("r&b", ("rnb", "soul")),
)

_CLUSTER_WEIGHT = 0.88

_TRIVIAL = frozenset({"a", "an", "the", "music", "song", "songs"})


def _normalize(s: str) -> str:
    return (s or "").strip().lower()


def _genre_tokens(text: str) -> FrozenSet[str]:
    cleaned = re.sub(r"[&/+]", " ", text.lower())
    parts = re.split(r"[^\w]+", cleaned)
    return frozenset(p for p in parts if len(p) > 1 and p not in _TRIVIAL)


def genre_alignment_weight(user_genre: Optional[str], song_genre: str) -> Tuple[float, str]:
    """
    Returns (weight 0..1, label): exact, overlap, tokens, related, or none.
    """
    if not user_genre or not str(user_genre).strip():
        return 0.0, ""

    u = _normalize(user_genre)
    s = _normalize(song_genre)
    if not u:
        return 0.0, ""

    if u == s:
        return 1.0, "exact"
    if u in s or s in u:
        return 0.82, "overlap"

    utoks = _genre_tokens(user_genre)
    stoks = _genre_tokens(song_genre)
    shared = utoks & stoks
    if shared:
        bump = min(0.14, 0.045 * len(shared))
        return round(min(0.78, 0.62 + bump), 3), "tokens"

    for anchor, needles in _GENRE_RELATIONS:
        if u != anchor:
            continue
        if any(n in s for n in needles):
            return 0.72, "related"

    for anchor, needles in _GENRE_RELATIONS:
        if u in needles and anchor in s:
            return 0.68, "related"

    return 0.0, ""


def mood_alignment_weight(user_mood: Optional[str], song_mood: str) -> Tuple[float, str]:
    """
    Returns (weight 0..1, label): exact, cluster, soft bridge, or none.
    """
    if not user_mood or not str(user_mood).strip():
        return 0.0, ""

    u = _normalize(user_mood)
    v = _normalize(song_mood)
    if not u:
        return 0.0, ""

    if u == v:
        return 1.0, "exact"

    for cluster in _MOOD_CLUSTERS:
        if u in cluster and v in cluster:
            return _CLUSTER_WEIGHT, "cluster"

    for bridge_set, weight in _MOOD_SOFT_BRIDGES:
        if u in bridge_set and v in bridge_set:
            return weight, "soft"

    return 0.0, ""


def retrieval_relevance_score(user_prefs: Dict, song: Dict) -> float:
    """
    Soft relevance score for ranking candidate pools (higher = better).
    Adds a synergy bump when both genre and mood contribute positively.
    """
    genre_w, _ = genre_alignment_weight(user_prefs.get("genre"), song["genre"])
    mood_w, _ = mood_alignment_weight(user_prefs.get("mood"), song["mood"])

    score = 0.0
    if user_prefs.get("genre"):
        score += 4.0 * genre_w
    if user_prefs.get("mood"):
        score += 3.0 * mood_w

    if user_prefs.get("genre") and user_prefs.get("mood"):
        if genre_w > 0 and mood_w > 0:
            score += 0.85 * genre_w * mood_w

    energy = user_prefs.get("energy")
    if energy is not None:
        score += 1.55 * max(0.0, 1.0 - abs(song["energy"] - energy))

    tempo = user_prefs.get("tempo_bpm")
    if tempo is not None:
        tempo_sim = max(0.0, 1.0 - abs(song["tempo_bpm"] - tempo) / 100.0)
        score += 1.15 * tempo_sim

    valence = user_prefs.get("valence")
    if valence is not None:
        score += 1.15 * max(0.0, 1.0 - abs(song["valence"] - valence))

    if energy is not None and energy >= 0.82:
        score += 0.35 * song["danceability"]
    if energy is not None and energy <= 0.42:
        score += 0.35 * song["acousticness"]

    return score
