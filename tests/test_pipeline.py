from src.parser import MOOD_NUMERIC_PROFILES, parse_query
from src.recommender import load_songs, recommendation_confidence, score_song
from src.retriever import retrieve_candidates


def test_parser_extracts_workout_signals():
    prefs = parse_query("need workout pop songs")
    assert prefs.get("mood") == "energetic"
    assert prefs["energy"] >= 0.8
    assert prefs["tempo_bpm"] >= 120


def test_parser_workout_music_is_not_numerics_only():
    prefs = parse_query("workout music")
    assert prefs.get("mood") == "energetic"


def test_parser_detects_breakup_sad_defaults():
    prefs = parse_query("I just went through a break up")
    assert prefs.get("mood") == "sad"
    assert prefs["valence"] < 0.45
    assert prefs["energy"] < 0.5


def test_parser_detects_uplift_hopeful_defaults():
    prefs = parse_query("I want to uplift my life")
    assert prefs.get("mood") == "hopeful"
    assert prefs["valence"] >= 0.75
    assert prefs["energy"] >= 0.65


def test_parser_desired_recovery_beats_situational_heartbreak():
    """Wanting to cheer up should win over mentioning heartbreak."""
    prefs = parse_query(
        "I am currently going through a heartbreak and want to cheer up"
    )
    assert prefs.get("mood") == "hopeful"
    assert prefs["valence"] >= 0.75
    assert prefs["energy"] >= 0.65


def test_parser_context_then_goal_prefers_regex_recovery():
    prefs = parse_query("I'm depressed I need upbeat songs")
    assert prefs["mood"] in ("hopeful", "happy")
    assert prefs["valence"] >= 0.75


def test_parser_lift_spirits_after_loss_targets_hopeful():
    prefs = parse_query("going through divorce lift my spirits")
    assert prefs.get("mood") == "hopeful"
    assert prefs["valence"] >= 0.75


def test_parser_explicit_cathartic_sad_prefers_wallow_intent():
    prefs = parse_query("breakup playlist sad songs only")
    assert prefs.get("mood") == "sad"
    assert prefs["valence"] < 0.45


def test_parser_nostalgic_uses_mood_profile_not_generic_fallback():
    prefs = parse_query("throwback nostalgic songs from childhood")
    assert prefs.get("mood") == "nostalgic"
    assert prefs["valence"] == 0.62
    assert prefs["energy"] == 0.52


def test_parser_extracts_explicit_numeric_preferences():
    prefs = parse_query("lofi study tracks, energy 0.42 valence 0.73 tempo 92")
    assert prefs["genre"] == "lofi"
    assert prefs["energy"] == 0.42
    assert prefs["valence"] == 0.73
    assert prefs["tempo_bpm"] == 92


def test_parser_clamps_out_of_range_values():
    prefs = parse_query("rock workout intense energy 5 valence -1 bpm 400")
    assert prefs["energy"] == 1.0
    assert prefs["tempo_bpm"] == 220
    # valence doesn't match "-1" regex pattern; workout intent supplies energetic profile
    assert prefs["valence"] == MOOD_NUMERIC_PROFILES["energetic"][2]


def test_recommendation_confidence_is_bounded():
    prefs = parse_query("chill lofi for studying")
    songs = load_songs("data/songs.csv")
    assert songs
    raw, _ = score_song(prefs, songs[0])
    conf = recommendation_confidence(raw, prefs)
    assert 0.0 <= conf <= 1.0


def test_retriever_returns_candidates():
    songs = load_songs("data/songs.csv")
    prefs = {"genre": "lofi", "mood": "chill", "energy": 0.35}
    candidates = retrieve_candidates(prefs, songs, limit=8)
    assert len(candidates) > 0
    assert len(candidates) <= 8
