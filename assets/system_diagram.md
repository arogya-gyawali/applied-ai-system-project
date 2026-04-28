```mermaid
flowchart TB
    UI[Streamlit app.py]
    CLI[CLI: python3 -m src.main]

    AGENT[Orchestrator: run_pipeline - agent.py]

    subgraph PIPE["Pipeline stages"]
        direction TB
        ST1["1. Parser (parser.py)"]
        ST2["2. Matching (matching.py)"]
        ST3["3. Retriever (retriever.py)"]
        ST4["4. Recommender (recommender.py)"]
        ST5["5. Explainer (explainer.py)"]
    end

    DB[("Song catalog: data/songs.csv")]

    OUT["Output: top-K songs + explanations"]

    EV[evaluate.py]
    PY[pytest]

    UI --> AGENT
    CLI --> AGENT
    AGENT --> ST1 --> ST2 --> ST3 --> ST4 --> ST5 --> OUT

    ST3 <-.-> DB

    EV -.-> AGENT
    PY -.-> ST1
```

Paste **only** the contents between the outer \`\`\` fences into [mermaid.live](https://mermaid.live), then export PNG.
