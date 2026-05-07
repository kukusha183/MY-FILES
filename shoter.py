from random import randint
from pygame import *

win_width = 700
win_height = 500
window = display.set_mode((700, 500))
display.set_caption("Shooter")
background = transform.scale(image.load("galaxy.jpg"), (700, 500))
mixer.init()
clock = time.Clock()
FPS = 60


class GameSprite(sprite.Sprite):
    def __init__(self, player_image, player_x, player_y, player_speed, w=65, h=65):
        super().__init__()
        self.image = transform.scale(image.load(player_image), (w, h))
        self.speed = player_speed
        self.rect = self.image.get_rect()
        self.rect.x = player_x
        self.rect.y = player_y

    def reset(self):
        window.blit(self.image, (self.rect.x, self.rect.y))


class Player(GameSprite):
    def update(self):
        keys = key.get_pressed()
        if keys[K_LEFT] and self.rect.x > 0:
            self.rect.x -= self.speed
        if keys[K_RIGHT] and self.rect.x < win_width - 70:
            self.rect.x += self.speed

    def fire(self):
        bullet = Bullet("bulet.png", self.rect.centerx, self.rect.top, 10, w=30, h=40)
        bullets.add(bullet)


class Bullet(GameSprite):
    def update(self):
        self.rect.y -= self.speed
        if self.rect.y < 0:
            self.kill()


bullets = sprite.Group()

lost = 0
score = 0


class Enemy(GameSprite):
    def update(self):
        global lost
        self.rect.y += self.speed
        if self.rect.y > win_height:
            self.rect.x = randint(80, win_width - 80)
            self.rect.y = 0
            lost = lost + 1


font.init()
font1 = font.Font(None, 70)

text_score = font1.render("Destroyed: " + str(score), True, (255, 255, 255))
text_lose = font1.render("Missed: " + str(lost), True, (255, 255, 255))

player = Player("galaxy_landed_in_hangar_-_isometric.png", 300, 430, 10)
monsters = sprite.Group()
for i in range(5):
    enemy = Enemy("alien.png", randint(0, win_width - 65), randint(-150, -40), 2)
    monsters.add(enemy)

game = True
finished = False

while game:
    window.blit(background, (0, 0))

    for e in event.get():
        if e.type == QUIT:
            game = False

        if e.type == KEYDOWN:
            if e.key == K_ESCAPE:
                game = False

            if e.key == K_SPACE and not finished:
                mixer.music.load("gun.mp3")
                mixer.music.play()
                player.fire()

            if e.key == K_RETURN and finished:
                finished = False
                score = 0
                lost = 0

                bullets.empty()
                monsters.empty()

                for i in range(5):
                    enemy = Enemy("alien.png", randint(0, win_width - 65), randint(-150, -40), 2)
                    monsters.add(enemy)

                player.rect.x = 300
                player.rect.y = 430

    if not finished:
        player.update()
        monsters.update()
        bullets.update()

        hits = sprite.groupcollide(monsters, bullets, True, True)
        for i in hits:
            score += 1
            enemy = Enemy("alien.png", randint(0, win_width - 65), randint(-150, -40), 2)
            monsters.add(enemy)

        if score >= 3:
            finished = True
            result_text = font1.render("You Win", True, (255, 255, 255))
        elif lost > 10:
            finished = True
            result_text = font1.render("You Lose", True, (255, 255, 255))
        elif sprite.spritecollide(player, monsters, False):
            finished = True
            result_text = font1.render("You Lose", True, (255, 255, 255))

        bullets.draw(window)
        player.reset()
        monsters.draw(window)

        text_score = font1.render("Destroyed: " + str(score), True, (255, 255, 255))
        text_lose = font1.render("Missed: " + str(lost), True, (255, 255, 255))
        window.blit(text_score, (10, 10))
        window.blit(text_lose, (10, 40))

    if finished:
        restart_text = font.Font(None, 40).render("Press ENTER to Restart", True, (255, 255, 0))
        exit_text = font.Font(None, 30).render("Press ESC to Exit", True, (255, 0, 0))
        window.blit(result_text, (win_width / 2 - 100, win_height / 2 - 50))
        window.blit(restart_text, (win_width / 2 - 130, win_height / 2 + 20))
        window.blit(exit_text, (win_width / 2 - 90, win_height / 2 + 70))

    clock.tick(FPS)
    display.update()