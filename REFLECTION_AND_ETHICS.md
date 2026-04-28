# Reflection and Ethics: Thinking Critically About This AI System

AI isn’t only about what works in the lab—it’s also about what’s responsible when real people use or rely on outputs. This document answers the course prompts directly. Related technical limits also appear in **`README.md`** (Reflection, Testing Summary) and **`model_card.md`** (Limitations and Bias).

---

## 1. What are the limitations or biases in your system?

**Limits**

- **Keyword-first parser.** Natural language is interpreted through phrases and regex patterns (`parser.py`). Unusual wording, sarcasm, mixed intents, or typos may map to neutral defaults or the wrong mood branch despite layered “goal vs. situation” rules.
- **Small, fixed catalog.** Recommendations can only rank songs in `data/songs.csv`; genres, languages, and cultures outside that table are invisible to the pipeline.
- **Synthetic audio features.** Energy, tempo, valence, etc. are demonstration fields—not measured from audio—so rankings illustrate mechanics rather than objective acoustics.
- **No personalization over time.** There is no collaborative filtering or listening history; “confidence” scores are relative rule scores, not calibrated probabilities.

**Biases / fairness considerations**

- **Genre and mood labels** encode simplified stereotypes (e.g. “workout” → high energy). Users whose taste doesn’t match those stereotypes may see systematically skewed suggestions.
- **Catalog bias:** whichever artists and genres appear in the CSV disproportionately shape what “good” looks like for retrieval and scoring.

---

## 2. Could your AI be misused, and how would you prevent that?

**Possible misuses**

- **Substituting for mental-health care.** Emotional queries (heartbreak, depression wording) might be misread as entertainment tuning only; treating playlists as therapy could delay appropriate help.
- **Over-trusting explanations.** Reasons are templated from matched features—they read plausible even when the parse or catalog match is weak.
- **Stereotype reinforcement.** Hard-coded mappings could reinforce narrow genre–activity associations if extended without review.

**Mitigations (design + future)**

- Keep **transparent labeling**: UI/README clarify rule-based retrieval + scoring, not clinical advice.
- Treat **confidence** as *relative fit to parsed prefs*, not medical or factual certainty—already documented in README.
- Add clear **disclaimers** in the product (“not therapy / not crisis support”) if used beyond the classroom.
- For deployment: **logging without storing sensitive queries**, optional **rate limits**, and **human escalation** paths for crisis keywords would be appropriate—out of scope for this codebase but worth naming.

---

## 3. What surprised you while testing your AI’s reliability?

**Surprises**

- **Failures clustered at the parser**, not only at ranking: small wording changes (“cheer up” vs “cheer me up”) could swing perceived mood until intent layering and tests were tightened—good regression tests caught unintended changes (`evaluate.py --strict`, pytest).
- **Passing smoke tests ≠ subjective quality.** End-to-end PASS proved nothing crashed; whether suggestions “felt right” still required manual tries—surprising how much human judgment remained necessary with a heuristic stack.
- **Retrieval pool size mattered.** Scoring every song vs. shortlisting first trades recall for speed; tuning candidate counts exposed edge cases where relevant tracks sat just outside the pool.

---

## 4. Describe your collaboration with AI during this project

**Course framing:** Identify one helpful suggestion and one flawed or incorrect suggestion.

### Helpful suggestion (AI-assisted tooling, e.g. Cursor)

Structured scaffolding for the pipeline (**parser → matching → retriever → recommender → explainer**) and boilerplate for **`pytest`** / **`evaluate.py`** accelerated iteration and kept filenames aligned with the architecture diagram—especially useful when expanding keyword lists and retrieval relevance without rewriting the whole stack each time.

### Flawed or incorrect suggestion

An early draft leaned toward **hard filter-style retrieval** (dropping tracks unless keywords matched strictly). That would have excluded reasonable matches (e.g. “indie pop” vs “pop”). The better fix—**graded relevance** in `matching.py` rather than binary filtering—came from domain reasoning and manual checks, not from accepting the first codegen answer uncritically.

**Lesson:** Treat AI suggestions as drafts to verify against tests, sample queries, and fairness/coverage intuition—especially for anything users say in natural language.

---

## Cross-references

| Topic | Where to read more |
|--------|---------------------|
| Limitations & bias (model framing) | `model_card.md` §6 |
| Reflection snippet & reproducibility | `README.md` → Reflection, Testing Summary |
| System behavior | `README.md` architecture sections |
