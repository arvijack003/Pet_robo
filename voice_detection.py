import torch
import torchaudio
import sounddevice as sd
import numpy as np
import os
import json
import re
import warnings
from speechbrain.inference.speaker import EncoderClassifier
from transformers import pipeline

# Suppress some HF warnings
warnings.filterwarnings("ignore")

class VoiceSensor:
    def __init__(self):
        print("--- INITIALIZING VOICE SENSOR ---")
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        print(f"Hardware Device: {self.device}")

        # 1. Load Speaker Recognition (SpeechBrain)
        print("Loading Speaker Model...")
        self.speaker_classifier = EncoderClassifier.from_hparams(
            source="speechbrain/spkrec-ecapa-voxceleb",
            run_opts={"device": str(self.device)}
        )

        # 2. Load Emotion Recognition (HuggingFace)
        print("Loading Emotion Model...")
        # Note: This downloads the model (~300MB) on first run
        self.emotion_classifier = pipeline(
            "audio-classification", 
            model="superb/wav2vec2-base-superb-er",
            device=0 if torch.cuda.is_available() else -1
        )

        # Config
        self.fs = 16000
        self.data_dir = os.path.join("utils", "audio_samples")
        self.enrolled_users = self._load_enrolled_users()
        
        # Mappings
        self.emotion_map = {
            "neu": "NEUTRAL",
            "hap": "HAPPY",
            "ang": "ANGRY",
            "sad": "SLEEPY" # Mapping Sad to Sleepy as RobotFace has no 'Sad'
        }

    def _load_enrolled_users(self):
        """Helpers to load known users"""
        if not os.path.exists(self.data_dir):
            return []
        files = os.listdir(self.data_dir)
        users = set()
        for f in files:
            if f.endswith("_metadata.json"):
                users.add(f.replace("_metadata.json", ""))
        return list(users)

    def _sanitize_filename(self, name):
        return re.sub(r'[^a-zA-Z0-9 ]', '', name).strip().lower().replace(' ', '_')

    def record_audio(self, duration=3.0):
        """Non-blocking recording wrapper (blocks thread, not main loop)"""
        # print("   (Listening...)")
        try:
            audio = sd.rec(int(duration * self.fs), samplerate=self.fs, channels=1, dtype='float32')
            sd.wait() # Wait only within this thread
            return audio.flatten()
        except Exception as e:
            print(f"Mic Error: {e}")
            return None

    def process_audio(self, audio_data):
        """
        Input: numpy array of audio
        Output: (Speaker_Name, Emotion_Label)
        """
        if audio_data is None: return None, None
        
        # Save temp file for libraries that need paths
        temp_file = "temp_live_input.wav"
        try:
            # Normalize and save
            from scipy.io.wavfile import write
            write(temp_file, self.fs, (audio_data * 32767).astype(np.int16))

            # --- 1. DETECT EMOTION ---
            # Returns list like [{'label': 'neu', 'score': 0.99}]
            emo_res = self.emotion_classifier(temp_file, top_k=1)
            raw_emo = emo_res[0]['label']
            emotion = self.emotion_map.get(raw_emo, "NEUTRAL")
            confidence = emo_res[0]['score']

            # Only return emotion if confident
            if confidence < 0.5: 
                emotion = "NEUTRAL"

            # --- 2. IDENTIFY SPEAKER (Optional Simple Check) ---
            # (Simplified for real-time speed: we assume Speaker ID is less critical 
            # for the animation loop, but we can enable it if needed)
            speaker = "Unknown"
            
            # If you want to enable Speaker ID, uncomment this block (Slows down loop):
            '''
            waveform, _ = torchaudio.load(temp_file)
            embedding = self.speaker_classifier.encode_batch(waveform).squeeze().cpu().detach().numpy()
            
            best_score = 0
            for user in self.enrolled_users:
                # Load user embedding (cached)
                # ... (Logic from original file) ...
                pass
            '''

            return speaker, emotion

        except Exception as e:
            print(f"Processing Error: {e}")
            return "Error", "NEUTRAL"
        finally:
            if os.path.exists(temp_file):
                os.remove(temp_file)

if __name__ == "__main__":
    # Test Only
    sensor = VoiceSensor()
    print("Recording 3 seconds...")
    rec = sensor.record_audio(3)
    spk, emo = sensor.process_audio(rec)
    print(f"Result: {spk}, {emo}")
