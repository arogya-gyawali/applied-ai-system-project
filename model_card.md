# Model Card: Music Recommender Simulation

---

## 1. Model Name

**VibeMatch 1.0**

---

## 2. Intended Use

This system recommends songs based on what a user tells it they like.

The user may type **natural language** (or structured prefs). The system **parses** intent, **retrieves** a shortlist using **relevance scoring**, then **scores** candidates with explainable rules.

It is built for a class project — not production music streaming.

---

## 3. How the System Works (aligned with code)

**Stages**

1. **Parse** (`parser.py`): NL → prefs (genre, mood, energy/tempo/valence targets, intent profiles).
2. **Retrieve** (`matching.py` + `retriever.py`): each song gets a **`retrieval_relevance_score`** (genre/mood alignment + numeric proximity + light danceability/acoustic cues). Songs are **sorted globally**, then the **top N** form the candidate pool.
3. **Rank** (`recommender.py`): **`score_song`** adds weighted genre/mood tiers (exact + fuzzy), numeric similarities, small workout/chill bonuses; results are diversified by artist.
4. **Explain** (`explainer.py`): prefixes targets onto reason strings.

**Genre / mood** are **not** exact-only anymore—see `matching.py` for clusters and soft bridges.

---

## 4. Data

The dataset is in `data/songs.csv`. As extended for this submission it contains on the **order of ~100** tracks (check file for exact count).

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

Every recommendation lists **human-readable reasons** tied to genre/mood tiers and numeric similarity.

Core behaviors live in **`matching.py`** (alignment + retrieval relevance) and **`recommender.py`** (ranking)—inspectable Python, not a black box.

---

## 6. Limitations and Bias

| Issue | Detail |
|---|---|
| **Keyword parser ceiling** | Rare phrases and typos may still fall through to neutral defaults unless mapped in `parser.py`. |
| **Catalog coverage** | Recommendations only reflect songs present in `songs.csv`; long tail genres may be absent. |
| **Synthetic features** | Energy/tempo/valence/etc. are demonstration values—not measured from audio. |
| **No personalization over time** | No collaborative filtering or implicit feedback (skips, replays). |
| **Transparency vs. nuance** | Rules are auditable but cannot encode full cultural/contextual taste. |

*(Older drafts claimed exact-only genre/mood scoring—that is obsolete; see `matching.py`.)*

---

## 7. Evaluation

- **`pytest`** covers parser edge cases, retrieval non-emptiness, and recommender behavior (`tests/`).
- **`evaluate.py`** runs end-to-end smoke queries; **`evaluate.py --strict`** adds parser regression checks (uplift / breakup / nostalgic) and a retrieval-pool sanity check.

Smoke tests catch **breakage**, not subjective “best song.”

---

## 8. Future Work

1. Optional **LLM JSON parser** with the same output schema as `parse_query`.
2. **Embedding retrieval** over normalized song rows or lyric tags (if allowed).
3. **Human-judged eval set** (CSV of query → acceptable genres/moods) for regression beyond PASS/FAIL.

---

## 9. Personal Reflection

See **`README.md` → Reflection** for Cursor-assisted workflow, limitations, and roadmap—kept current with this codebase.

For the ethics/reflection prompts (limitations/bias, misuse, testing surprises, AI collaboration), see **`REFLECTION_AND_ETHICS.md`**.

