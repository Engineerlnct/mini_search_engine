import math
from collections import defaultdict
from engine.parser import tokenize


class SearchIndex:
    def __init__(self):
        # Maps word -> {doc_name: term_frequency_count}
        self.inverted_index: dict[str, dict[str, int]] = defaultdict(
            lambda: defaultdict(int)
        )
        # Stores raw document text for snippet previews: {doc_name: raw_text}
        self.documents: dict[str, str] = {}
        # Stores total token count per document for TF normalization
        self.doc_lengths: dict[str, int] = {}

    def add_document(self, doc_name: str, content: str) -> list[str]:
        """
        Tokenizes and indexes a document. Returns the extracted tokens
        so they can also be fed into the Trie for autocomplete.
        """
        # If re-indexing an existing document name, remove old entries first
        if doc_name in self.documents:
            self.remove_document(doc_name)

        tokens = tokenize(content)
        self.documents[doc_name] = content
        self.doc_lengths[doc_name] = len(tokens)

        for token in tokens:
            self.inverted_index[token][doc_name] += 1

        return tokens

    def remove_document(self, doc_name: str) -> None:
        """Removes a document cleanly from the index."""
        if doc_name not in self.documents:
            return

        del self.documents[doc_name]
        del self.doc_lengths[doc_name]

        empty_words = []
        for word, doc_map in self.inverted_index.items():
            if doc_name in doc_map:
                del doc_map[doc_name]
            if not doc_map:
                empty_words.append(word)

        for word in empty_words:
            del self.inverted_index[word]

    def search(self, query: str) -> list[tuple[str, float]]:
        """
        Searches the index using TF-IDF scoring.
        Returns a list of (doc_name, score) sorted highest score first.
        """
        query_tokens = tokenize(query)
        if not query_tokens or not self.documents:
            return []

        total_docs = len(self.documents)
        scores: dict[str, float] = defaultdict(float)

        for token in query_tokens:
            if token not in self.inverted_index:
                continue

            matching_docs = self.inverted_index[token]
            # Smoothed IDF formula to prevent division by zero
            idf = math.log((total_docs + 1) / (len(matching_docs) + 1)) + 1.0

            for doc_name, count in matching_docs.items():
                doc_len = self.doc_lengths[doc_name]
                if doc_len > 0:
                    tf = count / doc_len
                    scores[doc_name] += tf * idf

        # Sort by score descending
        return sorted(scores.items(), key=lambda item: item[1], reverse=True)
