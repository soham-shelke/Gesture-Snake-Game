import pygame
import sys
import random 

# --- Snake Class ---
class Snake:
    def __init__(self):
        self.screen_width = 600
        self.screen_height = 600
        self.block_size = 20
        ### Call the reset method to set up the snake
        self.reset() 

    def reset(self):
        ### This method sets the snake to its starting state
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

    ### --- New Method to Check for Collisions --- ###
    def check_self_collision(self):
        head = self.body[0]
        # Check if the head's position matches any other block in the body
        for block in self.body[1:]:
            if head.colliderect(block):
                return True # Collision detected
        return False # No collision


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


# 1. Initialize Pygame
pygame.init()

# 2. Set up the game window
SCREEN_WIDTH = 600
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("My Nokia Snake Game")

# 3. Set up the game clock
clock = pygame.time.Clock()

### --- Set up Font for Score and Game Over --- ###
# You can use 'None' for the default pygame font
game_font = pygame.font.Font(None, 40)

# 4. Create our game objects
snake = Snake()
food = Food()

### --- Game State Variables --- ###
game_over = False
score = 0


### --- Helper Function to Draw Text --- ###
def draw_text(text, font, color, surface, x, y, center=False):
    text_obj = font.render(text, True, color)
    text_rect = text_obj.get_rect()
    if center:
        text_rect.center = (x, y)
    else:
        text_rect.topleft = (x, y)
    surface.blit(text_obj, text_rect)


# --- Main Game Loop ---
while True:
    # 5. Handle Events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        
        if event.type == pygame.KEYDOWN:
            ### If the game is over, check for 'R' to restart
            if game_over:
                if event.key == pygame.K_r:
                    # Reset the game
                    game_over = False
                    score = 0
                    snake.reset()
                    food.randomize_position(snake.body)
            else:
                ### Otherwise, handle normal game controls
                if event.key == pygame.K_UP and snake.direction != (0, 1):
                    snake.direction = (0, -1) 
                if event.key == pygame.K_DOWN and snake.direction != (0, -1):
                    snake.direction = (0, 1)
                if event.key == pygame.K_LEFT and snake.direction != (1, 0):
                    snake.direction = (-1, 0)
                if event.key == pygame.K_RIGHT and snake.direction != (-1, 0):
                    snake.direction = (1, 0)

    ### Only update and draw if the game is NOT over
    if not game_over:
        # 6. Update Game State
        snake.move_snake()
        
        # Check for food collision
        if snake.body[0].colliderect(food.rect):
            snake.growing = True 
            food.randomize_position(snake.body)
            score += 10 ### Increase score
            
        # Check for self-collision
        if snake.check_self_collision():
            game_over = True ### Set game over flag

        # 7. Draw Everything
        screen.fill((155, 188, 15)) 
        snake.draw_snake(screen)
        food.draw_food(screen)
        
        ### Draw the score
        draw_text(f"Score: {score}", game_font, (0, 0, 0), screen, 10, 10)

    else:
        ### 8. Draw Game Over Screen
        screen.fill((155, 188, 15)) # Clear screen
        draw_text("GAME OVER", game_font, (0, 0, 0), screen, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 50, center=True)
        draw_text(f"Final Score: {score}", game_font, (0, 0, 0), screen, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2, center=True)
        draw_text("Press 'R' to Restart", game_font, (0, 0, 0), screen, SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 50, center=True)


    # 9. Update the display
    pygame.display.update()
    
    # 10. Control the game speed
    clock.tick(10)