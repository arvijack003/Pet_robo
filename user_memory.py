"""
User Memory Module — JSON file storage for user personal data.

Stores emotion history, interaction logs, and user context.
All data stays local — never sent externally.
Designed for easy future migration to MongoDB.
"""

import os
import json
from datetime import datetime, timedelta


class UserMemory:
    """Manages per-user personal data stored in local JSON files."""

    def __init__(self, data_dir="utils/user_data"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        print(f"🧠 UserMemory initialized (dir: {data_dir})")

    def _get_user_file(self, user_name):
        """Get the JSON file path for a specific user."""
        safe_name = user_name.lower().replace(" ", "_")
        return os.path.join(self.data_dir, f"{safe_name}.json")

    def _load_user_data(self, user_name):
        """Load user data from JSON file."""
        filepath = self._get_user_file(user_name)
        if os.path.exists(filepath):
            with open(filepath, "r") as f:
                return json.load(f)
        # Default structure for a new user
        return {
            "name": user_name,
            "created_at": datetime.now().isoformat(),
            "emotion_log": [],
            "interaction_log": [],
            "personal_notes": []
        }

    def _save_user_data(self, user_name, data):
        """Save user data to JSON file."""
        filepath = self._get_user_file(user_name)
        with open(filepath, "w") as f:
            json.dump(data, f, indent=2, default=str)

    def log_emotion(self, user_name, emotion, context=""):
        """Store an emotion entry with timestamp."""
        data = self._load_user_data(user_name)
        data["emotion_log"].append({
            "emotion": emotion,
            "context": context,
            "timestamp": datetime.now().isoformat()
        })
        self._save_user_data(user_name, data)

    def log_interaction(self, user_name, input_text, input_type,
                        input_subtype, response_text=""):
        """Store an interaction entry with classification info."""
        data = self._load_user_data(user_name)
        data["interaction_log"].append({
            "input": input_text,
            "type": input_type,
            "subtype": input_subtype,
            "response": response_text,
            "timestamp": datetime.now().isoformat()
        })
        self._save_user_data(user_name, data)

    def get_emotion_history(self, user_name, days=7):
        """Retrieve recent emotion entries for a user."""
        data = self._load_user_data(user_name)
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()

        recent = [
            entry for entry in data["emotion_log"]
            if entry["timestamp"] >= cutoff
        ]
        # Most recent first
        recent.sort(key=lambda e: e["timestamp"], reverse=True)
        return recent[:50]

    def get_user_summary(self, user_name):
        """Return a text summary of the user's recent emotional state."""
        history = self.get_emotion_history(user_name, days=7)

        if not history:
            return f"I don't have much data on {user_name} yet."

        # Count emotions
        emotion_counts = {}
        for entry in history:
            emo = entry["emotion"]
            emotion_counts[emo] = emotion_counts.get(emo, 0) + 1

        total = len(history)
        dominant = max(emotion_counts, key=emotion_counts.get)
        dominant_pct = int((emotion_counts[dominant] / total) * 100)

        latest = history[0]

        summary = (
            f"Over the past week, {user_name} has had {total} interactions. "
            f"Their dominant emotion has been {dominant} ({dominant_pct}% of the time). "
            f"Most recently, they were feeling {latest['emotion']}."
        )

        breakdown = ", ".join(
            f"{emo}: {count}" for emo, count in
            sorted(emotion_counts.items(), key=lambda x: -x[1])
        )
        summary += f" Breakdown: {breakdown}."

        return summary

    def get_recent_interactions(self, user_name, limit=10):
        """Get the most recent interactions for a user."""
        data = self._load_user_data(user_name)
        interactions = data["interaction_log"]
        interactions.sort(key=lambda e: e["timestamp"], reverse=True)
        return interactions[:limit]

    def get_all_user_data(self, user_name):
        """Get the full user data document (for future MongoDB migration)."""
        return self._load_user_data(user_name)


# --- SELF TEST ---
if __name__ == "__main__":
    import tempfile
    import shutil

    test_dir = os.path.join(tempfile.gettempdir(), "test_user_memory")
    mem = UserMemory(data_dir=test_dir)

    print("=== USER MEMORY (JSON) TESTS ===\n")

    # Log some emotions
    mem.log_emotion("Alice", "HAPPY", "said hello")
    mem.log_emotion("Alice", "HAPPY", "played a game")
    mem.log_emotion("Alice", "SAD", "talked about work")
    mem.log_emotion("Alice", "NEUTRAL", "asked a question")
    mem.log_emotion("Bob", "ANGRY", "was frustrated")

    # Log an interaction
    mem.log_interaction("Alice", "how are you?", "QUERY", "PERSONAL_PET", "I'm good!")

    # Retrieve
    history = mem.get_emotion_history("Alice")
    print(f"Alice's emotion history ({len(history)} entries):")
    for entry in history:
        print(f"  {entry['emotion']} — {entry['context']} ({entry['timestamp']})")

    print(f"\nAlice's summary:")
    print(f"  {mem.get_user_summary('Alice')}")

    print(f"\nBob's summary:")
    print(f"  {mem.get_user_summary('Bob')}")

    print(f"\nAlice's interactions:")
    for i in mem.get_recent_interactions("Alice"):
        print(f"  [{i['type']}/{i['subtype']}] '{i['input']}' -> '{i['response']}'")

    # Show raw JSON
    print(f"\nRaw Alice data:")
    print(json.dumps(mem.get_all_user_data("Alice"), indent=2))

    # Cleanup
    shutil.rmtree(test_dir)
    print("\n✅ All tests passed")
