# 🔍 Mini Document Search Engine

A fast, in-memory document search engine built from scratch in Python using a **Prefix Trie** for real-time autocomplete and an **Inverted Index** with **TF-IDF ranking** for relevant document retrieval.

🔗 **Live Demo:** [](https://trie-search-engine.streamlit.app/)

## ✨ Features
- **O(L) Prefix Autocomplete:** Custom Trie data structure ranks prefix completions by term frequency in real time.
- **TF-IDF Ranked Search:** Inverted index maps tokens to documents and computes smoothed Term Frequency–Inverse Document Frequency scores.
- **Dynamic Corpus Ingestion:** Comes pre-loaded with sample technical notes and supports live `.txt`, `.md`, and `.py` file uploads.
- **Latency Benchmarking & Highlighting:** Tracks query execution time in milliseconds and bolds matching terms in snippets.

## 🏗️ Architecture
```text
mini_search_engine/
├── app.py              # Streamlit web interface & latency metrics
├── engine/
│   ├── parser.py       # Regex tokenization & stop-word filtering
│   ├── index.py        # Inverted index & TF-IDF scoring algorithm
│   └── trie.py         # Frequency-ranked Prefix Trie
├── sample_docs/        # Pre-loaded corpus for instant testing
└── tests/
    └── test_engine.py  # Pytest unit tests
```

## 🚀 Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## 🧪 Run Tests
```bash
python -m pytest
```
