import pygame
import random
import sys

# --- ინიციალიზაცია ---
pygame.init()

# --- მუდმივები (კონსტანტები) ---
WIDTH = 800
HEIGHT = 600
FPS = 60

# ფერები (RGB)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)

# ეკრანის შექმნა
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("დაიჭირე კვადრატები!")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 30)

# --- მოთამაშის კლასი ---
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((50, 50))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect()
        self.rect.centerx = WIDTH // 2
        self.rect.bottom = HEIGHT - 10
        self.speed = 8

    def update(self):
        # კლავიატურის მართვა
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < WIDTH:
            self.rect.x += self.speed

# --- ვარდნილი ობიექტის კლასი ---
class FallingObject(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((30, 30))
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.rect.x = random.randrange(WIDTH - self.rect.width)
        self.rect.y = random.randrange(-100, -40)
        self.speed_y = random.randrange(3, 8)

    def update(self):
        self.rect.y += self.speed_y
        # თუ ობიექტი ეკრანის ქვემოთ გავიდა, წავშალოთ
        if self.rect.top > HEIGHT:
            self.kill()
            return True # ნიშნავს რომ გამოგვეპარა
        return False

# --- ჯგუფების შექმნა ---
all_sprites = pygame.sprite.Group()
falling_objects = pygame.sprite.Group()

player = Player()
all_sprites.add(player)

# --- თამაშის ცვლადები ---
score = 0
lives = 3
game_over = False
spawn_timer = 0

# --- მთავარი ციკლი (Game Loop) ---
running = True
while running:
    # 1. მოვლენების დამუშავება (Event Handling)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        # თამაშის ხელახლა დაწყება ღილაკზე დაჭერით
        if game_over and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                game_over = False
                score = 0
                lives = 3
                all_sprites.empty()
                falling_objects.empty()
                all_sprites.add(player)

    if not game_over:
        # 2. განახლება (Update)
        all_sprites.update()

        # ახალი ობიექტების შექმნა (ყოველ 40 კადრში)
        spawn_timer += 1
        if spawn_timer >= 40:
            obj = FallingObject()
            all_sprites.add(obj)
            falling_objects.add(obj)
            spawn_timer = 0

        # შეჯახების შემოწმება (Collision Detection)
        # მოთამაშე ეჯახება ობიექტს?
        hits = pygame.sprite.spritecollide(player, falling_objects, True)
        for hit in hits:
            score += 10
            # სისწრაფის გაზრდა ქულების მიხედვით (რთულდება თამაში)
            if score % 50 == 0:
                player.speed += 1

        # ობიექტების წაშლა, რომლებმაც ეკრანი დატოვეს (სიცოცხლის დაკარგვა)
        for obj in falling_objects:
            if obj.rect.top > HEIGHT:
                obj.kill()
                lives -= 1
                if lives <= 0:
                    game_over = True

    # 3. დახატვა (Draw)
    screen.fill(BLACK) # ფონის გაწმენდა
    
    all_sprites.draw(screen)

    # ქულების და სიცოცხლის ჩვენება
    score_text = font.render(f"Score: {score}", True, WHITE)
    lives_text = font.render(f"Lives: {lives}", True, WHITE)
    screen.blit(score_text, (10, 10))
    screen.blit(lives_text, (WIDTH - 150, 10))

    if game_over:
        over_text = font.render("GAME OVER! Press 'R' to Restart", True, GREEN)
        text_rect = over_text.get_rect(center=(WIDTH/2, HEIGHT/2))
        screen.blit(over_text, text_rect)

    # ეკრანის განახლება
    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()