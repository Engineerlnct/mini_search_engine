import os
import re
import time
import streamlit as st
from engine.index import SearchIndex
from engine.trie import AutocompleteTrie
from engine.parser import tokenize
from engine.parser import extract_text, tokenize


st.set_page_config(
    page_title="Mini Document Search Engine", page_icon="🔍", layout="wide"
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
            if filename.endswith((".txt", ".md", ".py")):
                filepath = os.path.join(sample_dir, filename)
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                    tokens = index.add_document(filename, f.read())
                    for token in tokens:
                        trie.insert(token)

    return index, trie


index, trie = load_engine()

# --- Sidebar: Upload Custom Documents & Index Stats ---
with st.sidebar:
    st.header("📂 Document Corpus")
    uploaded_files = st.file_uploader(
        "Upload files (TXT, MD, PY, PDF, DOCX, CSV, XLSX)",
        type=["txt", "md", "py", "pdf", "docx", "csv", "xlsx"],
        accept_multiple_files=True,
    )

if uploaded_files:
    for uploaded_file in uploaded_files:
        if uploaded_file.name not in index.documents:
            content = extract_text(uploaded_file.name, uploaded_file.read())
            tokens = index.add_document(uploaded_file.name, content)
            for token in tokens:
                trie.insert(token)
    st.success(f"Indexed {len(uploaded_files)} uploaded file(s)!")

    st.divider()
    st.subheader("📊 Engine Metrics")
    col1, col2 = st.columns(2)
    col1.metric("Documents", len(index.documents))
    col2.metric("Unique Terms", len(index.inverted_index))

    with st.expander("View Indexed Files"):
        for doc in index.documents:
            st.write(f"• `{doc}`")

# --- Main Interface ---
st.title("🔍 Mini Document Search Engine")
st.caption(
    "Powered by a custom **Prefix Trie** (O(L) autocomplete) and **Inverted Index** with **TF-IDF ranking**."
)

query = st.text_input(
    "Search documents...",
    placeholder="Try typing: binary, trie, inverted index, sliding window...",
)

# Real-time Trie Autocomplete for the last word being typed
if query.strip():
    last_word = query.strip().split()[-1]
    suggestions = trie.suggest(last_word, limit=5)
    # Filter out exact match if user already finished typing the word
    suggestions = [s for s in suggestions if s != last_word.lower()]
    if suggestions:
        st.markdown(
            "💡 **Trie Autocomplete Suggestions:** "
            + " · ".join(f"`{s}`" for s in suggestions)
        )

# Execute Ranked Search with Latency Timer
if query.strip():
    start_time = time.perf_counter()
    results = index.search(query)
    elapsed_ms = (time.perf_counter() - start_time) * 1000

    st.divider()
    if results:
        st.write(
            f"Found **{len(results)}** matching document(s) in **{elapsed_ms:.3f} ms**:"
        )
        for doc_name, score in results:
            with st.container(border=True):
                c1, c2 = st.columns([4, 1])
                c1.subheader(f"📄 {doc_name}")
                c2.metric("TF-IDF Score", f"{score:.4f}")
                st.markdown(highlight_terms(index.documents[doc_name], query))
    else:
        st.warning(f"No matches found for '{query}' (searched in {elapsed_ms:.3f} ms).")
