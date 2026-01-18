import pyttsx3
import threading
import queue
import time

class RobotVoice:
    def __init__(self):
        print("--- INITIALIZING VOICE OUTPUT ---")
        self.engine = None
        self.is_speaking = False
        self.queue = queue.Queue()
        
        try:
            # Initialize pyttsx3
            self.engine = pyttsx3.init()
            
            # --- VOICE SETTINGS ---
            # 1. Speed (Rate)
            self.engine.setProperty('rate', 160)  # Normal speed (default is usually 200)
            
            # 2. Volume
            self.engine.setProperty('volume', 1.0)
            
            # 3. Voice Selection (Try to find a female/friendly voice)
            voices = self.engine.getProperty('voices')
            voice_found = False
            
            # Try to find a female voice (usually "Zira" on Windows or index 1)
            for voice in voices:
                if "zira" in voice.name.lower() or "female" in voice.name.lower():
                    self.engine.setProperty('voice', voice.id)
                    voice_found = True
                    break
            
            # If explicit female voice not found, try index 1 (often female)
            if not voice_found and len(voices) > 1:
                self.engine.setProperty('voice', voices[1].id)
                
        except Exception as e:
            print(f"TTS Init Error: {e}")

        # Start the background worker thread
        self.thread = threading.Thread(target=self._speech_loop, daemon=True)
        self.thread.start()

    def _speech_loop(self):
        """
        Background loop that checks the queue and speaks text.
        """
        if not self.engine:
            return

        while True:
            # Get text from queue (blocks until item is available)
            text_to_speak = self.queue.get()
            
            if text_to_speak == "STOP": 
                break
                
            self.is_speaking = True
            try:
                self.engine.say(text_to_speak)
                self.engine.runAndWait()
            except Exception as e:
                print(f"Speaking Error: {e}")
            finally:
                self.is_speaking = False
                self.queue.task_done()

    def say(self, text):
        """
        Public method to make the robot speak.
        """
        print(f"🤖 (Speaking): {text}")
        self.queue.put(text)
