# import torch
# import torchaudio
# import sounddevice as sd
# import numpy as np
# import random
# import librosa
# import os
# import json
# import re
# from pyannote.audio import Pipeline
# from speechbrain.inference.speaker import EncoderClassifier
# from scipy.spatial.distance import cosine
# from scipy.io.wavfile import write

# # --- CONFIGURATION & SETUP ---
# device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
# print(f"Using device: {device}")

# # Define directories
# BASE_DIR = "utils"
# DATA_DIR = os.path.join(BASE_DIR, "audio_samples")

# # Ensure directories exist
# os.makedirs(DATA_DIR, exist_ok=True)

# # Load classifier
# classifier = EncoderClassifier.from_hparams(
#     source="speechbrain/spkrec-ecapa-voxceleb",
#     run_opts={"device": device}
# )

# # Recording parameters
# FS = 16000
# ENROLLMENT_DURATION = 10
# VERIFICATION_DURATION = 10
# THRESHOLD = 0.7  # Similarity threshold to confirm identity

# # Tongue twisters
# enrollment_twisters = [
#     "The quick brown fox jumps over the lazy dog",
#     "She sells seashells by the seashore",
#     "Peter Piper picked a peck of pickled peppers",
#     "How much wood would a woodchuck chuck if a woodchuck could chuck wood"
# ]

# verification_twisters = [
#     "The quick brown fox jumps over the lazy dog",
#     "She sells seashells by the seashore",
#     "Peter Piper picked a peck of pickled peppers",
#     "How much wood would a woodchuck chuck if a woodchuck could chuck wood",
#     "Fuzzy Wuzzy was a bear, Fuzzy Wuzzy had no hair",
#     "Unique New York, you know you need unique New York",
#     "Red leather, yellow leather",
#     "Six slippery snails slid slowly seaward",
#     "Betty Botter bought some butter, but she said the butter's bitter"
# ]

# def sanitize_filename(name):
#     """Converts a name like 'John Doe' to 'john_doe' for safe saving"""
#     clean_name = re.sub(r'[^a-zA-Z0-9 ]', '', name).strip().lower().replace(' ', '_')
#     return clean_name

# def get_user_filenames(username):
#     """Returns the specific file paths for a given user"""
#     safe_name = sanitize_filename(username)
#     return {
#         "voiceprint": os.path.join(DATA_DIR, f"{safe_name}_voiceprint.npy"),
#         "cqcc": os.path.join(DATA_DIR, f"{safe_name}_cqcc.npy"),
#         "metadata": os.path.join(DATA_DIR, f"{safe_name}_metadata.json")
#     }

# def cleanup_temp_file(filepath):
#     """Safely delete a temporary file"""
#     if os.path.exists(filepath):
#         try:
#             os.remove(filepath)
#         except Exception as e:
#             print(f"Warning: Could not delete temp file {filepath}: {e}")

# def record_audio(duration, fs=FS):
#     """Record audio from microphone"""
#     print("Recording... Speak now.")
#     audio = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='float32')
#     sd.wait()
#     print("Recording complete.\n")
#     return audio.flatten()

# def extract_cqcc(filename):
#     """Extract CQCC features from audio file"""
#     y, sr = librosa.load(filename, sr=None)
#     cqcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
#     return np.mean(cqcc.T, axis=0)

# def list_enrolled_users():
#     """Lists all users currently in the database"""
#     if not os.path.exists(DATA_DIR):
#         return []
    
#     files = os.listdir(DATA_DIR)
#     users = set()
#     for f in files:
#         if f.endswith("_metadata.json"):
#             # Extract name part: "john_doe_metadata.json" -> "john_doe"
#             clean_name = f.replace("_metadata.json", "")
#             users.add(clean_name)
#     return list(users)

# def enroll_speaker():
#     """Enroll a new speaker with prefixed filenames"""
#     print("\n" + "="*60)
#     print("ENROLLMENT MODE")
#     print("="*60)
    
#     print("Please enter your details:")
#     user_name = input("Name: ").strip()
#     user_age = input("Age: ").strip()
    
#     if not user_name:
#         print("Error: Name cannot be empty.")
#         return

#     # Generate specific paths for this user
#     user_files = get_user_filenames(user_name)
    
#     # Check if already exists
#     if os.path.exists(user_files["metadata"]):
#         overwrite = input(f"User '{user_name}' already exists. Overwrite? (y/n): ").lower()
#         if overwrite != 'y':
#             print("Enrollment cancelled.")
#             return

#     user_data = {
#         "name": user_name,
#         "age": user_age,
#         "id": sanitize_filename(user_name)
#     }
    
