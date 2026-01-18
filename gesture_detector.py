import mediapipe as mp
import cv2

class GestureDetector:
    """
    Detects specific hand gestures for pet interactions.
    - Thumbs up = Treat/Reward
    - Open palm = Pet/Stroke
    - Pointing = Play/Follow
    - Peace sign = Special trick
    """
    
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils
        
        self.last_gesture = None
        self.gesture_confirmed_frames = 0
        self.CONFIRMATION_THRESHOLD = 5  # Needs 5 frames to confirm
    
    def _finger_extended(self, landmarks, finger_tip_id, finger_pip_id):
        """Check if a finger is extended"""
        tip = landmarks[finger_tip_id]
        pip = landmarks[finger_pip_id]
        return tip.y < pip.y  # Tip is above PIP joint
    
    def _detect_gesture_type(self, landmarks):
        """
        Identify specific gesture from hand landmarks.
        Returns: gesture_name or None
        """
        # Landmark indices
        THUMB_TIP = 4
        INDEX_TIP = 8
        MIDDLE_TIP = 12
        RING_TIP = 16
        PINKY_TIP = 20
        
        THUMB_IP = 3
        INDEX_PIP = 6
        MIDDLE_PIP = 10
        RING_PIP = 14
        PINKY_PIP = 18
        
        # Check which fingers are extended
        thumb_up = landmarks[THUMB_TIP].y < landmarks[THUMB_IP].y
        index_up = self._finger_extended(landmarks, INDEX_TIP, INDEX_PIP)
        middle_up = self._finger_extended(landmarks, MIDDLE_TIP, MIDDLE_PIP)
        ring_up = self._finger_extended(landmarks, RING_TIP, RING_PIP)
        pinky_up = self._finger_extended(landmarks, PINKY_TIP, PINKY_PIP)
        
        fingers_up = [thumb_up, index_up, middle_up, ring_up, pinky_up]
        count = sum(fingers_up)
        
        # THUMBS UP (Treat!)
        if thumb_up and not index_up and not middle_up and not ring_up and not pinky_up:
            return "TREAT"
        
        # OPEN PALM (Pet/Affection)
        if count >= 4:  # Most fingers extended
            return "PET"
        
        # POINTING (Play/Attention)
        if index_up and not middle_up and not ring_up and not pinky_up:
            return "PLAY"
        
        # PEACE SIGN (Special interaction)
        if index_up and middle_up and not ring_up and not pinky_up:
            return "PEACE"
        
        # FIST (No gesture)
        if count == 0 or count == 1:
            return "NONE"
        
        return "UNKNOWN"
    
    def process_frame(self, frame):
        """
        Process video frame and detect gestures.
        Returns: (annotated_frame, gesture_info)
        
        gesture_info = {
            "detected": True/False,
            "gesture": "TREAT/PET/PLAY/etc",
            "confidence": 0-100,
            "hand_position": (x, y)
        }
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb_frame)
        
        gesture_info = {
            "detected": False,
            "gesture": "NONE",
            "confidence": 0,
            "hand_position": (0.5, 0.5)
        }
        
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Draw hand skeleton
                self.mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS
                )
                
                # Get landmarks
                lm = hand_landmarks.landmark
                
                # Detect gesture
                detected_gesture = self._detect_gesture_type(lm)
                
                # Require consistent gesture over multiple frames
                if detected_gesture == self.last_gesture:
                    self.gesture_confirmed_frames += 1
                else:
                    self.last_gesture = detected_gesture
                    self.gesture_confirmed_frames = 1
                
                # Confirm gesture
                if self.gesture_confirmed_frames >= self.CONFIRMATION_THRESHOLD:
                    gesture_info["detected"] = True
                    gesture_info["gesture"] = detected_gesture
                    gesture_info["confidence"] = min(100, self.gesture_confirmed_frames * 10)
                    
                    # Get hand center position (normalized 0-1)
                    gesture_info["hand_position"] = (
                        lm[9].x,  # Middle of palm
                        lm[9].y
                    )
                    
                    # Draw gesture label
                    h, w, _ = frame.shape
                    x = int(lm[9].x * w)
                    y = int(lm[9].y * h)
                    
                    cv2.putText(
                        frame,
                        f"{detected_gesture}",
                        (x - 50, y - 30),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (0, 255, 0),
                        2
                    )
        else:
            # Reset if no hand detected
            self.last_gesture = None
            self.gesture_confirmed_frames = 0
        
        return frame, gesture_info
    
    def cleanup(self):
        """Release resources"""
        self.hands.close()


# --- TESTING ---
if __name__ == "__main__":
    cap = cv2.VideoCapture(0)
    detector = GestureDetector()
    
    print("=== GESTURE DETECTOR TEST ===")
    print("Gestures:")
    print("  👍 Thumbs Up = TREAT")
    print("  ✋ Open Palm = PET")
    print("  ☝️  Pointing = PLAY")
    print("  ✌️  Peace Sign = PEACE")
    print("\nPress 'q' to quit")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame = cv2.flip(frame, 1)  # Mirror
        annotated_frame, gesture_info = detector.process_frame(frame)
        
        # Display info
        if gesture_info["detected"] and gesture_info["gesture"] != "NONE":
            print(f"Detected: {gesture_info['gesture']} (Confidence: {gesture_info['confidence']}%)")
        
        cv2.imshow("Gesture Detection", annotated_frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    detector.cleanup()