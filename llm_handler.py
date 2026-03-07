import os
import requests
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class LLMClient:
    """
    Ollama-based LLM client with dual-model support.
    - Simple queries (greetings, personal, general) → fast small model
    - Complex queries (detailed explanations, reasoning) → powerful large model
    """

    def __init__(self, host=None,
                 simple_model="qwen2.5:0.5b",
                 complex_model="deepseek-r1:14b"):
        self.host = host or os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
        self.url = f"{self.host}/v1/chat/completions"
        self.headers = {"Content-Type": "application/json"}
        self.simple_model = simple_model
        self.complex_model = complex_model

        print(f"--- OLLAMA LLM CLIENT ---")
        print(f"    Host: {host}")
        print(f"    Simple model:  {simple_model}")
        print(f"    Complex model: {complex_model}")

    def query(self, prompt, user_name="User", emotion="NEUTRAL",
              custom_system_prompt=None, use_complex=False):
        """
        Send text to Ollama LLM.

        Args:
            prompt: User's question/input
            user_name: Name of the user
            emotion: Detected emotion
            custom_system_prompt: Override for system prompt
            use_complex: If True, use the large model (deepseek)
        """
        model = self.complex_model if use_complex else self.simple_model

        # Build system prompt
        if custom_system_prompt:
            system_instruction = custom_system_prompt
        else:
            base_instruction = f"You are Emo, a robot companion to {user_name}. "

            tone_instruction = ""
            if emotion == "HAPPY":
                tone_instruction = "The user is happy. Be enthusiastic!"
            elif emotion in ("SLEEPY", "SAD"):
                tone_instruction = "The user sounds sad or tired. Be gentle and comforting."
            elif emotion == "ANGRY":
                tone_instruction = "The user sounds angry. Be calm and de-escalating."
            elif emotion == "PLAYFUL":
                tone_instruction = "The user is playful. Be witty and fun!"
            else:
                tone_instruction = "Be friendly, helpful, and concise."

            system_instruction = (
                f"{base_instruction} {tone_instruction} "
                "Answer the user's question FIRST and clearly. "
                "Then add a short emotional comment. "
                "Keep response under 2 sentences."
            )

        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.7,
            "max_tokens": 300 if use_complex else 150
        }

        try:
            print(f"🧠 LLM [{model}] processing: '{prompt[:50]}...'")
            response = requests.post(
                self.url, headers=self.headers,
                json=payload, timeout=30 if use_complex else 15
            )
            response.raise_for_status()
            result = response.json()
            answer = result['choices'][0]['message']['content']

            # Strip <think>...</think> tags from deepseek-r1 responses
            if "<think>" in answer:
                import re
                answer = re.sub(r'<think>.*?</think>', '', answer, flags=re.DOTALL).strip()

            return answer

        except requests.exceptions.ConnectionError:
            return "I can't reach my brain. Is Ollama running? (ollama serve)"
        except requests.exceptions.Timeout:
            return "My brain is taking too long. Try again?"
        except Exception as e:
            print(f"LLM Error: {e}")
            return "My brain hurts. I had an error processing that."


# --- TEST ---
if __name__ == "__main__":
    bot = LLMClient()

    print("\n=== TEST 1: Simple model (qwen) ===")
    print(bot.query("Hi, how are you?", "Stark", "NEUTRAL", use_complex=False))

    print("\n=== TEST 2: Complex model (deepseek) ===")
    print(bot.query("What is quantum entanglement?", "Stark", "NEUTRAL", use_complex=True))

    print("\n=== TEST 3: Custom system prompt ===")
    custom = "You are a sleepy robot. Answer briefly and yawn."
    print(bot.query("What is Python?", "Stark", "NEUTRAL",
                    custom_system_prompt=custom, use_complex=False))