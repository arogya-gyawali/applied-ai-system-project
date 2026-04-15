# 🎵 Music Recommender Simulation

## Project Summary

In this project you will build and explain a small music recommender system.

Your goal is to:

- Represent songs and a user "taste profile" as data
- Design a scoring rule that turns that data into recommendations
- Evaluate what your system gets right and wrong
- Reflect on how this mirrors real world AI recommenders

Replace this paragraph with your own summary of what your version does.

---

## How The System Works

### Overview

This is a **content-based music recommender**. It does not learn from other users or track listening history. Instead, it compares a single user's stated taste profile directly against the measurable attributes of every song in the catalog, assigns each song a numeric score, and returns the highest-scoring songs as recommendations.

Every score is fully transparent — you can trace exactly why any song ranked where it did by looking at the feature values and the formula below. Real-world systems like Spotify and YouTube add collaborative filtering and behavioral learning on top of this foundation, but content-based scoring is the core layer all of them share.

---

### Song Features

Each `Song` object stores the following attributes drawn from `data/songs.csv`:

| Feature | Type | Description |
|---|---|---|
| `id` | int | Unique identifier |
| `title` | str | Song title |
| `artist` | str | Artist name |
| `genre` | str | Broad style category (e.g. pop, lofi, rock, jazz) |
| `mood` | str | Emotional character (e.g. happy, chill, intense, focused) |
| `energy` | float (0–1) | Overall intensity and loudness |
| `tempo_bpm` | float | Beats per minute — physical feel of the rhythm |
| `valence` | float (0–1) | Musical positivity (high = cheerful, low = melancholic) |
| `danceability` | float (0–1) | Rhythmic groove and beat consistency |
| `acousticness` | float (0–1) | Organic/acoustic sound vs. electronic/produced |

### UserProfile Features

Each `UserProfile` object stores a preference value for every feature the scoring algorithm uses:

| Preference | Type | Description |
|---|---|---|
| `preferred_genre` | str | The genre the user most wants to hear |
| `preferred_mood` | str | The mood the user is looking for right now |
| `preferred_energy` | float (0–1) | Target intensity level |
| `preferred_valence` | float (0–1) | Target emotional tone |
| `preferred_tempo_bpm` | float | Target tempo in BPM |

---

### Algorithm Recipe

The score for each song is built up by adding points for each feature match.

**Step 1 — Categorical matches (exact)**

```
if song.genre == user.preferred_genre:  score += 2.0
if song.mood  == user.preferred_mood:   score += 1.0
```

Genre carries the most weight because it is the broadest stylistic boundary — a rock song and a lofi song can share identical energy values but feel completely different. Mood is the second-strongest signal because it captures the listener's intent for this session.

**Step 2 — Numerical similarity (continuous)**

For each numeric feature, the closer the song's value is to the user's target, the more points it earns. The formula rewards closeness linearly:

```
score += 1 - |song.energy    - user.preferred_energy|
score += 1 - |song.valence   - user.preferred_valence|
score += 1 - |song.tempo_bpm - user.preferred_tempo_bpm| / 100
```

A perfect match contributes `1.0`; the maximum possible penalty brings that contribution to `0.0`. Tempo is divided by 100 to normalize it onto the same 0–1 scale as the other features (the catalog spans roughly 50–160 BPM).

**Combined weighted formula**

```
total_score = genre_match          (0 or 2.0)
            + mood_match           (0 or 1.0)
            + energy_similarity    (0.0 – 1.0)
            + valence_similarity   (0.0 – 1.0)
            + tempo_similarity     (0.0 – 1.0)
```

The maximum possible score is **6.0**. A song that matches on every feature exactly scores 6.0; a song with no genre or mood match and maximum distance on all numeric features scores near 0.0.

---

### Scoring Rule vs. Ranking Rule

| Concept | What it does |
|---|---|
| **Scoring Rule** | Evaluates a single song against the user profile and produces one number |
| **Ranking Rule** | Takes all scored songs and sorts them highest-to-lowest to determine recommendation order |

Both are necessary. The scoring rule answers "how good is this song for this user?" The ranking rule answers "which song should we show first?" Without scoring, there is nothing to sort. Without ranking, you have a pile of numbers with no order.

---

### Step-by-Step Process