#     print(f"\nProfile created for {user_name}. Proceeding to voice recording...")
#     print("You will be asked to read 4 tongue twisters.")
#     print("Each recording will last 10 seconds.\n")
    
#     recorded_audios = []
#     for i, twister in enumerate(enrollment_twisters):
#         print(f"Tongue Twister {i+1}/4:")
#         print(f"'{twister}'")
#         input("Press ENTER when ready to record...")
#         audio = record_audio(ENROLLMENT_DURATION)
#         recorded_audios.append(audio)
    
#     combined_audio = np.concatenate(recorded_audios)
#     temp_filename = "temp_enrollment.wav"
#     write(temp_filename, FS, (combined_audio * 32767).astype(np.int16))
    
#     try:
#         # Extract and save embedding
#         waveform, _ = torchaudio.load(temp_filename)
#         embedding = classifier.encode_batch(waveform.to(device)).squeeze().cpu().detach().numpy()
#         np.save(user_files["voiceprint"], embedding)
        
#         # Extract and save CQCC
#         cqcc = extract_cqcc(temp_filename)
#         np.save(user_files["cqcc"], cqcc)
        
#         # Save User Data
#         with open(user_files["metadata"], "w") as f:
#             json.dump(user_data, f)
            
#         print(f"\nSuccessfully enrolled {user_name}!")
#         print(f"Files saved in {DATA_DIR}")

#     finally:
#         cleanup_temp_file(temp_filename)
    
#     print("="*60 + "\n")

# def verify_speaker():
#     """Identifies the speaker by comparing against ALL enrolled users"""
#     print("\n" + "="*60)
#     print("IDENTIFICATION MODE")
#     print("="*60)
    
#     # 1. Check if we have any users
#     enrolled_users = list_enrolled_users()
#     if not enrolled_users:
#         print("No users enrolled yet! Please run Enrollment first.")
#         return

#     print(f"Database contains {len(enrolled_users)} users.")
    
#     # 2. Record Input Audio
#     prompt = random.choice(verification_twisters)
#     print(f"\nPlease say the following:")
#     print(f"'{prompt}'\n")
    
#     input("Press ENTER when ready to record...")
#     audio = record_audio(VERIFICATION_DURATION)
    
#     temp_input_file = "temp_input.wav"
#     temp_segment_file = "temp_segment.wav"
#     write(temp_input_file, FS, (audio * 32767).astype(np.int16))
    
#     print("Processing audio...")
    
#     try:
#         # 3. Extract Features from Input Audio (Once)
        
#         # Helper: Extract features from a waveform
#         def get_features_from_waveform(wav, sample_rate, segment_file_path):
#             # Embedding
#             emb = classifier.encode_batch(wav.to(device)).squeeze().cpu().detach().numpy()
#             # CQCC (needs a file on disk)
#             torchaudio.save(segment_file_path, wav, sample_rate)
#             cq = extract_cqcc(segment_file_path)
#             return emb, cq

#         # Try Diarization first
#         try:
#             HF_TOKEN = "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" 
#             diarization_pipeline = Pipeline.from_pretrained(
#                 "pyannote/speaker-diarization-3.1",
#                 use_auth_token=HF_TOKEN
#             )
#             diarization_pipeline.to(device)
            
#             diarization = diarization_pipeline(temp_input_file)
            
#             # Find the longest speech segment
#             best_segment = None
#             max_duration = 0
            
#             for segment, _, _ in diarization.itertracks(yield_label=True):
#                 if segment.duration > max_duration:
#                     max_duration = segment.duration
#                     best_segment = segment
            
#             if best_segment and max_duration > 0.5:
#                 info = torchaudio.info(temp_input_file)
#                 sr = info.sample_rate
#                 frame_offset = int(best_segment.start * sr)
#                 num_frames = int(best_segment.duration * sr)
                
#                 waveform, _ = torchaudio.load(temp_input_file, frame_offset=frame_offset, num_frames=num_frames)
#             else:
#                 raise Exception("No valid speech segment found")

#         except Exception as e:
#             print(f"Diarization skipped/failed ({e}), using full audio...")
#             waveform, sr = torchaudio.load(temp_input_file)

#         # Get features for the input audio
#         input_embedding, input_cqcc = get_features_from_waveform(waveform, 16000, temp_segment_file)
#         input_variability = np.std(input_embedding)

#         # 4. Compare against ALL enrolled users
#         best_match_name = None
#         best_match_score = -1.0
        
#         print("\nComparing against database...")
        
