"""Tamil Nadu Agri Schemes Assistant: polished single-panel chat UI.
Replace the existing project-root app.py with this file.
"""
import base64
import json
import os
from pathlib import Path

import streamlit as st
from src.config import DATA
from src.vector_store import VectorStore
from src.hybrid_retriever import HybridRetriever
from src.llm_service import answer
from src.calendar_service import SEASONS, SOURCE

st.set_page_config(page_title="Tamil Nadu Agri Schemes Assistant", page_icon="🌾", layout="wide", initial_sidebar_state="collapsed")
ROOT = Path(__file__).resolve().parent
HERO = ROOT / "assets" / "paddy_hero.png"
image64 = base64.b64encode(HERO.read_bytes()).decode("ascii") if HERO.exists() else ""
hero_style = (f"background-image:linear-gradient(90deg,rgba(10,57,32,.84),rgba(20,83,44,.42)),url('data:image/png;base64,{image64}');" if image64 else "background:linear-gradient(110deg,#174d30,#7ea65d);")

st.markdown("""
<style>
.stApp {background:linear-gradient(150deg,#e5f3df 0%,#f8fbf3 55%,#eaf5e6 100%);color:#193e2b;font-family:'Nirmala UI','Latha','Segoe UI',sans-serif}
.block-container {max-width:1240px;padding-top:1.1rem;padding-bottom:3rem}
header[data-testid="stHeader"] {background:transparent}
.hero {border-radius:24px;padding:3.4rem 1.7rem;text-align:center;color:white;background-size:cover!important;background-position:center!important;box-shadow:0 12px 35px #234c3333;margin-bottom:1rem}
.hero h1 {font-size:clamp(1.6rem,3.5vw,3rem);font-weight:800;color:white;margin:0 0 .6rem;line-height:1.2}
.hero .ta {font-size:clamp(1.1rem,2vw,1.7rem);font-weight:750;color:#f2ffe9}
.hero .sub {font-size:.98rem;color:#edf9e7;margin-top:.65rem}
.section-title {font-size:1.25rem;font-weight:800;color:#205a37;margin:1.1rem 0 .6rem}
.stButton>button {border:1px solid #c8dfc4;border-radius:14px;background:#fff;color:#245b38;min-height:55px;font-weight:650;box-shadow:0 3px 10px #174d3012}
.stButton>button:hover {background:#e7f5df;border-color:#7cb080;color:#174d30}
[data-testid="stExpander"] {background:#ffffffdd;border:1px solid #d2e5c9;border-radius:14px}
[data-testid="stChatMessage"] {background:#ffffffdb;border:1px solid #dfebd9;border-radius:15px;margin:.45rem 0}
[data-testid="stVerticalBlockBorderWrapper"] {border-radius:20px!important}
[data-testid="stChatInput"] {border-radius:14px}
[data-testid="stAlert"] {border-radius:13px}
@media(max-width:650px){.hero{padding:2rem .8rem}.block-container{padding-left:.75rem;padding-right:.75rem}}
</style>
""", unsafe_allow_html=True)

_, lang_col = st.columns([4, 1.3], vertical_alignment="center")
with lang_col:
    language = st.selectbox("🌐 Language / மொழி", ["தமிழ்", "English"], key="language_selector")
tamil = language == "தமிழ்"

st.markdown(f'''<div class="hero" style="{hero_style}">
<h1>🌾 Tamil Nadu Agri Schemes Assistant</h1>
<div class="ta">தமிழ்நாடு வேளாண்மைத் திட்ட உதவியாளர்</div>
<div class="sub">{"விவசாயிகளுக்கான வேளாண்மைத் திட்ட தகவல்கள்" if tamil else "Explore agricultural schemes with source references"}</div>
</div>''', unsafe_allow_html=True)
st.warning("⚠️ " + ("திட்ட விவரங்கள் பழையதாக இருக்கலாம். தற்போதைய தகுதி மற்றும் மானியங்களை உள்ளூர் வேளாண்மைத் துறையில் உறுதிப்படுத்தவும்." if tamil else "Scheme information may be historical. Confirm current eligibility and benefits with your local Agriculture Department."))

pages = ["💬 Chat / உரையாடல்", "🗓️ Paddy Calendar / நெல் பருவம்"]
page = st.radio("Section", pages, horizontal=True, label_visibility="collapsed")
if page == pages[1]:
    st.markdown('<div class="section-title">🌱 நெல் சாகுபடி பருவங்கள் / Paddy Sowing Calendar</div>', unsafe_allow_html=True)
    st.caption("Indicative TNAU sowing periods. Dates depend on district, rainfall, irrigation and variety.")
    for season in SEASONS:
        with st.container(border=True):
            st.subheader(season["name"])
            st.write("Sowing: " + season["sowing"])
            month_cols = st.columns(12)
            for m, col in enumerate(month_cols, 1):
                with col:
                    st.caption(f"{m:02d}")
                    st.write("🟩" if m in season["months"] else "▫️")
            st.caption(season["note"])
    with st.container(border=True):
        st.markdown("**மேலும் தகவலுக்கு / For more information**")
        st.link_button("📖 TNAU season reference", SOURCE)
    st.info("For nursery, transplanting, crop care and harvesting, consult district-specific agricultural guidance.")
    st.stop()

