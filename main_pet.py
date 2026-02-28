import pygame
import sys
import cv2
import threading
import queue
import time
import numpy as np
import sounddevice as sd

# --- IMPORTS ---
from robot_face import CatEyes, RoboEyes, AnimeEyes, CyberpunkEyes, MechEyes, IdleSceneManager
from config import (
    WIDTH, HEIGHT, BG_COLOR, FPS,
    INPUT_COOLDOWN_MS, IDLE_THRESHOLD_SEC,
    CLAP_THRESHOLD, SILENCE_THRESHOLD,
    VOICE_LISTEN_DURATION, AUTONOMOUS_CHECK_INTERVAL,
    FACE_STYLE,
)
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

# --- INPUT PRIORITY LEVELS ---
# Lower number = higher priority
PRIORITY_WAKE = 0      # Wake-up events (clap, PET while sleeping)
PRIORITY_VOICE = 1     # Speech / queries
PRIORITY_GESTURE = 2   # Hand gestures (treat, pet, play, peace)

# --- GLOBAL STATE ---
event_queue = queue.PriorityQueue()
event_counter = 0  # Tie-breaker for PriorityQueue ordering
bot_mouth = None
is_sleeping = True
just_woke_up = False

def put_event(priority, event_type, event_data):
    """Thread-safe helper to push an event with priority."""
    global event_counter
    event_counter += 1
    event_queue.put((priority, event_counter, event_type, event_data))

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
                        put_event(PRIORITY_WAKE, "WAKE", {"source": "clap"})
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
                    if text and len(text.strip()) > 2:
                        print(f"📝 Transcribed: '{text}' | Speaker: {name} | Emotion: {emo}")
                        put_event(PRIORITY_VOICE, "VOICE", {"text": text, "name": name, "emotion": emo})
                    else:
                        if text:
                            print(f"📝 Ignored short/noise text: '{text}'")
            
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
        llm_client = LLMClient(host="http://127.0.0.1:11434")
    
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
    
    # Initialize face (choose style from config)
    _FACE_MAP = {"cat": CatEyes, "robo": RoboEyes, "anime": AnimeEyes,
                 "cyber": CyberpunkEyes, "mech": MechEyes}
    FaceClass = _FACE_MAP.get(FACE_STYLE, CatEyes)
    cat = FaceClass(screen)
    idle_scene = IdleSceneManager(WIDTH, HEIGHT)
    running = True
    
    current_speaker = "System"
    current_response = "Zzz... (Clap to Wake)"
    face_override_timer = 0
    current_face_override = None
    last_autonomous_check = time.time()
    last_gesture = None
    gesture_cooldown = 0
    last_input_time = 0  # Tracks when last input was processed
    is_on_cooldown = False
    last_activity_time = time.time()  # Tracks any user interaction for idle detection
    is_idle = False
    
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
                
                # Wake-up gesture gets highest priority
                if is_sleeping and current_gesture == "PET":
                    put_event(PRIORITY_WAKE, "WAKE", {"source": "gesture"})
                elif not is_sleeping:
                    put_event(PRIORITY_GESTURE, "GESTURE", {
                        "gesture": current_gesture,
                        "hand_position": gesture_info["hand_position"]
                    })
        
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
                
                # Trigger a thought bubble matching the autonomous action
                action = autonomous.get("action", "IDLE")
                thought_map = {
                    "SLEEP":          "MOON",
                    "DEMAND_FOOD":    "FISH",
                    "SEEK_ATTENTION": "MUSIC",
                    "PLAY":           "SUN",
                    "IDLE":           None,  # Random pick below
                }
                thought = thought_map.get(action)
                if thought is None:
                    import random as _rnd
                    thought = _rnd.choice(["STORM", "SUN", "MOON", "FISH", "MUSIC"])
                cat.set_thought(thought, duration_ms=4000)
                
                if TTS_AVAILABLE and bot_mouth:
                    bot_mouth.say(current_response)
        
        # === PROCESS EVENT QUEUE (PRIORITY-BASED) ===
        # Drain all pending events, keep only the highest-priority one
        pending_events = []
        while not event_queue.empty():
            try:
                pending_events.append(event_queue.get_nowait())
            except queue.Empty:
                break
        
        if pending_events:
            # Sort by priority (already sorted from PriorityQueue, but be safe)
            pending_events.sort(key=lambda e: (e[0], e[1]))
            best_event = pending_events[0]  # Lowest priority number = highest importance
            
            priority, counter, event_type, event_data = best_event
            
            # --- COOLDOWN CHECK ---
            # Wake events bypass cooldown; everything else must wait
            now_ms = pygame.time.get_ticks()
            if event_type != "WAKE" and (now_ms - last_input_time) < INPUT_COOLDOWN_MS:
                is_on_cooldown = True
                discarded_all = len(pending_events)
                if discarded_all > 0:
                    confused_msgs = [
                        "Wait wait wait...",
                        "Too much! *spiral eyes*",
                        "One at a time!",
                        "*overloaded*",
                        "Slow down!",
                        "*dizzy*",
                    ]
                    import random as _rnd
                    current_response = _rnd.choice(confused_msgs)
                    current_face_override = "CONFUSED"
                    face_override_timer = now_ms + INPUT_COOLDOWN_MS
                    print(f"⏳ Cooldown active — dropped {discarded_all} event(s)")
                # Skip processing
                pending_events = []
            else:
                is_on_cooldown = False
        
        if pending_events:
            best_event = pending_events[0]
            discarded = len(pending_events) - 1
            priority, counter, event_type, event_data = best_event
            
            if discarded > 0:
                print(f"🎯 Processing {event_type} (priority {priority}), discarded {discarded} lower-priority event(s)")
            
            # Mark input time for cooldown
            last_input_time = pygame.time.get_ticks()
            last_activity_time = time.time()
            if is_idle:
                is_idle = False
                idle_scene.reset()
            
            # --- HANDLE WAKE EVENT ---
            if event_type == "WAKE":
                source = event_data.get("source", "unknown")
                print(f"🔔 WAKE from {source}!")
                is_sleeping = False
                just_woke_up = True
                current_response = "I'm awake! Who's there?"
                current_face_override = "CURIOUS"
                face_override_timer = pygame.time.get_ticks() + 3000
                
                if TTS_AVAILABLE and bot_mouth:
                    bot_mouth.say(current_response)
            
            # --- HANDLE VOICE EVENT ---
            elif event_type == "VOICE":
                u_text = event_data["text"]
                u_name = event_data["name"]
                u_emo = event_data["emotion"]
                
                # First greeting after wake
                if just_woke_up:
                    current_response = f"Oh hi {u_name}! *stretches*"
                    current_face_override = "HAPPY"
                    face_override_timer = pygame.time.get_ticks() + 3000
                    just_woke_up = False
                    
                    if TTS_AVAILABLE and bot_mouth:
                        bot_mouth.say(current_response)
                
                # Normal interaction
                else:
                    print(f"\n[{u_name}] ({u_emo}): '{u_text}'")
                    
                    response = pet.process_input(u_text, u_name, u_emo)
                    
                    current_response = response["text"]
                    current_speaker = "Emo"
                    current_face_override = response["face"]
                    face_override_timer = pygame.time.get_ticks() + 4000
                    
                    if response.get("use_llm", False):
                        print(f"[Emo] (via LLM 🧠) {current_response}")
                    else:
                        print(f"[Emo] (pet personality 🐱) {current_response}")
                    
                    if TTS_AVAILABLE and bot_mouth:
                        bot_mouth.say(current_response)
            
            # --- HANDLE GESTURE EVENT ---
            elif event_type == "GESTURE":
                gesture_type = event_data["gesture"]
                hand_pos = event_data["hand_position"]
                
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
                    
                    cat.target_look_x = max(-1, min(1, (hand_pos[0] - 0.5) * 2.0))
                    cat.target_look_y = max(-1, min(1, (hand_pos[1] - 0.5) * 2.0))
                    
                    if TTS_AVAILABLE and bot_mouth:
                        bot_mouth.say(current_response)
        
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
        
        # === IDLE DETECTION ===
        if not is_sleeping and not current_face_override:
            if time.time() - last_activity_time > IDLE_THRESHOLD_SEC:
                is_idle = True
        
        # === RENDER ===
        if is_idle:
            idle_scene.update()
            idle_scene.draw(screen)
            # Apply scene's face reaction while idle
            reaction = idle_scene.get_current_reaction()
            cat.set_state(reaction['face'])
        else:
            screen.fill(BG_COLOR)
        
        # === IDLE ANIMATIONS BASED ON STATS ===
        stats = pet.get_status()
        if not is_sleeping and not current_face_override:
            if stats['hunger'] > 70:
                cat.set_idle_anim('DROOL')
            elif stats['energy'] < 25:
                cat.set_idle_anim('ZZZ')
            elif stats['affection'] < 30:
                cat.set_idle_anim('TEAR')
            elif stats['playfulness'] > 70:
                cat.set_idle_anim('SPARKLE')
            elif is_idle:
                cat.set_idle_anim('WANDER')
            else:
                cat.set_idle_anim(None)
        else:
            cat.set_idle_anim(None)
        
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
                    put_event(PRIORITY_WAKE, "WAKE", {"source": "keyboard"})
                elif event.key == pygame.K_t:  # Manual treat
                    put_event(PRIORITY_GESTURE, "GESTURE", {"gesture": "TREAT", "hand_position": (0.5, 0.5)})
                elif event.key == pygame.K_p:  # Manual pet
                    put_event(PRIORITY_GESTURE, "GESTURE", {"gesture": "PET", "hand_position": (0.5, 0.5)})
                # --- THOUGHT BUBBLE TEST KEYS ---
                elif event.key == pygame.K_1:
                    cat.set_thought("STORM"); print("💭 Test: STORM")
                elif event.key == pygame.K_2:
                    cat.set_thought("SUN"); print("💭 Test: SUN")
                elif event.key == pygame.K_3:
                    cat.set_thought("MOON"); print("💭 Test: MOON")
                elif event.key == pygame.K_4:
                    cat.set_thought("FISH"); print("💭 Test: FISH")
                elif event.key == pygame.K_5:
                    cat.set_thought("MUSIC"); print("💭 Test: MUSIC")
                elif event.key == pygame.K_i:
                    is_idle = not is_idle
                    if is_idle:
                        idle_scene.reset()
                    print(f"🌧️ Idle scene: {'ON' if is_idle else 'OFF'}")
                elif event.key == pygame.K_n:
                    idle_scene.next_scene()
                    print(f"🎬 Scene: {idle_scene.get_current_name()}")
        
        cv2.imshow("Robot Vision + Gestures", annotated_frame)
        clock.tick(FPS)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    gesture_detector.cleanup()
    pygame.quit()
    sys.exit()