```
1. Load all songs from data/songs.csv into a list of Song objects.

2. For each song in the catalog:
     a. Compare genre  → add 2.0 if it matches the user's preferred genre
     b. Compare mood   → add 1.0 if it matches the user's preferred mood
     c. Calculate energy similarity  → add 1 - |song.energy - user.energy|
     d. Calculate valence similarity → add 1 - |song.valence - user.valence|
     e. Calculate tempo similarity   → add 1 - |song.tempo - user.tempo| / 100
     f. Sum all contributions into a final score for that song

3. Collect all (song, score) pairs into a results list.

4. Sort the results list by score in descending order (highest first).

5. Return the Top K songs — typically the top 3 to 5 — as recommendations.
```

---

### Potential Biases and Limitations

**Genre bias — over-prioritizing genre**
Genre carries 2.0 out of a maximum 6.0 points — one third of the total score. This means a song that perfectly matches on energy, valence, and tempo but belongs to a different genre will almost always rank below a genre-matching song, even if it would actually feel right to the listener. A user who likes pop might genuinely enjoy an indie pop or synthwave track, but the binary genre match gives those songs zero on the heaviest-weighted feature.

**Limited feature representation of "vibe"**
The five features used (genre, mood, energy, valence, tempo) do not capture everything a human notices about a song. Lyrics, cultural associations, instrumentation, and how a song fits a specific memory or moment in time are entirely invisible to this system. Two songs can score identically and still feel completely different to a real listener.

**No learning from user behavior**
This system asks the user to state their preferences upfront and never updates them. It cannot learn that a user skipped three recommended songs in a row, or that they replayed one song five times. Real systems like Spotify weight recent behavior heavily and adjust recommendations in real time — this simulation has no equivalent mechanism.

---

## Getting Started

### Setup

1. Create a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac or Linux
   .venv\Scripts\activate         # Windows

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python -m src.main
```

### Running Tests

Run the starter tests with:

```bash
pytest
```

You can add more tests in `tests/test_recommender.py`.

---

## Experiments You Tried

Use this section to document the experiments you ran. For example:

- What happened when you changed the weight on genre from 2.0 to 0.5
- What happened when you added tempo or valence to the score
- How did your system behave for different types of users

---

## Limitations and Risks

Summarize some limitations of your recommender.

Examples:

- It only works on a tiny catalog
- It does not understand lyrics or language
- It might over favor one genre or mood

You will go deeper on this in your model card.

---

## Reflection

Read and complete `model_card.md`:

[**Model Card**](model_card.md)

Write 1 to 2 paragraphs here about what you learned:

- about how recommenders turn data into predictions
- about where bias or unfairness could show up in systems like this


---

## 7. `model_card_template.md`

Combines reflection and model card framing from the Module 3 guidance. :contentReference[oaicite:2]{index=2}  

```markdown
# 🎧 Model Card - Music Recommender Simulation

## 1. Model Name

Give your recommender a name, for example:

> VibeFinder 1.0

---

## 2. Intended Use

- What is this system trying to do
- Who is it for

Example:

> This model suggests 3 to 5 songs from a small catalog based on a user's preferred genre, mood, and energy level. It is for classroom exploration only, not for real users.

---

## 3. How It Works (Short Explanation)

Describe your scoring logic in plain language.

- What features of each song does it consider
- What information about the user does it use
- How does it turn those into a number

Try to avoid code in this section, treat it like an explanation to a non programmer.

---

## 4. Data

Describe your dataset.

- How many songs are in `data/songs.csv`
- Did you add or remove any songs
- What kinds of genres or moods are represented
- Whose taste does this data mostly reflect

---

## 5. Strengths

Where does your recommender work well

You can think about:
- Situations where the top results "felt right"
- Particular user profiles it served well
- Simplicity or transparency benefits

---

## 6. Limitations and Bias

Where does your recommender struggle

Some prompts:
- Does it ignore some genres or moods
- Does it treat all users as if they have the same taste shape
- Is it biased toward high energy or one genre by default
- How could this be unfair if used in a real product

---

## 7. Evaluation

How did you check your system

Examples:
- You tried multiple user profiles and wrote down whether the results matched your expectations
- You compared your simulation to what a real app like Spotify or YouTube tends to recommend
- You wrote tests for your scoring logic

You do not need a numeric metric, but if you used one, explain what it measures.

---

## 8. Future Work

If you had more time, how would you improve this recommender

Examples:

- Add support for multiple users and "group vibe" recommendations
- Balance diversity of songs instead of always picking the closest match
- Use more features, like tempo ranges or lyric themes

---

## 9. Personal Reflection

A few sentences about what you learned:

- What surprised you about how your system behaved
- How did building this change how you think about real music recommenders
- Where do you think human judgment still matters, even if the model seems "smart"

This is the image.png

Test cases
test1.png
test2.png
test3.png
