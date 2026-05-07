import pygame
import random
import os

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 800, 400
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("galaxy parkur")

# ფონტები
font = pygame.font.SysFont("Arial", 22)
big_font = pygame.font.SysFont("Arial", 60)

# --- ხმების ჩატვირთვა ---
try:
    jump_sound = pygame.mixer.Sound("dragon-studio-cartoon-jump-463196.mp3")
    hit_sound = pygame.mixer.Sound("freesound_community-086398_game-die-81356.mp3")
    jump_sound.set_volume(0.5)
    hit_sound.set_volume(0.7)
except:
    jump_sound = hit_sound = None


# --- ფოტოების ჩატვირთვა ---
def load_img(name, size):
    if os.path.exists(name):
        try:
            return pygame.transform.scale(pygame.image.load(name).convert_alpha(), size)
        except:
            pass
    surf = pygame.Surface(size)
    surf.fill((random.randint(50, 200), 0, 200))
    return surf


# ASSETS
player_img = load_img("main.png", (40, 40))
bg1 = load_img("galaxy V2.png.png", (WIDTH, HEIGHT))
bg2 = load_img("6502013.jpg", (WIDTH, HEIGHT))
bg3 = load_img("StockCake-Tranquil_Pixel_Dawn-2372981-medium.jpg", (WIDTH, HEIGHT))
bg4 = load_img("5b0eb2d3-1655-4bc0-82cb-c8bf573ef943.jpg", (WIDTH, HEIGHT))
bg5 = load_img("5532919.jpg", (WIDTH, HEIGHT))

spike_img = load_img("M0wDU0-removebg-preview.png", (40, 40))
coin_img = load_img("pngimg.com_-_coin_PNG36871-removebg-preview.png", (30, 30))
trophy_img = load_img(
    "pngtree-elegant-gold-trophy-cup-award-championship-victory-symbol-sports-competition-prize-png-image_20427957-removebg-preview.png",
    (50, 70))
shield_img = load_img("divexfre-pixel-art-9752553-removebg-preview.png", (60, 60))

plat_img_low = load_img("png-clipart-pixel-art-2d-platform-text-computer-thumbnail-removebg-preview.png", (100, 100))
plat_img_high = load_img("platform-2.png", (100, 100))


# ---------------- LEVEL DATA ----------------
def get_level_data(level):
    base_floor = pygame.Rect(0, 360, 800, 40)
    data = {"platforms": [base_floor], "coins": [], "spikes": [], "finish_x": 780}
    if level == 1:
        data["coins"] = [pygame.Rect(450, 330, 30, 30)]
        data["spikes"] = [pygame.Rect(800, 320, 40, 40)]
    elif level == 2:
        p1, p2, p3 = pygame.Rect(80, 250, 140, 35), pygame.Rect(350, 180, 140, 35), pygame.Rect(620, 240, 140, 35)
        data["platforms"].extend([p1, p2, p3])
        data["coins"] = [pygame.Rect(p2.centerx - 15, p2.top - 35, 30, 30)]
        data["spikes"] = [pygame.Rect(400, 320, 40, 40)]
    elif level == 3:
        p1, p2 = pygame.Rect(200, 260, 150, 40), pygame.Rect(500, 180, 150, 40)
        data["platforms"].extend([p1, p2])
        data["coins"] = [pygame.Rect(p2.centerx - 15, p2.top - 35, 30, 30)]
        data["spikes"] = [pygame.Rect(400, 320, 40, 40)]
    elif level == 4:
        p1, p2 = pygame.Rect(150, 280, 150, 30), pygame.Rect(450, 200, 150, 30)
        data["platforms"].extend([p1, p2])
        data["coins"] = [pygame.Rect(p2.centerx - 15, p2.top - 35, 30, 30)]
        data["spikes"] = [pygame.Rect(350, 320, 40, 40)]
    elif level == 5:
        plats = [pygame.Rect(100, 280, 150, 30), pygame.Rect(350, 200, 150, 30), pygame.Rect(600, 280, 150, 30)]
        data["platforms"].extend(plats)
        data["coins"] = [pygame.Rect(plats[1].centerx - 15, plats[1].top - 35, 30, 30)]
        data["spikes"] = [pygame.Rect(300, 320, 40, 40), pygame.Rect(550, 320, 40, 40)]
        data["trophy"] = pygame.Rect(650, 210, 50, 70)
        data["finish_x"] = 1500
    return data


def reset_game(level=1, keep_shield=False):
    return {"player": pygame.Rect(50, 250, 40, 40), "vy": 0, "jump_count": 0, "lives": 3, "level": level,
            "game_over": False, "win": False, "state": "MENU", "has_shield": keep_shield}


# INITIAL STATE
game = reset_game()
level_data = get_level_data(1)
total_coins = 0
clock = pygame.time.Clock()

