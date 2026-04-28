import streamlit as st

from src.explainer import format_explanation
from src.parser import parse_query
from src.recommender import load_songs, recommend_songs, recommendation_confidence
from src.retriever import retrieve_candidates


st.set_page_config(page_title="Music Recommender", page_icon="🎵", layout="wide")

st.markdown(
    """
    <style>
    /* Larger, easier-to-read query area */
    .stTextArea textarea {
        min-height: 220px !important;
        font-size: 1.1rem !important;
        line-height: 1.5 !important;
        padding-top: 0.75rem !important;
    }
    /* Tighten default top padding so the query sits near the top */
    .block-container {
        padding-top: 1rem !important;
        max-width: 100% !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🎵 Music recommendation assistant")
st.caption("RAG-style flow: parse → retrieve → score / rank → explain")


@st.cache_data
def _load_catalog():
    return load_songs("data/songs.csv")


songs = _load_catalog()
if not songs:
    st.error("Could not load `data/songs.csv`.")
    st.stop()

st.markdown("##### What do you want to listen to?")

user_query = st.text_area(
    "Natural language query",
    label_visibility="collapsed",
    value="chill lofi songs for studying",
    height=240,
    placeholder=(
        "Describe your vibe in your own words — e.g. high-energy workout hip hop, "
        "calm jazz for reading, synthwave night drive..."
    ),
    help="This box uses the full width of the page. Write as much detail as you like.",
)

ctrl1, ctrl2, ctrl3 = st.columns((1.15, 1.15, 2.6), gap="large")
with ctrl1:
    top_k = st.slider("Top K recommendations", min_value=1, max_value=15, value=5)
with ctrl2:
    retrieval_limit = st.slider("Retriever candidate pool", min_value=5, max_value=50, value=18)
with ctrl3:
    run_button = st.button("Run recommender", type="primary", use_container_width=True)

st.caption(
    "**Top K** — how many songs to show. **Candidate pool** — how many songs are shortlisted "
    "before ranking (often several × Top K)."
)

st.markdown("---")

if run_button:
    st.subheader("Pipeline trace")
    st.write("[STEP 1] Parsing query...")
    prefs = parse_query(user_query)
    st.json(prefs)

    st.write("[STEP 2] Retrieving songs...")
    candidates = retrieve_candidates(prefs, songs, limit=int(retrieval_limit))
    st.info(f"Retrieved {len(candidates)} candidates from {len(songs)} total songs.")

    st.write("[STEP 3] Scoring and ranking songs...")
    ranked = recommend_songs(prefs, candidates, k=int(top_k))

    st.write("[STEP 4] Generating explanations...")
    if not ranked:
        st.warning("No recommendations generated. Try a broader query.")
    else:
        st.subheader("Recommendations")
        for idx, (song, score, explanation) in enumerate(ranked, start=1):
            reasons = explanation.split(" | ") if explanation else []
            pretty_explanation = format_explanation(song, reasons, prefs)
            conf = recommendation_confidence(score, prefs)
            with st.container(border=True):
                st.markdown(f"**{idx}. {song['title']}** by {song['artist']}")
                st.write(f"Genre: {song['genre']} | Mood: {song['mood']}")
                st.write(f"Score: {score:.2f}  |  **Confidence:** {conf:.2f} *(score vs ~max for your parsed prefs)*")
                st.write(f"Why this song: {pretty_explanation}")
else:
    st.info("Enter a query in the box above, adjust **Top K** / **Candidate pool** if you want, then click **Run recommender**.")
