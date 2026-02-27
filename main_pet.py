import pygame
import sys
import cv2
import threading
import queue
import time
import numpy as np
import sounddevice as sd

# --- IMPORTS ---
from robot_face import CatEyes, WIDTH, HEIGHT, BG_COLOR
from pet_brain import PetBrain
from gesture_detector import GestureDetector

# --- CHECK MODULES ---
try:
    from voice_detection import VoiceSystem
    VOICE_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ WARNING: voice_detection.py failed to load. REAL ERROR: {e}")
    VOICE_AVAILABLE = False

try:
    from llm_handler import LLMClient
    LLM_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ WARNING: llm_handler.py failed to load. REAL ERROR: {e}")
    LLM_AVAILABLE = False

try:
    from speech_engine import SpeechEngine
    TTS_AVAILABLE = True
except ImportError as e:
    print(f"⚠️ WARNING: speech_engine.py failed to load. REAL ERROR: {e}")
    TTS_AVAILABLE = False

# --- CONFIGURATION ---
FPS = 30
VOICE_LISTEN_DURATION = 4.0
CLAP_THRESHOLD = 0.8
SILENCE_THRESHOLD = 0.02
AUTONOMOUS_CHECK_INTERVAL = 15  # Check for autonomous behavior every 15 sec

# --- GLOBAL STATE ---
voice_queue = queue.Queue()
gesture_queue = queue.Queue()
bot_mouth = None
is_sleeping = True
just_woke_up = False

# --- AUDIO WORKER ---
def audio_listener_worker(mic_index):
    global is_sleeping, just_woke_up
    if not VOICE_AVAILABLE:
        print("⚠️ VOICE_AVAILABLE is False — audio thread will NOT start.")
        return
    
    print(f">> Audio Thread Started on Device {mic_index}...")
    
    sd.default.device = (mic_index, None)
    sd.default.latency = 'high'
    
    try:
        bot_ears = VoiceSystem()
        print("✅ VoiceSystem initialized successfully.")
    except Exception as e:
        print(f"❌ FATAL: VoiceSystem failed to initialize: {e}")
        print("   Audio thread is EXITING. Voice input will NOT work.")
        return
    
    # Quick mic test
    try:
        test_audio = sd.rec(int(0.3 * 16000), samplerate=16000, channels=1, dtype='float32')
        sd.wait()
        test_vol = np.linalg.norm(test_audio) * 10
        print(f"🎤 Mic test — Volume: {test_vol:.4f} (threshold: clap={CLAP_THRESHOLD}, silence={SILENCE_THRESHOLD})")
        if test_vol < 0.001:
            print("⚠️ WARNING: Mic volume is near zero. Check mic permissions or device ID.")
    except Exception as e:
        print(f"❌ Mic test FAILED: {e}")
    
    loop_count = 0
    while True:
        try:
            # Pause if speaking
            if bot_mouth and bot_mouth.is_speaking:
                time.sleep(0.5)
                continue
            
            # Sleep mode (clap detection)
            if is_sleeping:
                audio = bot_ears.listen(duration=0.5)
                if audio is not None:
                    volume = np.linalg.norm(audio) * 10
                    # Print volume periodically so user can confirm mic is working
                    loop_count += 1
                    if loop_count % 20 == 0:
                        print(f"🔇 [Sleep] Listening... vol={volume:.4f} (need >{CLAP_THRESHOLD} to wake)")
                    if volume > CLAP_THRESHOLD:
                        print(f"👏 CLAP DETECTED! (Vol: {volume:.2f})")
                        is_sleeping = False
                        just_woke_up = True
                        voice_queue.put(("WAKE_TRIGGER", "User", "NEUTRAL"))
                continue
            
            # Awake mode
            audio = bot_ears.listen(duration=VOICE_LISTEN_DURATION)
            if audio is not None:
                vol = np.linalg.norm(audio) * 10
                loop_count += 1
                if loop_count % 5 == 0:
                    print(f"🎙️ [Awake] Listening... vol={vol:.4f} (need >{SILENCE_THRESHOLD} to process)")
                if vol > SILENCE_THRESHOLD:
                    print(f"🎙️ Speech detected (vol={vol:.4f}), analyzing...")
                    text, name, emo, conf = bot_ears.analyze(audio)
                    if text:
                        print(f"📝 Transcribed: '{text}' | Speaker: {name} | Emotion: {emo}")
                        voice_queue.put((text, name, emo))
                    else:
                        print(f"📝 Analysis returned empty text (noise?)")
            
            time.sleep(0.1)
            
        except Exception as e:
            print(f"Audio Loop Error: {e}")
            import traceback
            traceback.print_exc()
            time.sleep(1)

