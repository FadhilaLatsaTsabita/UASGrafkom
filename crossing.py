# Nama : Fadhila Latsa Tsabita
# NPM : 140810230005
# UAS Grafkom

import pygame
import random
import math
import numpy as np

# Inisialisasi Pygame
pygame.init()
pygame.mixer.init()

# Generate suara sederhana (beep sounds)
def generate_beep(frequency, duration):
    sample_rate = 22050
    n_samples = int(duration * sample_rate)
    buf = []
    for i in range(n_samples):
        value = int(32767 * 0.5 * math.sin(2 * math.pi * frequency * i / sample_rate))
        buf.append([value, value])
    
    import numpy as np
    sound_array = np.array(buf, dtype=np.int16)
    sound = pygame.sndarray.make_sound(sound_array)
    return sound

# Buat suara
try:
    horn_sound = generate_beep(440, 0.2)  # Klakson
    crash_sound = generate_beep(150, 0.6)  # Tabrakan (frekuensi lebih rendah, durasi lebih lama)
    safe_sound = generate_beep(800, 0.15)  # Aman menyeberang
    print("✅ Suara berhasil dimuat!")
except Exception as e:
    print(f"⚠️ Error loading sounds: {e}")
    horn_sound = None
    crash_sound = None
    safe_sound = None

# Konstanta
WIDTH, HEIGHT = 1000, 600
FPS = 60

# Warna
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (100, 100, 100)
DARK_GRAY = (60, 60, 60)
YELLOW = (255, 220, 0)
RED = (220, 30, 30)
GREEN = (30, 220, 30)
ORANGE = (255, 165, 0)
BLUE = (70, 130, 180)
LIGHT_GRAY = (180, 180, 180)
ASPHALT = (45, 45, 45)
GRASS_GREEN = (34, 139, 34)
SKY_BLUE = (135, 206, 235)
GREEN_BG = (23, 46, 38)

# Setup layar
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Simulasi Penyeberangan Pejalan Kaki - Zebra Cross")
clock = pygame.time.Clock()

# Font
font_small = pygame.font.Font(None, 24)
font_medium = pygame.font.Font(None, 32)
font_large = pygame.font.Font(None, 48)
font_title = pygame.font.Font(None, 64)

class TrafficLight:
    def __init__(self, x, y, is_vehicle=True):
        self.x = x
        self.y = y
        self.is_vehicle = is_vehicle
        self.state = "RED" if is_vehicle else "GREEN"  # Kendaraan merah, pejalan kaki hijau awal
        self.glow_radius = 0
        
    def draw(self, surface):
        # Tiang lampu
        pygame.draw.rect(surface, DARK_GRAY, (self.x - 10, self.y + 60, 20, 80))
        
        # Box lampu
        pygame.draw.rect(surface, (40, 40, 40), (self.x - 25, self.y, 50, 120), border_radius=10)
        pygame.draw.rect(surface, BLACK, (self.x - 25, self.y, 50, 120), 3, border_radius=10)
        
        if self.is_vehicle:
            # Lampu kendaraan
            red_color = RED if self.state == "RED" else (80, 20, 20)
            yellow_color = YELLOW if self.state == "YELLOW" else (80, 70, 20)
            green_color = GREEN if self.state == "GREEN" else (20, 80, 20)
            
            pygame.draw.circle(surface, red_color, (self.x, self.y + 20), 15)
            pygame.draw.circle(surface, yellow_color, (self.x, self.y + 60), 15)
            pygame.draw.circle(surface, green_color, (self.x, self.y + 100), 15)
            
            # Efek glow
            if self.state == "RED":
                self.glow_radius = (self.glow_radius + 0.5) % 20
                pygame.draw.circle(surface, (255, 100, 100), (self.x, self.y + 20), 15 + int(self.glow_radius), 2)
        else:
            # Lampu pejalan kaki
            red_color = RED if self.state == "RED" else (80, 20, 20)
            green_color = GREEN if self.state == "GREEN" else (20, 80, 20)
            
            pygame.draw.circle(surface, red_color, (self.x, self.y + 30), 20)
            pygame.draw.circle(surface, green_color, (self.x, self.y + 85), 20)
            
            # Icon manusia
            if self.state == "RED":
                # Standing figure - merah
                pygame.draw.circle(surface, (150, 50, 50), (self.x, self.y + 20), 6)
                pygame.draw.line(surface, (150, 50, 50), (self.x, self.y + 26), (self.x, self.y + 40), 3)
            else:
                # Walking figure - hijau
                pygame.draw.circle(surface, (50, 150, 50), (self.x, self.y + 75), 6)
                pygame.draw.line(surface, (50, 150, 50), (self.x, self.y + 81), (self.x, self.y + 95), 3)
                pygame.draw.line(surface, (50, 150, 50), (self.x, self.y + 87), (self.x - 5, self.y + 100), 2)
                pygame.draw.line(surface, (50, 150, 50), (self.x, self.y + 87), (self.x + 5, self.y + 100), 2)

