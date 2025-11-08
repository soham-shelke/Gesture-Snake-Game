import pygame
import sys
import random
import cv2
import mediapipe as mp
import math

# -----------------------------------------------------------------
# --- PART 2: GESTURE DETECTION (OpenCV & MediaPipe)
# -----------------------------------------------------------------

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5
)
mp_draw = mp.solutions.drawing_utils

# Initialize OpenCV Webcam
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Error: Could not open webcam.")
    sys.exit()

### --- GESTURE FUNCTION (THUMB CONTROL VERSION) --- ###
def detect_gesture(hand_landmarks):
    # Get key landmarks
    thumb_tip = hand_landmarks.landmark[mp_hands.HandLandmark.THUMB_TIP]
    index_tip = hand_landmarks.landmark[mp_hands.HandLandmark.INDEX_FINGER_TIP]
    wrist = hand_landmarks.landmark[mp_hands.HandLandmark.WRIST]

    # --- 1. Check for PINCH Gesture ---
    pinch_distance = math.sqrt(
        (thumb_tip.x - index_tip.x)**2 + 
        (thumb_tip.y - index_tip.y)**2
    )
    pinch_threshold = 0.05 
    if pinch_distance < pinch_threshold:
        return "PINCH"

    # --- 2. Check for FIST (NEUTRAL) Gesture ---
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

    # --- 3. Check for Directional Gesture (Using THUMB) ---
    # This is the section that was changed:
    delta_x = thumb_tip.x - wrist.x 
    delta_y = thumb_tip.y - wrist.y 
    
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
### ---------------------------------------------------- ###


# -----------------------------------------------------------------
# --- PART 1: SNAKE GAME (Pygame)
# -----------------------------------------------------------------

# --- Snake Class ---
class Snake:
    def __init__(self):
        self.screen_width = 600
        self.screen_height = 600
        self.block_size = 20
        self.reset() 

    def reset(self):
        center_x = self.screen_width / 2
        center_y = self.screen_height / 2
        
        block1 = pygame.Rect(center_x, center_y, self.block_size, self.block_size)
        block2 = pygame.Rect(center_x - self.block_size, center_y, self.block_size, self.block_size)
        block3 = pygame.Rect(center_x - (2 * self.block_size), center_y, self.block_size, self.block_size)
        
        self.body = [block1, block2, block3] 
        self.direction = (1, 0) 
        self.growing = False

    def move_snake(self):
        head = self.body[0]
        new_head_x = (head.x + (self.direction[0] * self.block_size)) % self.screen_width
        new_head_y = (head.y + (self.direction[1] * self.block_size)) % self.screen_height
        
        new_head = pygame.Rect(new_head_x, new_head_y, self.block_size, self.block_size)
        
        self.body.insert(0, new_head)
        
        if self.growing:
            self.growing = False
        else:
            self.body.pop()

    def draw_snake(self, screen):
        head_color = (204, 255, 51)
        body_color = (204, 255, 51) 
        
        for block in self.body:
             pygame.draw.rect(screen, body_color, block)
             pygame.draw.rect(screen, (0, 0, 0), block, 1) # Border
        
        pygame.draw.rect(screen, head_color, self.body[0])
        pygame.draw.rect(screen, (0, 0, 0), self.body[0], 1)

    def check_self_collision(self):
        head = self.body[0]
        for block in self.body[1:]:
            if head.colliderect(block):
                return True 
        return False