#         for username in enrolled_users:
#             files = get_user_filenames(username)
            
#             # Load user data
#             try:
#                 user_emb = np.load(files["voiceprint"])
#                 user_cqcc = np.load(files["cqcc"])
                
#                 # Calculate scores
#                 emb_sim = 1 - cosine(user_emb, input_embedding)
#                 cqcc_sim = 1 - cosine(user_cqcc, input_cqcc)
                
#                 combined_score = (emb_sim + cqcc_sim) / 2
                
#                 # Debug print (optional, good for tuning)
#                 # print(f"  - {username}: {combined_score:.3f}")
                
#                 if combined_score > best_match_score:
#                     best_match_score = combined_score
#                     best_match_name = username
                    
#             except Exception as e:
#                 print(f"Skipping corrupted profile {username}: {e}")

#         # 5. Final Decision
#         print("\n" + "="*60)
        
#         if best_match_score > THRESHOLD and input_variability > 0.1:
#             # Load metadata for nice display name
#             files = get_user_filenames(best_match_name)
#             with open(files["metadata"], "r") as f:
#                 meta = json.load(f)
#                 display_name = meta.get("name", best_match_name)
                
#             print(f"IDENTIFICATION SUCCESSFUL!")
#             print(f"✓ Identity: {display_name}")
#             print(f"  Confidence Score: {best_match_score:.3f}")
#         else:
#             print("IDENTIFICATION FAILED")
#             print("✗ Unknown Speaker")
#             print(f"  Best guess was: {best_match_name} ({best_match_score:.3f})")
#             print(f"  Threshold required: {THRESHOLD}")
            
#         print("="*60 + "\n")

#     finally:
#         cleanup_temp_file(temp_input_file)
#         cleanup_temp_file(temp_segment_file)

# def main():
#     while True:
#         print("\n" + "="*60)
#         print("SPEAKER RECOGNITION SYSTEM")
#         print("="*60)
#         print("1. Enroll new speaker")
#         print("2. Identify speaker (Verify)")
#         print("3. List enrolled users")
#         print("4. Exit")
#         print("="*60)
        
#         choice = input("\nEnter your choice (1-4): ").strip()
        
#         if choice == "1":
#             enroll_speaker()
#         elif choice == "2":
#             verify_speaker()
#         elif choice == "3":
#             users = list_enrolled_users()
#             print("\nEnrolled Users:")
#             if users:
#                 for u in users: print(f"- {u}")
#             else:
#                 print("None")
#         elif choice == "4":
#             print("\nGoodbye!\n")
#             break
#         else:
#             print("\nInvalid choice. Please enter 1-4.\n")

# if __name__ == "__main__":
#     main()

import torch
import torchaudio
import sounddevice as sd
import numpy as np
import random
import librosa
import os
import json
import re
from pyannote.audio import Pipeline
from speechbrain.inference.speaker import EncoderClassifier
from transformers import pipeline  # NEW: For emotion recognition
from scipy.spatial.distance import cosine
from scipy.io.wavfile import write

# --- CONFIGURATION & SETUP ---
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"Using device: {device}")

# Define directories
BASE_DIR = "utils"
DATA_DIR = os.path.join(BASE_DIR, "audio_samples")

# Ensure directories exist
os.makedirs(DATA_DIR, exist_ok=True)

# 1. Load Speaker Recognition Model
print("Loading Speaker Recognition Model...")
speaker_classifier = EncoderClassifier.from_hparams(
    source="speechbrain/spkrec-ecapa-voxceleb",
    run_opts={"device": device}
)

# 2. Load Emotion Recognition Model (NEW)
print("Loading Emotion Recognition Model...")
# We use a robust model from the SUPERB benchmark
emotion_classifier = pipeline(
    "audio-classification", 
    model="superb/wav2vec2-base-superb-er",
    device=0 if torch.cuda.is_available() else -1
)

# Map abbreviated labels to full text
EMOTION_MAP = {
    "neu": "Neutral 😐",
    "hap": "Happy 😃",
    "ang": "Angry 😡",
    "sad": "Sad 😢"
}

# Recording parameters
FS = 16000
ENROLLMENT_DURATION = 10
VERIFICATION_DURATION = 10
THRESHOLD = 0.7

# Tongue twisters
enrollment_twisters = [
    "The quick brown fox jumps over the lazy dog",
    "She sells seashells by the seashore",
    "Peter Piper picked a peck of pickled peppers",
    "How much wood would a woodchuck chuck if a woodchuck could chuck wood"
]

