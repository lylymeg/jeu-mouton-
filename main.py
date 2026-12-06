import pygame
import random
import math
import sys

pygame.init()

WIDTH, HEIGHT = 950, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Voxel Cloud Hop — Birds & Wing Potion Edition")
clock = pygame.time.Clock()

# Palette Voxel Nocturne & Nuages Pastel
SKY_TOP = (12, 16, 36)
SKY_BOTTOM = (26, 32, 64)
CLOUD_MAIN = (238, 244, 255)
CLOUD_SHADOW = (196, 210, 238)
CLOUD_BOOST = (255, 198, 226)
SHEEP_WOOL = (250, 248, 255)
SHEEP_FACE = (62, 54, 72)
SHEEP_BLUSH = (255, 155, 188)
STAR_GOLD = (255, 224, 102)
STAR_GLOW = (255, 246, 188)
POTION_CYAN = (125, 238, 255)
POTION_CORK = (198, 138, 86)
BIRD_PINK = (255, 172, 212)
BIRD_WING = (255, 224, 240)
OUTLINE = (24, 22, 36)
TEXT_COLOR = (245, 246, 255)
GRAY = (138, 146, 172)

font_medium = pygame.font.SysFont("Arial", 20, bold=True)
font_small = pygame.font.SysFont("Arial", 14)


class PixelSparkle:
    def __init__(self, x, y, color):
        self.x = float(x)
        self.y = float(y)
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(1.0, 2.5)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.color = color
        self.life = 45
        self.max_life = 45

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, min(255, int((self.life / self.max_life) * 255)))
        s = pygame.Surface((8, 8), pygame.SRCALPHA)
        pygame.draw.rect(s, (*self.color, alpha), (1, 1, 6, 6))
        surface.blit(s, (int(self.x) - 4, int(self.y) - 4))


class CloudPlatform:
    def __init__(self, x, y, width=120, is_bouncy=False):
        self.x = float(x)
        self.y = float(y)
        self.w = width
        self.h = 22
        self.is_bouncy = is_bouncy
        self.vx = random.choice([-0.9, 0.9]) if random.random() < 0.35 else 0.0

    def update(self):
        self.x += self.vx
        if self.x < 50:
            self.x = 50
            self.vx = abs(self.vx)
        elif self.x + self.w > WIDTH - 50:
            self.x = WIDTH - 50 - self.w
            self.vx = -abs(self.vx)

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        main_col = CLOUD_BOOST if self.is_bouncy else CLOUD_MAIN
        pygame.draw.rect(surface, OUTLINE, (ix, iy, self.w, self.h))
        pygame.draw.rect(surface, main_col, (ix + 2, iy + 2, self.w - 4, self.h - 8))
        pygame.draw.rect(surface, CLOUD_SHADOW, (ix + 2, iy + self.h - 6, self.w - 4, 4))
        pygame.draw.rect(surface, main_col, (ix + 18, iy - 6, self.w - 36, 8))
        pygame.draw.line(surface, OUTLINE, (ix + 18, iy - 6), (ix + self.w - 18, iy - 6), 2)


class StarCollectible:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.phase = random.uniform(0, math.pi * 2)

    def update(self):
        self.phase += 0.09

    def draw(self, surface):
        bob = int(math.sin(self.phase) * 3)
        ix, iy = int(self.x), int(self.y + bob)
        halo = pygame.Surface((26, 26), pygame.SRCALPHA)
        pygame.draw.rect(halo, (*STAR_GOLD, 45), (0, 0, 26, 26))
        surface.blit(halo, (ix - 13, iy - 13))

        pygame.draw.rect(surface, OUTLINE, (ix - 7, iy - 7, 14, 14))
        pygame.draw.rect(surface, STAR_GOLD, (ix - 5, iy - 5, 10, 10))
        pygame.draw.rect(surface, STAR_GLOW, (ix - 2, iy - 2, 4, 4))


