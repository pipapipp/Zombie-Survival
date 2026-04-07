import pygame
import random
import sys

pygame.init()
pygame.mixer.init()

# ================== SETTING ==================
WIDTH, HEIGHT = 600, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Zombie Survival Mini")

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 30)

# ================== SIZE ==================
PLAYER_SIZE = 60
ZOMBIE_SIZE = 60
BULLET_SIZE = 20

# ================== LOAD IMAGE ==================
player_img = pygame.image.load("assets/images/player.png")
zombie_img = pygame.image.load("assets/images/zombie.png")
zombie2_img = pygame.image.load("assets/images/zombie2.png")
bullet_img = pygame.image.load("assets/images/bullet.png")
bg_img = pygame.image.load("assets/images/background.png")

player_img = pygame.transform.smoothscale(player_img, (PLAYER_SIZE, PLAYER_SIZE))
zombie_img = pygame.transform.smoothscale(zombie_img, (ZOMBIE_SIZE, ZOMBIE_SIZE))
zombie2_img = pygame.transform.smoothscale(zombie2_img, (ZOMBIE_SIZE, ZOMBIE_SIZE))
bullet_img = pygame.transform.smoothscale(bullet_img, (BULLET_SIZE, BULLET_SIZE))
bg_img = pygame.transform.scale(bg_img, (WIDTH, HEIGHT))

# ================== SOUND ==================
shoot_sound = pygame.mixer.Sound("assets/sounds/shoot.mp3")
zombie1_sound = pygame.mixer.Sound("assets/sounds/zombie1.mp3")
zombie2_sound = pygame.mixer.Sound("assets/sounds/zombie2.mp3")
explosion_sound = pygame.mixer.Sound("assets/sounds/explosion.mp3")

shoot_sound.set_volume(0.3)
zombie1_sound.set_volume(0.3)
zombie2_sound.set_volume(0.3)
explosion_sound.set_volume(0.5)

# ================== CLASS ==================
class Character:
    def __init__(self, x, y, speed, size, image, health):
        self.x = x
        self.y = y
        self.speed = speed
        self.size = size
        self.image = image
        self.health = health

    def draw(self, screen):
        screen.blit(self.image, (self.x, self.y))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.size, self.size)


class Player(Character):
    def move(self, keys):
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < WIDTH - self.size:
            self.x += self.speed
        if keys[pygame.K_UP] and self.y > 0:
            self.y -= self.speed
        if keys[pygame.K_DOWN] and self.y < HEIGHT - self.size:
            self.y += self.speed


class Zombie(Character):
    def move(self, player):
        if self.x < player.x:
            self.x += self.speed
        elif self.x > player.x:
            self.x -= self.speed

        if self.y < player.y:
            self.y += self.speed
        elif self.y > player.y:
            self.y -= self.speed

    def avoid_others(self, zombies):
        for other in zombies:
            if other != self:
                dx = self.x - other.x
                dy = self.y - other.y
                distance = (dx**2 + dy**2) ** 0.5

                if distance < self.size and distance != 0:
                    self.x += (dx / distance) * 1
                    self.y += (dy / distance) * 1


class Bullet(Character):
    def __init__(self, x, y):
        super().__init__(x, y, 10, BULLET_SIZE, bullet_img, 1)

    def move(self):
        self.y -= self.speed


# ================== RESET ==================
def reset_game():
    global player, zombies, bullets, score, game_over
    global last_shot_time, last_hit_time

    player = Player(WIDTH//2, HEIGHT//2, 5, PLAYER_SIZE, player_img, 100)

    zombies = []
    bullets = []

    score = 0
    game_over = False

    last_shot_time = pygame.time.get_ticks()
    last_hit_time = pygame.time.get_ticks()


reset_game()

# ================== LOOP ==================
running = True

while running:
    current_time = pygame.time.get_ticks()
    screen.blit(bg_img, (0, 0))

    # EVENT
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if game_over and event.key == pygame.K_r:
                reset_game()

    if not game_over:
        keys = pygame.key.get_pressed()
        player.move(keys)

        # ================== LEVEL ==================
        if score < 20:
            level = 1
            bullet_count = 1
            max_zombie = 6
            max_strong = 0
            shoot_delay = 1000
        elif score < 50:
            level = 2
            bullet_count = 2
            max_zombie = 8
            max_strong = 2
            shoot_delay = 700
        else:
            level = 3
            bullet_count = 3
            max_zombie = 10
            max_strong = 5
            shoot_delay = 500

        zombie_speed = 1.2

        # ================== AUTO SHOOT ==================
        if current_time - last_shot_time >= shoot_delay:
            shoot_sound.play()
            for i in range(bullet_count):
                offset = (i - bullet_count//2) * 20
                bullets.append(Bullet(player.x + player.size//2 + offset, player.y))
            last_shot_time = current_time

        # ================== SPAWN ==================
        strong_count = sum(1 for z in zombies if z.health > 1)

        while len(zombies) < max_zombie:
            x = random.randint(0, WIDTH - ZOMBIE_SIZE)
            y = random.randint(0, HEIGHT - ZOMBIE_SIZE)

            if strong_count < max_strong:
                zombies.append(Zombie(x, y, zombie_speed, ZOMBIE_SIZE, zombie2_img, 4))
                zombie2_sound.play()
                strong_count += 1
            else:
                zombies.append(Zombie(x, y, zombie_speed, ZOMBIE_SIZE, zombie_img, 1))
                zombie1_sound.play()

        # ================== MOVE ==================
        for z in zombies:
            z.move(player)
        for z in zombies:
            z.avoid_others(zombies)

        for b in bullets:
            b.move()

        bullets = [b for b in bullets if b.y > 0]

        # ================== COLLISION ==================
        for b in bullets[:]:
            for z in zombies[:]:
                if b.get_rect().colliderect(z.get_rect()):
                    z.health -= 1
                    if b in bullets:
                        bullets.remove(b)

                    if z.health <= 0:
                        zombies.remove(z)
                        explosion_sound.play()
                        score += 2
                    break

        # ================== DAMAGE ==================
        hit = any(player.get_rect().colliderect(z.get_rect()) for z in zombies)
        if hit:
            if current_time - last_hit_time >= 1000:
                player.health -= 10
                last_hit_time = current_time
        else:
            last_hit_time = current_time

        # ================== DRAW ==================
        player.draw(screen)
        for z in zombies:
            z.draw(screen)
        for b in bullets:
            b.draw(screen)

        # UI BOX
        screen.blit(font.render(f"HP: {player.health}", True, (255,255,255)), (10,10))
        screen.blit(font.render(f"Score: {score}", True, (255,255,255)), (10,40))
        screen.blit(font.render(f"Level: {level}", True, (255,255,255)), (10,70))

        if player.health <= 0:
            game_over = True

    else:
        screen.blit(font.render("GAME OVER", True, (255,0,0)), (WIDTH//2 - 80, HEIGHT//2 - 20))
        screen.blit(font.render("Press R to Restart", True, (255,255,255)), (WIDTH//2 - 100, HEIGHT//2 + 30))

    pygame.display.update()
    clock.tick(60)

pygame.quit()
sys.exit()