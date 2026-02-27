"""
Hierarchical Input Classifier for Pet Robot.

Two-level classification:
  Level 1: ACTION vs QUERY
  Level 2: Sub-type (FEED, PET, PLAY, COMMAND, WELCOME, COMPLIMENT,
                      GENERAL_QUERY, PERSONAL_PET, PERSONAL_USER, COMPLEX_QUERY)
"""

import re


class InputClassifier:
    """Classifies text input into type + subtype for function routing."""

    # --- ACTION KEYWORDS ---
    _ACTION_PATTERNS = {
        "FEED": [
            "treat", "food", "snack", "eat", "hungry", "feed",
            "give treat", "have a treat"
        ],
        "PET": [
            "pet you", "stroke", "rub", "scratch", "pat",
            "petting", "touch"
        ],
        "PLAY": [
            "play", "game", "toy", "fun", "chase", "fetch",
            "let's play", "wanna play"
        ],
        "COMMAND": [
            "stop", "come here", "sit", "stay", "quiet",
            "shut up", "go away", "leave me", "down boy", "no "
        ],
    }

    # --- QUERY: WELCOME ---
    _WELCOME_PATTERNS = [
        "hi", "hello", "hey", "sup", "yo", "howdy",
        "good morning", "good evening", "good night",
        "what's up", "whats up", "greetings"
    ]

    # --- QUERY: COMPLIMENT ---
    _COMPLIMENT_PATTERNS = [
        "cute", "adorable", "sweet", "good boy", "good girl",
        "love you", "i love", "you're the best", "you are the best",
        "beautiful", "pretty", "amazing", "awesome", "wonderful",
        "smart", "clever", "best pet", "so cool", "you rock",
        "proud of you", "well done", "great job", "nice"
    ]

    # --- QUERY: PERSONAL_PET (about the pet) ---
    _PERSONAL_PET_PATTERNS = [
        "how are you", "how do you feel", "are you okay",
        "are you hungry", "are you tired", "are you sleepy",
        "your mood", "your energy", "your name",
        "what did you eat", "what did you do",
        "do you like me", "do you love me",
        "what's your favorite", "who is your favorite",
        "tell me about yourself", "about yourself"
    ]

    # --- QUERY: PERSONAL_USER (about the user's stored data) ---
    _PERSONAL_USER_PATTERNS = [
        "my mood", "my emotion", "my feeling",
        "how was i", "how am i", "how have i been",
        "my history", "my data", "my past",
        "remember me", "what do you know about me",
        "my state", "about me", "my info",
        "how i felt", "was i happy", "was i sad", "was i angry"
    ]

    # --- QUERY: GENERAL (lighter questions) ---
    _GENERAL_PATTERNS = [
        "tell me a joke", "tell me a story", "tell me something",
        "what time", "whats the time", "what day",
        "thank you", "thanks", "okay", "sure", "alright"
    ]

    # --- QUERY: COMPLEX indicators ---
    _COMPLEX_STARTERS = [
        "explain", "describe", "define", "calculate", "solve",
        "help me", "teach me", "show me how",
        "what is the", "what are the", "how does",
        "why does", "why is", "why are",
        "compare", "analyze", "summarize",
        "write", "create", "generate", "code"
    ]

    _QUESTION_WORDS = [
        "what", "why", "how", "when", "where", "who",
        "which", "whose", "whom",
        "can you", "could you", "would you", "should",
        "is it", "are there", "do you know", "does"
    ]

    def classify(self, text):
        """
        Classify text into type + subtype.

        Returns:
            dict with keys: type, subtype, confidence
        """
        if not text or not text.strip():
            return {"type": "QUERY", "subtype": "GENERAL_QUERY", "confidence": 0.0}

        text_lower = text.lower().strip()
        text_lower = re.sub(r'[^\w\s]', '', text_lower)  # Remove punctuation
        word_count = len(text_lower.split())

        # === QUERY subtypes checked FIRST (they are more specific) ===
        # Personal pet / personal user patterns are checked before
        # action keywords to avoid "are you hungry" -> FEED
        query_result = self._classify_query(text_lower, word_count)
        if query_result["confidence"] >= 0.85:
            return query_result

        # === ACTION check ===
        action_result = self._check_action(text_lower)
        if action_result:
            return action_result

        # === Fallback to query result ===
        return query_result

    def _check_action(self, text):
        """Check if text is an action command."""
        for subtype, patterns in self._ACTION_PATTERNS.items():
            for pattern in patterns:
                if pattern in text:
                    return {
                        "type": "ACTION",
                        "subtype": subtype,
                        "confidence": 0.9
                    }
        return None

    def _classify_query(self, text, word_count):
        """Sub-classify a query into its specific type."""

        # --- COMPLIMENT (check before WELCOME so 'I love you' doesn't match 'yo') ---
        for pattern in self._COMPLIMENT_PATTERNS:
            if pattern in text:
                return {
                    "type": "QUERY",
                    "subtype": "COMPLIMENT",
                    "confidence": 0.85
                }

        # --- PERSONAL_PET (about the pet — check before WELCOME) ---
        for pattern in self._PERSONAL_PET_PATTERNS:
            if pattern in text:
                return {
                    "type": "QUERY",
                    "subtype": "PERSONAL_PET",
                    "confidence": 0.9
                }

        # --- PERSONAL_USER (about user's stored data — check before WELCOME) ---
        for pattern in self._PERSONAL_USER_PATTERNS:
            if pattern in text:
                return {
                    "type": "QUERY",
                    "subtype": "PERSONAL_USER",
                    "confidence": 0.9
                }

        # --- WELCOME (short greetings) ---
        if word_count <= 3:
            for pattern in self._WELCOME_PATTERNS:
                if pattern in text or text.startswith(pattern):
                    return {
                        "type": "QUERY",
                        "subtype": "WELCOME",
                        "confidence": 0.95
                    }

        # --- GENERAL (lighter questions — check before COMPLEX) ---
        for pattern in self._GENERAL_PATTERNS:
            if pattern in text:
                return {
                    "type": "QUERY",
                    "subtype": "GENERAL_QUERY",
                    "confidence": 0.8
                }

        # --- COMPLEX_QUERY (detailed questions, explanations) ---
        for starter in self._COMPLEX_STARTERS:
            if text.startswith(starter) or f" {starter}" in text:
                return {
                    "type": "QUERY",
                    "subtype": "COMPLEX_QUERY",
                    "confidence": 0.85
                }

        # --- GENERAL_QUERY (questions with question words) ---
        for qword in self._QUESTION_WORDS:
            if text.startswith(qword) or f" {qword} " in text:
                return {
                    "type": "QUERY",
                    "subtype": "GENERAL_QUERY",
                    "confidence": 0.75
                }

        # --- FALLBACK ---
        # Short = general, long = complex
        if word_count <= 3:
            return {"type": "QUERY", "subtype": "GENERAL_QUERY", "confidence": 0.5}
        else:
            return {"type": "QUERY", "subtype": "COMPLEX_QUERY", "confidence": 0.5}