# --- HELPER: MIC SELECTION ---
def select_microphone():
    print("\n--- AVAILABLE MICROPHONES ---")
    print(sd.query_devices())
    print("-----------------------------")
    try:
        idx = int(input("Enter Mic ID: "))
        return idx
    except:
        return None

# --- MAIN ---
if __name__ == "__main__":
    mic_idx = select_microphone()
    
    # Initialize LLM (optional but recommended)
    llm_client = None
    if LLM_AVAILABLE:
        llm_client = LLMClient(host="http://127.0.0.1:1234")
    
    # Initialize pet brain WITH LLM
    pet = PetBrain(name="Emo", llm_client=llm_client)
    
    # Initialize gesture detector
    gesture_detector = GestureDetector()
    
    # Initialize Pygame
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("EMO: Pet Robot AI")
    clock = pygame.time.Clock()
    cap = cv2.VideoCapture(0)
    font = pygame.font.SysFont("arial", 20)
    small_font = pygame.font.SysFont("arial", 14)
    
    # Initialize TTS
    if TTS_AVAILABLE:
        bot_mouth = SpeechEngine(model_dir="utils/tts")
    
    # Start audio thread
    if VOICE_AVAILABLE:
        t = threading.Thread(target=audio_listener_worker, args=(mic_idx,), daemon=True)
        t.start()
    
    # Initialize face
    cat = CatEyes(screen)
    running = True
    
    current_speaker = "System"
    current_response = "Zzz... (Clap to Wake)"
    face_override_timer = 0
    current_face_override = None
    last_autonomous_check = time.time()
    last_gesture = None
    gesture_cooldown = 0
    
    print("\n--- PET ROBOT STARTED ---")
    print("Gestures: 👍=Treat, ✋=Pet, ☝️=Play")
    
    while running:
        ret, frame = cap.read()
        if not ret:
            continue
        
        frame = cv2.flip(frame, 1)
        
        # === GESTURE DETECTION ===
        annotated_frame, gesture_info = gesture_detector.process_frame(frame)
        
        # Process confirmed gestures (with cooldown to avoid spam)
        if gesture_info["detected"] and gesture_info["gesture"] != "NONE":
            current_gesture = gesture_info["gesture"]
            
            # Only trigger if different from last gesture or cooldown expired
            if (current_gesture != last_gesture or pygame.time.get_ticks() > gesture_cooldown):
                last_gesture = current_gesture
                gesture_cooldown = pygame.time.get_ticks() + 2000  # 2 sec cooldown
                
                # Queue gesture event
                gesture_queue.put((current_gesture, gesture_info["hand_position"]))
        
        # === AUTONOMOUS BEHAVIOR ===
        now = time.time()
        if not is_sleeping and now - last_autonomous_check > AUTONOMOUS_CHECK_INTERVAL:
            last_autonomous_check = now
            autonomous = pet.get_autonomous_behavior()
            if autonomous:
                current_response = autonomous["text"]
                current_speaker = "Emo"
                current_face_override = autonomous["face"]
                face_override_timer = pygame.time.get_ticks() + 4000
                
                if TTS_AVAILABLE and bot_mouth:
                    bot_mouth.say(current_response)
        
        # === PROCESS GESTURE QUEUE ===
        try:
            gesture_type, hand_pos = gesture_queue.get_nowait()
            
            # Wake on petting gesture (open palm) while sleeping
            if is_sleeping and gesture_type == "PET":
                print("✋ PET GESTURE DETECTED — Waking up!")
                is_sleeping = False
                just_woke_up = True
                voice_queue.put(("WAKE_TRIGGER", "User", "NEUTRAL"))
            elif not is_sleeping:
                response = None
                if gesture_type == "TREAT":
                    response = pet.receive_treat("User")
                    print("👍 User gave treat!")
                elif gesture_type == "PET":
                    response = pet.receive_petting("User")
                    print("✋ User is petting!")
                elif gesture_type == "PLAY":
                    response = pet.process_input("Let's play!", "User", "PLAYFUL")
                    print("☝️ User wants to play!")
                elif gesture_type == "PEACE":
                    response = pet.process_input("You're so cool!", "User", "HAPPY")
                    print("✌️ User made peace sign!")
                
                if response:
                    current_response = response["text"]
                    current_speaker = "Emo"
                    current_face_override = response["face"]
                    face_override_timer = pygame.time.get_ticks() + 3000
                    
                    # Point eyes at hand
                    cat.target_look_x = max(-1, min(1, (hand_pos[0] - 0.5) * 2.0))
                    cat.target_look_y = max(-1, min(1, (hand_pos[1] - 0.5) * 2.0))
                    
                    if TTS_AVAILABLE and bot_mouth:
                        bot_mouth.say(current_response)
                    
        except queue.Empty:
            pass
        
        # === PROCESS VOICE QUEUE ===
        try:
            u_text, u_name, u_emo = voice_queue.get_nowait()
            
            # Wake trigger
            if u_text == "WAKE_TRIGGER":
                current_response = "I'm awake! Who's there?"
                current_face_override = "CURIOUS"
                face_override_timer = pygame.time.get_ticks() + 3000
                
                if TTS_AVAILABLE and bot_mouth:
                    bot_mouth.say(current_response)
            
            # First greeting after wake
            elif just_woke_up:
                current_response = f"Oh hi {u_name}! *stretches*"
                current_face_override = "HAPPY"
                face_override_timer = pygame.time.get_ticks() + 3000
                just_woke_up = False
                
                if TTS_AVAILABLE and bot_mouth:
                    bot_mouth.say(current_response)
            
            # Normal interaction
            else:
                print(f"\n[{u_name}] ({u_emo}): '{u_text}'")
                
                # Pet brain decides: simple pet response OR complex LLM response
                response = pet.process_input(u_text, u_name, u_emo)
                
                current_response = response["text"]
                current_speaker = "Emo"
                current_face_override = response["face"]
                face_override_timer = pygame.time.get_ticks() + 4000
                
                # Log if LLM was used
                if response.get("use_llm", False):
                    print(f"[Emo] (via LLM 🧠) {current_response}")
                else:
                    print(f"[Emo] (pet personality 🐱) {current_response}")
                
                if TTS_AVAILABLE and bot_mouth:
                    bot_mouth.say(current_response)
                    
        except queue.Empty:
            pass
        
        # === FACE OVERRIDE TIMEOUT ===
        if current_face_override and pygame.time.get_ticks() > face_override_timer:
            current_face_override = None
        
        # === UPDATE PET STATE ===
        if is_sleeping:
            cat.set_state("SLEEPY")
            current_response = "Zzz... (Clap to Wake)"
        elif current_face_override:
            cat.set_state(current_face_override)
        else:
            # Use pet's natural mood
            cat.set_state(pet.current_mood)
        
        # === RENDER ===
        screen.fill(BG_COLOR)
        cat.update()
        
        # Bottom panel (dialogue)
        pygame.draw.rect(screen, (30, 30, 30), (0, HEIGHT-120, WIDTH, 120))
        
        # Text wrapping
        words = f"{current_speaker}: {current_response}".split()
        lines = []
        curr = []
        for w in words:
            if len(" ".join(curr + [w])) < 50:
                curr.append(w)
            else:
                lines.append(" ".join(curr))
                curr = [w]
        lines.append(" ".join(curr))
        
        # Render text
        for i, line in enumerate(lines[:3]):
            text_surf = font.render(line, True, (255, 255, 255))
            screen.blit(text_surf, (20, HEIGHT-100 + (i*25)))
        
        # Pet stats display (top right)
        stats = pet.get_status()
        stat_y = 10
        stat_labels = [
            f"Mood: {stats['mood']}",
            f"Hunger: {stats['hunger']}%",
            f"Energy: {stats['energy']}%",
            f"Affection: {stats['affection']}%",
            f"Treats: {stats['treats_today']}"
        ]
        
        for label in stat_labels:
            stat_surf = small_font.render(label, True, (200, 200, 200))
            screen.blit(stat_surf, (WIDTH - 180, stat_y))
            stat_y += 20
        
        pygame.display.flip()
        
        # === EVENT HANDLING ===
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w:
                    is_sleeping = False
                    voice_queue.put(("WAKE_TRIGGER", "Admin", "NEUTRAL"))
                elif event.key == pygame.K_t:  # Manual treat
                    gesture_queue.put(("TREAT", (0.5, 0.5)))
                elif event.key == pygame.K_p:  # Manual pet
                    gesture_queue.put(("PET", (0.5, 0.5)))
        
        cv2.imshow("Robot Vision + Gestures", annotated_frame)
        clock.tick(FPS)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    gesture_detector.cleanup()
    pygame.quit()
    sys.exit()