import os
import re
import time

import streamlit as st

from engine.index import SearchIndex
from engine.parser import extract_text, tokenize
from engine.trie import AutocompleteTrie

st.set_page_config(
    page_title="DocSearch | Mini Search Engine", page_icon="🔍", layout="centered"
)


def highlight_terms(text: str, query: str) -> str:
    """Highlights matching query tokens in bold inside the preview snippet."""
    tokens = set(tokenize(query))
    if not tokens:
        return text
    pattern = re.compile(
        r"\b(" + "|".join(re.escape(t) for t in tokens) + r")\b", re.IGNORECASE
    )
    return pattern.sub(r"**\1**", text)


@st.cache_resource
def load_engine():
    """Initializes the SearchIndex and AutocompleteTrie with sample_docs."""
    index = SearchIndex()
    trie = AutocompleteTrie()

    sample_dir = "sample_docs"
    if os.path.exists(sample_dir):
        for filename in os.listdir(sample_dir):
            filepath = os.path.join(sample_dir, filename)
            if os.path.isfile(filepath):
                with open(filepath, "rb") as f:
                    content = extract_text(filename, f.read())
                tokens = index.add_document(filename, content)
                for token in tokens:
                    trie.insert(token)

    return index, trie


index, trie = load_engine()

# Initialize session state for clickable search pills & autocomplete
if "search_query" not in st.session_state:
    st.session_state.search_query = ""


def set_query(new_query: str):
    st.session_state.search_query = new_query


# --- Sidebar: Upload & Corpus Management ---
with st.sidebar:
    st.header("📂 Your Documents")
    st.caption(
        "Upload PDFs, Word docs, Excel/CSV sheets, or text/code files to search them instantly."
    )

    uploaded_files = st.file_uploader(
        "Add files to search",
        type=["txt", "md", "py", "pdf", "docx", "csv", "xlsx"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )

    if uploaded_files:
        added = 0
        for uploaded_file in uploaded_files:
            if uploaded_file.name not in index.documents:
                content = extract_text(uploaded_file.name, uploaded_file.read())
                tokens = index.add_document(uploaded_file.name, content)
                for token in tokens:
                    trie.insert(token)
                added += 1
        if added:
            st.success(f"Added {added} new file(s)!")

    st.divider()
    c1, c2 = st.columns(2)
    c1.metric("Indexed Files", len(index.documents))
    c2.metric("Keywords", len(index.inverted_index))

    with st.expander("📄 View All Indexed Files", expanded=False):
        for doc in index.documents:
            st.write(f"• `{doc}`")

# --- Main Hero Search Area ---
st.markdown("<h1 style='text-align: center;'>🔍 DocSearch</h1>", unsafe_allow_html=True)
st.markdown(
    "<p style='text-align: center; color: gray;'>Instant document search powered by a Prefix Trie & TF-IDF Inverted Index</p>",
    unsafe_allow_html=True,
)

# Search Bar + Clear Button
search_col, clear_col = st.columns([5, 1])
with search_col:
    query = st.text_input(
        "Search",
        key="search_query",
        placeholder="Type a keyword (e.g., binary, trie, python)...",
        label_visibility="collapsed",
    )
with clear_col:
    if st.button("Clear", use_container_width=True):
        set_query("")
        st.rerun()

# --- Interactive Trie Autocomplete Buttons ---
if query.strip():
    words = query.strip().split()
    last_word = words[-1]
    suggestions = [
        s for s in trie.suggest(last_word, limit=4) if s != last_word.lower()
    ]

    if suggestions:
        st.caption("✨ **Autocomplete (click to complete):**")
        cols = st.columns(len(suggestions))
        for i, suggestion in enumerate(suggestions):
            completed_query = " ".join(words[:-1] + [suggestion])
            cols[i].button(
                f"🔍 {suggestion}",
                key=f"ac_{suggestion}",
                on_click=set_query,
                args=(completed_query,),
                use_container_width=True,
            )

# --- Empty State: One-Click Demo Searches & Simple Guide ---
if not query.strip():
    st.caption("👆 **Try a one-click sample search:**")
    sample_queries = ["binary tree", "inverted index", "sliding window", "autocomplete"]
    pill_cols = st.columns(len(sample_queries))
    for i, sq in enumerate(sample_queries):
        pill_cols[i].button(
            sq,
            key=f"pill_{sq}",
            on_click=set_query,
            args=(sq,),
            use_container_width=True,
        )

    st.divider()
    st.subheader("How it works in 3 simple steps")
    step1, step2, step3 = st.columns(3)
    step1.info(
        "**1. Pre-Indexed**\n\nSample notes are already loaded, or upload your own PDFs/Docs on the left."
    )
    step2.info(
        "**2. Type or Click**\n\nStart typing for live Trie autocomplete, or click any sample search above."
    )
    step3.info(
        "**3. Ranked Results**\n\nBest matches appear first using TF-IDF relevance scoring in milliseconds."
    )

# --- Search Results ---
else:
    start_time = time.perf_counter()
    results = index.search(query)
    elapsed_ms = (time.perf_counter() - start_time) * 1000

    st.divider()
    if results:
        st.caption(
            f"⚡ Found **{len(results)}** matching document(s) in **{elapsed_ms:.3f} ms**"
        )

        for rank, (doc_name, score) in enumerate(results, start=1):
            with st.container(border=True):
                top_left, top_right = st.columns([4, 1])
                top_left.markdown(f"### #{rank} 📄 {doc_name}")
                top_right.metric("Relevance", f"{score:.2f}")

                raw_text = index.documents[doc_name].strip()
                preview = raw_text[:300] + ("..." if len(raw_text) > 300 else "")
                st.markdown(highlight_terms(preview, query))

                if len(raw_text) > 300:
                    with st.expander("Read full document"):
                        st.markdown(highlight_terms(raw_text, query))
    else:
        st.warning(
            f"No documents matched **'{query}'** (searched in {elapsed_ms:.3f} ms). Try another keyword or upload more files in the sidebar."
        )
