"""Command line runner for the RAG-style music recommendation pipeline."""

from src.agent import run_pipeline
from src.recommender import load_songs, recommendation_confidence

sample_queries = {
    "High-Energy Pop": "happy high energy pop songs for workout",
    "Chill Lofi": "chill lofi songs for studying",
    "Deep Intense Rock": "intense rock songs with strong energy",
}


def main() -> None:
    songs = load_songs("data/songs.csv")
    if not songs:
        print("No songs were loaded. Please verify data/songs.csv exists.")
        return

    print("\n" + "=" * 40)
    print("   TOP MUSIC RECOMMENDATIONS")
    print("=" * 40)
    print(f"[INFO] Loaded {len(songs)} songs from catalog.")

    for profile_name, query in sample_queries.items():
        print(f"\n===== {profile_name} =====")
        print(f"Query: {query}")
        prefs, recommendations = run_pipeline(query, songs, k=5)
        print(f"[INFO] Parsed preferences: {prefs}")

        for i, (song, score, explanation) in enumerate(recommendations, start=1):
            print(f"\n--- Recommendation {i} ---")
            print(f"Title:  {song['title']}")
            print(f"Artist: {song['artist']}")
            print(f"Genre:  {song['genre']}  |  Mood: {song['mood']}")
            conf = recommendation_confidence(score, prefs)
            print(f"Score:  {score:.2f}  |  Confidence: {conf:.2f} (score vs ~max for parsed prefs)")
            print("Reasons:")
            for reason in explanation.split(" | "):
                print(f"  * {reason}")

    print("\n" + "=" * 40 + "\n")

if __name__ == "__main__":
    main()

