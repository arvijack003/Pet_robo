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
from control_panel import launch_panel
from sound_effects import SoundEffects, SUBTYPE_SOUND_MAP
from pet_animations import PetAnimator
import config as config_module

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
PRIORITY_VOICE = 1     # Speech / queries / text chat
PRIORITY_GESTURE = 2   # Hand gestures (treat, pet, play, peace)
PRIORITY_AUTONOMOUS = 10  # Autonomous pet behavior (lowest priority)

# --- CAMERA TRIGGER PHRASES ---
CAMERA_TRIGGERS = [
    "look here", "look at this", "check this out",
    "hey buddy look", "look here buddy", "see this",
    "take a look", "watch this", "look at me",
]

# --- INPUT MODE ---
# Shared mutable dict: {"mode": "NORMAL" | "TEXT" | "CAMERA"}
# NORMAL = audio + gestures active, camera passive
# TEXT   = audio + gestures paused, chat active
# CAMERA = all active including camera analysis
input_mode = {"mode": "NORMAL"}

# --- GLOBAL STATE ---
event_queue = queue.PriorityQueue()
event_counter = 0  # Tie-breaker for PriorityQueue ordering
bot_mouth = None
is_sleeping = True
just_woke_up = False
is_analyzing_voice = False  # To know when voice is busy processing
control_panel = None  # ControlPanel instance for chat callbacks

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
            # --- PAUSE IF TEXT MODE ---
            if input_mode.get("mode") == "TEXT":
                time.sleep(0.3)
                continue

            # Pause if speaking (to prevent self-echo and listening to its own voice)
            if bot_mouth and bot_mouth.is_speaking:
                print("🔇 Speech engine is active... pausing microphone.")
                while bot_mouth.is_speaking:
                    time.sleep(0.5)
                # Flush the event queue so we ignore whatever happened while talking
                while not event_queue.empty():
                    _ = event_queue.get()
                time.sleep(0.5)  # give it an extra half second breather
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
                    global is_analyzing_voice
                    is_analyzing_voice = True
                    try:
                        text, name, emo, conf = bot_ears.analyze(audio)
                        if text and len(text.strip()) > 2:
                            print(f"📝 Transcribed: '{text}' | Speaker: {name} | Emotion: {emo}")
                            put_event(PRIORITY_VOICE, "VOICE", {"text": text, "name": name, "emotion": emo})
                        else:
                            if text:
                                print(f"📝 Ignored short/noise text: '{text}'")
                    finally:
                        is_analyzing_voice = False
            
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
        llm_client = LLMClient()
    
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

    # Initialize Sound Effects
    from config import SFX_ENABLED, SFX_VOLUME, SFX_DIRECTORY
    sfx = SoundEffects(
        enabled=SFX_ENABLED, volume=SFX_VOLUME, sfx_dir=SFX_DIRECTORY
    )

    # Initialize Animator
    animator = PetAnimator()
    
    # Start audio thread
    if VOICE_AVAILABLE:
        t = threading.Thread(target=audio_listener_worker, args=(mic_idx,), daemon=True)
        t.start()
    
    # Launch Control Panel (Settings + Chat)
    control_panel = launch_panel(
        event_queue, put_event, input_mode,
        pet_ref=pet, config_reload_fn=config_module.reload
    )
    print("🎛️  Control Panel launched")
    
    # Initialize face (choose style from config)
    _FACE_MAP = {"cat": CatEyes, "robo": RoboEyes, "anime": AnimeEyes,
                 "cyber": CyberpunkEyes, "mech": MechEyes}
    FaceClass = _FACE_MAP.get(FACE_STYLE, CatEyes)
    cat = FaceClass(screen)
    
    face_keys = list(_FACE_MAP.keys())
    current_face_idx = face_keys.index(FACE_STYLE) if FACE_STYLE in face_keys else 0
    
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
    camera_mode_timer = 0  # When camera mode should expire
    
    print("\n--- PET ROBOT STARTED ---")
    print("Gestures: 👍=Treat, ✋=Pet, ☝️=Play")
    print("Control Panel: Settings + Chat window is open")
    
    while running:
        ret, frame = cap.read()
        if not ret:
            continue
        
        frame = cv2.flip(frame, 1)
        
        # === CAMERA MODE TIMEOUT ===
        if input_mode["mode"] == "CAMERA" and time.time() > camera_mode_timer:
            input_mode["mode"] = "NORMAL"
            print("📷 Camera mode expired → NORMAL")

        # === GESTURE DETECTION (skip in TEXT mode) ===
        annotated_frame, gesture_info = gesture_detector.process_frame(frame)
        
        # Process confirmed gestures (with cooldown to avoid spam)
        if input_mode["mode"] != "TEXT" and gesture_info["detected"] and gesture_info["gesture"] != "NONE":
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
                # Queue autonomous actions at low priority so user VOICE events
                # (priority 1) will always be processed first.
                put_event(PRIORITY_AUTONOMOUS, "AUTONOMOUS", autonomous)
        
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
            
            # --- DONT STEAL FOCUS FROM VOICE ---
            if is_analyzing_voice and best_event[0] > PRIORITY_VOICE:
                # Wait for the voice event to finish analyzing
                for ev in pending_events:
                    event_queue.put(ev)
                pending_events = []
            
        if pending_events:
            best_event = pending_events[0]  # Recalculate just in case
            priority, counter, event_type, event_data = best_event
            
            # --- COOLDOWN CHECK ---
            # Wake and Voice events bypass cooldown; everything else must wait
            now_ms = pygame.time.get_ticks()
            if event_type not in ["WAKE", "VOICE", "TEXT_CHAT"] and (now_ms - last_input_time) < INPUT_COOLDOWN_MS:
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
                print(f"[Emo] (System ⚙️) {current_response}")
                sfx.play("WAKE")
                animator.play("WAKE", cat)
                
                if TTS_AVAILABLE and bot_mouth:
                    bot_mouth.say(current_response)
            
            # --- HANDLE VOICE EVENT ---
            elif event_type == "VOICE":
                u_text = event_data["text"]
                u_name = event_data["name"]
                u_emo = event_data["emotion"]
                
                # --- CHECK FOR CAMERA TRIGGER ---
                text_lower = u_text.lower().strip()
                is_camera_trigger = any(
                    trigger in text_lower for trigger in CAMERA_TRIGGERS
                )
                if is_camera_trigger:
                    input_mode["mode"] = "CAMERA"
                    camera_mode_timer = time.time() + 15  # 15 sec camera mode
                    current_response = "I'm looking! Show me what you've got."
                    current_face_override = "CURIOUS"
                    face_override_timer = pygame.time.get_ticks() + 5000
                    print(f"📷 Camera mode activated for 15 seconds!")
                    if TTS_AVAILABLE and bot_mouth:
                        bot_mouth.say(current_response)
                
                # First greeting after wake
                elif just_woke_up:
                    current_response = f"Oh hi {u_name}! *stretches*"
                    current_face_override = "HAPPY"
                    face_override_timer = pygame.time.get_ticks() + 3000
                    just_woke_up = False
                    print(f"[Emo] (System ⚙️) {current_response}")
                    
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
            
            # --- HANDLE TEXT CHAT EVENT ---
            elif event_type == "TEXT_CHAT":
                u_text = event_data["text"]
                u_name = event_data.get("name", "User")
                u_emo = event_data.get("emotion", "NEUTRAL")
                
                print(f"\n💬 [Chat] {u_name}: '{u_text}'")
                
                response = pet.process_input(u_text, u_name, u_emo, from_text_chat=True)
                
                current_response = response["text"]
                current_speaker = "Emo"
                current_face_override = response["face"]
                face_override_timer = pygame.time.get_ticks() + 4000
                
                if response.get("use_llm", False):
                    print(f"[Emo] (via LLM 🧠) {current_response}")
                else:
                    print(f"[Emo] (pet personality 🐱) {current_response}")
                
                # Send response back to chat panel
                if control_panel:
                    control_panel.show_response(current_response)
                
                if TTS_AVAILABLE and bot_mouth:
                    bot_mouth.say(current_response)

            # --- HANDLE AUTONOMOUS EVENT ---
            elif event_type == "AUTONOMOUS":
                autonomous = event_data
                current_response = autonomous.get("text")
                current_speaker = "Emo"
                current_face_override = autonomous.get("face")
                face_override_timer = pygame.time.get_ticks() + 4000
                print(f"[Emo] (Autonomous 🔋) {current_response}")

                # Trigger a thought bubble matching the autonomous action
                action = autonomous.get("action", "IDLE")
                thought_map = {
                    "SLEEP":          "MOON",
                    "DEMAND_FOOD":    "FISH",
                    "SEEK_ATTENTION": "MUSIC",
                    "PLAY":           "SUN",
                    "IDLE":           None,
                }
                thought = thought_map.get(action)
                if thought is None:
                    import random as _rnd
                    thought = _rnd.choice(["STORM", "SUN", "MOON", "FISH", "MUSIC"])
                cat.set_thought(thought, duration_ms=4000)

                if TTS_AVAILABLE and bot_mouth:
                    bot_mouth.say(current_response)
            
            # --- HANDLE GESTURE EVENT ---
            elif event_type == "GESTURE":
                gesture_type = event_data["gesture"]
                hand_pos = event_data["hand_position"]
                
                response = None
                if gesture_type == "TREAT":
                    response = pet.receive_treat("User")
                    sfx.play("MUNCH")
                    print("👍 User gave treat!")
                elif gesture_type == "PET":
                    response = pet.receive_petting("User")
                    sfx.play("NUZZLE")
                    print("✋ User is petting!")
                elif gesture_type == "PLAY":
                    response = pet.process_input("Let's play!", "User", "PLAYFUL")
                    sfx.play("PLAYFUL")
                    print("☝️ User wants to play!")
                elif gesture_type == "PEACE":
                    response = pet.process_input("You're so cool!", "User", "HAPPY")
                    sfx.play("HAPPY_MEOW")
                    print("✌️ User made peace sign!")
                
                if response:
                    current_response = response["text"]
                    current_speaker = "Emo"
                    current_face_override = response["face"]
                    face_override_timer = pygame.time.get_ticks() + 3000
                    animator.play(gesture_type, cat)
                    
                    cat.target_look_x = max(-1, min(1, (hand_pos[0] - 0.5) * 2.0))
                    cat.target_look_y = max(-1, min(1, (hand_pos[1] - 0.5) * 2.0))
                    
                    if TTS_AVAILABLE and bot_mouth:
                        bot_mouth.say(current_response)
        
        # === FACE OVERRIDE TIMEOUT ===
        if current_face_override and pygame.time.get_ticks() > face_override_timer:
            current_face_override = None
        
        # === UPDATE PET STATE ===
        # Animator takes priority when playing
        if animator.is_playing:
            animator.tick(cat)
        elif is_sleeping:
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
        
        # Render cat over background
        cat.update()
        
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
                elif event.key == pygame.K_i or event.key == pygame.K_b:
                    is_idle = not is_idle
                    if is_idle:
                        idle_scene.reset()
                    print(f"🌧️ Background (Idle Scene): {'ON' if is_idle else 'OFF'}")
                elif event.key == pygame.K_n:
                    idle_scene.next_scene()
                    print(f"🎬 Scene: {idle_scene.get_current_name()}")
                elif event.key == pygame.K_f:
                    current_face_idx = (current_face_idx + 1) % len(face_keys)
                    new_style = face_keys[current_face_idx]
                    FaceClass = _FACE_MAP[new_style]
                    old_state = cat.state
                    cat = FaceClass(screen)
                    cat.set_state(old_state)
                    print(f"🤖 Face changed to: {new_style.upper()}")
        
        cv2.imshow("Robot Vision + Gestures", annotated_frame)
        clock.tick(FPS)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    gesture_detector.cleanup()
    pygame.quit()
    sys.exit()