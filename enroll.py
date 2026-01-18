import torch
import sounddevice as sd
import numpy as np
import os
import json
import torchaudio
from speechbrain.inference.speaker import EncoderClassifier
from scipy.io.wavfile import write

# --- CONFIG ---
DATA_DIR = "utils/audio_samples"
os.makedirs(DATA_DIR, exist_ok=True)
DURATION = 5  # Seconds to record
FS = 16000

print("--- SPEAKER ENROLLMENT ---")
print("Loading Model... (This takes a moment)")
# Use CPU to avoid VRAM conflicts if Robot is running
classifier = EncoderClassifier.from_hparams(
    source="speechbrain/spkrec-ecapa-voxceleb",
    run_opts={"device": "cpu"} 
)

def enroll():
    name = input("\nEnter your Name (e.g., 'Stark'): ").strip()
    clean_name = name.lower().replace(" ", "_")
    
    print(f"\nI will record for {DURATION} seconds.")
    print("Please read this sentence clearly and naturally:")
    print(f"--> 'Hello robot, my name is {name} and I am teaching you my voice.'")
    input("\nPress ENTER to start recording...")
    
    # 1. Record
    print("Recording... Speak now!")
    audio = sd.rec(int(DURATION * FS), samplerate=FS, channels=1, dtype='float32')
    sd.wait()
    print("Recording Complete.")

    # 2. Save Temp File
    temp_file = "temp_enroll.wav"
    write(temp_file, FS, (audio * 32767).astype(np.int16))
    
    # 3. Generate Voice Print (Embedding)
    signal, fs = torchaudio.load(temp_file)
    embedding = classifier.encode_batch(signal).squeeze().cpu().detach().numpy()
    
    # 4. Save to Disk
    np.save(os.path.join(DATA_DIR, f"{clean_name}_voiceprint.npy"), embedding)
    
    # Save readable metadata
    with open(os.path.join(DATA_DIR, f"{clean_name}_meta.json"), "w") as f:
        json.dump({"name": name}, f)
        
    print(f"\nSUCCESS! {name} has been saved.")
    print(f"File stored in: {DATA_DIR}")
    os.remove(temp_file)

if __name__ == "__main__":
    enroll()
