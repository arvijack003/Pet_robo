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
                except Exception as e:
                    print(f"Failed to load Piper model: {e}")
            else:
                print(f"⚠️ Piper TTS Model missing at: {onnx_path}")
                print("Download 'en_US-lessac-medium.onnx' and '.json' from huggingface to 'utils/tts/'")
                print("Falling back to system TTS.")

        # If piper failed, try pyttsx3 as a fallback
        self.fallback_engine = None
        if not self.tts_voice:
            try:
                import pyttsx3
                self.fallback_engine = pyttsx3.init()
                self.fallback_engine.setProperty('rate', 160)
                print("✅ System TTS (pyttsx3) initialized as fallback.")
            except ImportError:
                print("⚠️ pyttsx3 not installed. Install with `pip install pyttsx3` for fallback voice.")
        
        # Start the background worker thread
        threading.Thread(target=self._speech_worker, daemon=True).start()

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
        if not self.tts_voice and not self.fallback_engine:
            print(f"[Silent Mode] Robot says: {text}")
            return
        clean = self._sanitize_for_tts(text)
        if clean:
            self.speech_queue.put(clean)

    @staticmethod
    def _sanitize_for_tts(text):
        """Strip markdown and formatting so TTS reads clean text."""
        import re
        s = text

        # Remove action/emote text: *purrs*, *sighs deeply*, etc.
        s = re.sub(r'\*[^*]+\*', '', s)

        # Remove markdown bold/italic markers that survived
        s = s.replace('**', '').replace('__', '')
        s = s.replace('*', '').replace('_', ' ')

        # Remove markdown headers
        s = re.sub(r'^#+\s*', '', s, flags=re.MULTILINE)

        # Remove markdown links [text](url) → text
        s = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', s)

        # Remove common emoji (unicode ranges)
        s = re.sub(
            r'[\U0001F600-\U0001F64F'   # emoticons
            r'\U0001F300-\U0001F5FF'      # symbols & pictographs
            r'\U0001F680-\U0001F6FF'      # transport
            r'\U0001F900-\U0001F9FF'      # supplemental
            r'\U00002702-\U000027B0'      # dingbats
            r'\U0000FE00-\U0000FE0F'      # variation selectors
            r'\U0000200D'                 # zero width joiner
            r']+', '', s
        )

        # Collapse whitespace
        s = re.sub(r'\s+', ' ', s).strip()

        return s

    @staticmethod
    def _split_sentences(text):
        """Split text into natural speech chunks by punctuation."""
        import re
        # Split on sentence-ending punctuation, keeping the punctuation
        parts = re.split(r'(?<=[.!?;:,])\s+', text)
        # Filter empty parts and merge very short ones
        chunks = []
        buffer = ""
        for part in parts:
            part = part.strip()
            if not part:
                continue
            buffer = (buffer + " " + part).strip() if buffer else part
            # Flush buffer if it's long enough or ends with sentence ender
            if len(buffer) > 20 or buffer[-1] in '.!?':
                chunks.append(buffer)
                buffer = ""
        if buffer:
            chunks.append(buffer)
        return chunks if chunks else [text]

    def _speech_worker(self):
        """Background thread — splits text, synthesizes chunks, merges, plays."""
        import platform
        is_mac = platform.system() == 'Darwin'

        while True:
            text = self.speech_queue.get()
            if text is None:
                break

            self.is_speaking = True
            print(f"🤖 Speaking: {text}")

            try:
                if self.tts_voice:
                    self._speak_piper_chunked(text, is_mac)
                elif self.fallback_engine:
                    self.fallback_engine.say(text)
                    self.fallback_engine.runAndWait()
            except Exception as e:
                print(f"TTS Error: {e}")
            finally:
                self.is_speaking = False
                self.speech_queue.task_done()

    def _speak_piper_chunked(self, text, is_mac):
        """Split text → synthesize each chunk → merge WAVs → play once."""
        import struct

        chunks = self._split_sentences(text)
        chunk_files = []
        sample_rate = 22050
        sample_width = 2
        n_channels = 1

        try:
            # 1. Synthesize each chunk to a temp WAV
            for i, chunk in enumerate(chunks):
                chunk = chunk.strip()
                if not chunk:
                    continue
                tmp = f"_tts_chunk_{i}.wav"
                try:
                    with wave.open(tmp, "wb") as wf:
                        wf.setnchannels(n_channels)
                        wf.setsampwidth(sample_width)
                        wf.setframerate(sample_rate)
                        self.tts_voice.synthesize_wav(chunk, wf)
                    chunk_files.append(tmp)
                except Exception as e:
                    print(f"TTS chunk error ({chunk[:30]}...): {e}")

            if not chunk_files:
                return

            # 2. Merge all chunk WAVs into one
            combined_file = "temp_tts_output.wav"
            all_frames = b""
            for cf in chunk_files:
                try:
                    with wave.open(cf, "rb") as rf:
                        all_frames += rf.readframes(rf.getnframes())
                except Exception as e:
                    print(f"WAV read error ({cf}): {e}")

            with wave.open(combined_file, "wb") as out:
                out.setnchannels(n_channels)
                out.setsampwidth(sample_width)
                out.setframerate(sample_rate)
                out.writeframes(all_frames)

            # 3. Play the combined file
            if os.path.exists(combined_file):
                player = "afplay" if is_mac else "aplay"
                subprocess.run(
                    [player, combined_file] if is_mac else [player, "-q", combined_file],
                    check=False
                )

        finally:
            # 4. Cleanup all temp files
            for cf in chunk_files:
                try:
                    os.remove(cf)
                except OSError:
                    pass
            try:
                os.remove("temp_tts_output.wav")
            except OSError:
                pass