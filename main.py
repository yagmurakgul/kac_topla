import pygame
import random
import sys
import os

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Kaç ve Topla")
clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

def load_image(path, size=None):
    try:
        if os.path.exists(path):
            img = pygame.image.load(path)
            if size:
                img = pygame.transform.scale(img, size)
            return img
        else:

            if "character" in path:
                surf = pygame.Surface((40, 60))
                surf.fill(BLUE)
                return surf
            elif "rock" in path:
                surf = pygame.Surface((30, 30))
                surf.fill(BLACK)
                return surf
            elif "heart" in path:
                surf = pygame.Surface((25, 25))
                surf.fill(RED)
                return surf
            else:  # fruit
                surf = pygame.Surface((25, 25))
                surf.fill(GREEN)
                return surf
    except Exception as e:
        print(f"Görsel yüklenemedi {path}: {e}")
        surf = pygame.Surface((30, 30))
        surf.fill(RED)
        return surf

character_img = load_image("images/character.png", (50, 70))
rock_img = load_image("images/rock.png", (35, 35))
heart_img = load_image("images/heart.png", (30, 30))

fruit_imgs = []
fruit_names = ["fruit.png", "fruit1.png", "fruit2.png", "fruit3.png", "fruit4.png", "fruit5.png"]
for i, fruit_name in enumerate(fruit_names):
    try:
        img = load_image(f"images/{fruit_name}", (30, 30))
        fruit_imgs.append(img)
    except:
        surf = pygame.Surface((30, 30))
        colors = [GREEN, (255, 165, 0), RED, (255, 255, 0), (128, 0, 128), (255, 192, 203)]
        surf.fill(colors[i % len(colors)])
        fruit_imgs.append(surf)

if not fruit_imgs:
    surf = pygame.Surface((30, 30))
    surf.fill(GREEN)
    fruit_imgs.append(surf)

fruit_points = [5, 10, 3, 8, 2, 7]

character = character_img.get_rect()
character.centerx = WIDTH // 2
character.bottom = HEIGHT - 10
character_speed = 7

lives = 3
score = 0
font = pygame.font.SysFont(None, 36)
small_font = pygame.font.SysFont(None, 24)

falling_objects = []

def spawn_object():
    """Rastgele nesne oluştur"""
    obj_type = random.choice(["rock", "heart", "fruit"])
    
    if obj_type == "rock":
        return {
            "type": "rock",
            "img": rock_img,
            "rect": rock_img.get_rect(topleft=(random.randint(0, WIDTH - rock_img.get_width()), -50)),
            "speed": random.randint(3, 6)
        }
    elif obj_type == "heart":
        return {
            "type": "heart",
            "img": heart_img,
            "rect": heart_img.get_rect(topleft=(random.randint(0, WIDTH - heart_img.get_width()), -50)),
            "speed": random.randint(2, 4)
        }
    else:  # fruit
        index = random.randint(0, len(fruit_imgs) - 1)
        img = fruit_imgs[index]
        points = fruit_points[index % len(fruit_points)]
        return {
            "type": "fruit",
            "img": img,
            "points": points,
            "rect": img.get_rect(topleft=(random.randint(0, WIDTH - img.get_width()), -50)),
            "speed": random.randint(3, 5)
        }

def draw_instructions():
    """Oyun talimatlarını çiz"""
    instructions = [
        "Sol/Sağ ok tuşları ile hareket et",
        "Meyveleri topla = Puan kazan",
        "Kalpleri topla = Can kazan", 
        "Taşlardan kaçın = Can kaybedersin"
    ]
    
    for i, instruction in enumerate(instructions):
        text = small_font.render(instruction, True, BLACK)
        screen.blit(text, (WIDTH - 250, 10 + i * 25))

spawn_timer = 0
SPAWN_INTERVAL = 45  

print("Oyun başlatılıyor...")
print("Eğer görsel dosyaları yoksa renkli dikdörtgenler kullanılacak.")

running = True
game_started = False
start_timer = 0

while running:
    screen.fill(WHITE)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not game_started:
                game_started = True

    if not game_started:
        title_text = font.render("KAÇ VE TOPLA", True, BLACK)
        start_text = small_font.render("Başlamak için SPACE tuşuna bas", True, BLACK)
        
        screen.blit(title_text, (WIDTH//2 - title_text.get_width()//2, HEIGHT//2 - 50))
        screen.blit(start_text, (WIDTH//2 - start_text.get_width()//2, HEIGHT//2))
        
        draw_instructions()
        
    else:
        start_timer += 1
        
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and character.left > 0:
            character.x -= character_speed
        if keys[pygame.K_RIGHT] and character.right < WIDTH:
            character.x += character_speed

        if start_timer > 180:  # 3 saniye
            spawn_timer += 1
            if spawn_timer >= SPAWN_INTERVAL:
                obj = spawn_object()
                # Kalpler daha az çıksın
                if obj["type"] == "heart" and random.random() > 0.15:
                    pass  # Kalbi atla
                else:
                    falling_objects.append(obj)
                spawn_timer = 0

        for obj in falling_objects[:]:
            obj["rect"].y += obj["speed"]

            if character.colliderect(obj["rect"]):
                if obj["type"] == "rock":
                    lives -= 1
                    print(f"Taşa çarptın! Kalan can: {lives}")
                elif obj["type"] == "heart":
                    lives += 1
                    print(f"Kalp topladın! Can: {lives}")
                elif obj["type"] == "fruit":
                    score += obj["points"]
                    print(f"Meyve topladın! +{obj['points']} puan. Toplam: {score}")
                falling_objects.remove(obj)

            elif obj["rect"].top > HEIGHT:
                falling_objects.remove(obj)

        screen.blit(character_img, character)
        for obj in falling_objects:
            screen.blit(obj["img"], obj["rect"])

        lives_text = font.render(f"Can: {lives}", True, BLACK)
        score_text = font.render(f"Puan: {score}", True, BLACK)
        screen.blit(lives_text, (10, 10))
        screen.blit(score_text, (10, 50))

        if score > 100 and SPAWN_INTERVAL > 25:
            SPAWN_INTERVAL = 35
        elif score > 200 and SPAWN_INTERVAL > 20:
            SPAWN_INTERVAL = 25

        if lives <= 0:
            game_over_text = font.render("OYUN BİTTİ!", True, RED)
            final_score_text = small_font.render(f"Final Puan: {score}", True, BLACK)
            restart_text = small_font.render("Tekrar oynamak için programı yeniden başlat", True, BLACK)
            
            screen.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width()//2, HEIGHT // 2 - 50))
            screen.blit(final_score_text, (WIDTH // 2 - final_score_text.get_width()//2, HEIGHT // 2))
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width()//2, HEIGHT // 2 + 30))
            
            pygame.display.flip()
            pygame.time.wait(5000)
            running = False

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()