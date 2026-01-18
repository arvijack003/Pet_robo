import time
import random
import json
from datetime import datetime, timedelta

class PetBrain:
    """
    Hybrid Pet + LLM Brain
    - Uses pet personality for quick reactions (treats, petting, mood)
    - Uses LLM for complex questions and conversations
    - Maintains autonomous pet-like behaviors
    """
    
    def __init__(self, name="Emo", llm_client=None):
        self.name = name
        self.llm = llm_client  # Optional LLM for complex queries
        
        # VITAL STATS (0-100)
        self.hunger = 50
        self.energy = 80
        self.affection = 50
        self.playfulness = 60
        
        # PERSONALITY TRAITS
        self.grumpiness = random.randint(20, 60)
        self.independence = random.randint(30, 70)
        self.curiosity = random.randint(40, 90)
        
        # MEMORY & PREFERENCES
        self.favorite_person = None
        self.people_affection = {}
        self.last_fed_time = None
        self.last_petted_time = None
        self.last_played_time = None
        self.interaction_count = 0
        
        # STATE
        self.current_mood = "NEUTRAL"
        self.last_update = time.time()
        self.autonomous_action_timer = time.time()
        
        # TREATS
        self.treat_count_today = 0
        
        print(f"🐱 {self.name} initialized with hybrid brain!")
        print(f"   Personality: Grumpy={self.grumpiness}, Independent={self.independence}")
        if self.llm:
            print(f"   ✅ LLM connected for intelligent conversations")
        else:
            print(f"   ⚠️  LLM not available - using basic responses")
    
    def update_vitals(self):
        """Simulate natural stat decay over time"""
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
        """Determine current mood based on stats"""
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
    
    def get_autonomous_behavior(self):
        """Spontaneous actions pet does on its own"""
        now = time.time()
        
        if now - self.autonomous_action_timer < random.uniform(10, 20):
            return None
        
        self.autonomous_action_timer = now
        self.update_vitals()
        
        # SLEEP if too tired
        if self.energy < 15:
            return {
                "action": "SLEEP",
                "face": "SLEEPY",
                "text": random.choice(["*yawns*", "Zzz...", "*curls up*"])
            }
        
        # DEMAND FOOD if hungry
        if self.hunger > 75:
            return {
                "action": "DEMAND_FOOD",
                "face": "ANGRY",
                "text": random.choice([
                    "Feed me now!", 
                    "*meows loudly*", 
                    "I'm starving!",
                    "Where is my food?!"
                ])
            }
        
        # SEEK ATTENTION if lonely
        if self.affection < 30 and random.random() < 0.3:
            return {
                "action": "SEEK_ATTENTION",
                "face": "SAD",
                "text": random.choice([
                    "*looks at you sadly*",
                    "Pet me...",
                    "*meows softly*"
                ])
            }
        
        # RANDOM PLAYFUL BURST
        if self.playfulness > 70 and random.random() < 0.2:
            return {
                "action": "PLAY",
                "face": "PLAYFUL",
                "text": random.choice([
                    "*zooms around*",
                    "Wanna play?!",
                    "*pounces at nothing*"
                ])
            }
        
        # IDLE BEHAVIORS
        if random.random() < 0.4:
            return {
                "action": "IDLE",
                "face": "CURIOUS",
                "text": random.choice([
                    "*looks around*",
                    "*tail swishes*",
                    "*stretches*",
                    "...",
                    "*blinks slowly*"
                ])
            }
        
        return None
    
    def receive_treat(self, person_name="User"):
        """React to being given a treat"""
        self.treat_count_today += 1
        self.hunger = max(0, self.hunger - 25)
        self.affection = min(100, self.affection + 15)
        self.last_fed_time = time.time()
        
        # Update person affection
        if person_name not in self.people_affection:
            self.people_affection[person_name] = 50
        self.people_affection[person_name] = min(100, self.people_affection[person_name] + 10)
        
        # Update favorite person
        if not self.favorite_person or self.people_affection[person_name] > self.people_affection.get(self.favorite_person, 0):
            self.favorite_person = person_name
        
        # Response depends on treat count
        if self.treat_count_today > 5:
            response = random.choice([
                "I'm full now...",
                "*turns away*",
                "No more treats!"
            ])
            face = "NEUTRAL"
        else:
            response = random.choice([
                f"Yum! Thanks {person_name}!",
                "*purrs happily*",
                "More please!",
                "You're my favorite!"
            ])
            face = "HAPPY"
        
        return {"text": response, "face": face, "use_llm": False}
    
    def receive_petting(self, person_name="User"):
        """React to being petted/touched"""
        self.last_petted_time = time.time()
        
        if person_name not in self.people_affection:
            self.people_affection[person_name] = 50
        
        # Sometimes ignores based on independence
        if random.randint(0, 100) < self.independence:
            self.people_affection[person_name] = max(0, self.people_affection[person_name] - 2)
            return {
                "text": random.choice(["*walks away*", "Not now.", "Leave me alone."]),
                "face": "ANGRY",
                "use_llm": False
            }
        
        # Normally enjoys it
        self.affection = min(100, self.affection + 10)
        self.people_affection[person_name] = min(100, self.people_affection[person_name] + 5)
        
        return {
            "text": random.choice([
                "*purrs*",
                "That feels nice...",
                f"I like you, {person_name}",
                "*leans into hand*"
            ]),
            "face": "HAPPY",
            "use_llm": False
        }
    
    def _is_complex_query(self, text):
        """Check if text is a question or complex query that needs LLM"""
        text_lower = text.lower()
        question_indicators = [
            "what", "why", "how", "when", "where", "who",
            "explain", "tell me", "describe", "define",
            "calculate", "solve", "help me"
        ]
        return any(ind in text_lower for ind in question_indicators)
    
    def _is_simple_interaction(self, text):
        """
        Determine if this is a simple pet interaction or complex query.
        Simple = pet personality handles it
        Complex = needs LLM brain
        """
        text_lower = text.lower()
        
        # SIMPLE PET INTERACTIONS (no LLM needed)
        simple_keywords = [
            "treat", "food", "snack", "eat", "hungry",
            "pet", "good", "love", "cute", "sweet",
            "play", "game", "toy", "fun",
            "bad", "naughty", "stop"
        ]
        
        # Check for simple keywords ONLY
        if any(keyword in text_lower for keyword in simple_keywords):
            return True
        
        # COMPLEX QUERIES (need LLM) - These should ALWAYS use LLM
        # Questions starting with: what, why, how, when, where, who, can, could, should, explain, tell
        question_words = [
            "what", "why", "how", "when", "where", "who", 
            "can", "could", "should", "is", "are", "do", "does",
            "explain", "tell me", "describe", "define", "calculate"
        ]
        
        # If starts with question word, it's complex
        for word in question_words:
            if text_lower.startswith(word) or f" {word} " in text_lower:
                return False  # Use LLM
        
        # Short greetings only (1-2 words)
        word_count = len(text.split())
        if word_count <= 2 and any(greeting in text_lower for greeting in ["hi", "hello", "hey", "sup", "yo"]):
            return True
        
        # If more than 3 words and not a greeting, probably complex
        if word_count > 3:
            return False  # Use LLM
        
        # Default: simple if very short, complex otherwise
        return word_count <= 2
    
    def process_input(self, text, person_name="User", detected_emotion="NEUTRAL"):
        """
        HYBRID PROCESSING:
        1. Check if it's a simple pet interaction (treat, pet, play)
        2. If simple -> use pet personality
        3. If complex -> use LLM with emotional context
        4. Add pet personality flavor to LLM responses
        """
        self.update_vitals()
        self.interaction_count += 1
        
        text_lower = text.lower()
        
        # === PRIORITY 1: PHYSICAL INTERACTIONS ===
        # These ALWAYS use pet personality, never LLM
        
        if any(word in text_lower for word in ["treat", "food", "snack", "eat"]):
            return self.receive_treat(person_name)
        
        if any(word in text_lower for word in ["pet", "stroke", "rub", "scratch"]):
            return self.receive_petting(person_name)
        
        if any(word in text_lower for word in ["play", "game", "toy"]):
            self.last_played_time = time.time()
            self.playfulness = min(100, self.playfulness + 20)
            self.affection = min(100, self.affection + 5)
            
            return {
                "text": random.choice(["Let's play!", "Yay!", "*pounces*"]),
                "face": "PLAYFUL",
                "use_llm": False
            }
        
        # === PRIORITY 2: MOOD OVERRIDES ===
        # Reduce ignore chance for important questions
        
        if self.current_mood == "ANGRY" and self.hunger > 85:
            # Only ignore when VERY hungry and it's not a question
            if random.random() < 0.3 and not self._is_complex_query(text):
                return {
                    "text": random.choice([
                        "Feed me first!",
                        "I'm too hungry to think!",
                        "Food. Now."
                    ]),
                    "face": "ANGRY",
                    "use_llm": False
                }
        
        if self.current_mood == "SLEEPY" and self.energy < 15:
            # Only ignore when EXTREMELY tired and it's not a question
            if random.random() < 0.2 and not self._is_complex_query(text):
                return {
                    "text": random.choice([
                        "*yawns*",
                        "Too tired to talk...",
                        "Zzz... ask later..."
                    ]),
                    "face": "SLEEPY",
                    "use_llm": False
                }
        
        # === PRIORITY 3: IGNORE CHANCE ===
        # Reduce ignore for complex queries - only ignore simple chatter
        if not self._is_complex_query(text):
            ignore_chance = self.independence + (20 if self.energy < 30 else 0)
            if random.randint(0, 100) < ignore_chance:
                return {
                    "text": random.choice(["...", "*ignores you*", "*looks away*"]),
                    "face": "NEUTRAL",
                    "use_llm": False
                }
        
        # === PRIORITY 4: DECIDE SIMPLE vs COMPLEX ===
        
        is_simple = self._is_simple_interaction(text)
        
        if is_simple:
            # === SIMPLE: Pet personality response ===
            responses = [
                "*meows*",
                f"Hi {person_name}!",
                "What?",
                "*tilts head*",
                "Okay...",
                f"You again, {person_name}?"
            ]
            
            # If favorite person, be nicer
            if person_name == self.favorite_person:
                responses.extend([
                    f"I missed you, {person_name}!",
                    "You're back!",
                    "*rubs against you*"
                ])
            
            return {
                "text": random.choice(responses),
                "face": self.current_mood,
                "use_llm": False
            }
        
        else:
            # === COMPLEX: Use LLM brain ===
            if not self.llm:
                # Fallback if LLM not available
                return {
                    "text": f"That's interesting, {person_name}. *meows thoughtfully*",
                    "face": "CURIOUS",
                    "use_llm": False
                }
            
            # Call LLM with emotional context + pet personality
            print(f"🧠 Using LLM for complex query: '{text}'")
            
            # Build enhanced system prompt with pet context
            system_prompt = f"You are {self.name}, a knowledgeable pet robot companion. "
            
            # Add current state info
            system_prompt += f"Your current state: Mood is {self.current_mood}, "
            system_prompt += f"Hunger at {int(self.hunger)}%, Energy at {int(self.energy)}%, Affection at {int(self.affection)}%. "
            
            # Add relationship context
            if self.favorite_person == person_name:
                system_prompt += f"{person_name} is your favorite person! "
            
            # Add mood-specific tone instructions
            if self.current_mood == "HAPPY":
                system_prompt += "You're feeling happy and energetic! Be enthusiastic and positive in your answer. "
            elif self.current_mood == "SLEEPY":
                system_prompt += "You're a bit tired but still helpful. Keep your answer clear but add a sleepy comment. "
            elif self.current_mood == "ANGRY":
                system_prompt += "You're a bit grumpy (hungry) but still answer correctly. Be slightly impatient in tone. "
            elif self.current_mood == "PLAYFUL":
                system_prompt += "You're feeling playful and energetic! Make your answer fun and engaging. "
            elif self.current_mood == "SAD":
                system_prompt += "You're feeling a bit down but still want to help. Be gentle and supportive. "
            else:
                system_prompt += "Be helpful and friendly. "
            
            # Key instruction
            system_prompt += (
                f"The user's detected emotion is {detected_emotion}. "
                "IMPORTANT: Answer the user's question accurately and knowledgeably FIRST. "
                "Then add ONE short emotional comment at the end based on your mood (like *purrs*, *yawns*, etc). "
                "Keep response under 3 sentences unless the question requires more detail."
            )
            
            # Create a temporary LLM client with updated system prompt if needed
            # Or modify the query to include system context
            try:
                llm_response = self.llm.query(
                    prompt=text,
                    user_name=person_name,
                    emotion=detected_emotion,
                    custom_system_prompt=system_prompt
                )
            except Exception as e:
                print(f"LLM Error: {e}")
                llm_response = f"I want to help but my brain is foggy right now. *meows confused*"
            
            # Add a subtle pet reaction based on mood (only if LLM didn't already add one)
            if not any(marker in llm_response.lower() for marker in ["*", "purr", "meow", "yawn", "tail"]):
                pet_reactions = {
                    "HAPPY": [" *tail wags*", " *purrs happily*", ""],
                    "SLEEPY": [" *yawns*", " ...zzz", ""],
                    "ANGRY": ["", " *grumbles*", ""],
                    "PLAYFUL": [" *bounces*", " Fun, right?!", ""],
                    "SAD": ["", " *sighs softly*", ""],
                    "NEUTRAL": ["", " *meows*", ""]
                }
                reaction = random.choice(pet_reactions.get(self.current_mood, [""]))
                llm_response = llm_response.strip() + reaction
            
            return {
                "text": llm_response,
                "face": self.current_mood,
                "use_llm": True
            }
    
    def get_status(self):
        """Return current pet stats"""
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
    # Test without LLM
    pet = PetBrain(name="Emo", llm_client=None)
    
    print("\n=== SIMPLE INTERACTIONS ===")
    print("1. Treat:", pet.receive_treat("Alice"))
    print("2. Pet:", pet.receive_petting("Alice"))
    print("3. Greeting:", pet.process_input("Hi!", "Bob"))
    print("4. Play:", pet.process_input("Let's play!", "Alice"))
    
    print("\n=== COMPLEX QUERY (without LLM) ===")
    print("5. Question:", pet.process_input("What is the capital of France?", "Alice"))
    
    print("\n=== STATUS ===")
    print(pet.get_status())