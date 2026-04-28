"""
Natural-language → structured prefs for retrieval/scoring.

Entry point: `parse_query`. This is intentionally lightweight (keywords + regex).
For richer emotion understanding, swap in an LLM classifier or embedding similarity
(see module docstring on `parse_query`).
"""

import re
from typing import Dict, Optional


GENRE_KEYWORDS = {
    "pop": ["pop"],
    "lofi": ["lofi", "lo-fi"],
    "rock": ["rock"],
    "hip-hop": ["hip-hop", "hip hop", "rap", "drake"],
    "jazz": ["jazz"],
    "classical": ["classical", "orchestral", "piano"],
    "electronic": ["electronic", "edm"],
    "ambient": ["ambient"],
}

# Keys align with moods used in `data/songs.csv` where possible so retrieval matches songs.
MOOD_KEYWORDS = {
    "chill": [
        "chill",
        "chilled",
        "chillout",
        "laid-back",
        "laid back",
        "downtempo",
        "lowkey",
        "low key",
        "easy",
    ],
    "calm": [
        "calm",
        "peaceful",
        "peace",
        "serene",
        "zen",
        "meditate",
        "meditation",
        "mindful",
        "mindfulness",
        "spa",
        "soft",
    ],
    "relaxed": [
        "relaxed",
        "relax",
        "relaxing",
        "unwind",
        "lounge",
        "lazy sunday",
        "easy listening",
        "wind down",
    ],
    "focused": [
        "focused",
        "focus",
        "studying",
        "study",
        "homework",
        "deep work",
        "concentration",
        "productive",
        "productivity",
        "coding",
        "pomodoro",
        "grind",
        "exam",
    ],
    "happy": [
        "happy",
        "happier",
        "joy",
        "joyful",
        "cheerful",
        "smile",
        "upbeat",
        "fun",
        "celebrate",
        "party",
        "dance floor",
        "feel good",
    ],
    "hopeful": [
        "hopeful",
        "hopefully",
        "uplift",
        "uplifting",
        "inspire",
        "inspired",
        "inspiration",
        "motivate",
        "motivation",
        "motivational",
        "cheer me up",
        "cheer up",
        "cheering up",
        "pick me up",
        "feel better",
        "positive",
        "brighter",
        "empower",
        "empowering",
        "better life",
        "good vibes",
        "sunshine",
        "new beginnings",
    ],
    "sad": [
        "sad",
        "depressed",
        "depressing",
        "melanchol",
        "sorrow",
        "grief",
        "grieving",
        "crying",
        "cry",
        "tears",
        "tearful",
        "lonely",
        "alone",
        "empty",
        "hurt",
        "hurting",
        "break up",
        "breakup",
        "broke up",
        "heartbreak",
        "heart break",
        "dumped",
        "divorce",
        "miss them",
        "miss him",
        "miss her",
    ],
    "intense": [
        "intense",
        "aggressive",
        "hard-hitting",
        "in your face",
        "heavy",
        "adrenaline",
    ],
    "moody": [
        "moody",
        "brooding",
        "noir",
        "late night",
        "rainy day",
        "gloomy",
        "somber",
    ],
    "energetic": [
        "energetic",
        "energy",
        "high energy",
        "workout",
        "gym",
        "cardio",
        "lifting",
        "hiit",
        "crossfit",
        "pump",
        "amped",
        "hype",
        "hyped",
        "banger",
        "festival",
        "club",
    ],
    "romantic": [
        "romantic",
        "romance",
        "love song",
        "in love",
        "date night",
        "wedding",
        "slow dance",
        "valentine",
        "sweetheart",
        "intimate",
        "candle",
    ],
    "nostalgic": [
        "nostalgic",
        "nostalgia",
        "throwback",
        "old school",
        "back in the day",
        "memories",
        "memory lane",
        "childhood",
        "retro",
        "90s",
        "80s",
        "2000s",
        "golden age",
    ],
    "emotional": [
        "emotional",
        "feels",
        "cathartic",
        "vulnerable",
        "raw",
        "sentimental",
        "moving",
        "touching",
        "heartfelt",
    ],
}

