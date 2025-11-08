import cv2
import mediapipe as mp
import sys
import math # We'll need this for the pinch gesture

# 1. Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)
mp_draw = mp.solutions.drawing_utils

# 2. Initialize OpenCV Webcam
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Error: Could not open webcam.")
    sys.exit()

### --- New Gesture Detection Function (v2) --- ###
### --- New Gesture Detection Function (v3 - With Fist) --- ###
def detect_gesture(hand_landmarks):
    # Get key landmarks
    thumb_tip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
    index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
    wrist = hand_landmarks.landmark[mp_hands.HandLandmark.WRIST]

    # --- 1. Check for PINCH Gesture ---
    # (This logic doesn't need to change)
    pinch_distance = math.sqrt(
        (thumb_tip.x - index_tip.x)**2 + 
        (thumb_tip.y - index_tip.y)**2
    )
    pinch_threshold = 0.05 
    if pinch_distance < pinch_threshold:
        return "PINCH"

    # --- 2. Check for FIST (NEUTRAL) Gesture ---
    # (This logic also doesn't need to change)
    index_pip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_PIP]
    middle_tip = hand_landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_TIP]
    middle_pip = hand_landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_PIP]
    ring_tip = hand_landmarks.landmark[mp_hands.HandLandmark.RING_FINGER_TIP]
    ring_pip = hand_landmarks.landmark[mp_hands.HandLandmark.RING_FINGER_PIP]
    pinky_tip = hand_landmarks.landmark[mp_hands.HandLandmark.PINKY_TIP]
    pinky_pip = hand_landmarks.landmark[mp_hands.HandLandmark.PINKY_PIP]

    is_fist = (
        index_tip.y > index_pip.y and
        middle_tip.y > middle_pip.y and
        ring_tip.y > ring_pip.y and
        pinky_tip.y > pinky_pip.y
    )
    if is_fist:
        return "NEUTRAL"

    # --- 3. Check for Directional Gesture ---
    ### --- MODIFIED PART --- ###
    # We now use thumb_tip instead of index_tip
    delta_x = thumb_tip.x - wrist.x 
    delta_y = thumb_tip.y - wrist.y 
    ### --------------------- ###
    
    direction_threshold = 0.1 

    if abs(delta_x) > abs(delta_y):
        if delta_x > direction_threshold:
            return "RIGHT"
        elif delta_x < -direction_threshold:
            return "LEFT"
    else:
        if delta_y < -direction_threshold:
            return "UP"
        elif delta_y > direction_threshold:
            return "DOWN"

    return "NEUTRAL"

    ### --- 2. Check for FIST (NEUTRAL) Gesture --- ###
    # Get all 4 fingertips and their middle (PIP) joints
    index_pip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_PIP]
    middle_tip = hand_landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_TIP]
    middle_pip = hand_landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_PIP]
    ring_tip = hand_landmarks.landmark[mp_hands.HandLandmark.RING_FINGER_TIP]
    ring_pip = hand_landmarks.landmark[mp_hands.HandLandmark.RING_FINGER_PIP]
    pinky_tip = hand_landmarks.landmark[mp_hands.HandLandmark.PINKY_TIP]
    pinky_pip = hand_landmarks.landmark[mp_hands.HandLandmark.PINKY_PIP]

    # Check if all 4 fingertips are curled *below* their middle joint
    # (In image coordinates, "below" means a larger Y value)
    is_fist = (
        index_tip.y > index_pip.y and
        middle_tip.y > middle_pip.y and
        ring_tip.y > ring_pip.y and
        pinky_tip.y > pinky_pip.y
    )
    
    if is_fist:
        return "NEUTRAL"

    # --- 3. Check for Directional Gesture ---
    # Calculate the vector from wrist to index tip
    delta_x = index_tip.x - wrist.x
    delta_y = index_tip.y - wrist.y # Remember: y is inverted (0 is top)

    # Define a threshold to avoid "NEUTRAL" jitter
    direction_threshold = 0.1 

    # Check which direction is dominant
    if abs(delta_x) > abs(delta_y):
        # Horizontal movement
        if delta_x > direction_threshold:
            return "RIGHT"
        elif delta_x < -direction_threshold:
            return "LEFT"
            
    else:
        # Vertical movement
        if delta_y < -direction_threshold: # Negative delta_y means moving UP
            return "UP"
        elif delta_y > direction_threshold:
            return "DOWN"

    # If no dominant direction, it's neutral
    return "NEUTRAL"
    # --- 2. Check for Directional Gesture ---
    # Calculate the vector from wrist to index tip
    # (This represents the main direction of the hand)
    delta_x = index_tip.x - wrist.x
    delta_y = index_tip.y - wrist.y # Remember: y is inverted (0 is top)

    # Define a threshold to avoid "NEUTRAL" jitter
    direction_threshold = 0.1 

    # Check which direction is dominant (is it more horizontal or vertical?)
    if abs(delta_x) > abs(delta_y):
        # Horizontal movement
        if delta_x > direction_threshold:
            return "RIGHT"
        elif delta_x < -direction_threshold:
            return "LEFT"
            
    else:
        # Vertical movement
        if delta_y < -direction_threshold: # Negative delta_y means moving UP
            return "UP"
        elif delta_y > direction_threshold:
            return "DOWN"

    # If no dominant direction, it's neutral
    return "NEUTRAL"


# --- Main Webcam Loop ---
while True:
    success, frame = cap.read()
    if not success:
        break

    frame = cv2.flip(frame, 1)
    frame_height, frame_width, _ = frame.shape

    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(frame_rgb)

    if results.multi_hand_landmarks:
        hand_landmarks = results.multi_hand_landmarks[0]
        
        mp_draw.draw_landmarks(
            frame, 
            hand_landmarks, 
            mp_hands.HAND_CONNECTIONS
        )
        
        ### --- Get and Display New Gesture --- ###
        gesture = detect_gesture(hand_landmarks)
        
        # Print to console
        print(f"Gesture: {gesture}") 
        
        # Draw on screen
        cv2.putText(
            frame, 
            f"Gesture: {gesture}", 
            (10, 50), 
            cv2.FONT_HERSHEY_SIMPLEX, 
            1, (0, 255, 0), 2
        )

    cv2.imshow("Gesture Detector", frame)

    if cv2.waitKey(5) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()