class Building:
    def __init__(self, x, y, width, height, color, building_type):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = color
        self.building_type = building_type
    
    def draw(self, surface):
        # Bangunan utama
        pygame.draw.rect(surface, self.color, (self.x, self.y, self.width, self.height))
        pygame.draw.rect(surface, BLACK, (self.x, self.y, self.width, self.height), 2)
        
        # Jendela
        window_rows = self.height // 25
        window_cols = self.width // 20
        for row in range(window_rows):
            for col in range(window_cols):
                window_x = self.x + 10 + col * 20
                window_y = self.y + 10 + row * 25
                pygame.draw.rect(surface, (255, 255, 200), (window_x, window_y, 12, 15))
        
        # Atap
        if self.building_type == "house":
            points = [(self.x, self.y), (self.x + self.width // 2, self.y - 30), 
                     (self.x + self.width, self.y)]
            pygame.draw.polygon(surface, (180, 50, 50), points)
            pygame.draw.polygon(surface, BLACK, points, 2)

class Cloud:
    def __init__(self, x, y, size):
        self.x = x
        self.y = y
        self.size = size
        self.speed = random.uniform(0.1, 0.3)
    
    def update(self):
        self.x += self.speed
        if self.x > WIDTH + 100:
            self.x = -100
    
    def draw(self, surface):
        # Awan terdiri dari beberapa lingkaran
        cloud_color = (255, 255, 255)
        pygame.draw.circle(surface, cloud_color, (int(self.x), int(self.y)), self.size)
        pygame.draw.circle(surface, cloud_color, (int(self.x + self.size), int(self.y)), int(self.size * 0.8))
        pygame.draw.circle(surface, cloud_color, (int(self.x + self.size * 2), int(self.y)), self.size)
        pygame.draw.circle(surface, cloud_color, (int(self.x + self.size * 1.5), int(self.y - self.size * 0.5)), int(self.size * 0.7))

class Vehicle:
    def __init__(self, x, y, speed, color, vehicle_type="car"):
        self.x = x
        self.y = y
        self.speed = speed
        self.original_speed = speed
        self.color = color
        self.vehicle_type = vehicle_type
        self.width = 80 if vehicle_type == "car" else 100
        self.height = 45 if vehicle_type == "car" else 60
        
    def update(self, traffic_light_state):
        # Cek jarak ke zebra cross VERTIKAL
        zebra_x = WIDTH // 2 - 50  # Posisi zebra cross
        distance_to_zebra = zebra_x - (self.x + self.width)
        
        if traffic_light_state == "RED" and 0 < distance_to_zebra < 150:
            # Perlambatan gradual sebelum zebra cross
            self.speed = max(0, self.speed - 0.5)
        elif traffic_light_state == "GREEN":
            # Akselerasi kembali ke kecepatan normal
            self.speed = min(self.original_speed, self.speed + 0.3)
        
        self.x += self.speed
        
    def draw(self, surface):
        if self.vehicle_type == "car":
            # Body mobil
            pygame.draw.rect(surface, self.color, (self.x, self.y, self.width, self.height), border_radius=8)
            pygame.draw.rect(surface, BLACK, (self.x, self.y, self.width, self.height), 2, border_radius=8)
            
            # Kaca depan dan belakang
            window_color = (100, 150, 200, 150)
            pygame.draw.rect(surface, window_color, (self.x + 50, self.y + 5, 25, 20), border_radius=5)
            pygame.draw.rect(surface, window_color, (self.x + 10, self.y + 5, 25, 20), border_radius=5)
            
            # Roda
            pygame.draw.circle(surface, BLACK, (int(self.x + 20), int(self.y + self.height)), 10)
            pygame.draw.circle(surface, GRAY, (int(self.x + 20), int(self.y + self.height)), 7)
            pygame.draw.circle(surface, BLACK, (int(self.x + self.width - 20), int(self.y + self.height)), 10)
            pygame.draw.circle(surface, GRAY, (int(self.x + self.width - 20), int(self.y + self.height)), 7)
            
            # Lampu depan
            pygame.draw.circle(surface, YELLOW, (int(self.x + self.width - 5), int(self.y + 15)), 5)
        else:  # bus
            # Body bus
            pygame.draw.rect(surface, self.color, (self.x, self.y, self.width, self.height), border_radius=10)
            pygame.draw.rect(surface, BLACK, (self.x, self.y, self.width, self.height), 2, border_radius=10)
            
            # Jendela bus
            for i in range(3):
                pygame.draw.rect(surface, (100, 150, 200), (self.x + 15 + i * 25, self.y + 10, 20, 25), border_radius=3)
            
            # Roda bus
            pygame.draw.circle(surface, BLACK, (int(self.x + 20), int(self.y + self.height)), 12)
            pygame.draw.circle(surface, GRAY, (int(self.x + 20), int(self.y + self.height)), 9)
            pygame.draw.circle(surface, BLACK, (int(self.x + self.width - 20), int(self.y + self.height)), 12)
            pygame.draw.circle(surface, GRAY, (int(self.x + self.width - 20), int(self.y + self.height)), 9)

class Pedestrian:
    def __init__(self, x, y, target_y, priority_type):
        self.x = x
        self.y = y
        self.target_y = target_y 
        self.priority_type = priority_type
        self.crossing = False
        self.waiting = True
        self.animation_frame = 0
        
        # Kecepatan dan ukuran berdasarkan prioritas
        if priority_type == "child":
            self.speed = 1.0
            self.color = (255, 150, 150)
            self.size = 20  
            self.name = "Anak-anak"
        elif priority_type == "elderly":
            self.speed = 0.6
            self.color = (200, 200, 200)
            self.size = 35
            self.name = "Lansia"
        elif priority_type == "disabled":
            self.speed = 0.7
            self.color = (150, 150, 255)
            self.size = 35
            self.name = "Difabel"
        else:
            self.speed = 1.5
            self.color = (100, 180, 100)
            self.size = 35
            self.name = "Dewasa"
    
    def update(self, pedestrian_light_state):
        if pedestrian_light_state == "GREEN" and self.waiting:
            self.crossing = True
            self.waiting = False
        
        if self.crossing:
            self.y -= self.speed 
            self.animation_frame = (self.animation_frame + 0.2) % 4
            
            # Selesai menyeberang
            if self.y < self.target_y:
                self.crossing = False
                return True  # Berhasil menyeberang
        return False
    
    def draw(self, surface):
        if self.x < WIDTH:
            head_size = 6 if self.priority_type == "child" else 10
            body_length = 15 if self.priority_type == "child" else 25
            
            # Kepala
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y - self.size)), head_size)
            
            # Badan
            pygame.draw.line(surface, self.color, (self.x, self.y - self.size + head_size), 
                           (self.x, self.y - 5), 4 if self.priority_type == "child" else 5)
            
            # Kursi roda untuk difabel
            if self.priority_type == "disabled":
                # Roda kursi roda
                pygame.draw.circle(surface, (80, 80, 80), (int(self.x - 8), int(self.y + 5)), 10, 2)
                pygame.draw.circle(surface, (80, 80, 80), (int(self.x + 8), int(self.y + 5)), 10, 2)
                # Rangka kursi
                pygame.draw.rect(surface, (100, 100, 100), (self.x - 12, self.y - 10, 24, 15), 2)
            else:
                # Animasi kaki berjalan (untuk non-difabel)
                if self.crossing:
                    leg_offset = math.sin(self.animation_frame) * 8
                    leg_length = 12 if self.priority_type == "child" else 20
                    pygame.draw.line(surface, self.color, (self.x, self.y - 5), 
                                   (self.x - leg_offset, self.y + leg_length), 3)
                    pygame.draw.line(surface, self.color, (self.x, self.y - 5), 
                                   (self.x + leg_offset, self.y + leg_length), 3)
                else:
                    leg_length = 12 if self.priority_type == "child" else 20
                    pygame.draw.line(surface, self.color, (self.x, self.y - 5), 
                                   (self.x, self.y + leg_length), 3)
            
            # Animasi tangan
            arm_offset = math.sin(self.animation_frame + 1) * 6 if self.crossing else 0
            arm_length = 10 if self.priority_type == "child" else 15
            pygame.draw.line(surface, self.color, (self.x, self.y - self.size + head_size + 5), 
                           (self.x - 8 - arm_offset, self.y - 5), 2)
            pygame.draw.line(surface, self.color, (self.x, self.y - self.size + head_size + 5), 
                           (self.x + 8 + arm_offset, self.y - 5), 2)
            
            # Aksesoris khusus
            if self.priority_type == "child":
                # Topi anak 
                pygame.draw.circle(surface, (255, 200, 0), (int(self.x), int(self.y - self.size - 8)), 5)
            elif self.priority_type == "elderly":
                # Tongkat lansia
                pygame.draw.line(surface, (139, 69, 19), (self.x + 10, self.y - 10), 
                               (self.x + 10, self.y + 15), 3)
                pygame.draw.circle(surface, (139, 69, 19), (int(self.x + 10), int(self.y - 10)), 4)
            
            # Label prioritas
            if self.waiting or self.crossing:
                label = font_small.render(self.name, True, WHITE)
                label_bg = pygame.Surface((label.get_width() + 10, label.get_height() + 5))
                label_bg.set_alpha(180)
                label_bg.fill(BLACK)
                surface.blit(label_bg, (self.x - label.get_width() // 2, self.y - self.size - 30))
                surface.blit(label, (self.x - label.get_width() // 2 + 5, self.y - self.size - 27))

def draw_road(surface):
    # Langit
    pygame.draw.rect(surface, SKY_BLUE, (0, 0, WIDTH, HEIGHT // 4))  
    
    # Rumput/trotoar atas
    pygame.draw.rect(surface, GRASS_GREEN, (0, HEIGHT // 4, WIDTH, 60))  
    
    # Jalan aspal dengan tekstur
    road_y = HEIGHT // 4 + 60  
    pygame.draw.rect(surface, ASPHALT, (0, road_y, WIDTH, 200)) 
    
    # Tekstur jalan (garis-garis halus)
    for i in range(0, WIDTH, 20):
        pygame.draw.line(surface, (55, 55, 55), (i, road_y), (i, road_y + 200), 1)  
    
    # Marka jalan tengah (garis putus-putus)
    lane_y = road_y + 60  
    for i in range(0, WIDTH, 60):
        pygame.draw.rect(surface, WHITE, (i, lane_y, 40, 5))
    
    lane_y2 = road_y + 130 
    for i in range(0, WIDTH, 60):
        pygame.draw.rect(surface, WHITE, (i, lane_y2, 40, 5))
    
    # Zebra cross VERTIKAL DI TENGAH (berpotongan dengan jalan)
    zebra_x = WIDTH // 2 - 50  # Di tengah layar
    zebra_y = road_y  # Mulai dari atas jalan
    zebra_width = 100  # Lebar zebra cross
    zebra_height = 200  # Tinggi = tinggi jalan
    stripe_width = 15  # Lebar garis zebra
    
    # Garis zebra putih VERTIKAL
    for i in range(0, zebra_width, stripe_width * 2):
        pygame.draw.rect(surface, WHITE, (zebra_x + i, zebra_y, stripe_width, zebra_height))
    
    # Border zebra cross kuning VERTIKAL
    pygame.draw.line(surface, YELLOW, (zebra_x, zebra_y), (zebra_x, zebra_y + zebra_height), 5)
    pygame.draw.line(surface, YELLOW, (zebra_x + zebra_width, zebra_y), (zebra_x + zebra_width, zebra_y + zebra_height), 5)
    
    # Trotoar bawah
    pygame.draw.rect(surface, LIGHT_GRAY, (0, road_y + 200, WIDTH, 60))  
    
    # Rumput bawah
    pygame.draw.rect(surface, GRASS_GREEN, (0, road_y + 260, WIDTH, HEIGHT - (road_y + 260)))  

def draw_ui(surface, vehicle_light, pedestrian_light, score, safe_crossings):
    # Panel informasi
    panel_height = 120  
    panel = pygame.Surface((WIDTH, panel_height))
    panel.set_alpha(200)
    panel.fill((20, 20, 40))
    surface.blit(panel, (0, HEIGHT - panel_height))
    
    # Judul
    title = font_medium.render("Simulasi Zebra Cross - Keselamatan Pejalan Kaki", True, WHITE)  
    surface.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT - panel_height + 5)) 
    
    # Status lampu
    status_text = f"Lampu Kendaraan: {vehicle_light.state}  |  Lampu Pejalan Kaki: {pedestrian_light.state}"
    status = font_small.render(status_text, True, YELLOW if vehicle_light.state == "RED" else GREEN)  
    surface.blit(status, (30, HEIGHT - panel_height + 40)) 
    
    # Skor
    score_text = font_small.render(f"Penyeberangan Aman: {safe_crossings}", True, GREEN)  
    surface.blit(score_text, (30, HEIGHT - panel_height + 65)) 
    
    # Instruksi
    instruction = font_small.render("SPACE/ENTER: Ubah Lampu | ESC: Keluar | R: Reset", True, WHITE)
    surface.blit(instruction, (30, HEIGHT - panel_height + 90))  
    
    # Indikator SDG 11
    sdg_text = font_small.render("SDG 11: Transportasi Inklusif", True, ORANGE)  
    surface.blit(sdg_text, (WIDTH - 280, HEIGHT - panel_height + 90))  

def show_welcome_screen(surface):
    surface.fill(GREEN_BG)

    # BOX BACKGROUND UNTUK JUDUL
    box_width = 620
    box_height = 90
    box_x = WIDTH // 2 - box_width // 2
    box_y = 40

    # Buat surface transparan
    title_box = pygame.Surface((box_width, box_height), pygame.SRCALPHA)

    # Gambar rectangle dengan rounded corners
    pygame.draw.rect(
        title_box,               
        (10, 20, 15, 140),     
        (0, 0, box_width, box_height),  
        border_radius=18       
    )

    # Border tipis elegan
    pygame.draw.rect(title_box, (180, 255, 230, 180), 
                     (0, 0, box_width, box_height), 
                     width=2, border_radius=18)

    surface.blit(title_box, (box_x, box_y))

    # JUDUL 
    title = font_large.render("SIMULASI ZEBRA CROSS", True, (245, 240, 220))
    surface.blit(title, (WIDTH // 2 - title.get_width() // 2, 55))

    # SUBTITLE 
    subtitle = font_medium.render("Keselamatan Pejalan Kaki & Transportasi Inklusif", True, (180, 255, 230))
    surface.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 95))

    # INFORMASI LAIN
    info_y = 130
    infos = [
        "",
        "CARA BERMAIN:",
        "SPACE / ENTER = Ganti lampu (Merah: Mobil berhenti | Hijau: Mobil berjalan)",
        "",
        "PRIORITAS PEJALAN KAKI (SDG 11 - Transportasi Inklusif):",
        "Anak-anak: Kecepatan lambat",
        "Lansia: Kecepatan sangat lambat",
        "Difabel: Kecepatan sedang",
        "Dewasa: Kecepatan normal",
        "",
        "PERHATIAN: Pastikan TIDAK ADA pejalan kaki tertabrak!",
        "",
        "Tekan SPACE untuk Memulai Simulasi"
    ]
    
    for i, info in enumerate(infos):
        if info.startswith("CARA") or info.startswith("PRIORITAS"):
            text = font_small.render(info, True, ORANGE)
        elif info.startswith("Tekan SPACE"):
            text = font_medium.render(info, True, GREEN)
        else:
            text = font_small.render(info, True, WHITE if info else WHITE)
        surface.blit(text, (WIDTH // 2 - text.get_width() // 2, info_y + i * 35))
    
    pygame.display.flip()

def main():
    # Welcome screen
    show_welcome_screen(screen)
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                    waiting = False
    
    # Inisialisasi objek
    road_y = HEIGHT // 4 + 60
    zebra_x = WIDTH // 2 - 50
    
    # Lampu kendaraan di kiri jalan (sebelum zebra cross)
    vehicle_light = TrafficLight(zebra_x - 80, road_y + 10, is_vehicle=True)
    
    # Lampu pejalan kaki di samping zebra cross
    pedestrian_light = TrafficLight(zebra_x + 120, road_y + 170, is_vehicle=False)
    
    #Tambahkan bangunan (statis)
    buildings = [
        Building(50, 50, 80, 100, (200, 100, 100), "house"),
        Building(150, 40, 100, 110, (150, 150, 200), "building"),
        Building(270, 55, 70, 95, (200, 150, 100), "house"),
        Building(WIDTH - 250, 45, 90, 105, (180, 180, 220), "building"),
        Building(WIDTH - 140, 50, 80, 100, (210, 160, 120), "house"),
    ]
    
    # Tambahkan awan (bergerak)
    clouds = [
        Cloud(100, 40, 20),
        Cloud(300, 60, 25),
        Cloud(600, 35, 22),
        Cloud(850, 50, 18),
    ]

    vehicles = []
    pedestrians = []
    
    spawn_timer = 0
    pedestrian_spawn_timer = 0
    safe_crossings = 0
    
    running = True
    light_change_cooldown = 0
    
    while running:
        clock.tick(FPS)
        
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                if event.key == pygame.K_r:
                    vehicles.clear()
                    pedestrians.clear()
                    safe_crossings = 0
                    vehicle_light.state = "GREEN"
                    pedestrian_light.state = "RED"
                if (event.key == pygame.K_SPACE or event.key == pygame.K_RETURN) and light_change_cooldown == 0:
                    # Toggle lampu
                    if vehicle_light.state == "GREEN":
                        vehicle_light.state = "RED"
                        pedestrian_light.state = "GREEN"
                    else:
                        vehicle_light.state = "GREEN"
                        pedestrian_light.state = "RED"
                    light_change_cooldown = 30
        
        if light_change_cooldown > 0:
            light_change_cooldown -= 1
        
        # Spawn kendaraan
        spawn_timer += 1
        if spawn_timer > random.randint(80, 150):
            spawn_timer = 0
            road_y = HEIGHT // 4 + 60  # Definisikan road_y
            lane = random.choice([road_y + 20, road_y + 80, road_y + 140])  
            color = random.choice([(200, 50, 50), (50, 50, 200), (50, 200, 50), (200, 200, 50), (150, 50, 150)])
            v_type = random.choice(["car", "car", "car", "bus"])
            speed = random.uniform(2.5, 4.0) if v_type == "car" else random.uniform(1.5, 2.5)
            vehicles.append(Vehicle(-100, lane, speed, color, v_type))
        
        # Spawn pejalan kaki 
        pedestrian_spawn_timer += 1
        if pedestrian_spawn_timer > random.randint(100, 200):
            pedestrian_spawn_timer = 0
            p_type = random.choice(["child", "elderly", "disabled", "adult", "adult"])
            road_y = HEIGHT // 4 + 60
            zebra_x = WIDTH // 2 - 50  # Posisi zebra cross
            start_x = random.randint(zebra_x + 10, zebra_x + 80)  # Random di area zebra saja
            start_y = road_y + 220  # Mulai dari trotoar bawah
            target_y = HEIGHT // 4 + 40  # Target ke trotoar atas
            pedestrians.append(Pedestrian(start_x, start_y, target_y, p_type))
        
        # Update vehicles
        for vehicle in vehicles[:]:
            vehicle.update(vehicle_light.state)
            
            # Klakson jika ada pedestrian di depan saat lampu hijau
            if vehicle_light.state == "GREEN":
                for pedestrian in pedestrians:
                    if (pedestrian.crossing and 
                        abs(vehicle.x - pedestrian.x) < 100 and
                        random.random() < 0.01):  # Random klakson
                        if horn_sound:
                            horn_sound.play()
            
            if vehicle.x > WIDTH:
                vehicles.remove(vehicle)
        
        for pedestrian in pedestrians[:]:
            pedestrian.update(pedestrian_light.state)
            if pedestrian.x > WIDTH + 50:
                pedestrians.remove(pedestrian)
                if pedestrian.crossing:
                    safe_crossings += 1
        
        # Update pedestrians dan cek tabrakan
        collision_occurred = False
        for pedestrian in pedestrians[:]:
            success = pedestrian.update(pedestrian_light.state)
            
            if success:
                pedestrians.remove(pedestrian)
                safe_crossings += 1
                if safe_sound:
                    safe_sound.play()
            
            # Deteksi collision REAL - AREA ZEBRA CROSS VERTIKAL
            if pedestrian.crossing:
                road_y = HEIGHT // 4 + 60
                zebra_x = WIDTH // 2 - 50
                zebra_y_start = road_y  
                zebra_y_end = road_y + 200
                
                # Cek apakah pedestrian di area zebra cross
                if (zebra_x < pedestrian.x < zebra_x + 100 and 
                    zebra_y_start < pedestrian.y < zebra_y_end):
                    
                    for vehicle in vehicles:
                        # Cek overlap posisi dengan mobil
                        if (vehicle.x < pedestrian.x < vehicle.x + vehicle.width and
                            vehicle.y - 20 < pedestrian.y < vehicle.y + vehicle.height + 20):
                            
                            if vehicle.speed > 0.5:  # Mobil masih bergerak = TABRAKAN!
                                collision_occurred = True
                                if crash_sound:
                                    crash_sound.play()
                                
                                # Tampilkan warning
                                draw_road(screen)
                                for v in vehicles:
                                    v.draw(screen)
                                for p in pedestrians:
                                    p.draw(screen)
                                
                                warning = font_large.render("TABRAKAN!", True, RED)
                                warning_bg = pygame.Surface((warning.get_width() + 40, warning.get_height() + 20))
                                warning_bg.fill(BLACK)
                                screen.blit(warning_bg, (WIDTH // 2 - warning.get_width() // 2 - 20, HEIGHT // 2 - 40))
                                screen.blit(warning, (WIDTH // 2 - warning.get_width() // 2, HEIGHT // 2 - 30))
                                pygame.display.flip()
                                pygame.time.wait(2000)
                                
                                # Reset setelah tabrakan
                                vehicles.clear()
                                pedestrians.clear()
                                safe_crossings = 0
                                vehicle_light.state = "GREEN"
                                pedestrian_light.state = "RED"
                                break
        
        if collision_occurred:
            continue
        
        # Drawing
        draw_road(screen)

        # Draw bangunan
        for building in buildings:
            building.draw(screen)
        
        # Draw dan update awan
        for cloud in clouds:
            cloud.update()
            cloud.draw(screen)
        
        # Draw vehicles
        for vehicle in vehicles:
            vehicle.draw(screen)
        
        # Draw pedestrians
        for pedestrian in pedestrians:
            pedestrian.draw(screen)
        
        # Draw lampu lalu lintas 
        vehicle_light.draw(screen)
        pedestrian_light.draw(screen)

        # Draw UI
        draw_ui(screen, vehicle_light, pedestrian_light, 0, safe_crossings)
        
        pygame.display.flip()
    
    pygame.quit()

if __name__ == "__main__":
    main()