import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

import torch
import torchaudio
import sounddevice as sd
import numpy as np
import os
import json
import whisper
import warnings

# --- COMPATIBILITY PATCH ---
# Fix: speechbrain passes deprecated 'use_auth_token' to huggingface_hub.
# Newer huggingface_hub removed that param. This shim converts it to 'token'.
import huggingface_hub
_original_hf_hub_download = huggingface_hub.hf_hub_download

def _patched_hf_hub_download(*args, **kwargs):
    if 'use_auth_token' in kwargs:
        kwargs['token'] = kwargs.pop('use_auth_token')
    
    # Prioritize environment token if missing
    if 'token' not in kwargs or not kwargs['token']:
        kwargs['token'] = os.getenv("HF_TOKEN")
        
    return _original_hf_hub_download(*args, **kwargs)

huggingface_hub.hf_hub_download = _patched_hf_hub_download
# --- END PATCH ---

from speechbrain.inference.speaker import EncoderClassifier
from transformers import pipeline
from scipy.spatial.distance import cosine
from scipy.io.wavfile import write

warnings.filterwarnings("ignore")

class VoiceSystem:
    def __init__(self):
        print("--- INITIALIZING AUDIO SUBSYSTEM ---")
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Audio Device: {self.device}")
        
        # 1. EMOTION MODEL (HuggingFace)
        print("Loading Emotion Model...")
        self.emo_pipe = pipeline("audio-classification", model="superb/wav2vec2-base-superb-er", device=0 if self.device=="cuda" else -1, token=os.getenv("HF_TOKEN"))
        
        # 2. SPEAKER RECOGNITION (SpeechBrain)
        print("Loading Speaker Model...")
        self.spk_classifier = EncoderClassifier.from_hparams(source="speechbrain/spkrec-ecapa-voxceleb", run_opts={"device": self.device})
        
        # 3. SPEECH TO TEXT (Whisper)
        print("Loading Whisper STT...")
        self.stt_model = whisper.load_model("tiny") # 'tiny' is fast. Use 'base' for better accuracy.
        
        self.fs = 16000
        self.data_dir = "utils/audio_samples"
        self.known_speakers = self._load_speakers()
        
        # Map detected emotions to Robot Face States
        self.emotion_map = {
            "hap": "HAPPY",
            "neu": "NEUTRAL",
            "ang": "ANGRY",
            "sad": "SLEEPY", # Robot face doesn't have SAD, so we use SLEEPY or NEUTRAL
            "exc": "PLAYFUL"
        }

    def _load_speakers(self):
        """Loads all .npy files created by enroll.py"""
        speakers = {}
        if not os.path.exists(self.data_dir): return speakers
        
        for f in os.listdir(self.data_dir):
            if f.endswith("_voiceprint.npy"):
                name_key = f.replace("_voiceprint.npy", "")
                emb = np.load(os.path.join(self.data_dir, f))
                
                # Try to find pretty name in json
                meta_path = os.path.join(self.data_dir, f"{name_key}_meta.json")
                if os.path.exists(meta_path):
                    with open(meta_path) as mf:
                        pretty_name = json.load(mf)["name"]
                else:
                    pretty_name = name_key
                
                speakers[name_key] = {"emb": emb, "name": pretty_name}
        print(f"Loaded {len(speakers)} known speakers.")
        return speakers

    def listen(self, duration=4):
        """Records audio clip"""
        try:
            audio = sd.rec(int(duration * self.fs), samplerate=self.fs, channels=1, dtype='float32')
            sd.wait()
            return audio.flatten()
        except Exception as e:
            print(f"Mic Error: {e}")
            return None

    def analyze(self, audio_data):
        """
        Full Pipeline: Audio -> Text + Speaker + Emotion
        Returns: (text, speaker_name, emotion, confidence)
        """
        if audio_data is None: return "", "Unknown", "NEUTRAL", 0
        
        temp_wav = "temp_proc.wav"
        try:
            write(temp_wav, self.fs, (audio_data * 32767).astype(np.int16))
            
            # A. TRANSCRIBE (Whisper)
            # We use this to check if user actually said something meaningful
            stt_result = self.stt_model.transcribe(temp_wav)
            text = stt_result["text"].strip()
            
            # If text is empty/noise, ignore
            if len(text) < 2: return "", "Unknown", "NEUTRAL", 0

            # B. EMOTION DETECTION
            emo_res = self.emo_pipe(temp_wav, top_k=1)
            raw_emo = emo_res[0]['label']
            confidence = emo_res[0]['score']
            emotion = self.emotion_map.get(raw_emo, "NEUTRAL")

            # C. SPEAKER IDENTIFICATION
            signal, _ = torchaudio.load(temp_wav)
            input_emb = self.spk_classifier.encode_batch(signal).squeeze().cpu().detach().numpy()
            
            best_score = 0.25 # Threshold (Cosine Similarity)
            speaker_name = "Guest"
            
            if self.known_speakers:
                for k, data in self.known_speakers.items():
                    score = 1 - cosine(data["emb"], input_emb)
                    if score > best_score:
                        best_score = score
                        speaker_name = data["name"]
            
            return text, speaker_name, emotion, confidence

        except Exception as e:
            print(f"Analysis Error: {e}")
            return "", "Error", "NEUTRAL", 0
        finally:
            if os.path.exists(temp_wav): os.remove(temp_wav)