# When a mood label is detected but no higher-priority intent branch ran, use these
# instead of generic 0.6 / 100 / 0.6 so the UI rarely shows “empty” emotional defaults.
# Tuple: (energy, tempo_bpm, valence)

# --- Goal-oriented intents (beat situational keywords like heartbreak/depressed) ---
#
# Users often describe context ("heartbreak") then state what music they WANT ("something upbeat").
# Substrings below mean "desired listening outcome is uplifting / energetic positivity".

DESIRED_POSITIVE_OUTCOME_PHRASES = (
    "uplift",
    "uplifting",
    "upbeat",
    "inspire",
    "inspired",
    "inspiration",
    "motivate",
    "motivation",
    "motivational",
    "cheer me up",
    "cheer up",
    "cheering up",
    "pick me up",
    "feel better",
    "feel happier",
    "feel happy again",
    "feel good again",
    "positive vibes",
    "positive energy",
    "stay positive",
    "positivity",
    "brighter",
    "bright side",
    "empower",
    "empowering",
    "better life",
    "good vibes",
    "sunshine",
    "new beginnings",
    "lift my spirits",
    "raise my spirits",
    "lift my mood",
    "boost my mood",
    "mood boost",
    "snap out of it",
    "get out of this funk",
    "get out of this rut",
    "turn my day around",
    "brighten my day",
    "brighten my mood",
    "happy songs",
    "happy music",
    "happiness",
    "something happy",
    "something upbeat",
    "escape the sadness",
    "take my mind off",
    "forget about him",
    "forget about her",
    "forget about them",
    "counter the negativity",
)

# Explicit requests for sad/cathartic listening — beats generic recovery if user clearly wants to wallow.
CATHARTIC_SAD_PHRASES = (
    "sad songs",
    "sad song",
    "sad playlist",
    "songs to cry",
    "song to cry",
    "cry it out",
    "cry with",
    "want to cry",
    "need to cry",
    "really sad music",
    "wallow",
    "melancholic playlist",
)

# Patterns for recovery intent without relying on fixed phrases alone.
_RECOVERY_REGEXES = tuple(
    re.compile(p, re.IGNORECASE)
    for p in (
        r"\b(?:want|need|wanna|looking for|give me|find me|play(?: me)?)\s+.+\b(?:upbeat|happier|uplifting)\b",
        r"\b(?:want|need)\s+.+\b(?:happy|positive)\s+(?:music|songs|playlist|tracks)\b",
        r"\b(?:something|anything)\s+(?:happy|upbeat|positive|uplifting)\b",
        r"\b(?:lift|raise)\s+(?:my\s+)?(?:spirits|mood)\b",
        r"\b(?:feel|get)\s+(?:me\s+)?(?:happy|better)\s+again\b",
        r"\brighten\s+(?:my\s+)?(?:day|mood)\b",
        r"\bout\s+of\s+(?:this\s+)?(?:funk|rut|slump)\b",
        r"\bsnap\s+out\s+of\s+(?:this\s+)?(?:it|funk|rut)\b",
        r"\b(?:even\s+)?though\b.+\b(?:want|need)\b.+\b(?:happy|upbeat|positive)\b",
        r"\b(?:depressed|sad|down|heartbroken)\b.+\b(?:want|need)\b.+\b(?:happy|upbeat|positive)\b",
        r"\bsomething\s+to\s+(?:cheer|lift)\b",
    )
)


def _matches_recovery_regex(text: str) -> bool:
    return any(r.search(text) for r in _RECOVERY_REGEXES)


def _negated_wanting_sad(text: str) -> bool:
    """'don't want sad music' — avoid routing to cathartic sad."""
    return bool(re.search(r"\b(?:don't|dont|do not)\s+(?:want|need)\s+.+\bsad\b", text))


