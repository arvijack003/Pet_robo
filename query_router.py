"""
LLM-Powered Query Router — Unified classifier for all input routing.

Replaces the keyword-based InputClassifier with a single LLM call that
determines:
  1. Input type:    ACTION or QUERY
  2. Input subtype: FEED, PET, PLAY, COMMAND, WELCOME, COMPLIMENT,
                    PERSONAL_PET, PERSONAL_USER, GENERAL_QUERY, COMPLEX_QUERY
  3. RAG decision:  NONE, PERSONAL, GENERAL, BOTH

Falls back to keyword matching if LLM is unavailable.
"""

import os
import re
import json
import requests
from typing import Dict, Any, Optional


# --- Classification prompt ---
_ROUTER_SYSTEM_PROMPT = """You are a query classifier. Given a message, respond with ONLY a JSON object.

Format: {"type": "<TYPE>", "subtype": "<SUBTYPE>", "rag": "<RAG>"}

TYPE: ACTION or QUERY

SUBTYPE options:
- ACTION subtypes: FEED, PET, PLAY, COMMAND
- QUERY subtypes: WELCOME, COMPLIMENT, PERSONAL_PET, PERSONAL_USER, GENERAL_QUERY, COMPLEX_QUERY

RAG: NONE, PERSONAL, GENERAL, or BOTH

Rules:
- ACTION always has rag=NONE
- WELCOME/COMPLIMENT always has rag=NONE
- subtype MUST be one of the exact values listed above

Examples:
User: "hi there" -> {"type": "QUERY", "subtype": "WELCOME", "rag": "NONE"}
User: "give me a treat" -> {"type": "ACTION", "subtype": "FEED", "rag": "NONE"}
User: "how are you feeling" -> {"type": "QUERY", "subtype": "PERSONAL_PET", "rag": "NONE"}
User: "explain quantum physics" -> {"type": "QUERY", "subtype": "COMPLEX_QUERY", "rag": "GENERAL"}
User: "hey how's it going" -> {"type": "QUERY", "subtype": "WELCOME", "rag": "NONE"}
User: "you're so cute" -> {"type": "QUERY", "subtype": "COMPLIMENT", "rag": "NONE"}
User: "tell me a joke" -> {"type": "QUERY", "subtype": "GENERAL_QUERY", "rag": "NONE"}
User: "what did I write in my notes" -> {"type": "QUERY", "subtype": "PERSONAL_USER", "rag": "PERSONAL"}
User: "let's play" -> {"type": "ACTION", "subtype": "PLAY", "rag": "NONE"}

Respond with ONLY the JSON. No explanation."""


