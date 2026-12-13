from engine.index import SearchIndex
from engine.parser import tokenize
from engine.trie import AutocompleteTrie


def test_tokenizer_removes_stopwords_and_punctuation():
    tokens = tokenize("The Binary-Tree is fast, clean, and O(log n)!")
    assert tokens == ["binary", "tree", "fast", "clean", "log"]


def test_inverted_index_ranking():
    idx = SearchIndex()
    idx.add_document("doc1.txt", "Python backend APIs with FastAPI")
    idx.add_document("doc2.txt", "Binary search trees and tries in Python")

    results = idx.search("binary trie")
    assert len(results) == 1
    assert results[0][0] == "doc2.txt"
    assert results[0][1] > 0


def test_document_removal():
    idx = SearchIndex()
    idx.add_document("temp.txt", "temporary data structure")
    assert len(idx.documents) == 1

    idx.remove_document("temp.txt")
    assert len(idx.documents) == 0
    assert idx.search("temporary") == []


def test_trie_autocomplete_frequency_order():
    trie = AutocompleteTrie()
    for word in ["tree", "trie", "trie", "traversal", "binary"]:
        trie.insert(word)

    suggestions = trie.suggest("tr")
    assert suggestions[0] == "trie"  # Most frequent comes first
    assert set(suggestions) == {"trie", "tree", "traversal"}
    assert trie.suggest("xyz") == []
