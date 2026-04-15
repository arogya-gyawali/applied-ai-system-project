# Model Card: Music Recommender Simulation

---

## 1. Model Name

**VibeMatch 1.0**

---

## 2. Intended Use

This system recommends songs based on what a user tells it they like.

The user gives it a genre, a mood, and an energy level. The system finds the best matching songs from the catalog.

It is built for a class project. It is not meant for real users or real apps.

---

## 3. How the Model Works

The system looks at each song in the catalog and gives it a score.

Songs that match the user's preferences get more points. Songs that don't match get fewer points.

Here is how points are assigned:

| Feature | How it's scored | Max Points |
|---|---|---|
| Genre | Exact match only | +2.0 |
| Mood | Exact match only | +1.0 |
| Energy | How close the value is to the target | +1.0 |
| Valence | How close the value is to the target | +1.0 |
| Tempo | How close the value is to the target | +1.0 |

The formula for numeric features is:

```
score += 1 - abs(song_value - user_target)
```

A song that is very close to the target gets nearly 1.0. A song that is far away gets close to 0.0.

After all songs are scored, they are sorted from highest to lowest. The top results are returned as recommendations.

---

## 4. Data

The dataset is in `data/songs.csv`. It has **18 songs**.

Each song has these features:

| Feature | What it means |
|---|---|
| `genre` | The style of music (e.g. pop, lofi, rock) |
| `mood` | The feeling of the song (e.g. happy, chill, intense) |
| `energy` | How intense or loud the song feels (0.0–1.0) |
| `tempo_bpm` | How fast the song is in beats per minute |
| `valence` | How happy or sad the song sounds (0.0–1.0) |
| `danceability` | How easy it is to dance to (0.0–1.0) |
| `acousticness` | How acoustic vs. electronic it sounds (0.0–1.0) |

**Genres in the catalog:** pop, lofi, rock, hip-hop, jazz, classical, ambient, synthwave, indie pop, electronic, r&b, country

The catalog is small. It does not cover every genre or music style in the world.

---

## 5. Strengths

The system works best when the user has a clear preference.

It does a good job with profiles like:
- **High-energy pop** → returns loud, upbeat songs
- **Chill lofi** → returns calm, quiet songs
- **Intense rock** → returns fast, heavy songs

Every recommendation comes with a reason. You can see exactly why each song was picked.

The logic is simple and easy to understand. There is no hidden math.

---

## 6. Limitations and Bias

The system has some real weaknesses.

| Problem | What happens |
|---|---|
| **Genre is too powerful** | Genre gives +2.0 points. If the genre doesn't match, a song almost never wins, even if everything else fits. |
| **Mood is all-or-nothing** | "Chill" and "calm" score the same as "chill" and "intense" — both give 0. Near-miss moods get no credit. |
| **Missing genres hurt** | If the user picks a genre not in the catalog, no song ever gets the +2.0 genre points. The whole ranking shifts. |
| **Tiny catalog** | 18 songs is not many. The same songs show up again and again across different profiles. |
| **No learning** | The system never updates. It can't tell if the user skipped a song or played it five times. |
| **No lyrics or context** | The system knows nothing about what the words say, who made the song, or what culture it comes from. |

---

## 7. Evaluation

The system was tested with several different user profiles:

- High-Energy Pop
- Chill Lofi
- Deep Intense Rock
- Edge cases like conflicting preferences or genres not in the catalog

For each profile, we checked if the top songs felt like the right match.

**One surprising result:** "Gym Hero" kept showing up across many profiles. It has very high energy (0.93), so it scores well on energy similarity for almost any target above 0.7. This showed that high-energy songs have a built-in advantage in the scoring system.

---

## 8. Future Work

Here are some ways to make VibeMatch better:

- **Add more songs.** 18 is not enough. More songs means better variety.
- **Allow partial genre matches.** Lofi and ambient are similar. They shouldn't both score 0 when the user picks one of them.
- **Allow partial mood matches.** "Chill" and "calm" are close. They should get some credit, not zero.
- **Add danceability and acousticness to scoring.** These features are already in the dataset. Using them would give better results.
- **Let users pick more than one genre.** A user might like both pop and indie pop. Right now they can only pick one.
- **Learn from feedback.** If a user skips a song, the system should remember that.

---

## 9. Personal Reflection

This project showed me how recommender systems actually work under the hood.

The math is simple. But getting the weights right is hard. When I changed genre from +2.0 to +0.5, the results changed a lot. That was surprising.

I also learned that features matter more than the algorithm. If the data doesn't capture how music actually feels, no formula will fix that.

Building this made me think differently about Spotify and YouTube. Behind the scenes, they are doing something similar — but with millions of songs and billions of data points. Even then, they still get it wrong sometimes. That makes sense now.