class QueryRouter:
    """LLM-powered unified query classifier and RAG router."""

    # --- Keyword fallback patterns (from old InputClassifier) ---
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

    _WELCOME_PATTERNS = [
        "hi", "hello", "hey", "sup", "yo", "howdy",
        "good morning", "good evening", "good night",
        "what's up", "whats up", "greetings",
        "how's it going", "hows it going", "how's all going",
        "how are things", "what's going on", "whats going on",
        "how's everything", "hey buddy", "hey there",
    ]

    _COMPLIMENT_PATTERNS = [
        "cute", "adorable", "sweet", "good boy", "good girl",
        "love you", "i love", "you're the best", "you are the best",
        "beautiful", "pretty", "amazing", "awesome", "wonderful",
        "smart", "clever", "best pet", "so cool", "you rock",
        "proud of you", "well done", "great job", "nice"
    ]

    _PERSONAL_PET_PATTERNS = [
        "how are you", "how do you feel", "are you okay",
        "are you hungry", "are you tired", "are you sleepy",
        "your mood", "your energy", "your name",
        "what did you eat", "what did you do",
        "do you like me", "do you love me",
        "what's your favorite", "who is your favorite",
        "tell me about yourself", "about yourself",
        "how's all going for you", "how are you doing",
        "how you doing", "hows everything with you",
    ]

    _PERSONAL_USER_PATTERNS = [
        "my mood", "my emotion", "my feeling",
        "how was i", "how am i", "how have i been",
        "my history", "my data", "my past",
        "remember me", "what do you know about me",
        "my state", "about me", "my info",
        "how i felt", "was i happy", "was i sad", "was i angry"
    ]

    _GENERAL_PATTERNS = [
        "tell me a joke", "tell me a story", "tell me something",
        "what time", "whats the time", "what day",
        "thank you", "thanks", "okay", "sure", "alright"
    ]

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

    def __init__(self, llm_host=None, router_model="qwen2.5:0.5b"):
        """
        Args:
            llm_host: Ollama host URL
            router_model: Fast model for classification
        """
        self.llm_host = llm_host or os.getenv(
            "OLLAMA_HOST", "http://127.0.0.1:11434"
        )
        self.router_model = router_model
        self.url = f"{self.llm_host}/v1/chat/completions"
        self.headers = {"Content-Type": "application/json"}

        print(f"[ROUTER] QueryRouter initialized")
        print(f"[ROUTER]   LLM: {self.router_model} @ {self.llm_host}")

    def route(self, text: str) -> Dict[str, Any]:
        """
        Classify user input — keywords first (instant), LLM for ambiguous.

        Returns:
            {
                "type": "ACTION" | "QUERY",
                "subtype": "FEED" | "PET" | ... | "COMPLEX_QUERY",
                "rag": "NONE" | "PERSONAL" | "GENERAL" | "BOTH",
                "confidence": float,
                "method": "llm" | "keyword"
            }
        """
        if not text or not text.strip():
            return {
                "type": "QUERY", "subtype": "GENERAL_QUERY",
                "rag": "NONE", "confidence": 0.0, "method": "keyword"
            }

        # --- FAST PATH: Try keywords first (instant, ~0ms) ---
        keyword_result = self._keyword_fallback(text)
        if keyword_result["confidence"] >= 0.80:
            keyword_result["method"] = "keyword"
            return keyword_result

        # --- SLOW PATH: Ambiguous input → ask LLM (1-2s) ---
        llm_result = self._classify_with_llm(text)
        if llm_result:
            llm_result["method"] = "llm"
            llm_result["confidence"] = 0.9
            return llm_result

        # --- Final fallback: use keyword result even if low confidence ---
        keyword_result["method"] = "keyword"
        return keyword_result

    def _classify_with_llm(self, text: str) -> Optional[Dict[str, Any]]:
        """Send text to LLM for classification."""
        payload = {
            "model": self.router_model,
            "messages": [
                {"role": "system", "content": _ROUTER_SYSTEM_PROMPT},
                {"role": "user", "content": text}
            ],
            "temperature": 0.1,
            "max_tokens": 50  # JSON response is tiny
        }

        try:
            response = requests.post(
                self.url, headers=self.headers,
                json=payload, timeout=5  # 5s timeout — fast model only
            )
            response.raise_for_status()
            result = response.json()
            answer = result["choices"][0]["message"]["content"].strip()

            # Strip <think>...</think> tags (deepseek-r1 style)
            if "<think>" in answer:
                answer = re.sub(
                    r'<think>.*?</think>', '', answer, flags=re.DOTALL
                ).strip()

            # Parse JSON from response
            parsed = self._parse_llm_response(answer)
            if parsed:
                return parsed

            print(f"[ROUTER] Could not parse LLM response: {answer}")
            return None

        except requests.exceptions.ConnectionError:
            print("[ROUTER] LLM connection failed")
            return None
        except requests.exceptions.Timeout:
            print("[ROUTER] LLM timed out")
            return None
        except Exception as e:
            print(f"[ROUTER] LLM error: {e}")
            return None

    def _parse_llm_response(self, answer: str) -> Optional[Dict[str, Any]]:
        """Extract and validate the JSON classification from LLM output."""
        # Try direct JSON parse
        try:
            data = json.loads(answer)
            return self._validate_classification(data)
        except json.JSONDecodeError:
            pass

        # Try to extract JSON from markdown code block
        json_match = re.search(r'\{[^}]+\}', answer)
        if json_match:
            try:
                data = json.loads(json_match.group())
                return self._validate_classification(data)
            except json.JSONDecodeError:
                pass

        return None

    def _validate_classification(self, data: Dict) -> Optional[Dict[str, Any]]:
        """Validate + repair the LLM classification fields."""
        valid_types = {"ACTION", "QUERY"}
        valid_subtypes = {
            "FEED", "PET", "PLAY", "COMMAND",
            "WELCOME", "COMPLIMENT",
            "PERSONAL_PET", "PERSONAL_USER",
            "GENERAL_QUERY", "COMPLEX_QUERY"
        }
        valid_rag = {"NONE", "PERSONAL", "GENERAL", "BOTH"}

        input_type = data.get("type", "").upper().strip()
        subtype = data.get("subtype", "").upper().strip()
        rag = data.get("rag", "NONE").upper().strip()

        # --- Fix type ---
        if input_type not in valid_types:
            # Try to guess from subtype if subtype looks valid
            if subtype in {"FEED", "PET", "PLAY", "COMMAND"}:
                input_type = "ACTION"
            elif subtype in valid_subtypes:
                input_type = "QUERY"
            else:
                return None  # Truly unparseable

        # --- Fix subtype ---
        if subtype not in valid_subtypes:
            # Subtype is garbage (e.g. a whole sentence). Infer from type.
            if input_type == "ACTION":
                subtype = "COMMAND"
            else:
                # Default to GENERAL_QUERY for conversational input
                subtype = "GENERAL_QUERY"
            print(f"[ROUTER] Repaired bad subtype → {subtype}")

        # --- Fix rag ---
        if rag not in valid_rag:
            rag = "NONE"

        # Enforce: actions always have rag=NONE
        if input_type == "ACTION":
            rag = "NONE"

        # Enforce: greetings/compliments always have rag=NONE
        if subtype in ("WELCOME", "COMPLIMENT"):
            rag = "NONE"

        return {"type": input_type, "subtype": subtype, "rag": rag}

    # =========================================================================
    # KEYWORD FALLBACK (from old InputClassifier)
    # =========================================================================

    def _keyword_fallback(self, text: str) -> Dict[str, Any]:
        """Keyword-based classification as fallback."""
        text_lower = text.lower().strip()
        text_clean = re.sub(r'[^\w\s]', '', text_lower)
        word_count = len(text_clean.split())

        # --- Query subtypes first (more specific) ---
        query_result = self._keyword_classify_query(text_clean, word_count)
        if query_result["confidence"] >= 0.85:
            return query_result

        # --- Action check ---
        action_result = self._keyword_check_action(text_clean)
        if action_result:
            return action_result

        # --- Fallback to query ---
        return query_result

    def _keyword_check_action(self, text: str) -> Optional[Dict[str, Any]]:
        """Check for action keywords."""
        for subtype, patterns in self._ACTION_PATTERNS.items():
            for pattern in patterns:
                if pattern in text:
                    return {
                        "type": "ACTION", "subtype": subtype,
                        "rag": "NONE", "confidence": 0.9
                    }
        return None

    def _keyword_classify_query(self, text: str,
                                word_count: int) -> Dict[str, Any]:
        """Keyword-based query sub-classification."""
        # Compliment
        for p in self._COMPLIMENT_PATTERNS:
            if p in text:
                return {
                    "type": "QUERY", "subtype": "COMPLIMENT",
                    "rag": "NONE", "confidence": 0.85
                }

        # Personal pet
        for p in self._PERSONAL_PET_PATTERNS:
            if p in text:
                return {
                    "type": "QUERY", "subtype": "PERSONAL_PET",
                    "rag": "NONE", "confidence": 0.9
                }

        # Personal user
        for p in self._PERSONAL_USER_PATTERNS:
            if p in text:
                return {
                    "type": "QUERY", "subtype": "PERSONAL_USER",
                    "rag": "NONE", "confidence": 0.9
                }

        # Welcome (short)
        if word_count <= 3:
            for p in self._WELCOME_PATTERNS:
                if p in text or text.startswith(p):
                    return {
                        "type": "QUERY", "subtype": "WELCOME",
                        "rag": "NONE", "confidence": 0.95
                    }

        # General
        for p in self._GENERAL_PATTERNS:
            if p in text:
                return {
                    "type": "QUERY", "subtype": "GENERAL_QUERY",
                    "rag": "NONE", "confidence": 0.8
                }

        # Complex
        for s in self._COMPLEX_STARTERS:
            if text.startswith(s) or f" {s}" in text:
                return {
                    "type": "QUERY", "subtype": "COMPLEX_QUERY",
                    "rag": "GENERAL", "confidence": 0.85
                }

        # Question words
        for qw in self._QUESTION_WORDS:
            if text.startswith(qw) or f" {qw} " in text:
                return {
                    "type": "QUERY", "subtype": "GENERAL_QUERY",
                    "rag": "NONE", "confidence": 0.75
                }

        # Fallback
        if word_count <= 3:
            return {
                "type": "QUERY", "subtype": "GENERAL_QUERY",
                "rag": "NONE", "confidence": 0.5
            }
        return {
            "type": "QUERY", "subtype": "COMPLEX_QUERY",
            "rag": "GENERAL", "confidence": 0.5
        }


