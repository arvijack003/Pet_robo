import requests
import json

class LLMClient:
    def __init__(self, host="http://127.0.0.1:1234"):
        self.host = host
        self.url = f"{host}/v1/chat/completions"
        self.headers = {"Content-Type": "application/json"}
        print(f"--- LLM CLIENT CONNECTED TO {host} ---")

    def query(self, prompt, user_name="User", emotion="NEUTRAL"):
        """
        Sends text to local LLM with specific emotional context.
        """
        # 1. DYNAMIC SYSTEM PROMPT
        # This forces the LLM to adopt the persona MATCHING the user's mood.
        base_instruction = f"You are Emo, a robot companion to {user_name}. "
        
        tone_instruction = ""
        if emotion == "HAPPY":
            tone_instruction = "The user is happy. Be high-energy, enthusiastic, and celebrate with them!"
        elif emotion == "SLEEPY" or emotion == "SAD": # Mapping sad to sleepy/comforting
            tone_instruction = "The user sounds sad or tired. Be gentle, empathetic, warm, and comforting."
        elif emotion == "ANGRY":
            tone_instruction = "The user sounds angry. Be calm, apologetic, and de-escalating. Do not get defensive."
        elif emotion == "PLAYFUL":
            tone_instruction = "The user is playful. Be witty, crack a joke, and have fun!"
        else:
            tone_instruction = "Be friendly, helpful, and concise."

        # STRICT RULE: Answer query first, then add emotional flavor.
        system_instruction = (
            f"{base_instruction} {tone_instruction} "
            "IMPORTANT: Always answer the user's specific question FIRST and clearly. "
            "Then add a short emotional comment based on the mood. "
            "Keep response under 2 sentences."
        )

        payload = {
            "model": "local-model",
            "messages": [
                { "role": "system", "content": system_instruction },
                { "role": "user", "content": prompt }
            ],
            "temperature": 0.7,
            "max_tokens": 150
        }

        try:
            response = requests.post(self.url, headers=self.headers, json=payload, timeout=5)
            response.raise_for_status()
            result = response.json()
            return result['choices'][0]['message']['content']
            
        except requests.exceptions.ConnectionError:
            return "I cannot reach my brain. Please check if LM Studio is running."
        except Exception as e:
            print(f"LLM Error: {e}")
            return "My brain hurts. I had an error processing that."

# Test
if __name__ == "__main__":
    bot = LLMClient()
    print(bot.query("What is the capital of France?", "Stark", "SAD"))