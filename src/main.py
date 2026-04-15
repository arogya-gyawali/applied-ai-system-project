"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

You will implement the functions in recommender.py:
- load_songs
- score_song
- recommend_songs
"""

from src.recommender import load_songs, recommend_songs

user_profiles = {
    "High-Energy Pop": {
        "genre": "pop",
        "mood": "happy",
        "energy": 0.9
    },
    "Chill Lofi": {
        "genre": "lofi",
        "mood": "calm",
        "energy": 0.2
    },
    "Deep Intense Rock": {
        "genre": "rock",
        "mood": "intense",
        "energy": 0.85
    }
}


def main() -> None:
    songs = load_songs("data/songs.csv") 

    print("\n" + "=" * 40)
    print("   TOP MUSIC RECOMMENDATIONS")
    print("=" * 40)

    for profile_name, user_prefs in user_profiles.items():
        print(f"\n===== {profile_name} =====")

        recommendations = recommend_songs(user_prefs, songs, k=5)

        for i, (song, score, explanation) in enumerate(recommendations, start=1):
            print(f"\n--- Recommendation {i} ---")
            print(f"Title:  {song['title']}")
            print(f"Artist: {song['artist']}")
            print(f"Genre:  {song['genre']}  |  Mood: {song['mood']}")
            print(f"Score:  {score:.2f}")
            print("Reasons:")
            for reason in explanation.split(" | "):
                print(f"  * {reason}")

    print("\n" + "=" * 40 + "\n")

if __name__ == "__main__":
    main()