# --- Food Class ---
class Food:
    def __init__(self):
        self.block_size = 20
        self.screen_width = 600
        self.screen_height = 600
        self.rect = pygame.Rect(0, 0, self.block_size, self.block_size)
        self.randomize_position([]) 

    def randomize_position(self, snake_body):
        while True:
            rand_x = random.randint(0, (self.screen_width // self.block_size) - 1) * self.block_size
            rand_y = random.randint(0, (self.screen_height // self.block_size) - 1) * self.block_size
            
            self.rect.topleft = (rand_x, rand_y)
            
            collides_with_snake = False
            for block in snake_body:
                if self.rect.colliderect(block):
                    collides_with_snake = True
                    break 
            
            if not collides_with_snake:
                break

    def draw_food(self, screen):
        food_color = (255, 0, 0) # Red
        pygame.draw.rect(screen, food_color, self.rect)
        pygame.draw.rect(screen, (0, 0, 0), self.rect, 1) # Border

# --- Pygame Initialization ---
pygame.init()
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Gesture Snake!")
clock = pygame.time.Clock()
game_font = pygame.font.Font(None, 40)

# --- Helper Function to Draw Text ---
def draw_text(text, font, color, surface, x, y, center=False):
    text_obj = font.render(text, True, color)
    text_rect = text_obj.get_rect()
    if center:
        text_rect.center = (x, y)
    else:
        text_rect.topleft = (x, y)
    surface.blit(text_obj, text_rect)

# --- Game Objects ---
snake = Snake()
food = Food()

# --- Game State Variables ---
game_over = False
score = 0
current_gesture = "NEUTRAL" # Holds the latest gesture
base_speed = 8
boost_speed = 15
current_speed = base_speed

# -----------------------------------------------------------------
# --- MAIN GAME LOOP (Combined)
# -----------------------------------------------------------------

while True:
    
    # --- 1. Get Gesture Input ---
    success, frame = cap.read()
    if not success:
        print("Error: Could not read frame.")
        break

    frame = cv2.flip(frame, 1)
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(frame_rgb)
    
    gesture_text = "No Hand"
    if results.multi_hand_landmarks:
        hand_landmarks = results.multi_hand_landmarks[0]
        
        # Update the gesture
        current_gesture = detect_gesture(hand_landmarks)
        gesture_text = f"Gesture: {current_gesture}"
        
        # Draw landmarks on the frame
        mp_draw.draw_landmarks(
            frame, 
            hand_landmarks, 
            mp_hands.HAND_CONNECTIONS
        )
    else:
        current_gesture = "NEUTRAL"
        
    # Draw gesture text on the frame
    cv2.putText(frame, gesture_text, (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    
    # Show the webcam window
    cv2.imshow("Gesture Controller", frame)

    
    # --- 2. Handle Game Events ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            cap.release()
            cv2.destroyAllWindows()
            sys.exit()

    # --- 3. Use Gesture to Control Game ---
    if game_over:
        # Check for 'UP' gesture to restart
        if current_gesture == "UP":
            game_over = False
            score = 0
            snake.reset()
            food.randomize_position(snake.body)
    else:
        # Use gestures to set snake direction
        if current_gesture == "UP" and snake.direction != (0, 1):
            snake.direction = (0, -1) 
        elif current_gesture == "DOWN" and snake.direction != (0, -1):
            snake.direction = (0, 1)
        elif current_gesture == "LEFT" and snake.direction != (1, 0):
            snake.direction = (-1, 0)
        elif current_gesture == "RIGHT" and snake.direction != (-1, 0):
            snake.direction = (1, 0)
        # 'NEUTRAL' (fist or no hand) does not change direction
        
        # Use PINCH to set speed
        if current_gesture == "PINCH":
            current_speed = boost_speed
        else:
            current_speed = base_speed

    # --- 4. Update Game State (if not game over) ---
    if not game_over:
        snake.move_snake()
        
        if snake.body[0].colliderect(food.rect):
            snake.growing = True 
            food.randomize_position(snake.body)
            score += 10
            
        if snake.check_self_collision():
            game_over = True 

    # --- 5. Draw Everything (Game Window) ---
    screen.fill((155, 188, 15)) 
    
    if game_over:
        draw_text("GAME OVER", game_font, (0, 0, 0), screen, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 50, center=True)
        draw_text(f"Final Score: {score}", game_font, (0, 0, 0), screen, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, center=True)
        draw_text("Show 'UP' gesture to Restart", game_font, (0, 0, 0), screen, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 50, center=True)
    else:
        snake.draw_snake(screen)
        food.draw_food(screen)
        draw_text(f"Score: {score}", game_font, (0, 0, 0), screen, 10, 10)

    # Update the Pygame display
    pygame.display.update()
    
    # Control the game speed
    clock.tick(current_speed)
    
    # Check for 'q' in the OpenCV window to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# --- 6. Cleanup ---
pygame.quit()
cap.release()
cv2.destroyAllWindows()
sys.exit()