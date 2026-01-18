import pygame
import sys
import cv2
import mediapipe as mp

# IMPORT YOUR FACE CLASS
from robot_face import CatEyes, WIDTH, HEIGHT, BG_COLOR

# --- SETUP CONFIGURATION ---
FPS = 60

# --- SETUP MEDIAPIPE ---
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)

# --- SETUP PYGAME ---
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("EMO: Vision & Face")
clock = pygame.time.Clock()

# --- SETUP CAMERA ---
cap = cv2.VideoCapture(0)

# --- HELPER: GESTURE DECODER ---
def decode_gesture(lm):
    # Finger states: True if tip is higher (smaller Y) than knuckle
    index_up = lm[8].y < lm[6].y
    middle_up = lm[12].y < lm[10].y
    ring_up = lm[16].y < lm[14].y
    pinky_up = lm[20].y < lm[18].y
    
    if not index_up and not middle_up and not ring_up and not pinky_up:
        return "FIST", "ANGRY"
    if index_up and middle_up and not ring_up and not pinky_up:
        return "VICTORY", "HAPPY"
    if index_up and middle_up and ring_up and pinky_up:
        return "OPEN", "SURPRISED"
    if index_up and not middle_up and not ring_up and not pinky_up:
        return "POINTING", "CURIOUS"
    if index_up and not middle_up and not ring_up and pinky_up:
        return "ROCK", "PLAYFUL"
    return "UNKNOWN", "NEUTRAL"

# --- MAIN LOOP ---
# Instantiate the face class we imported
cat = CatEyes(screen) 
running = True

print("EMO ROBOT STARTED")
print("Press 'q' in camera window to exit.")

while running:
    # 1. READ CAMERA
    ret, frame = cap.read()
    if not ret: continue
    
    # Mirror and Convert
    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # 2. PROCESS VISION
    results = hands.process(rgb_frame)
    current_gesture_name = "NONE"
    
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            # Draw Skeleton
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            
            # Decode Gesture
            lm = hand_landmarks.landmark
            gesture_name, emotion = decode_gesture(lm)
            current_gesture_name = gesture_name
            
            # UPDATE ROBOT STATE
            cat.set_state(emotion)
            
            # UPDATE EYE TRACKING (Index Finger)
            # Map 0..1 to -1..1
            target_x = (lm[8].x - 0.5) * 2.0
            target_y = (lm[8].y - 0.5) * 2.0
            cat.target_look_x = max(-1, min(1, target_x))
            cat.target_look_y = max(-1, min(1, target_y))
    else:
        # No hand seen
        cat.set_state("NEUTRAL")
        cat.target_look_x = 0
        cat.target_look_y = 0

    # 3. UPDATE GRAPHICS
    screen.fill(BG_COLOR)
    
    # Pygame Events
    for event in pygame.event.get():
        if event.type == pygame.QUIT: running = False
        # Keyboard Overrides
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_s: cat.set_state("SYSTEM_FAIL")
            if event.key == pygame.K_d: cat.set_state("DIZZY")

    # Draw Face
    cat.update()
    pygame.display.flip()
    
    # 4. SHOW CAMERA DEBUG WINDOW
    cv2.putText(frame, f"Gesture: {current_gesture_name}", (10, 50), 
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.imshow("Robot Vision", frame)
    
    clock.tick(FPS)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
pygame.quit()
sys.exit()