# --- SELF TEST ---
if __name__ == "__main__":
    print("=== QUERY ROUTER SELF TEST ===\n")

    router = QueryRouter()

    tests = [
        # (input_text, expected_type, expected_subtype, expected_rag)
        ("hi", "QUERY", "WELCOME", "NONE"),
        ("hello there", "QUERY", "WELCOME", "NONE"),
        ("good morning", "QUERY", "WELCOME", "NONE"),
        ("you are so cute", "QUERY", "COMPLIMENT", "NONE"),
        ("good boy", "QUERY", "COMPLIMENT", "NONE"),
        ("I love you", "QUERY", "COMPLIMENT", "NONE"),
        ("give me a treat", "ACTION", "FEED", "NONE"),
        ("let's play", "ACTION", "PLAY", "NONE"),
        ("stop that", "ACTION", "COMMAND", "NONE"),
        ("how are you feeling", "QUERY", "PERSONAL_PET", "NONE"),
        ("how was I feeling yesterday", "QUERY", "PERSONAL_USER", "NONE"),
        ("what is quantum physics", "QUERY", "COMPLEX_QUERY", None),
        ("explain how neural networks work", "QUERY", "COMPLEX_QUERY", None),
        ("what did my notes say about travel", "QUERY", None, "PERSONAL"),
        ("tell me a joke", "QUERY", "GENERAL_QUERY", "NONE"),
    ]

    print("Testing router (LLM + fallback)...\n")
    passed = 0
    for test in tests:
        text = test[0]
        exp_type = test[1]
        exp_sub = test[2]
        exp_rag = test[3] if len(test) > 3 else None

        result = router.route(text)
        method = result.get("method", "?")

        type_ok = result["type"] == exp_type
        sub_ok = exp_sub is None or result["subtype"] == exp_sub
        rag_ok = exp_rag is None or result["rag"] == exp_rag

        ok = type_ok and sub_ok and rag_ok
        status = "✅" if ok else "❌"
        if ok:
            passed += 1

        print(f'  {status} [{method}] "{text}"')
        print(f'       → {result["type"]}/{result["subtype"]} '
              f'rag={result["rag"]} (conf={result["confidence"]:.2f})')
        if not ok:
            print(f'       EXPECTED: {exp_type}/{exp_sub} rag={exp_rag}')

    print(f"\n{passed}/{len(tests)} passed")
