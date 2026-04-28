# 🎵 Applied AI System Project  
## AI-Powered Music Recommendation Assistant (RAG-Based)

---

## 📌 Project Overview

This project is an AI-powered music recommendation system that generates personalized song suggestions based on user preferences such as genre, mood, and audio features (energy, tempo, valence).

The system now combines a scoring-based recommender with a **Retrieval-Augmented Generation (RAG)-style pipeline** by adding a retrieval step before scoring and ranking.

### Dataset Note
This dataset includes real song titles and artists, while audio features (energy, tempo, valence, etc.) are synthetically generated for demonstration purposes.

### What counts as “AI” here
The pipeline is **applied AI in the systems sense**: natural-language parsing, **retrieval-augmented shortlisting**, heuristic ranking, and explanations. There is **no neural network or LLM in the default path**—behavior is **transparent rules + similarity**. You can swap `parse_query` for an LLM later without changing retriever/scorer interfaces.

### Demo video (Loom)

**[Watch the walkthrough](https://www.loom.com/share/ea276fd7902b4f29a05f845cc784ec22)** — Streamlit demo (multiple queries), pipeline trace (parse → retrieve → score/rank → explain), RAG-style retrieval + agent orchestration, and reliability checks (`evaluate.py --strict`).

---

## 🕰️ Original Project Context

**Original project name:** `Music Recommender Simulation`

The original version of this project was a rule-based, content-driven recommender that scored songs directly from structured user preferences (genre, mood, and audio feature targets). Its initial goal was to show how recommendation logic can be transparent and explainable using simple weighted rules. This RAG-oriented version builds on that foundation by adding a retrieval layer and a more complete AI workflow.

---

## 🎯 Objectives

- Transform an existing rule-based recommender into a structured AI system  
- Introduce a retrieval layer to improve efficiency and relevance  
- Provide explainable recommendations based on user preferences  
- Implement logging, testing, and evaluation for reliability  
- Extend the system with advanced AI workflow features  

---

## ⚙️ Original baseline vs. current implementation

| | **Original module (baseline)** | **This submission (extended)** |
|---|-------------------------------|--------------------------------|
| **Input** | Structured prefs (genre / mood / energy) | **Natural language queries** via `parse_query()` + optional explicit numbers (`energy 0.8`, `120 bpm`) |
| **Catalog pass** | Score every song, then top‑K | **Retrieve** top‑N by `retrieval_relevance_score()` in `matching.py`, **then** `score_song()` on that pool |
| **Matching** | Exact genre/mood strings only | **Fuzzy** genre + **cluster / soft** mood alignment (`matching.py`) |
| **UI** | CLI only | **CLI** (`python3 -m src.main`) **+ Streamlit** (`app.py`) |
| **Reliability** | Ad hoc | **`pytest`**, **`evaluate.py`** (add `--strict` for parser checks + pool guardrail) |

The **core scoring idea** (weighted genre/mood + numeric similarity + reasons) is the same family as the baseline; the extension adds **retrieval, NL parsing, alignment logic, evaluation, and UI**.

---

## 🧠 Upgraded AI System (RAG-Based)

### New Workflow:

User Query
↓
Query Parser
↓
Retriever (rank / shortlist candidates)
↓
Scoring (existing logic)
↓
Ranking
↓
Explanation
↓
Output


### Key Improvement:
Instead of evaluating every song, the system first **retrieves relevant candidates**, making it more efficient and aligned with modern AI system design.

---

## 🏗️ Architecture Overview

The architecture follows `assets/system_diagram.md` / `assets/system_diagram.png`: **Streamlit or CLI** sends text to the **parser**; **`matching.py`** supplies relevance weights for **retrieval** (ordered shortlist); the **recommender** scores only that pool; the **explainer** formats reasons.

- **Streamlit (`app.py`):** Primary demo UI (large query box, pipeline trace, recommendations).
- **Parser (`parser.py`):** NL → prefs + mood/intent numeric profiles.
- **Matching (`matching.py`):** Genre/mood alignment + `retrieval_relevance_score` (used by retriever).
- **Retriever (`retriever.py`):** Sorts full catalog by relevance, returns top‑`limit` candidates.
- **Recommender (`recommender.py`):** `score_song` + ranking + artist diversification.
- **Explainer (`explainer.py`):** Prefixes targets onto reason strings.
- **Evaluator (`evaluate.py`):** Smoke queries; **`--strict`** adds parser regressions + pool sanity check.

---

## 🧩 Components

### Parser (`parser.py`)
- Converts user input into structured preferences  
- Extracts genre, mood, and activity  

### Matching (`matching.py`)
- Genre overlap, token overlap, curated genre pairs  
- Mood clusters + soft cross-cluster bridges  
- **`retrieval_relevance_score`** used to order candidates before dense scoring  

### Retriever (`retriever.py`)
- Ranks the catalog by relevance score and returns the top‑`limit` slice  

### Recommender (`recommender.py`)
- Computes similarity scores  
- Ranks songs based on relevance  

### Explainer (`explainer.py`)
- Generates explanations for recommendations  
- Describes why songs match user preferences  

### Main Application (`main.py`)
- CLI demo: runs **three sample NL queries** through `run_pipeline`  

### Streamlit UI (`app.py`)
- Interactive query, sliders for Top K / candidate pool, pipeline trace + cards  

### Agent Orchestrator (`agent.py`)
- Runs parse -> retrieve -> score/rank -> explain as a single pipeline  
- Emits observable step logs for traceability  

---

## 🚀 Stretch Features

### 🔹 1. RAG Enhancement
- Retrieval ranks by **`retrieval_relevance_score`** (`matching.py`) before dense **`score_song`** ranking  
- Uses genre/mood alignment, numeric proximity, synergy when both axes match  


---

### 🔹 2. Agentic Workflow (Lightweight)
- Implemented step-by-step processing:
  1. Parse query  
  2. Retrieve songs  
  3. Score and rank  
  4. Generate explanation  

- Added logging for transparency:


[STEP 1] Parsing query...  
[STEP 2] Retrieving songs...  
[STEP 3] Scoring songs...  
[STEP 4] Generating explanation...


---

### 🔹 3. Evaluation / Test Harness

Created **`evaluate.py`**:

- **Default:** smoke-test queries (`chill songs`, `workout music`, Drake-style, gibberish) → `PASS` / `FAIL`.
- **`python3 evaluate.py --strict`:** adds **parser regression** checks (uplift, breakup, nostalgic) + **retrieval pool** sanity when the catalog is large enough.

Sample lines:

```text
Query: chill songs -> PASS
...
parser uplift → hopeful -> PASS
...
```

---

## 📁 Project Structure


applied-ai-system-final/  
+-- app.py                 # Streamlit UI  
+-- evaluate.py            # Evaluation harness (--strict optional)  
+-- requirements.txt  
+-- model_card.md  
+-- PROJECT_PLAN.md  
+-- data/songs.csv  
+-- src/  
|   +-- parser.py  
|   +-- matching.py        # Alignment + retrieval relevance  
|   +-- retriever.py  
|   +-- recommender.py  
|   +-- explainer.py  
|   +-- agent.py  
|   +-- main.py  
+-- tests/  
|   +-- test_pipeline.py  
|   +-- test_recommender.py  
+-- assets/  
|   +-- system_diagram.md  
|   +-- system_diagram.png  

---

## ▶️ Setup and Run Instructions

1. Create and activate a virtual environment (recommended):

```bash
python3 -m venv .venv
source .venv/bin/activate      # macOS/Linux
.venv\Scripts\activate         # Windows
```

2. Install dependencies:

```bash
python3 -m pip install -r requirements.txt
```

3. **CLI demo** (three built-in NL queries):

```bash
python3 -m src.main
```

4. **Streamlit UI** (interactive):

```bash
python3 -m streamlit run app.py
```

5. Unit tests:

```bash
python3 -m pytest -q
```

6. Evaluation harness:

```bash
python3 evaluate.py
python3 evaluate.py --strict   # parser + retrieval guardrails
```

---

## 🔍 Logging & reliability

- **Pipeline logs:** `[STEP 1]`–`[STEP 4]` in `run_pipeline` (CLI); mirrored in Streamlit “Pipeline trace”.  
- **Empty catalog:** CLI/UI stop with an error if `data/songs.csv` is missing.  
- **Evaluation:** `evaluate.py` for repeatable smoke checks; **`--strict`** catches parser regressions and tiny retrieval pools.  

### Evaluation limitations (honest scope)

- Smoke tests use **shallow heuristics** (e.g., chill moods, energy threshold)—they catch gross breakage, not recommendation quality at Spotify scale.  
- **No learned metric**: improving “quality” means tightening rules, expanding data, or adding embeddings/LLMs later.

---

## 🧪 Testing

- Unit tests for:
  - Scoring logic  
  - Retrieval accuracy  
- Integration testing via evaluation script  

---

## 🧪 Testing Summary

- **What worked:** weighted scoring produced consistent ranking behavior for clear profile matches, and explanation strings reflected matched features.
- **What did not work as well:** edge cases with vague or unsupported queries required stronger parser fallback behavior and safer defaults when retrieval returns few candidates.
- **Lessons learned:** deterministic tests and step-level logs are critical for debugging recommendation pipelines because failures can occur in parsing, retrieval, ranking, or explanation independently.

### Evaluation snapshot (rubric-style)

Run `python3 -m pytest -q` and `python3 evaluate.py --strict`. Expect **all tests PASS** unless you broke the parser or data file.

**Example summary line:** *“pytest 10/10 pass; `evaluate.py` smoke 4/4 PASS; `--strict` parser + pool checks PASS; UI/CLI show **confidence** = raw score normalized by ~max achievable for parsed prefs — weak spot remains nonsense queries that still get generic defaults.”*

Each recommendation lists **Confidence** (0–1): `score / approx_max_score_for_prefs(...)` — a **relative** strength signal, not a learned probability.

---

## 🔁 Reproducibility

- Dependencies pinned in **`requirements.txt`** (`pytest`, `streamlit`).  
- **CLI:** `python3 -m src.main`  
- **UI:** `python3 -m streamlit run app.py`  
- **Tests / eval:** `python3 -m pytest -q`, `python3 evaluate.py [--strict]`  

---

## 💬 Sample interactions (concrete)

### Example 1
**Input:** "I want chill songs for studying"  
**Output (sample):**
- Midnight Coding
- Library Rain
- Focus Flow

**Why:** These songs align with chill/focused mood and lower energy-tempo profiles suited to studying.

### Example 2
**Input:** "Give me workout music"  
**Output (sample):**
- Gym Hero
- Neon Pulse
- Storm Runner

**Why:** These recommendations are high-energy tracks with faster tempo and intense or energetic mood signals.

### Example 3
**Input:** "songs like Drake"  
**Output (sample):**
- Basement Cypher
- Block Party
- Night Drive Loop

**Why:** The system maps the request to hip-hop/moody/modern-production traits and retrieves candidates with similar profile patterns.

---

## 🧠 Design Decisions and Trade-offs

- **Retrieval before scoring:** improves efficiency by reducing the candidate pool; trade-off is possible omission of borderline relevant songs.
- **Weighted rule-based scoring:** improves transparency and debuggability; trade-off is less flexibility than fully learned models.
- **Modular pipeline (parser, retriever, recommender, explainer):** makes testing and iteration easier; trade-off is added integration complexity.
- **Explainable outputs:** increase user trust and auditability; trade-off is additional logic to keep explanations aligned with ranking behavior.

---

## 🪞 Reflection

**Course checklist** (limitations/bias, misuse prevention, reliability surprises, AI collaboration—including helpful vs flawed suggestions): see **`REFLECTION_AND_ETHICS.md`**.

### Project learning
Effective systems are usually **pipelines**, not monoliths: parsing, retrieval, ranking, and explanations each fail independently—tests and step logs matter.

### AI-assisted development (Cursor)
- **How I used Cursor:** scaffolding **`matching.py`** and **`parser.py`** keyword expansions, drafting **`pytest`** cases, aligning **`README`** sections with the rubric, and iterating **`evaluate.py`** guardrails.
- **Good suggestion:** generating **structured module layouts** (`parser` → `retriever` → `recommender`) saved time and kept filenames consistent with the diagram.
- **Bad suggestion:** early drafts pushed **boolean “filter” retrieval** that dropped valid tracks (e.g. `pop` vs `indie pop`). I **rejected** that and implemented **graded relevance** in `matching.py` instead—keyword codegen needs domain checks.

### Limitations (current)
- No collaborative filtering or listening history; **cold catalog**.  
- Parser is **keyword-first**—typos and nuance need an LLM or embeddings for production.  
- **Synthetic audio features** in CSV—rankings illustrate mechanics, not Spotify-ground truth.

### Future improvements
1. Optional **LLM JSON parser** behind the same `parse_query` signature.  
2. **Embedding retrieval** over song text tags or user query.  
3. Richer **eval set** with labeled “expected genre/mood” for regression.

---

## ✅ Summary

This project evolves a traditional scoring-based recommender into a structured AI system by:

- Introducing a retrieval step (RAG)
- Improving efficiency and relevance
- Adding explainability and logging
- Implementing evaluation and testing

The system demonstrates how AI can combine retrieval, reasoning, and ranking to deliver meaningful recommendations.