class WingPotion:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.phase = random.uniform(0, math.pi * 2)

    def update(self):
        self.phase += 0.08

    def draw(self, surface):
        bob = int(math.sin(self.phase) * 4)
        ix, iy = int(self.x), int(self.y + bob)

        # Halo cyan
        halo = pygame.Surface((32, 32), pygame.SRCALPHA)
        pygame.draw.rect(halo, (*POTION_CYAN, 50), (0, 0, 32, 32))
        surface.blit(halo, (ix - 16, iy - 16))

        # Petites ailes blanches sur les côtés de la fiole
        pygame.draw.rect(surface, OUTLINE, (ix - 15, iy - 4, 7, 6))
        pygame.draw.rect(surface, SHEEP_WOOL, (ix - 14, iy - 3, 5, 4))
        pygame.draw.rect(surface, OUTLINE, (ix + 8, iy - 4, 7, 6))
        pygame.draw.rect(surface, SHEEP_WOOL, (ix + 9, iy - 3, 5, 4))

        # Fiole cubique et bouchon
        pygame.draw.rect(surface, OUTLINE, (ix - 7, iy - 7, 14, 16))
        pygame.draw.rect(surface, POTION_CYAN, (ix - 5, iy - 5, 10, 12))
        pygame.draw.rect(surface, (220, 252, 255), (ix - 3, iy - 3, 4, 5))
        pygame.draw.rect(surface, OUTLINE, (ix - 4, iy - 11, 8, 5))
        pygame.draw.rect(surface, POTION_CORK, (ix - 3, iy - 10, 6, 3))


class VoxelBird:
    def __init__(self, y):
        self.facing_right = random.choice([True, False])
        self.x = -25.0 if self.facing_right else float(WIDTH + 25)
        self.y = float(y)
        self.vx = random.uniform(2.0, 3.1) * (1 if self.facing_right else -1)
        self.flap_phase = random.uniform(0, math.pi * 2)

    def update(self):
        self.flap_phase += 0.25
        self.x += self.vx
        self.y += math.sin(self.flap_phase * 0.35) * 0.6

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        d = 1 if self.facing_right else -1
        flap = int(math.sin(self.flap_phase) * 4)

        # Corps cubique pastel
        pygame.draw.rect(surface, OUTLINE, (ix - 11, iy - 8, 22, 16))
        pygame.draw.rect(surface, BIRD_PINK, (ix - 9, iy - 6, 18, 12))

        # Aile battante
        pygame.draw.rect(surface, OUTLINE, (ix - 5, iy - 3 - flap, 10, 7))
        pygame.draw.rect(surface, BIRD_WING, (ix - 4, iy - 2 - flap, 8, 5))

        # Petit bec jaune et œil
        beak_x = ix + d * 10 if d == 1 else ix - 14
        pygame.draw.rect(surface, STAR_GOLD, (beak_x, iy - 1, 5, 4))
        eye_x = ix + d * 5
        pygame.draw.rect(surface, OUTLINE, (eye_x - 1, iy - 3, 3, 3))


class VoxelSheep:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.vx = 0.0
        self.vy = -8.0
        self.facing_right = True
        self.fly_timer = 0
        self.wing_phase = 0.0

    def update(self, keys, sparkles):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vx = -5.8
            self.facing_right = False
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vx = 5.8
            self.facing_right = True
        else:
            self.vx *= 0.82

        self.x += self.vx
        if self.x < 35:
            self.x = WIDTH - 35
        elif self.x > WIDTH - 35:
            self.x = 35

        if self.fly_timer > 0:
            self.fly_timer -= 1
            self.wing_phase += 0.35
            self.vy = -7.8
            if random.random() < 0.35:
                sparkles.append(PixelSparkle(self.x + random.randint(-12, 12), self.y, POTION_CYAN))
        else:
            self.vy += 0.36

        self.y += self.vy

    def draw(self, surface):
        ix, iy = int(self.x), int(self.y)
        d = 1 if self.facing_right else -1

        # Petites ailes angéliques si la potion est active
        if self.fly_timer > 0:
            flap = int(math.sin(self.wing_phase) * 5)
            pygame.draw.rect(surface, OUTLINE, (ix - 24, iy - 28 - flap, 12, 10))
            pygame.draw.rect(surface, POTION_CYAN, (ix - 22, iy - 26 - flap, 8, 6))
            pygame.draw.rect(surface, OUTLINE, (ix + 12, iy - 28 - flap, 12, 10))
            pygame.draw.rect(surface, POTION_CYAN, (ix + 14, iy - 26 - flap, 8, 6))

        # Pattes cubiques foncées
        pygame.draw.rect(surface, OUTLINE, (ix - 12, iy - 8, 6, 8))
        pygame.draw.rect(surface, SHEEP_FACE, (ix - 11, iy - 7, 4, 6))
        pygame.draw.rect(surface, OUTLINE, (ix + 6, iy - 8, 6, 8))
        pygame.draw.rect(surface, SHEEP_FACE, (ix + 7, iy - 7, 4, 6))

        # Corps laineux cubique
        pygame.draw.rect(surface, OUTLINE, (ix - 18, iy - 28, 36, 22))
        pygame.draw.rect(surface, SHEEP_WOOL, (ix - 16, iy - 26, 32, 18))

        # Tête cubique
        hx = ix + d * 14
        pygame.draw.rect(surface, OUTLINE, (hx - 10, iy - 26, 20, 16))
        pygame.draw.rect(surface, SHEEP_FACE, (hx - 8, iy - 24, 16, 12))
        pygame.draw.rect(surface, SHEEP_WOOL, (hx - 8, iy - 28, 16, 6))

        # Yeux et joues roses
        eye_x = hx + d * 3
        pygame.draw.rect(surface, (255, 255, 255), (eye_x - 1, iy - 20, 4, 4))
        pygame.draw.rect(surface, OUTLINE, (eye_x + (1 if d == 1 else 0), iy - 19, 2, 2))
        pygame.draw.rect(surface, SHEEP_BLUSH, (hx + d * 2, iy - 15, 4, 2))


