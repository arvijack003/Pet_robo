import requests
import json

class LLMClient:
    def __init__(self, host="http://127.0.0.1:1234"):
        self.host = host
        self.url = f"{host}/v1/chat/completions"
        self.headers = {"Content-Type": "application/json"}
        print(f"--- LLM CLIENT CONNECTED TO {host} ---")

    def query(self, prompt, user_name="User", emotion="NEUTRAL", custom_system_prompt=None):
        """
        Sends text to local LLM with specific emotional context.
        
        Args:
            prompt: User's question/input
            user_name: Name of the user
            emotion: Detected emotion (HAPPY, SAD, ANGRY, etc)
            custom_system_prompt: Optional override for system prompt (for pet brain)
        """
        
        # Use custom system prompt if provided, otherwise build default
        if custom_system_prompt:
            system_instruction = custom_system_prompt
        else:
            # Original system prompt building
            base_instruction = f"You are Emo, a robot companion to {user_name}. "
            
            tone_instruction = ""
            if emotion == "HAPPY":
                tone_instruction = "The user is happy. Be high-energy, enthusiastic, and celebrate with them!"
            elif emotion == "SLEEPY" or emotion == "SAD":
                tone_instruction = "The user sounds sad or tired. Be gentle, empathetic, warm, and comforting."
            elif emotion == "ANGRY":
                tone_instruction = "The user sounds angry. Be calm, apologetic, and de-escalating. Do not get defensive."
            elif emotion == "PLAYFUL":
                tone_instruction = "The user is playful. Be witty, crack a joke, and have fun!"
            else:
                tone_instruction = "Be friendly, helpful, and concise."

            system_instruction = (
                f"{base_instruction} {tone_instruction} "
                "IMPORTANT: Always answer the user's specific question FIRST and clearly. "
                "Then add a short emotional comment based on the mood. "
                "Keep response under 2 sentences unless the question requires detailed explanation."
            )

        payload = {
            "model": "local-model",
            "messages": [
                { "role": "system", "content": system_instruction },
                { "role": "user", "content": prompt }
            ],
            "temperature": 0.7,
            "max_tokens": 250  # Increased for complex answers
        }

        try:
            response = requests.post(self.url, headers=self.headers, json=payload, timeout=10)
            response.raise_for_status()
            result = response.json()
            return result['choices'][0]['message']['content']
            
        except requests.exceptions.ConnectionError:
            return "I cannot reach my brain. Please check if LM Studio is running."
        except requests.exceptions.Timeout:
            return "My brain is taking too long to think. Try again?"
        except Exception as e:
            print(f"LLM Error: {e}")
            return "My brain hurts. I had an error processing that."

# Test
if __name__ == "__main__":
    bot = LLMClient()
    
    print("\n=== TEST 1: Default prompt ===")
    print(bot.query("What is the capital of France?", "Stark", "NEUTRAL"))
    
    print("\n=== TEST 2: Custom system prompt ===")
    custom = "You are a sleepy robot. Answer briefly and yawn."
    print(bot.query("What is Python?", "Stark", "NEUTRAL", custom_system_prompt=custom))