running = True
while running:
    screen.fill((0, 0, 0))
    for event in pygame.event.get():
        if event.type == pygame.QUIT: running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_q: running = False

            if game["state"] == "MENU":
                if event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5]:
                    game = reset_game(int(event.unicode), keep_shield=game["has_shield"])
                    level_data = get_level_data(game["level"])
                    game["state"] = "PLAYING"
                if event.key == pygame.K_s: game["state"] = "SHOP"

            elif game["state"] == "SHOP":
                if event.key == pygame.K_b and total_coins >= 5 and not game["has_shield"]:
                    total_coins -= 5
                    game["has_shield"] = True
                if event.key == pygame.K_ESCAPE: game["state"] = "MENU"

            elif game["state"] == "PLAYING":
                if not game["game_over"]:
                    if event.key == pygame.K_SPACE and game["jump_count"] < 2:
                        game["vy"] = -14
                        game["jump_count"] += 1
                        if jump_sound: jump_sound.play()
                else:
                    if event.key == pygame.K_r:
                        game = reset_game(level=1, keep_shield=game["has_shield"])
                        level_data = get_level_data(1)
                        game["state"] = "PLAYING"
                    if event.key == pygame.K_m:
                        game["state"] = "MENU"
                        game["game_over"] = False

    if game["state"] == "MENU":
        screen.blit(bg1, (0, 0))
        screen.blit(big_font.render("ULTRA PARKOUR", True, (255, 255, 255)), (160, 80))
        screen.blit(font.render(f"Wallet: {total_coins} | 1-5 Start | Shop (S) | Quit (Q)", True, (255, 255, 0)),
                    (210, 220))

    elif game["state"] == "SHOP":
        screen.fill((20, 20, 40))
        txt = "BOUGHT" if game["has_shield"] else "5 Coins"
        screen.blit(font.render(f"Shield: {txt} | Coins: {total_coins}", True, (255, 255, 255)), (250, 180))
        screen.blit(font.render("Press 'B' to Buy | ESC to Exit", True, (0, 255, 0)), (260, 230))

    elif game["state"] == "PLAYING":
        bgs = {1: bg1, 2: bg2, 3: bg3, 4: bg4, 5: bg5}
        screen.blit(bgs.get(game["level"], bg1), (0, 0))

        if not game["game_over"]:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_a]: game["player"].x -= 6
            if keys[pygame.K_d]: game["player"].x += 6
            game["vy"] += 0.8
            game["player"].y += game["vy"]

            for p in level_data["platforms"]:
                if game["player"].colliderect(p) and game["vy"] > 0:
                    game["player"].bottom = p.top
                    game["vy"] = 0
                    game["jump_count"] = 0

            for c in level_data["coins"][:]:
                if game["player"].colliderect(c):
                    total_coins += 1
                    level_data["coins"].remove(c)

            for s in level_data["spikes"]:
                if game["level"] == 1:
                    s.x -= 6
                    if s.x < -40: s.x = 850
                if game["player"].colliderect(s):
                    if game["has_shield"]:
                        game["has_shield"] = False
                        if hit_sound: hit_sound.play()
                        if game["level"] == 1: s.x = 800
                    else:
                        game["lives"] -= 1
                        if hit_sound: hit_sound.play()
                        game["player"].x, game["player"].y = 50, 250
                        if game["level"] == 1: s.x = 800

            if game["player"].top > HEIGHT:
                if not game["has_shield"]: game["lives"] -= 1
                game["has_shield"] = False
                game["player"].x, game["player"].y = 50, 250

            if "trophy" in level_data and game["player"].colliderect(level_data["trophy"]):
                game["win"] = True
                game["game_over"] = True
            if game["lives"] <= 0: game["game_over"] = True

            if game["player"].x > level_data["finish_x"] and game["level"] < 5:
                game["level"] += 1
                level_data = get_level_data(game["level"])
                game["player"].x = 50

        # --- Drawing (თეთრი ქვედა ნაწილი) ---
        # ჯერ ვხატავთ თეთრ ზოლს
        bottom_strip = pygame.Rect(0, 360, WIDTH, HEIGHT - 360)
        pygame.draw.rect(screen, (255, 255, 255), bottom_strip)

        for i, p in enumerate(level_data["platforms"]):
            if i == 0:
                pygame.draw.rect(screen, (255, 255, 255), p)
            else:
                img = plat_img_high if game["level"] in [4, 5] else plat_img_low
                screen.blit(pygame.transform.scale(img, (p.width, p.height)), (p.x, p.y))

        for s in level_data["spikes"]: screen.blit(spike_img, (s.x, s.y))
        for c in level_data["coins"]: screen.blit(coin_img, (c.x, c.y))
        if "trophy" in level_data: screen.blit(trophy_img, (level_data["trophy"].x, level_data["trophy"].y))
        if game["has_shield"]: screen.blit(shield_img, (game["player"].centerx - 30, game["player"].centery - 30))
        screen.blit(player_img, game["player"])

        # ტექსტი შავია, რომ თეთრზე გამოჩნდეს
        screen.blit(
            font.render(f"Hearts: {game['lives']} | Coins: {total_coins} | Lvl: {game['level']}", True, (0, 0, 0)),
            (20, 20))

        if game["game_over"]:
            msg = "VICTORY!" if game["win"] else "GAME OVER"
            screen.blit(big_font.render(msg, True, (255, 255, 255)), (230, 130))
            screen.blit(font.render("Press 'R' to Restart | 'M' for Menu | 'Q' to Quit", True, (255, 255, 0)),
                        (240, 210))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()