# --- SELF TEST ---
if __name__ == "__main__":
    c = InputClassifier()

    tests = [
        # (input_text, expected_type, expected_subtype)
        ("hi", "QUERY", "WELCOME"),
        ("hello there", "QUERY", "WELCOME"),
        ("good morning", "QUERY", "WELCOME"),
        ("you are so cute", "QUERY", "COMPLIMENT"),
        ("good boy", "QUERY", "COMPLIMENT"),
        ("I love you", "QUERY", "COMPLIMENT"),
        ("give me a treat", "ACTION", "FEED"),
        ("let's play", "ACTION", "PLAY"),
        ("stop that", "ACTION", "COMMAND"),
        ("come here", "ACTION", "COMMAND"),
        ("how are you feeling", "QUERY", "PERSONAL_PET"),
        ("are you hungry", "QUERY", "PERSONAL_PET"),
        ("how was I feeling yesterday", "QUERY", "PERSONAL_USER"),
        ("my mood history", "QUERY", "PERSONAL_USER"),
        ("what do you know about me", "QUERY", "PERSONAL_USER"),
        ("what is the capital of France", "QUERY", "COMPLEX_QUERY"),
        ("explain quantum physics", "QUERY", "COMPLEX_QUERY"),
        ("tell me a joke", "QUERY", "GENERAL_QUERY"),
        ("what time is it", "QUERY", "GENERAL_QUERY"),
    ]

    print("=== INPUT CLASSIFIER TESTS ===\n")
    passed = 0
    for text, exp_type, exp_sub in tests:
        r = c.classify(text)
        ok = r["type"] == exp_type and r["subtype"] == exp_sub
        status = "✅" if ok else "❌"
        if ok:
            passed += 1
        print(f'  {status} "{text}"')
        print(f'       -> {r["type"]}/{r["subtype"]} (conf={r["confidence"]:.2f})')
        if not ok:
            print(f'       EXPECTED: {exp_type}/{exp_sub}')
    print(f"\n{passed}/{len(tests)} passed")