st.markdown('<div class="section-title">🌿 '+("தலைப்பைத் தேர்ந்தெடுக்கவும்" if tamil else "Explore topics")+'</div>', unsafe_allow_html=True)
topics = [
    ("🌾", "Paddy seed schemes", "நெல் விதைத் திட்டங்கள்"),
    ("💰", "Subsidies and incentives", "மானியங்கள் மற்றும் ஊக்கத்தொகை"),
    ("🚜", "Farm machinery", "விவசாய இயந்திரங்கள்"),
    ("💧", "Irrigation support", "பாசன உதவி"),
    ("🛡️", "Crop insurance", "பயிர் காப்பீடு"),
    ("🏦", "Agricultural loans", "வேளாண் கடன்கள்"),
    ("📋", "Eligibility and documents", "தகுதி மற்றும் ஆவணங்கள்"),
    ("👩‍🌾", "Agriculture officer contacts", "வேளாண்மை அலுவலர்கள்"),
]
for row in range(2):
    for col, (icon, en, ta) in zip(st.columns(4, gap="small"), topics[row * 4:(row + 1) * 4]):
        with col:
            if st.button(f"{icon} {ta if tamil else en}", key=f"topic_{en}", use_container_width=True):
                st.session_state["suggested_question"] = (f"{ta} பற்றி விளக்கவும்" if tamil else f"Explain {en} for Tamil Nadu paddy farmers.")

st.markdown('<div class="section-title">⚙️ '+("விருப்ப அமைப்புகள்" if tamil else "Search preferences")+'</div>', unsafe_allow_html=True)
filters_col, retrieval_col = st.columns([2, 3], gap="medium")
with filters_col:
    with st.expander("📍 Optional farmer filters / விருப்பத் தேர்வுகள்"):
        district = st.text_input("District / மாவட்டம்", max_chars=60)
        st.selectbox("Crop / பயிர்", ["Paddy / நெல்"])
        st.selectbox("Farmer category", ["Not specified", "Small", "Marginal", "Women farmer", "Other"])
with retrieval_col:
    with st.expander("🔎 Retrieval settings / தேடல் அமைப்புகள்"):
        left, right = st.columns(2)
        with left:
            use_vector = st.toggle("Vector search", value=True)
            use_bm25 = st.toggle("BM25 search", value=True)
        with right:
            use_graph = st.toggle("Neo4j enrichment", value=False)
            show_sources = st.toggle("Show sources", value=True)
        learning = st.toggle("Learning mode", value=False)
        k = st.slider("Top K results", 1, 10, 5)

@st.cache_resource(show_spinner=False)
def load_retriever():
    path = DATA / "processed" / "chunks.json"
    chunks = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    vector = None
    if (DATA / "indexes" / "vectors.faiss").exists():
        try:
            vector = VectorStore([])
            vector.load()
        except Exception:
            vector = None
    return HybridRetriever(chunks, vector)

retriever = load_retriever()
if "messages" not in st.session_state:
    st.session_state.messages = []

# SINGLE CHAT FRAME: heading, clear, conversation and input all together.
with st.container(border=True):
    heading_col, clear_col = st.columns([5, 1], vertical_alignment="center")
    with heading_col:
        st.markdown("### 💬 " + ("உங்கள் கேள்வியைக் கேளுங்கள்" if tamil else "Ask your question"))
    with clear_col:
        if st.button("🧹 Clear", key="clear_chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input("உங்கள் கேள்வியை இங்கே எழுதுங்கள்..." if tamil else "Type your question here...", max_chars=600, key="farmer_question")
    if not question:
        question = st.session_state.pop("suggested_question", None)

    if question and question.strip():
        question = question.strip()[:600]
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)
        with st.chat_message("assistant"):
            with st.spinner("🔍 " + ("ஆதாரங்களைத் தேடுகிறது..." if tamil else "Searching evidence...")):
                try:
                    query = question + (" " + district if district else "")
                    results, stats = retriever.search(query, k, use_vector, use_bm25, use_graph)
                    response = answer(question, results, language, max_chars=int(os.getenv("MAX_CONTEXT_CHARS", "11000")))
                except Exception:
                    results, stats = [], {"counts": {}}
                    response = "தேடலில் சிக்கல் உள்ளது. தரவு மற்றும் அமைப்புகளைச் சரிபார்க்கவும்." if tamil else "Search unavailable. Check prepared data and retrieval settings."
            st.markdown(response)
            if show_sources:
                with st.expander("📚 Sources / ஆதாரங்கள்"):

                    unique_sources = {}

                    for item in results:
                        url = item.get("source_url", "").strip()

                        if url and url not in unique_sources:
                            unique_sources[url] = item

                    if unique_sources:
                        for i, (url, item) in enumerate(
                            unique_sources.items(), start=1
                        ):
                            st.markdown(
                                f"**{url}"
                            )

                            st.caption(
                                f"Retrieved: {item.get('retrieved_date', 'Unknown')} | "
                                f"Status: {item.get('status', 'Unverified')}"
                            )
                    else:
                        st.info("No source references available.")
            if learning:
                with st.expander("🧠 Learning: retrieval evidence"):
                    st.json(stats)
                    st.json([{"id": r["id"], "score": r["rrf_score"], "retrievers": r["retrievers"], "text": r["text"][:450], "graph_relation": r.get("graph_relation")} for r in results])
        st.session_state.messages.append({"role": "assistant", "content": response})

if not (DATA / "processed" / "chunks.json").exists():
    st.info("No prepared data found. Run `python -m scripts.prepare` from the project folder.")
st.markdown("<p style='text-align:center;color:#56785e;font-size:.85rem;margin-top:1.4rem'>🌾 Learning prototype · Verify all scheme details with official departments.</p>", unsafe_allow_html=True)