def _wants_cathartic_sad(text: str) -> bool:
    if _negated_wanting_sad(text):
        return False
    return any(p in text for p in CATHARTIC_SAD_PHRASES)


def _desired_positive_outcome(text: str, prefs_so_far: Dict) -> bool:
    """
    True when user signals wanting emotionally uplifting targets,
    including hopeful/happy keyword hits from MOOD_KEYWORDS.
    """
    if prefs_so_far.get("mood") in ("hopeful", "happy"):
        return True
    if any(p in text for p in DESIRED_POSITIVE_OUTCOME_PHRASES):
        return True
    return _matches_recovery_regex(text)


MOOD_NUMERIC_PROFILES = {
    "chill": (0.35, 78, 0.58),
    "calm": (0.28, 68, 0.55),
    "relaxed": (0.36, 76, 0.62),
    "focused": (0.42, 82, 0.58),
    "happy": (0.78, 112, 0.88),
    "hopeful": (0.74, 108, 0.84),
    "sad": (0.38, 72, 0.28),
    "intense": (0.88, 132, 0.52),
    "moody": (0.55, 95, 0.42),
    "energetic": (0.88, 124, 0.78),
    "romantic": (0.48, 85, 0.78),
    "nostalgic": (0.52, 92, 0.62),
    "emotional": (0.56, 88, 0.48),
}


def _best_keyword_match(text: str, mapping: Dict[str, list]) -> Optional[str]:
    """
    Choose the best match using simple weighted overlap count.
    This is more robust than first-match wins.
    """
    scores = {}
    for label, terms in mapping.items():
        score = sum(1 for term in terms if term in text)
        if score > 0:
            scores[label] = score

    if not scores:
        return None

    # Highest score wins; ties are resolved by stable dict order.
    return max(scores, key=scores.get)


def _extract_number(pattern: str, text: str, cast_type=float):
    match = re.search(pattern, text)
    if not match:
        return None
    try:
        return cast_type(match.group(1))
    except (ValueError, TypeError):
        return None


def _clamp(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(value, maximum))


def _apply_workout_activity_prefs(prefs: Dict) -> None:
    """High-intensity activity: always expose a mood + profile so retrieval/scoring aren't numerics-only."""
    prefs.setdefault("mood", "energetic")
    e, tmp, val = MOOD_NUMERIC_PROFILES["energetic"]
    prefs.setdefault("energy", e)
    prefs.setdefault("tempo_bpm", tmp)
    prefs.setdefault("valence", val)


def _apply_study_activity_prefs(prefs: Dict) -> None:
    prefs.setdefault("mood", "focused")
    e, tmp, val = MOOD_NUMERIC_PROFILES["focused"]
    prefs.setdefault("energy", e)
    prefs.setdefault("tempo_bpm", tmp)
    prefs.setdefault("valence", val)


