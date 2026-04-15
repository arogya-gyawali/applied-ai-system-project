from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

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
        # TODO: Implement recommendation logic
        return self.songs[:k]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        # TODO: Implement explanation logic
        return "Explanation placeholder"

def load_songs(csv_path: str) -> List[Dict]:
    """
    Reads songs from a CSV file and returns them as a list of dictionaries.
    Numeric fields are cast to the correct types: int for tempo_bpm, float
    for all 0-1 scale features, and int for the song id.
    """
    import csv

    # Fields that should be stored as floats (0.0 – 1.0 scale)
    float_fields = {"energy", "valence", "danceability", "acousticness"}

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

    Scoring rules:
      +2.0  exact genre match
      +1.0  exact mood match
      +0-1  energy similarity  using 1 - abs(song_value - user_target)
      +0-1  valence similarity (if user supplied a target)
      +0-1  tempo similarity   (if user supplied a target, normalized /100)

    Returns a (score, reasons) tuple so every point can be explained.
    """
    score = 0.0
    reasons = []

    # --- Categorical matches ---
    if song["genre"] == user_prefs.get("genre", ""):
        score += 2.0
        reasons.append("genre match (+2.0)")

    if song["mood"] == user_prefs.get("mood", ""):
        score += 1.0
        reasons.append("mood match (+1.0)")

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

    return round(score, 2), reasons


def recommend_songs(user_prefs: Dict, songs: List[Dict], k: int = 5) -> List[Tuple[Dict, float, str]]:
    """
    Scores every song in the catalog against the user profile, ranks them
    from highest to lowest score, and returns the top k results.

    Each item in the returned list is a (song, score, explanation) tuple
    matching the format expected by src/main.py.

    Steps:
      1. Score each song using score_song()
      2. Collect results into a list of dictionaries
      3. Sort by score (highest first) using sorted()
      4. Return the top k entries
    """
    # Step 1 & 2 — score every song and store in a structured list
    results = []
    for song in songs:
        score, reasons = score_song(user_prefs, song)
        results.append({
            "song":        song,
            "score":       score,
            "explanation": " | ".join(reasons) if reasons else "no matching features",
        })

    # Step 3 — sort by score, highest first
    # sorted() is used here because it returns a NEW list and leaves
    # the original `results` list unchanged — safer and more predictable.
    ranked = sorted(results, key=lambda item: item["score"], reverse=True)

    # Step 4 — unpack back into (song, score, explanation) tuples for main.py
    return [(r["song"], r["score"], r["explanation"]) for r in ranked[:k]]