def reset_game():
    start_clouds = [CloudPlatform(WIDTH // 2 - 70, HEIGHT - 85, width=140)]
    for i in range(1, 8):
        cy = HEIGHT - 85 - i * 82
        cx = random.randint(90, WIDTH - 220)
        start_clouds.append(CloudPlatform(cx, cy, width=random.randint(105, 145), is_bouncy=(random.random() < 0.22)))
    stars = [StarCollectible(c.x + c.w / 2, c.y - 22) for c in start_clouds[1:] if random.random() < 0.65]
    return VoxelSheep(WIDTH // 2, HEIGHT - 95), start_clouds, stars, [], [], 0


sheep, clouds, star_items, potions, birds, score = reset_game()
best_score = 0
sparkles = []
bird_timer = 0
bg_stars = [
    (random.randint(30, WIDTH - 30), random.randint(75, HEIGHT - 40), random.uniform(0, math.pi * 2))
    for _ in range(35)
]

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            sheep, clouds, star_items, potions, birds, score = reset_game()
            sparkles = []

    keys = pygame.key.get_pressed()
    sheep.update(keys, sparkles)

    bird_timer += 1
    if bird_timer >= 170 and len(birds) < 3:
        bird_timer = 0
        birds.append(VoxelBird(random.uniform(120, HEIGHT - 220)))

    for c in clouds:
        c.update()

    # Rebond du mouton sur un nuage uniquement en phase descendante
    if sheep.vy > 0:
        sheep_foot = pygame.Rect(int(sheep.x) - 14, int(sheep.y) - 6, 28, 10)
        for c in clouds:
            c_rect = pygame.Rect(int(c.x), int(c.y), c.w, 12)
            if sheep_foot.colliderect(c_rect):
                sheep.y = c.y
                sheep.vy = -13.2 if c.is_bouncy else -9.6
                for _ in range(6):
                    sparkles.append(PixelSparkle(sheep.x, sheep.y, CLOUD_BOOST if c.is_bouncy else CLOUD_MAIN))
                break

    # Défilement de la caméra vers le haut quand le mouton grimpe
    if sheep.y < HEIGHT * 0.42:
        shift = HEIGHT * 0.42 - sheep.y
        sheep.y = HEIGHT * 0.42
        score += int(shift * 0.15)
        best_score = max(best_score, score)

        for c in clouds:
            c.y += shift
        for st in star_items:
            st.y += shift
        for pot in potions:
            pot.y += shift
        for b in birds:
            b.y += shift
        for sp in sparkles:
            sp.y += shift

    # Génération de nouveaux nuages en haut et suppression en bas
    clouds = [c for c in clouds if c.y < HEIGHT + 30]
    while len(clouds) < 8:
        highest_y = min(c.y for c in clouds)
        new_y = highest_y - random.randint(74, 92)
        new_x = random.randint(80, WIDTH - 220)
        new_c = CloudPlatform(new_x, new_y, width=random.randint(100, 145), is_bouncy=(random.random() < 0.22))
        clouds.append(new_c)
        if random.random() < 0.12:
            potions.append(WingPotion(new_c.x + new_c.w / 2, new_c.y - 24))
        elif random.random() < 0.6:
            star_items.append(StarCollectible(new_c.x + new_c.w / 2, new_c.y - 22))

    sheep_body = pygame.Rect(int(sheep.x) - 18, int(sheep.y) - 30, 36, 30)

    # Collecte des étoiles dorées
    for st in star_items[:]:
        st.update()
        st_rect = pygame.Rect(int(st.x) - 10, int(st.y) - 10, 20, 20)
        if sheep_body.colliderect(st_rect):
            star_items.remove(st)
            score += 25
            best_score = max(best_score, score)
            for _ in range(10):
                sparkles.append(PixelSparkle(st.x, st.y, STAR_GOLD))
        elif st.y > HEIGHT + 30:
            star_items.remove(st)

    # Collecte des potions d'ailes
    for pot in potions[:]:
        pot.update()
        pot_rect = pygame.Rect(int(pot.x) - 12, int(pot.y) - 12, 24, 24)
        if sheep_body.colliderect(pot_rect):
            potions.remove(pot)
            sheep.fly_timer = 150
            score += 40
            best_score = max(best_score, score)
            for _ in range(14):
                sparkles.append(PixelSparkle(pot.x, pot.y, POTION_CYAN))
        elif pot.y > HEIGHT + 30:
            potions.remove(pot)

    # Petits oiseaux : rebond bonus si le mouton saute dessus !
    for b in birds[:]:
        b.update()
        b_rect = pygame.Rect(int(b.x) - 12, int(b.y) - 9, 24, 18)
        if sheep_body.colliderect(b_rect):
            birds.remove(b)
            sheep.vy = -12.4
            score += 50
            best_score = max(best_score, score)
            for _ in range(12):
                sparkles.append(PixelSparkle(b.x, b.y, BIRD_PINK))
        elif b.x < -50 or b.x > WIDTH + 50 or b.y > HEIGHT + 40:
            birds.remove(b)

    for sp in sparkles[:]:
        sp.update()
        if sp.life <= 0:
            sparkles.remove(sp)

    # Chute tout en bas : redémarrage doux
    if sheep.y > HEIGHT + 50:
        sheep, clouds, star_items, potions, birds, score = reset_game()
        sparkles = []

    # --- RENDU GRAPHIQUE ---
    for row in range(0, HEIGHT, 10):
        t = row / HEIGHT
        r = int(SKY_TOP[0] * (1 - t) + SKY_BOTTOM[0] * t)
        g = int(SKY_TOP[1] * (1 - t) + SKY_BOTTOM[1] * t)
        b = int(SKY_TOP[2] * (1 - t) + SKY_BOTTOM[2] * t)
        pygame.draw.rect(screen, (r, g, b), (0, row, WIDTH, 10))

    ticks = pygame.time.get_ticks()
    for sx, sy, sphase in bg_stars:
        bright = int(125 + math.sin(ticks * 0.003 + sphase) * 95)
        pygame.draw.rect(screen, (bright, bright + 8, 255), (sx, sy, 4, 4))

    for c in clouds:
        c.draw(screen)

    for st in star_items:
        st.draw(screen)

    for pot in potions:
        pot.draw(screen)

    for b in birds:
        b.draw(screen)

    for sp in sparkles:
        sp.draw(screen)

    sheep.draw(screen)

    # --- HUD ET INSTRUCTIONS ---
    title_txt = font_medium.render("VOXEL CLOUD HOP — OISEAUX & POTION D'AILES", True, TEXT_COLOR)
    screen.blit(title_txt, (WIDTH // 2 - title_txt.get_width() // 2, 12))

    fly_status = f" | Vol : {sheep.fly_timer // 60 + 1}s" if sheep.fly_timer > 0 else ""
    stats_txt = font_small.render(f"Score : {score} | Record : {best_score}{fly_status}", True, STAR_GOLD)
    screen.blit(stats_txt, (40, 42))

    inst_txt = font_small.render("← / → : Diriger | Oiseau : +50 & Rebond | Potion : Vol | R : Reset", True, GRAY)
    screen.blit(inst_txt, (WIDTH - inst_txt.get_width() - 40, 42))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()