from typing import List, Dict, Tuple
from dataclasses import dataclass

from src.matching import genre_alignment_weight, mood_alignment_weight


@dataclass
class Song:
    """
    Represents a song and its attributes.
    Required by tests/test_recommender.py
    """
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: float
    valence: float
    danceability: float
    acousticness: float

@dataclass
class UserProfile:
    """
    Represents a user's taste preferences.
    Required by tests/test_recommender.py
    """
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool

class Recommender:
    """
    OOP implementation of the recommendation logic.
    Required by tests/test_recommender.py
    """
    def __init__(self, songs: List[Song]):
        self.songs = songs

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        scored = sorted(
            self.songs,
            key=lambda song: self._score_song_obj(user, song),
            reverse=True,
        )
        return scored[:k]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        reasons = []
        gw, _ = genre_alignment_weight(user.favorite_genre, song.genre)
        if gw >= 1.0:
            reasons.append("genre matches your favorite")
        elif gw >= 0.58:
            reasons.append("genre is aligned with your favorite")
        mw, _ = mood_alignment_weight(user.favorite_mood, song.mood)
        if mw >= 1.0:
            reasons.append("mood matches your preference")
        elif mw >= 0.48:
            reasons.append("mood is compatible (cluster or soft bridge)")
        reasons.append(f"energy distance={abs(song.energy - user.target_energy):.2f}")
        acoustic_msg = (
            "acoustic profile aligns"
            if (user.likes_acoustic and song.acousticness >= 0.5)
            or (not user.likes_acoustic and song.acousticness < 0.5)
            else "acoustic profile differs"
        )
        reasons.append(acoustic_msg)
        return "; ".join(reasons)

    def _score_song_obj(self, user: UserProfile, song: Song) -> float:
        prefs = {
            "genre": user.favorite_genre,
            "mood": user.favorite_mood,
            "energy": user.target_energy,
        }
        song_dict = {
            "genre": song.genre,
            "mood": song.mood,
            "energy": song.energy,
            "tempo_bpm": song.tempo_bpm,
            "valence": song.valence,
            "danceability": song.danceability,
            "acousticness": song.acousticness,
        }
        base, _ = score_song(prefs, song_dict)
        if user.likes_acoustic:
            base += song.acousticness * 0.2
        else:
            base += (1 - song.acousticness) * 0.2
        return base

def load_songs(csv_path: str) -> List[Dict]:
    """
    Reads songs from a CSV file and returns them as a list of dictionaries.
    Numeric fields are cast to the correct types: int for tempo_bpm, float
    for all 0-1 scale features, and int for the song id.
    """
    import csv

    try:
        songs = []
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                song = {
                    "id":           int(row["id"]),
                    "title":        row["title"],
                    "artist":       row["artist"],
                    "genre":        row["genre"],
                    "mood":         row["mood"],
                    "energy":       float(row["energy"]),
                    "tempo_bpm":    int(row["tempo_bpm"]),
                    "valence":      float(row["valence"]),
                    "danceability": float(row["danceability"]),
                    "acousticness": float(row["acousticness"]),
                }
                songs.append(song)
        return songs

    except FileNotFoundError:
        print(f"Error: could not find the file '{csv_path}'. Check the path and try again.")
        return []

