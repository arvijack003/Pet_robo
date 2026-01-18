import pygame
import sys
import cv2
import mediapipe as mp
import threading
import queue
import time
import numpy as np
import sounddevice as sd

# --- IMPORTS ---
from robot_face import CatEyes, WIDTH, HEIGHT, BG_COLOR

# --- CHECK MODULES ---
try:
    from voice_detection import VoiceSystem
    VOICE_AVAILABLE = True
except ImportError:
    print("❌ ERROR: voice_detection.py not found.")
    VOICE_AVAILABLE = False

try:
    from llm_handler import LLMClient
    LLM_AVAILABLE = True
except ImportError:
    print("⚠️ WARNING: llm_handler.py not found.")
    LLM_AVAILABLE = False

try:
    from speech_engine import SpeechEngine
    TTS_AVAILABLE = True
except ImportError:
    print("⚠️ WARNING: speech_engine.py not found.")
    TTS_AVAILABLE = False

# --- CONFIGURATION ---
FPS = 30  # Reduced from 60 to save CPU for Audio
VOICE_LISTEN_DURATION = 4.0 
CLAP_THRESHOLD = 0.8  
SILENCE_THRESHOLD = 0.02

# --- GLOBAL STATE ---
voice_queue = queue.Queue()
bot_mouth = None
is_sleeping = True
just_woke_up = False 

# --- AUDIO WORKER ---
def audio_listener_worker(mic_index):
    global is_sleeping, just_woke_up
    if not VOICE_AVAILABLE: return
    
    print(f">> Audio Thread Started on Device {mic_index}...")
    
    # CRITICAL FIX: High latency prevents crashes
    sd.default.device = (mic_index, None)
    sd.default.latency = 'high'
    
    bot_ears = VoiceSystem()
    
    while True:
        try:
            # 1. PAUSE IF SPEAKING
            if bot_mouth and bot_mouth.is_speaking:
                time.sleep(0.5)
                continue

            # 2. SLEEP MODE (Clap Detection)
            if is_sleeping:
                audio = bot_ears.listen(duration=0.5)
                if audio is not None:
                    volume = np.linalg.norm(audio) * 10
                    if volume > CLAP_THRESHOLD:
                        print(f"CLAP DETECTED! (Vol: {volume:.2f})")
                        is_sleeping = False
                        just_woke_up = True 
                        voice_queue.put(("WAKE_TRIGGER", "User", "NEUTRAL"))
                continue

            # 3. AWAKE MODE
            audio = bot_ears.listen(duration=VOICE_LISTEN_DURATION)
            if audio is not None:
                vol = np.linalg.norm(audio) * 10
                if vol > SILENCE_THRESHOLD: 
                    text, name, emo, conf = bot_ears.analyze(audio)
                    if text:
                        voice_queue.put((text, name, emo))
                
            time.sleep(0.1)
            
        except Exception as e:
            print(f"Audio Loop Error: {e}")
            time.sleep(1) # Safety pause

