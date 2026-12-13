class TrieNode:
    def __init__(self):
        self.children: dict[str, "TrieNode"] = {}
        self.is_end_of_word: bool = False
        # Tracks how often this word appears across documents for ranking suggestions
        self.frequency: int = 0


class AutocompleteTrie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        """Inserts a normalized word into the Trie and increments its frequency."""
        word = word.lower().strip()
        if not word:
            return

        node = self.root
        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]

        node.is_end_of_word = True
        node.frequency += 1

    def suggest(self, prefix: str, limit: int = 5) -> list[str]:
        """
        Returns up to `limit` words starting with `prefix`,
        ordered by highest frequency first (then alphabetically).
        """
        prefix = prefix.lower().strip()
        if not prefix:
            return []

        # Step 1: Traverse down to the end of the prefix
        node = self.root
        for char in prefix:
            if char not in node.children:
                return []
            node = node.children[char]

        # Step 2: DFS from that node to collect all complete words underneath
        matches: list[tuple[str, int]] = []
        self._dfs(node, prefix, matches)

        # Sort by frequency descending, then alphabetically
        matches.sort(key=lambda item: (-item[1], item[0]))
        return [word for word, _ in matches[:limit]]

    def _dfs(
        self, node: TrieNode, current_word: str, matches: list[tuple[str, int]]
    ) -> None:
        if node.is_end_of_word:
            matches.append((current_word, node.frequency))

        for char, child_node in node.children.items():
            self._dfs(child_node, current_word + char, matches)