def parse_query(query: str) -> Dict:
    """
    Parse natural language query into structured user preferences.
    Returns a dictionary that can be consumed by the retriever/scorer.

    **Intent layering:** workout/study branches run first; then *desired outcome*
    (recovery/upbeat regex + phrases that beat situational sadness); then explicit
    cathartic ("sad songs") requests; then heartbreak defaults; then mood profiles.

    **Limits:** keyword lists cannot capture all emotions or nuance. Stronger options:
    - Call an LLM with a strict JSON schema (emotion labels + numeric targets).
    - Use sentence embeddings + similarity to labeled example queries (few-shot).
    - Fine-tune a small classifier on (text → mood/energy/valence) pairs.

    This project uses transparent rules first; swap `parse_query` implementation
    behind the same function signature to experiment.
    """
    text = (query or "").strip().lower()
    prefs: Dict = {}

    # Genre and mood extraction (weighted best match)
    genre = _best_keyword_match(text, GENRE_KEYWORDS)
    mood = _best_keyword_match(text, MOOD_KEYWORDS)
    if genre:
        prefs["genre"] = genre
    if mood:
        prefs["mood"] = mood

    # Explicit numeric controls from query text
    # Supported examples:
    # - "energy 0.8"
    # - "valence 0.6"
    # - "tempo 120", "120 bpm", "bpm 95"
    explicit_energy = _extract_number(r"(?:energy)\s*[:=]?\s*(\d+(?:\.\d+)?)", text, float)
    explicit_valence = _extract_number(r"(?:valence)\s*[:=]?\s*(\d+(?:\.\d+)?)", text, float)
    explicit_tempo = _extract_number(r"(?:tempo|bpm)\s*[:=]?\s*(\d+(?:\.\d+)?)", text, float)
    if explicit_tempo is None:
        explicit_tempo = _extract_number(r"(\d+(?:\.\d+)?)\s*bpm", text, float)

    if explicit_energy is not None:
        prefs["energy"] = round(_clamp(explicit_energy, 0.0, 1.0), 2)
    if explicit_valence is not None:
        prefs["valence"] = round(_clamp(explicit_valence, 0.0, 1.0), 2)
    if explicit_tempo is not None:
        prefs["tempo_bpm"] = int(round(_clamp(explicit_tempo, 40.0, 220.0)))

    # Numeric targets from intent words (specialized behavior)
    # Apply only when explicit values were not provided.
    heartbreak_hit = prefs.get("mood") == "sad" or any(
        phrase in text
        for phrase in (
            "break up",
            "breakup",
            "broke up",
            "heartbreak",
            "heart break",
            "dumped",
            "divorce",
        )
    )

    wants_recovery = _desired_positive_outcome(text, prefs)
    wants_cathartic_sad = _wants_cathartic_sad(text)

    if any(word in text for word in ["workout", "gym", "run", "hype", "cardio", "lifting"]):
        _apply_workout_activity_prefs(prefs)
    elif any(
        phrase in text
        for phrase in (
            "study",
            "studying",
            "homework",
            "exam",
            "deep work",
            "pomodoro",
            "grind session",
            "productive day",
            "coding session",
        )
    ):
        _apply_study_activity_prefs(prefs)
    elif wants_recovery:
        # Goal beats situation: depressed + want upbeat → hopeful/happy targets, not sad defaults.
        mood_label = "happy" if prefs.get("mood") == "happy" else "hopeful"
        prefs["mood"] = mood_label
        e, tmp, val = MOOD_NUMERIC_PROFILES[mood_label]
        prefs.setdefault("energy", e)
        prefs.setdefault("tempo_bpm", tmp)
        prefs.setdefault("valence", val)
    elif wants_cathartic_sad:
        prefs["mood"] = "sad"
        e, tmp, val = MOOD_NUMERIC_PROFILES["sad"]
        prefs.setdefault("energy", e)
        prefs.setdefault("tempo_bpm", tmp)
        prefs.setdefault("valence", val)
    elif heartbreak_hit:
        prefs.setdefault("mood", "sad")
        prefs.setdefault("energy", 0.38)
        prefs.setdefault("tempo_bpm", 72)
        prefs.setdefault("valence", 0.28)
    elif prefs.get("mood") in MOOD_NUMERIC_PROFILES:
        e, tmp, val = MOOD_NUMERIC_PROFILES[prefs["mood"]]
        prefs.setdefault("energy", e)
        prefs.setdefault("tempo_bpm", tmp)
        prefs.setdefault("valence", val)
    else:
        # Label + profile beats anonymous defaults—helps retrieval/explain even for vague queries.
        prefs.setdefault("mood", "relaxed")
        e, tmp, val = MOOD_NUMERIC_PROFILES["relaxed"]
        prefs.setdefault("energy", e)
        prefs.setdefault("tempo_bpm", tmp)
        prefs.setdefault("valence", val)

    return prefs