# --- LOGIC HANDLER ---
def process_logic(llm, text, name, emotion):
    global just_woke_up
    
    response_text = ""
    target_face = "NEUTRAL"
    
    # CASE A: JUST WOKE UP
    if text == "WAKE_TRIGGER":
        response_text = "I am online. Who is there?"
        target_face = "CURIOUS"
        return response_text, target_face

    if just_woke_up:
        response_text = f"Good morning {name}! I noticed you sound {emotion}."
        if emotion == "HAPPY": response_text += " That is great!"
        elif emotion == "SAD" or emotion == "SLEEPY": response_text += " I hope you feel better."
        elif emotion == "ANGRY": response_text += " Relax, I am here."
        
        target_face = "HAPPY"
        just_woke_up = False 
        
    # CASE B: NORMAL CONVERSATION
    else:
        print(f"\n[User] {name} ({emotion}): '{text}'")
        if LLM_AVAILABLE and llm:
            response_text = llm.query(prompt=text, user_name=name, emotion=emotion)
        else:
            response_text = f"I heard {text}. (LLM Offline)"

        if emotion == "HAPPY": target_face = "HAPPY"
        elif emotion == "ANGRY": target_face = "ANGRY"
        elif emotion == "PLAYFUL": target_face = "PLAYFUL"
        elif emotion == "SLEEPY": target_face = "SLEEPY"

    print(f"[Robot] {response_text}")
    if TTS_AVAILABLE and bot_mouth:
        bot_mouth.say(response_text)
        
    return response_text, target_face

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

    mp_hands = mp.solutions.hands
    mp_drawing = mp.solutions.drawing_utils
    hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("EMO: AI Robot")
    clock = pygame.time.Clock()
    cap = cv2.VideoCapture(0)
    font = pygame.font.SysFont("arial", 22)

    llm_client = None
    if LLM_AVAILABLE:
        llm_client = LLMClient(host="http://127.0.0.1:1234")

    if TTS_AVAILABLE:
        bot_mouth = SpeechEngine(model_dir="utils/tts")

    if VOICE_AVAILABLE:
        t = threading.Thread(target=audio_listener_worker, args=(mic_idx,), daemon=True)
        t.start()

    cat = CatEyes(screen) 
    running = True

    current_speaker = "System"
    current_response = "Zzz... (Clap to Wake)"
    face_override_timer = 0
    current_face_override = None

    print("\n--- ROBOT STARTED ---")

    while running:
        ret, frame = cap.read()
        if not ret: continue
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # LOGIC LOOP
        try:
            data = voice_queue.get_nowait()
            u_text, u_name, u_emo = data
            
            resp_text, reaction_face = process_logic(llm_client, u_text, u_name, u_emo)
            
            current_response = resp_text
            current_speaker = u_name
            current_face_override = reaction_face
            face_override_timer = pygame.time.get_ticks() + 5000 
            
        except queue.Empty:
            pass

        if current_face_override and pygame.time.get_ticks() > face_override_timer:
            current_face_override = None

        # VISION LOOP
        results = hands.process(rgb_frame)
        gesture_emotion = "NEUTRAL"
        hand_detected = False
        
        if results.multi_hand_landmarks:
            hand_detected = True
            for hand_landmarks in results.multi_hand_landmarks:
                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                lm = hand_landmarks.landmark
                if lm[8].y < lm[6].y: gesture_emotion = "HAPPY"
                
                cat.target_look_x = max(-1, min(1, (lm[8].x - 0.5) * 2.0))
                cat.target_look_y = max(-1, min(1, (lm[8].y - 0.5) * 2.0))

        # STATE UPDATE
        if is_sleeping:
            cat.set_state("SLEEPY")
            current_response = "Zzz... (Clap to Wake)"
        elif current_face_override:
            cat.set_state(current_face_override)
        elif hand_detected:
            cat.set_state(gesture_emotion)
        else:
            cat.set_state("NEUTRAL")

        # RENDER
        screen.fill(BG_COLOR)
        cat.update()
        
        pygame.draw.rect(screen, (30, 30, 30), (0, HEIGHT-100, WIDTH, 100))
        
        words = f"{current_speaker}: {current_response}".split()
        lines = []
        curr = []
        for w in words:
            if len(" ".join(curr + [w])) < 55: curr.append(w)
            else: lines.append(" ".join(curr)); curr = [w]
        lines.append(" ".join(curr))
        
        for i, line in enumerate(lines[:3]):
            text_surf = font.render(line, True, (255, 255, 255))
            screen.blit(text_surf, (20, HEIGHT-90 + (i*25)))

        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w: 
                    is_sleeping = False
                    voice_queue.put(("WAKE_TRIGGER", "Admin", "NEUTRAL"))

        cv2.imshow("Robot Vision", frame)
        clock.tick(FPS)
        if cv2.waitKey(1) & 0xFF == ord('q'): break

    cap.release()
    cv2.destroyAllWindows()
    pygame.quit()
    sys.exit()