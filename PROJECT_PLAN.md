# 🎵 Applied AI System Project  
## AI-Powered Music Recommendation Assistant (RAG-Based)

---

## 📌 Project Overview

This project is an AI-powered music recommendation system that generates personalized song suggestions based on user preferences such as genre, mood, and audio features (energy, tempo, valence).

The current system uses a scoring-based recommendation approach. It will be extended into a **Retrieval-Augmented Generation (RAG)** system by introducing a retrieval step before scoring and ranking.

---

## 🎯 Objectives

- Transform an existing rule-based recommender into a structured AI system  
- Introduce a retrieval layer to improve efficiency and relevance  
- Provide explainable recommendations based on user preferences  
- Implement logging, testing, and evaluation for reliability  
- Extend the system with advanced AI workflow features  

---

## ⚙️ Current System (Baseline)

### Workflow:

User Preferences -> Score Songs -> Rank -> Explain -> Output


### Implementation Details:
- Loads song data from `data/songs.csv`
- Uses `score_song()` to compute similarity scores
- Applies weighted scoring:
  - Genre match (+2.0)
  - Mood match (+1.0)
  - Feature similarity (energy, tempo, valence)
- Sorts songs by score and returns top results
- Generates explanations for each recommendation

### Limitation:
- Scores **all songs in the dataset** (no retrieval step)
- Uses structured input instead of natural language queries

---

## 🧠 Upgraded AI System (RAG-Based)

### New Workflow:

User Query
↓
Query Parser
↓
Retriever (filters relevant songs)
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

## 🧩 Components

### Parser (`parser.py`)
- Converts user input into structured preferences  
- Extracts genre, mood, and activity  

### Retriever (`retriever.py`)
- Filters songs based on user preferences  
- Reduces search space before scoring  

### Recommender (`recommender.py`)
- Computes similarity scores  
- Ranks songs based on relevance  

### Explainer (`explainer.py`)
- Generates explanations for recommendations  
- Describes why songs match user preferences  

### Main Application (`main.py`)
- Runs the system end-to-end  
- Displays results in the terminal  

---

## 🚀 Stretch Features

### 🔹 1. RAG Enhancement
- Incorporate multiple attributes:
  - Genre  
  - Mood  
  - Energy / tempo / valence  
- Improve retrieval quality using richer filtering  
- Demonstrate improved recommendation relevance  

---

### 🔹 2. Agentic Workflow (Lightweight)
- Implement step-by-step processing:
  1. Parse query  
  2. Retrieve songs  
  3. Score and rank  
  4. Generate explanation  

- Add logging for transparency:


[STEP 1] Parsing query...  
[STEP 2] Retrieving songs...  
[STEP 3] Scoring songs...  
[STEP 4] Generating explanation...


---

### 🔹 3. Evaluation / Test Harness

Create an evaluation script (`evaluate.py`) that:

- Runs predefined queries:


"chill songs"  
"workout music"  
"songs like Drake"


- Outputs structured results:


Query: chill songs -> PASS  
Query: workout music -> PASS  
Query: unknown input -> HANDLED


---

## 📁 Project Structure


applied-ai-system-final/  
|  
+-- src/  
|   +-- parser.py  
|   +-- retriever.py  
|   +-- recommender.py  
|   +-- explainer.py  
|   +-- agent.py  
|   +-- main.py  
|  
+-- data/  
+-- tests/  
+-- assets/  
+-- evaluate.py  
+-- requirements.txt  
+-- README.md


---

## 🔍 Logging & Reliability

- Logs user queries and system steps  
- Tracks number of retrieved and scored songs  
- Handles edge cases (e.g., no results found)  

---

## 🧪 Testing

- Unit tests for:
  - Scoring logic  
  - Retrieval accuracy  
- Integration testing via evaluation script  

---

## 🔁 Reproducibility

- Clear setup instructions in README  
- Dependencies listed in `requirements.txt`  
- Runs via command-line interface  

---

## 📊 Example Workflow

### Input:

"I want chill songs for studying"


### Output:

Recommended Songs:

Song A  
Song B  
Song C

Explanation:  
These songs were selected because they match the requested mood  
and have low energy and tempo, making them suitable for studying.

---

## ✅ Summary

This project evolves a traditional scoring-based recommender into a structured AI system by:

- Introducing a retrieval step (RAG)
- Improving efficiency and relevance
- Adding explainability and logging
- Implementing evaluation and testing

The system demonstrates how AI can combine retrieval, reasoning, and ranking to deliver meaningful recommendations.