verification_twisters = [
    "The quick brown fox jumps over the lazy dog",
    "She sells seashells by the seashore",
    "Peter Piper picked a peck of pickled peppers",
    "How much wood would a woodchuck chuck if a woodchuck could chuck wood",
    "Fuzzy Wuzzy was a bear, Fuzzy Wuzzy had no hair",
    "Unique New York, you know you need unique New York",
    "Red leather, yellow leather",
    "Six slippery snails slid slowly seaward",
    "Betty Botter bought some butter, but she said the butter's bitter"
]

def sanitize_filename(name):
    """Converts a name like 'John Doe' to 'john_doe'"""
    clean_name = re.sub(r'[^a-zA-Z0-9 ]', '', name).strip().lower().replace(' ', '_')
    return clean_name

def get_user_filenames(username):
    """Returns the specific file paths for a given user"""
    safe_name = sanitize_filename(username)
    return {
        "voiceprint": os.path.join(DATA_DIR, f"{safe_name}_voiceprint.npy"),
        "cqcc": os.path.join(DATA_DIR, f"{safe_name}_cqcc.npy"),
        "metadata": os.path.join(DATA_DIR, f"{safe_name}_metadata.json")
    }

def cleanup_temp_file(filepath):
    if os.path.exists(filepath):
        try:
            os.remove(filepath)
        except Exception as e:
            print(f"Warning: Could not delete temp file {filepath}: {e}")

def record_audio(duration, fs=FS):
    print("Recording... Speak now.")
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='float32')
    sd.wait()
    print("Recording complete.\n")
    return audio.flatten()

def extract_cqcc(filename):
    y, sr = librosa.load(filename, sr=None)
    cqcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
    return np.mean(cqcc.T, axis=0)

def list_enrolled_users():
    if not os.path.exists(DATA_DIR):
        return []
    files = os.listdir(DATA_DIR)
    users = set()
    for f in files:
        if f.endswith("_metadata.json"):
            clean_name = f.replace("_metadata.json", "")
            users.add(clean_name)
    return list(users)

def get_emotion(audio_file):
    """Predicts emotion from audio file"""
    try:
        # The pipeline returns a list of dictionaries [{'label': 'neu', 'score': 0.9}, ...]
        results = emotion_classifier(audio_file, top_k=1)
        raw_label = results[0]['label']
        score = results[0]['score']
        
        # Convert 'neu' to 'Neutral', etc.
        human_label = EMOTION_MAP.get(raw_label, raw_label)
        return human_label, score
    except Exception as e:
        print(f"Emotion detection failed: {e}")
        return "Unknown", 0.0

def enroll_speaker():
    """Enroll a new speaker"""
    print("\n" + "="*60)
    print("ENROLLMENT MODE")
    print("="*60)
    
    print("Please enter your details:")
    user_name = input("Name: ").strip()
    user_age = input("Age: ").strip()
    
    if not user_name:
        print("Error: Name cannot be empty.")
        return

    user_files = get_user_filenames(user_name)
    
    if os.path.exists(user_files["metadata"]):
        overwrite = input(f"User '{user_name}' already exists. Overwrite? (y/n): ").lower()
        if overwrite != 'y': return

    user_data = {
        "name": user_name,
        "age": user_age,
        "id": sanitize_filename(user_name)
    }
    
    print(f"\nProfile created for {user_name}. Proceeding to voice recording...")
    
    recorded_audios = []
    for i, twister in enumerate(enrollment_twisters):
        print(f"Tongue Twister {i+1}/4:")
        print(f"'{twister}'")
        input("Press ENTER when ready to record...")
        audio = record_audio(ENROLLMENT_DURATION)
        recorded_audios.append(audio)
    
    combined_audio = np.concatenate(recorded_audios)
    temp_filename = "temp_enrollment.wav"
    write(temp_filename, FS, (combined_audio * 32767).astype(np.int16))
    
    try:
        waveform, _ = torchaudio.load(temp_filename)
        embedding = speaker_classifier.encode_batch(waveform.to(device)).squeeze().cpu().detach().numpy()
        np.save(user_files["voiceprint"], embedding)
        
        cqcc = extract_cqcc(temp_filename)
        np.save(user_files["cqcc"], cqcc)
        
        with open(user_files["metadata"], "w") as f:
            json.dump(user_data, f)
            
        print(f"\nSuccessfully enrolled {user_name}!")
        print(f"Files saved in {DATA_DIR}")

    finally:
        cleanup_temp_file(temp_filename)
    
    print("="*60 + "\n")

