import os
import whisper
import wave
import time
import threading
import queue
import numpy as np
import subprocess  # <--- NEW: For safe external playback

# Try importing piper
try:
    from piper import PiperVoice
    PIPER_AVAILABLE = True
except ImportError:
    print("Warning: 'piper' library not found. TTS will be disabled.")
    PIPER_AVAILABLE = False

class SpeechEngine:
    def __init__(self, model_dir="utils/tts"):
        print("--- INITIALIZING SPEECH ENGINE (SAFE MODE) ---")
        self.model_dir = model_dir
        self.is_speaking = False
        
        # 1. SETUP WHISPER (STT)
        print("Loading Whisper STT Model (turbo)...")
        self.stt_model = whisper.load_model("turbo")
        
        # 2. SETUP PIPER (TTS)
        self.tts_voice = None
        self.speech_queue = queue.Queue()
        
        if PIPER_AVAILABLE:
            onnx_path = os.path.join(model_dir, "en_US-lessac-medium.onnx")
            json_path = os.path.join(model_dir, "en_US-lessac-medium.onnx.json")
            
            if os.path.exists(onnx_path) and os.path.exists(json_path):
                print(f"Loading Piper TTS Model: {onnx_path}")
                try:
                    self.tts_voice = PiperVoice.load(onnx_path, config_path=json_path)
                    # Start the background worker thread
                    threading.Thread(target=self._speech_worker, daemon=True).start()
                except Exception as e:
                    print(f"Failed to load Piper model: {e}")
            else:
                print(f"❌ TTS Model missing at: {onnx_path}")
                print("Download 'en_US-lessac-medium.onnx' and '.json' from huggingface to 'utils/tts/'")

    def transcribe(self, audio_data, sample_rate=16000):
        """Converts Audio Data (numpy) -> Text"""
        try:
            import scipy.io.wavfile as wav
            temp_file = "temp_stt_input.wav"
            wav.write(temp_file, sample_rate, (audio_data * 32767).astype(np.int16))
            
            result = self.stt_model.transcribe(temp_file, fp16=False)
            text = result['text'].strip()
            
            if os.path.exists(temp_file): os.remove(temp_file)
            return text
        except Exception as e:
            print(f"STT Error: {e}")
            return ""

    def say(self, text):
        """Adds text to the speech queue (Non-blocking)"""
        if not self.tts_voice:
            print(f"[Silent Mode] Robot says: {text}")
            return
        self.speech_queue.put(text)

    def _speech_worker(self):
        """Background thread that handles talking using System Call"""
        while True:
            text = self.speech_queue.get()
            if text is None: break
            
            self.is_speaking = True
            print(f"🤖 Speaking: {text}")
            
            try:
                # 1. Synthesize to WAV
                wave_file = "temp_tts_output.wav"
                with wave.open(wave_file, "wb") as wav_stream:
                    wav_stream.setnchannels(1)
                    wav_stream.setsampwidth(2)
                    wav_stream.setframerate(22050)
                    self.tts_voice.synthesize_wav(text, wav_stream)

                # 2. Play using APLAY (System Call)
                # This isolates the playback process so it CANNOT crash Python
                if os.path.exists(wave_file):
                    subprocess.run(
                        ["aplay", "-q", wave_file], 
                        check=False  # Don't crash if aplay has a minor error
                    )
                    os.remove(wave_file)
                
            except Exception as e:
                print(f"TTS Error: {e}")
            finally:
                self.is_speaking = False
                self.speech_queue.task_done()