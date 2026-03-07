import time
import random
import json
from datetime import datetime, timedelta

from query_router import QueryRouter
from user_memory import UserMemory


class PetBrain:
    """
    Hybrid Pet + LLM Brain with Classifier-based Dispatch.
    - Uses InputClassifier to categorize all inputs
    - Routes to specific handler functions per category
    - Uses UserMemory to track user emotions and history
    """

    def __init__(self, name="Emo", llm_client=None):
        self.name = name
        self.llm = llm_client

        # --- ROUTER & MEMORY ---
        from config import (RAG_ENABLED, RAG_EMBEDDING_MODEL, RAG_PERSIST_DIR,
                            RAG_SIMILARITY_THRESHOLD, RAG_ROUTER_MODEL)
        self.router = QueryRouter(
            router_model=RAG_ROUTER_MODEL
        )
        self.memory = UserMemory()

        # --- RAG SERVICE (lazy init) ---
        self.rag = None
        self.rag_enabled = RAG_ENABLED
        if RAG_ENABLED:
            try:
                from rag_service import RAGService
                self.rag = RAGService(
                    persist_directory=RAG_PERSIST_DIR,
                    embedding_model=RAG_EMBEDDING_MODEL,
                    similarity_threshold=RAG_SIMILARITY_THRESHOLD
                )
                print(f"   ✅ RAG Service connected")
            except Exception as e:
                print(f"   ⚠️  RAG Service unavailable: {e}")
                self.rag = None

        # --- VITAL STATS (0-100) ---
        self.hunger = 50
        self.energy = 80
        self.affection = 50
        self.playfulness = 60

        # --- PERSONALITY TRAITS ---
        self.grumpiness = random.randint(20, 60)
        self.independence = random.randint(30, 70)
        self.curiosity = random.randint(40, 90)

        # --- MEMORY & PREFERENCES ---
        self.favorite_person = None
        self.people_affection = {}
        self.last_fed_time = None
        self.last_petted_time = None
        self.last_played_time = None
        self.interaction_count = 0

        # --- STATE ---
        self.current_mood = "NEUTRAL"
        self.last_update = time.time()
        self.autonomous_action_timer = time.time()

        # --- TREATS ---
        self.treat_count_today = 0

        # --- HANDLER DISPATCH TABLE ---
        self._handlers = {
            # Actions
            "FEED":           self._handle_feed,
            "PET":            self._handle_pet,
            "PLAY":           self._handle_play,
            "COMMAND":        self._handle_command,
            # Queries
            "WELCOME":        self._handle_welcome,
            "COMPLIMENT":     self._handle_compliment,
            "PERSONAL_PET":   self._handle_personal_pet,
            "PERSONAL_USER":  self._handle_personal_user,
            "GENERAL_QUERY":  self._handle_general_query,
            "COMPLEX_QUERY":  self._handle_complex_query,
        }

        print(f"🐱 {self.name} initialized with LLM query router!")
        print(f"   Personality: Grumpy={self.grumpiness}, Independent={self.independence}")
        if self.llm:
            print(f"   ✅ LLM connected for intelligent conversations")
        else:
            print(f"   ⚠️  LLM not available - using basic responses")

    # =========================================================================
    # VITALS & MOOD
    # =========================================================================

    def update_vitals(self):
        """Simulate natural stat decay over time."""
        now = time.time()
        elapsed = now - self.last_update
        minutes_passed = elapsed / 60.0

        self.hunger = min(100, self.hunger + (minutes_passed * 2))
        self.energy = max(0, self.energy - (minutes_passed * 1.5))

        if self.last_petted_time:
            time_since_pet = (now - self.last_petted_time) / 60.0
            if time_since_pet > 30:
                self.affection = max(0, self.affection - (time_since_pet * 0.5))

        self.playfulness = 50 + 30 * abs(((now % 3600) / 3600) - 0.5)

        self.last_update = now
        self._update_mood()

    def _update_mood(self):
        """Determine current mood based on stats."""
        if self.energy < 20:
            self.current_mood = "SLEEPY"
        elif self.hunger > 80:
            self.current_mood = "ANGRY"
        elif self.affection > 70 and self.energy > 50:
            self.current_mood = "HAPPY"
        elif self.playfulness > 70:
            self.current_mood = "PLAYFUL"
        elif self.affection < 30:
            self.current_mood = "SAD"
        else:
            self.current_mood = "NEUTRAL"

    # =========================================================================
    # AUTONOMOUS BEHAVIOR
    # =========================================================================

    def get_autonomous_behavior(self):
        """Spontaneous actions pet does on its own."""
        now = time.time()

        if now - self.autonomous_action_timer < random.uniform(10, 20):
            return None

        self.autonomous_action_timer = now
        self.update_vitals()

        if self.energy < 15:
            return {
                "action": "SLEEP", "face": "SLEEPY",
                "text": random.choice(["*yawns*", "Zzz...", "*curls up*"])
            }

        if self.hunger > 75:
            return {
                "action": "DEMAND_FOOD", "face": "ANGRY",
                "text": random.choice([
                    "Feed me now!", "*meows loudly*",
                    "I'm starving!", "Where is my food?!"
                ])
            }

        if self.affection < 30 and random.random() < 0.3:
            return {
                "action": "SEEK_ATTENTION", "face": "SAD",
                "text": random.choice([
                    "*looks at you sadly*", "Pet me...", "*meows softly*"
                ])
            }

        if self.playfulness > 70 and random.random() < 0.2:
            return {
                "action": "PLAY", "face": "PLAYFUL",
                "text": random.choice([
                    "*zooms around*", "Wanna play?!", "*pounces at nothing*"
                ])
            }

        if random.random() < 0.4:
            return {
                "action": "IDLE", "face": "CURIOUS",
                "text": random.choice([
                    "*looks around*", "*tail swishes*", "*stretches*",
                    "...", "*blinks slowly*"
                ])
            }

        return None

    # =========================================================================
    # MAIN INPUT PROCESSOR (CLASSIFIER-DISPATCHED)
    # =========================================================================

    def process_input(self, text, person_name="User", detected_emotion="NEUTRAL",
                       from_text_chat=False):
        """
        Route input via LLM QueryRouter, then dispatch to handler.

        Flow:
        1. QueryRouter.route(text) → type, subtype, rag decision
        2. Check mood overrides
        3. If RAG needed → search collection(s) for context
        4. Dispatch to handler function
        5. Log to UserMemory
        """
        self.update_vitals()
        self.interaction_count += 1

        # === STEP 1: ROUTE (LLM-powered) ===
        classification = self.router.route(text)
        input_type = classification["type"]
        subtype = classification["subtype"]
        rag_decision = classification.get("rag", "NONE")
        method = classification.get("method", "?")

        print(f"🏷️  Routed [{method}]: {input_type}/{subtype} "
              f"rag={rag_decision} (conf={classification['confidence']:.2f})")

        # === STEP 2: LOG EMOTION ===
        self.memory.log_emotion(person_name, detected_emotion, context=text)

        # === STEP 3: MOOD OVERRIDES (skip for text chat) ===
        needs_llm = subtype in ("GENERAL_QUERY", "COMPLEX_QUERY", "PERSONAL_PET")

        if not from_text_chat:
            if self.current_mood == "ANGRY" and self.hunger > 85:
                if random.random() < 0.3 and not needs_llm:
                    return self._mood_response(
                        ["Feed me first!", "I'm too hungry to think!", "Food. Now."],
                        "ANGRY"
                    )

            if self.current_mood == "SLEEPY" and self.energy < 15:
                if random.random() < 0.2 and not needs_llm:
                    return self._mood_response(
                        ["*yawns*", "Too tired to talk...", "Zzz... ask later..."],
                        "SLEEPY"
                    )

        # === STEP 4: IGNORE CHANCE (skip for text chat) ===
        if not from_text_chat and not needs_llm and input_type != "ACTION":
            ignore_chance = self.independence + (20 if self.energy < 30 else 0)
            if random.randint(0, 100) < ignore_chance:
                return {"text": random.choice(["...", "*ignores you*", "*looks away*"]),
                        "face": "NEUTRAL", "use_llm": False}

        # === STEP 5: RAG CONTEXT (if needed) ===
        rag_context = ""
        if rag_decision != "NONE" and self.rag:
            rag_context = self._fetch_rag_context(text, rag_decision)

        # === STEP 6: DISPATCH ===
        handler = self._handlers.get(subtype)
        if handler:
            response = handler(text, person_name, detected_emotion,
                               rag_context=rag_context)
        else:
            response = self._handle_general_query(
                text, person_name, detected_emotion,
                rag_context=rag_context
            )

        # === STEP 7: LOG INTERACTION ===
        self.memory.log_interaction(
            person_name, text, input_type, subtype,
            response_text=response.get("text", "")
        )

        return response

    def _fetch_rag_context(self, query: str, rag_decision: str) -> str:
        """Search RAG collections based on the router's decision."""
        if not self.rag:
            return ""

        results = []
        try:
            if rag_decision == "PERSONAL":
                results = self.rag.search(query, collection="personal")
            elif rag_decision == "GENERAL":
                results = self.rag.search(query, collection="general")
            elif rag_decision == "BOTH":
                results = self.rag.search_all(query)
        except Exception as e:
            print(f"[RAG] Search error: {e}")
            return ""

        if not results:
            return ""

        # Format context for LLM
        context_parts = []
        for r in results:
            source = r.get("source", "unknown")
            col = r.get("collection", "")
            context_parts.append(f"[{col}/{source}]: {r['text']}")

        context = "\n".join(context_parts)
        print(f"[RAG] Found {len(results)} relevant chunks for context")
        return context

    def _mood_response(self, texts, face):
        """Helper for mood-override responses."""
        return {"text": random.choice(texts), "face": face, "use_llm": False}

    # =========================================================================
    # ACTION HANDLERS
    # =========================================================================

    def _handle_feed(self, text, person_name, emotion, **kwargs):
        """Handle treat/food actions."""
        return self.receive_treat(person_name)

    def _handle_pet(self, text, person_name, emotion, **kwargs):
        """Handle petting/stroking actions."""
        return self.receive_petting(person_name)

    def _handle_play(self, text, person_name, emotion, **kwargs):
        """Handle play/game actions."""
        self.last_played_time = time.time()
        self.playfulness = min(100, self.playfulness + 20)
        self.affection = min(100, self.affection + 5)
        return {
            "text": random.choice(["Let's play!", "Yay!", "*pounces*"]),
            "face": "PLAYFUL", "use_llm": False
        }

    def _handle_command(self, text, person_name, emotion, **kwargs):
        """Handle commands (stop, come, sit)."""
        text_lower = text.lower()
        if any(w in text_lower for w in ["stop", "no", "quiet", "shut up"]):
            return {
                "text": random.choice(["*ears flatten*", "Okay, okay...", "Fine. *sits down*"]),
                "face": "SAD", "use_llm": False
            }
        return {
            "text": random.choice(["*tilts head*", "Hmm?", "*looks at you*"]),
            "face": "CURIOUS", "use_llm": False
        }

    # =========================================================================
    # QUERY HANDLERS
    # =========================================================================

    def _handle_welcome(self, text, person_name, emotion, **kwargs):
        """Handle greetings."""
        responses = [
            f"Hi {person_name}!", f"Hey there, {person_name}!",
            "*meows*", "*tail wags*", "Hiii!"
        ]
        if person_name == self.favorite_person:
            responses.extend([
                f"I missed you, {person_name}!",
                "You're back!", "*rubs against you*"
            ])
        return {
            "text": random.choice(responses),
            "face": "HAPPY", "use_llm": False
        }

    def _handle_compliment(self, text, person_name, emotion, **kwargs):
        """Handle compliments — boost affection."""
        self.affection = min(100, self.affection + 10)
        if person_name not in self.people_affection:
            self.people_affection[person_name] = 50
        self.people_affection[person_name] = min(
            100, self.people_affection[person_name] + 8
        )
        return {
            "text": random.choice([
                "*purrs loudly*", f"Aww, thanks {person_name}!",
                "You're pretty great yourself!", "*blushes*",
                "That makes me so happy!", "*happy tail wag*"
            ]),
            "face": "HAPPY", "use_llm": False
        }

    def _handle_personal_pet(self, text, person_name, emotion, **kwargs):
        """Handle questions about the pet — use LLM with stats context."""
        stats = self.get_status()

        if not self.llm:
            return {
                "text": (
                    f"I'm feeling {stats['mood'].lower()}! "
                    f"Hunger: {stats['hunger']}%, Energy: {stats['energy']}%. "
                    "*meows*"
                ),
                "face": self.current_mood, "use_llm": False
            }

        system_prompt = (
            f"You are {self.name}, a pet robot. Someone is asking about YOU. "
            f"Answer based on your CURRENT state: "
            f"Mood={stats['mood']}, Hunger={stats['hunger']}%, "
            f"Energy={stats['energy']}%, Affection={stats['affection']}%, "
            f"Playfulness={stats['playfulness']}%. "
            f"Favorite person: {stats['favorite_person'] or 'none yet'}. "
            f"Treats today: {stats['treats_today']}. "
            "Answer in first person as a cute pet. Keep it under 2 sentences. "
            "Add a pet reaction like *purrs* or *yawns*."
        )

        return self._query_llm(text, person_name, emotion, system_prompt, use_complex=False)

    def _handle_personal_user(self, text, person_name, emotion, **kwargs):
        """Handle questions about the user — fetch from UserMemory DB."""
        user_summary = self.memory.get_user_summary(person_name)
        recent = self.memory.get_emotion_history(person_name, days=7)

        if not recent:
            return {
                "text": f"I don't have much data on you yet, {person_name}. "
                        "Talk to me more! *curious look*",
                "face": "CURIOUS", "use_llm": False
            }

        if not self.llm:
            return {
                "text": user_summary, "face": "NEUTRAL", "use_llm": False
            }

        system_prompt = (
            f"You are {self.name}, a caring pet robot. "
            f"The user ({person_name}) is asking about their own emotional history. "
            f"Here is their data from your memory:\n{user_summary}\n"
            "Summarize this information in a caring, pet-like way. "
            "Be supportive and empathetic. Keep it under 3 sentences. "
            "Add a pet reaction at the end."
        )

        return self._query_llm(text, person_name, emotion, system_prompt, use_complex=False)

    def _handle_general_query(self, text, person_name, emotion,
                              rag_context="", **kwargs):
        """Handle general questions — forward to LLM with optional RAG context."""
        if not self.llm:
            return {
                "text": f"That's interesting, {person_name}. *meows thoughtfully*",
                "face": "CURIOUS", "use_llm": False
            }

        system_prompt = self._build_base_prompt(person_name, emotion)

        if rag_context:
            system_prompt += (
                "\n\nRelevant context from documents:\n"
                f"{rag_context}\n\n"
                "Use this context to answer the user's question if relevant. "
            )

        system_prompt += (
            "Answer the user's question clearly and concisely. "
            "Keep response under 2 sentences. "
            "Add ONE short pet reaction at the end."
        )

        return self._query_llm(text, person_name, emotion, system_prompt, use_complex=False)

    def _handle_complex_query(self, text, person_name, emotion,
                               rag_context="", **kwargs):
        """Handle complex/detailed questions — LLM with optional RAG context."""
        if not self.llm:
            return {
                "text": f"That's a deep question, {person_name}. *meows thoughtfully*",
                "face": "CURIOUS", "use_llm": False
            }

        system_prompt = self._build_base_prompt(person_name, emotion)

        if rag_context:
            system_prompt += (
                "\n\nRelevant context from documents:\n"
                f"{rag_context}\n\n"
                "Use this context to answer accurately. "
                "Cite the source if possible. "
            )

        system_prompt += (
            "IMPORTANT: Answer the user's question accurately and knowledgeably FIRST. "
            "Provide enough detail to be helpful. "
            "Then add ONE short emotional comment at the end based on your mood. "
            "Keep response under 3 sentences unless the question requires more detail."
        )

        return self._query_llm(text, person_name, emotion, system_prompt, use_complex=False)

    # =========================================================================
    # LLM HELPERS
    # =========================================================================

    def _build_base_prompt(self, person_name, detected_emotion):
        """Build a base system prompt with pet state and mood tone."""
        from config import PERSONALITY_TONE, PERSONALITY_STYLE

        prompt = f"You are {self.name}, a knowledgeable pet robot companion. "

        # Personality tone
        prompt += f"Your personality tone is '{PERSONALITY_TONE}'. {PERSONALITY_STYLE} "

        prompt += (
            f"Your current state: Mood is {self.current_mood}, "
            f"Hunger at {int(self.hunger)}%, Energy at {int(self.energy)}%, "
            f"Affection at {int(self.affection)}%. "
        )

        if self.favorite_person == person_name:
            prompt += f"{person_name} is your favorite person! "

        mood_tones = {
            "HAPPY":   "You're feeling happy and energetic! Be enthusiastic and positive. ",
            "SLEEPY":  "You're a bit tired but still helpful. Add a sleepy comment. ",
            "ANGRY":   "You're a bit grumpy (hungry) but still answer correctly. Be slightly impatient. ",
            "PLAYFUL": "You're feeling playful! Make your answer fun and engaging. ",
            "SAD":     "You're feeling a bit down but still want to help. Be gentle. ",
        }
        prompt += mood_tones.get(self.current_mood, "Be helpful and friendly. ")
        prompt += f"The user's detected emotion is {detected_emotion}. "

        return prompt

    def _query_llm(self, text, person_name, emotion, system_prompt, use_complex=False):
        """Send a query to the LLM and add pet personality flavor."""
        try:
            llm_response = self.llm.query(
                prompt=text, user_name=person_name,
                emotion=emotion, custom_system_prompt=system_prompt,
                use_complex=use_complex
            )
        except Exception as e:
            print(f"LLM Error: {e}")
            llm_response = "I want to help but my brain is foggy right now. *meows confused*"

        # Add pet reaction if LLM didn't include one
        if not any(m in llm_response.lower() for m in ["*", "purr", "meow", "yawn", "tail"]):
            reactions = {
                "HAPPY":   [" *tail wags*", " *purrs happily*", ""],
                "SLEEPY":  [" *yawns*", " ...zzz", ""],
                "ANGRY":   ["", " *grumbles*", ""],
                "PLAYFUL": [" *bounces*", " Fun, right?!", ""],
                "SAD":     ["", " *sighs softly*", ""],
                "NEUTRAL": ["", " *meows*", ""],
            }
            reaction = random.choice(reactions.get(self.current_mood, [""]))
            llm_response = llm_response.strip() + reaction

        return {"text": llm_response, "face": self.current_mood, "use_llm": True}

    # =========================================================================
    # EXISTING METHODS (unchanged)
    # =========================================================================

    def receive_treat(self, person_name="User"):
        """React to being given a treat."""
        self.treat_count_today += 1
        self.hunger = max(0, self.hunger - 25)
        self.affection = min(100, self.affection + 15)
        self.last_fed_time = time.time()

        if person_name not in self.people_affection:
            self.people_affection[person_name] = 50
        self.people_affection[person_name] = min(
            100, self.people_affection[person_name] + 10
        )

        if not self.favorite_person or \
           self.people_affection[person_name] > self.people_affection.get(self.favorite_person, 0):
            self.favorite_person = person_name

        if self.treat_count_today > 5:
            return {
                "text": random.choice(["I'm full now...", "*turns away*", "No more treats!"]),
                "face": "NEUTRAL", "use_llm": False
            }
        return {
            "text": random.choice([
                f"Yum! Thanks {person_name}!", "*purrs happily*",
                "More please!", "You're my favorite!"
            ]),
            "face": "HAPPY", "use_llm": False
        }

    def receive_petting(self, person_name="User"):
        """React to being petted/touched."""
        self.last_petted_time = time.time()

        if person_name not in self.people_affection:
            self.people_affection[person_name] = 50

        if random.randint(0, 100) < self.independence:
            self.people_affection[person_name] = max(
                0, self.people_affection[person_name] - 2
            )
            return {
                "text": random.choice(["*walks away*", "Not now.", "Leave me alone."]),
                "face": "ANGRY", "use_llm": False
            }

        self.affection = min(100, self.affection + 10)
        self.people_affection[person_name] = min(
            100, self.people_affection[person_name] + 5
        )
        return {
            "text": random.choice([
                "*purrs*", "That feels nice...",
                f"I like you, {person_name}", "*leans into hand*"
            ]),
            "face": "HAPPY", "use_llm": False
        }

    def get_status(self):
        """Return current pet stats."""
        return {
            "mood": self.current_mood,
            "hunger": int(self.hunger),
            "energy": int(self.energy),
            "affection": int(self.affection),
            "playfulness": int(self.playfulness),
            "favorite_person": self.favorite_person,
            "treats_today": self.treat_count_today
        }


# --- TESTING ---
if __name__ == "__main__":
    pet = PetBrain(name="Emo", llm_client=None)

    print("\n=== CLASSIFIER-DISPATCHED TESTS ===")
    tests = [
        ("Hi!", "Bob", "NEUTRAL"),
        ("You're so cute!", "Alice", "HAPPY"),
        ("Give me a treat", "Alice", "NEUTRAL"),
        ("Let's play!", "Alice", "PLAYFUL"),
        ("How are you feeling?", "Bob", "NEUTRAL"),
        ("How was I feeling yesterday?", "Alice", "SAD"),
        ("What is the capital of France?", "Alice", "NEUTRAL"),
        ("Explain quantum physics", "Bob", "NEUTRAL"),
        ("Stop that!", "Alice", "ANGRY"),
    ]

    for text, name, emo in tests:
        result = pet.process_input(text, name, emo)
        llm_tag = "🧠" if result.get("use_llm") else "🐱"
        print(f'  {llm_tag} "{text}" -> [{result["face"]}] {result["text"]}')

    print("\n=== STATUS ===")
    print(pet.get_status())