def verify_and_analyze():
    """Identifies speaker AND detects emotion"""
    print("\n" + "="*60)
    print("SPEAKER & EMOTION IDENTIFICATION")
    print("="*60)
    
    enrolled_users = list_enrolled_users()
    if not enrolled_users:
        print("No users enrolled yet! Please run Enrollment first.")
        return

    print(f"Database contains {len(enrolled_users)} users.")
    
    prompt = random.choice(verification_twisters)
    print(f"\nPlease say the following (with any emotion!):")
    print(f"'{prompt}'\n")
    
    input("Press ENTER when ready to record...")
    audio = record_audio(VERIFICATION_DURATION)
    
    temp_input_file = "temp_input.wav"
    temp_segment_file = "temp_segment.wav"
    write(temp_input_file, FS, (audio * 32767).astype(np.int16))
    
    print("Processing audio...")
    
    try:
        # --- 1. SPEAKER IDENTIFICATION ---
        try:
            HF_TOKEN = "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" 
            diarization_pipeline = Pipeline.from_pretrained(
                "pyannote/speaker-diarization-3.1",
                use_auth_token=HF_TOKEN
            )
            diarization_pipeline.to(device)
            
            diarization = diarization_pipeline(temp_input_file)
            
            # Find longest segment
            best_segment = None
            max_duration = 0
            for segment, _, _ in diarization.itertracks(yield_label=True):
                if segment.duration > max_duration:
                    max_duration = segment.duration
                    best_segment = segment
            
            if best_segment and max_duration > 0.5:
                info = torchaudio.info(temp_input_file)
                sr = info.sample_rate
                frame_offset = int(best_segment.start * sr)
                num_frames = int(best_segment.duration * sr)
                waveform, _ = torchaudio.load(temp_input_file, frame_offset=frame_offset, num_frames=num_frames)
            else:
                raise Exception("No valid speech segment found")

        except Exception as e:
            print(f"Diarization skipped ({e}), using full audio...")
            waveform, sr = torchaudio.load(temp_input_file)

        # Extract Speaker Features
        input_embedding = speaker_classifier.encode_batch(waveform.to(device)).squeeze().cpu().detach().numpy()
        torchaudio.save(temp_segment_file, waveform, 16000)
        input_cqcc = extract_cqcc(temp_segment_file)
        
        # Compare with Database
        best_match_name = None
        best_match_score = -1.0
        
        for username in enrolled_users:
            files = get_user_filenames(username)
            try:
                user_emb = np.load(files["voiceprint"])
                user_cqcc = np.load(files["cqcc"])
                
                emb_sim = 1 - cosine(user_emb, input_embedding)
                cqcc_sim = 1 - cosine(user_cqcc, input_cqcc)
                combined_score = (emb_sim + cqcc_sim) / 2
                
                if combined_score > best_match_score:
                    best_match_score = combined_score
                    best_match_name = username
            except: pass

        # --- 2. EMOTION RECOGNITION ---
        # We pass the temp file to the emotion pipeline
        # Note: We use the full input file to capture context, or you can use temp_segment_file
        emotion_label, emotion_conf = get_emotion(temp_input_file)

        # --- 3. FINAL OUTPUT ---
        print("\n" + "="*60)
        
        # Speaker Result
        if best_match_score > THRESHOLD:
            files = get_user_filenames(best_match_name)
            with open(files["metadata"], "r") as f:
                meta = json.load(f)
                display_name = meta.get("name", best_match_name)
            
            print(f"👤 SPEAKER:  {display_name}")
            print(f"   Confidence: {best_match_score:.1%}")
        else:
            print("👤 SPEAKER:  Unknown")
        
        print("-" * 30)
        
        # Emotion Result
        print(f"🎭 EMOTION:  {emotion_label}")
        print(f"   Confidence: {emotion_conf:.1%}")
            
        print("="*60 + "\n")

    finally:
        cleanup_temp_file(temp_input_file)
        cleanup_temp_file(temp_segment_file)

def main():
    while True:
        print("\n" + "="*60)
        print("AI VOICE ANALYSIS SYSTEM")
        print("="*60)
        print("1. Enroll new speaker")
        print("2. Identify Speaker & Emotion")
        print("3. List enrolled users")
        print("4. Exit")
        print("="*60)
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == "1":
            enroll_speaker()
        elif choice == "2":
            verify_and_analyze()
        elif choice == "3":
            users = list_enrolled_users()
            print("\nEnrolled Users:")
            if users:
                for u in users: print(f"- {u}")
            else:
                print("None")
        elif choice == "4":
            print("\nGoodbye!\n")
            break
        else:
            print("\nInvalid choice. Please enter 1-4.\n")

if __name__ == "__main__":
    main()