def score_song(user_prefs: Dict, song: Dict) -> Tuple[float, List[str]]:
    """
    Scores a single song against the user's taste profile.

    Uses fuzzy genre overlap (e.g. pop vs indie pop), mood clusters, numerical
    similarity, and small intent bonuses for workout vs study vibes.

    Returns a (score, reasons) tuple so every point can be explained.
    """
    score = 0.0
    reasons = []

    ug = user_prefs.get("genre")
    if ug:
        gw, _ = genre_alignment_weight(str(ug), song["genre"])
        if gw >= 1.0:
            score += 2.0
            reasons.append("genre match (+2.0)")
        elif gw >= 0.78:
            score += 1.65
            reasons.append("genre alignment (+1.65)")
        elif gw >= 0.65:
            score += 1.45
            reasons.append("genre alignment (+1.45)")
        elif gw >= 0.58:
            score += 1.28
            reasons.append("genre alignment (+1.28)")

    um = user_prefs.get("mood")
    if um:
        mw, _ = mood_alignment_weight(str(um), song["mood"])
        if mw >= 1.0:
            score += 1.0
            reasons.append("mood match (+1.0)")
        elif mw >= 0.8:
            score += 0.85
            reasons.append("mood alignment (+0.85)")
        elif mw >= 0.48:
            pts = round(0.35 + mw * 0.42, 2)
            score += pts
            reasons.append(f"mood soft alignment (+{pts})")

    # --- Numerical similarity ---
    if "energy" in user_prefs:
        sim = round(1 - abs(song["energy"] - user_prefs["energy"]), 2)
        score += sim
        reasons.append(f"energy similarity (+{sim})")

    if "valence" in user_prefs:
        sim = round(1 - abs(song["valence"] - user_prefs["valence"]), 2)
        score += sim
        reasons.append(f"valence similarity (+{sim})")

    if "tempo_bpm" in user_prefs:
        sim = round(1 - abs(song["tempo_bpm"] - user_prefs["tempo_bpm"]) / 100, 2)
        sim = max(0.0, sim)   # clamp — never go negative
        score += sim
        reasons.append(f"tempo similarity (+{sim})")

    energy_target = user_prefs.get("energy")
    if energy_target is not None and energy_target >= 0.82:
        bonus = round(0.15 * song["danceability"], 2)
        if bonus > 0:
            score += bonus
            reasons.append(f"danceability fit (+{bonus})")

    if energy_target is not None and energy_target <= 0.42:
        bonus = round(0.15 * song["acousticness"], 2)
        if bonus > 0:
            score += bonus
            reasons.append(f"acoustic fit (+{bonus})")

    return round(score, 2), reasons


def approx_max_score_for_prefs(user_prefs: Dict) -> float:
    """
    Optimistic upper bound on raw score given which preference keys are active,
    used only to normalize confidence into [0, 1].
    """
    m = 0.0
    if user_prefs.get("genre"):
        m += 2.0
    if user_prefs.get("mood"):
        m += 1.0
    if "energy" in user_prefs:
        m += 1.0
    if "valence" in user_prefs:
        m += 1.0
    if "tempo_bpm" in user_prefs:
        m += 1.0
    et = user_prefs.get("energy")
    if et is not None and (et >= 0.82 or et <= 0.42):
        m += 0.15
    return m if m > 1e-6 else 1.0


def recommendation_confidence(raw_score: float, user_prefs: Dict) -> float:
    """
    Relative confidence: raw score vs approximate maximum achievable for this prefs shape.
    Not a statistical likelihood — a transparency hook for UI / rubric 'confidence scoring'.
    """
    cap = approx_max_score_for_prefs(user_prefs)
    return round(min(1.0, max(0.0, raw_score / cap)), 3)


def _diversify_ranked_rows(rows: List[Dict], k: int, max_per_artist: int = 2) -> List[Dict]:
    """Prefer variety across artists without starving short catalogs."""
    picked: List[Dict] = []
    counts: Dict[str, int] = {}
    for row in rows:
        artist = row["song"]["artist"]
        if counts.get(artist, 0) >= max_per_artist:
            continue
        picked.append(row)
        counts[artist] = counts.get(artist, 0) + 1
        if len(picked) >= k:
            break

    seen_ids = {row["song"]["id"] for row in picked}
    if len(picked) < k:
        for row in rows:
            if row["song"]["id"] in seen_ids:
                continue
            picked.append(row)
            seen_ids.add(row["song"]["id"])
            if len(picked) >= k:
                break

    return picked[:k]


def recommend_songs(user_prefs: Dict, songs: List[Dict], k: int = 5) -> List[Tuple[Dict, float, str]]:
    """
    Scores each song in the provided candidate list (typically from retrieval),
    ranks by score, optionally diversifies by artist, and returns top k results.

    Each item in the returned list is a (song, score, explanation) tuple
    matching the format expected by src/main.py.

    Steps:
      1. Score each song using score_song()
      2. Collect results into a list of dictionaries
      3. Sort by score (highest first) using sorted()
      4. Diversify so one artist cannot dominate when k is larger
      5. Return the top k entries
    """
    results = []
    for song in songs:
        score, reasons = score_song(user_prefs, song)
        results.append({
            "song":        song,
            "score":       score,
            "explanation": " | ".join(reasons) if reasons else "no matching features",
        })

    ranked = sorted(results, key=lambda item: item["score"], reverse=True)
    diverse = _diversify_ranked_rows(ranked, k=k, max_per_artist=2)

    return [(r["song"], r["score"], r["explanation"]) for r in diverse]
