import pygame
import math
import random
import os
import json
import sys


def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


pygame.init()
pygame.mixer.init()

INFO = pygame.display.Info()
WIDTH, HEIGHT = INFO.current_w, INFO.current_h
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("DOTO 2")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)
font_small = pygame.font.Font(None, 24)
font_big = pygame.font.Font(None, 72)
font_title = pygame.font.Font(None, 100)

DARK_GRAY = (40, 40, 50)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (50, 150, 255)
YELLOW = (255, 255, 50)
ORANGE = (255, 165, 0)
PURPLE = (200, 50, 255)
LASER_COLOR = (255, 100, 200)
GRAY = (100, 100, 100)
ICE_COLOR = (150, 220, 255)
LIGHT_BLUE = (173, 216, 230)
DARK_RED = (139, 0, 0)
GOLD = (255, 215, 0)
BROWN = (101, 67, 33)
DARK_BROWN = (61, 43, 31)
LIGHT_GOLD = (255, 235, 150)
FROG_GREEN = (50, 200, 50)
LIGHTNING_BLUE = (100, 150, 255)
SHADOW_COLOR = (80, 0, 100)
EMBER_COLOR = (255, 100, 50)
INVOKER_COLOR = (138, 43, 226)
CYAN = (0, 255, 255)

key_bindings = {
    'move': 3,
    'skill1': pygame.K_q,
    'skill2': pygame.K_w,
    'skill3': pygame.K_e,
    'skill4': pygame.K_r,
    'skill5': pygame.K_z,
    'skill6': pygame.K_x
}

master_volume = 0.7
config_file = 'config.json'


def load_config():
    global key_bindings, master_volume
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
                if 'key_bindings' in config:
                    key_bindings.update(config['key_bindings'])
                if 'master_volume' in config:
                    master_volume = config['master_volume']
        except:
            pass


def save_config():
    config = {
        'key_bindings': key_bindings,
        'master_volume': master_volume
    }
    with open(config_file, 'w') as f:
        json.dump(config, f)


load_config()

laser_sound = None
rocket_sound = None
shiva_sound = None
blink_sound = None
rearm_sound = None
dagon_sound = None
hex_sound = None
light_sound = None
chakra_sound = None
illuminate_sound = None
storm_ult_sound = None
storm_pull_sound = None
sf_raze_sound = None
sf_ult_sound = None
refresher_sound = None
chain_sound = None
flame_guard_sound = None
sun_strike_sound = None
invoke_sound = None
chaos_meteor_sound = None
cold_snap_sound = None
deafening_blast_sound = None
tornado_sound = None
emp_sound = None

sound_files = {
    'laser': ['laser.mp3', 'laser.mp3.mpeg'],
    'rocket': ['rocket.mp3', 'rocket.mp3.mpeg'],
    'shiva': ['shiva.mp3', 'shiva.mp3.mpeg'],
    'blink': ['blink.mp3', 'blink.mp3.mpeg'],
    'rearm': ['rearm.mp3', 'rearm.mp3.mpeg'],
    'dagon': ['dagon.mp3', 'dagon.mp3.mpeg'],
    'hex': ['hex.mp3', 'hex.mp3.mpeg'],
    'light': ['light.mp3', 'light.mp3.mpeg'],
    'chakra': ['chakra.mp3', 'chakra.mp3.mpeg'],
    'illuminate': ['illuminate.mp3', 'illuminate.mp3.mpeg'],
    'storm_ult': ['storm_ult.mp3', 'storm_ult.mp3.mpeg'],
    'storm_pull': ['storm_pull.mp3', 'storm_pull.mp3.mpeg'],
    'sf_raze': ['sf_raze.mp3', 'sf_raze.mp3.mpeg'],
    'sf_ult': ['sf_ult.mp3', 'sf_ult.mp3.mpeg'],
    'refresher': ['refresher.mp3', 'refresher.mp3.mpeg'],
    'chain': ['chain.mp3', 'chain.mp3.mpeg'],
    'flame_guard': ['flame_guard.mp3', 'flame_guard.mp3.mpeg'],
    'sun_strike': ['sun_strike.mp3', 'sun_strike.mp3.mpeg'],
    'invoke': ['invoke.mp3', 'invoke.mp3.mpeg'],
    'chaos_meteor': ['chaos_meteor.mp3', 'chaos_meteor.mp3.mpeg'],
    'cold_snap': ['cold_snap.mp3', 'cold_snap.mp3.mpeg'],
    'deafening_blast': ['deafening_blast.mp3', 'deafening_blast.mp3.mpeg'],
    'tornado': ['tornado.mp3', 'tornado.mp3.mpeg'],
    'emp': ['emp.mp3', 'emp.mp3.mpeg']
}

for sound_name, filenames in sound_files.items():
    for filename in filenames:
        full_path = resource_path(filename)
        if os.path.exists(full_path):
            try:
                sound = pygame.mixer.Sound(full_path)
                sound.set_volume(master_volume)
                if sound_name == 'laser':
                    laser_sound = sound
                elif sound_name == 'rocket':
                    rocket_sound = sound
                elif sound_name == 'shiva':
                    shiva_sound = sound
                elif sound_name == 'blink':
                    blink_sound = sound
                elif sound_name == 'rearm':
                    rearm_sound = sound
                elif sound_name == 'dagon':
                    dagon_sound = sound
                elif sound_name == 'hex':
                    hex_sound = sound
                elif sound_name == 'light':
                    light_sound = sound
                elif sound_name == 'chakra':
                    chakra_sound = sound
                elif sound_name == 'illuminate':
                    illuminate_sound = sound
                elif sound_name == 'storm_ult':
                    storm_ult_sound = sound
                elif sound_name == 'storm_pull':
                    storm_pull_sound = sound
                elif sound_name == 'sf_raze':
                    sf_raze_sound = sound
                elif sound_name == 'sf_ult':
                    sf_ult_sound = sound
                elif sound_name == 'refresher':
                    refresher_sound = sound
                elif sound_name == 'chain':
                    chain_sound = sound
                elif sound_name == 'flame_guard':
                    flame_guard_sound = sound
                elif sound_name == 'sun_strike':
                    sun_strike_sound = sound
                elif sound_name == 'invoke':
                    invoke_sound = sound
                elif sound_name == 'chaos_meteor':
                    chaos_meteor_sound = sound
                elif sound_name == 'cold_snap':
                    cold_snap_sound = sound
                elif sound_name == 'deafening_blast':
                    deafening_blast_sound = sound
                elif sound_name == 'tornado':
                    tornado_sound = sound
                elif sound_name == 'emp':
                    emp_sound = sound
                break
            except:
                pass


class ClickAnimation:
    def __init__(self):
        self.active = False
        self.x = 0
        self.y = 0
        self.start_time = 0

    def start(self, x, y):
        self.active = True
        self.x = x
        self.y = y
        self.start_time = pygame.time.get_ticks()

    def draw(self, surf):
        if self.active:
            now = pygame.time.get_ticks()
            elapsed = now - self.start_time
            if elapsed > 200:
                self.active = False
                return
            progress = elapsed / 200
            radius = int(5 + progress * 15)
            for i in range(2):
                r = radius - i * 5
                if r > 0:
                    pygame.draw.circle(surf, YELLOW, (self.x, self.y), r, 1)


class Button:
    def __init__(self, x, y, width, height, text, color, hover_color, action=None):
        self.rect = pygame.Rect(x - width // 2, y - height // 2, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.action = action
        self.hovered = False

    def draw(self, surf):
        color = self.hover_color if self.hovered else self.color
        pygame.draw.rect(surf, color, self.rect)
        pygame.draw.rect(surf, GOLD, self.rect, 2)
        text_surf = font.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surf.blit(text_surf, text_rect)

    def update(self, mouse_pos):
        self.hovered = self.rect.collidepoint(mouse_pos)

    def check_click(self, mouse_pos):
        if self.hovered and self.action:
            self.action()


class Slider:
    def __init__(self, x, y, width, min_val, max_val, initial_val, text):
        self.x = x
        self.y = y
        self.width = width
        self.min_val = min_val
        self.max_val = max_val
        self.value = initial_val
        self.text = text
        self.dragging = False

    def draw(self, surf):
        text_surf = font_small.render(f"{self.text}: {int(self.value * 100)}%", True, WHITE)
        text_rect = text_surf.get_rect(midright=(self.x - 20, self.y))
        surf.blit(text_surf, text_rect)
        bar_rect = pygame.Rect(self.x, self.y - 5, self.width, 10)
        pygame.draw.rect(surf, DARK_BROWN, bar_rect)
        fill_rect = pygame.Rect(self.x, self.y - 5, self.width * self.value, 10)
        pygame.draw.rect(surf, GOLD, fill_rect)
        knob_x = self.x + self.width * self.value
        pygame.draw.circle(surf, WHITE, (int(knob_x), self.y), 10)

    def update(self, mouse_pos, mouse_pressed):
        if mouse_pressed[0]:
            if self.dragging or (mouse_pos[0] >= self.x and mouse_pos[0] <= self.x + self.width and abs(
                    mouse_pos[1] - self.y) <= 15):
                self.dragging = True
                new_value = (mouse_pos[0] - self.x) / self.width
                self.value = max(self.min_val, min(self.max_val, new_value))
                global master_volume
                master_volume = self.value
                for sound in [laser_sound, rocket_sound, shiva_sound, blink_sound, rearm_sound, dagon_sound, hex_sound,
                              light_sound, chakra_sound, illuminate_sound, storm_ult_sound, storm_pull_sound,
                              sf_raze_sound, sf_ult_sound, refresher_sound, chain_sound, flame_guard_sound,
                              sun_strike_sound, invoke_sound, chaos_meteor_sound, cold_snap_sound,
                              deafening_blast_sound, tornado_sound, emp_sound]:
                    if sound:
                        sound.set_volume(master_volume)
        else:
            self.dragging = False


class CharacterCard:
    def __init__(self, name, x, y, color, description):
        self.name = name
        self.x = x
        self.y = y
        self.radius = 50
        self.color = color
        self.description = description
        self.selected = False
        self.hovered = False
        self.click_timer = 0

    def draw(self, surf):
        shadow_offset = 5
        pygame.draw.circle(surf, BLACK, (int(self.x + shadow_offset), int(self.y + shadow_offset)), self.radius + 2)

        if self.selected:
            pygame.draw.circle(surf, GOLD, (int(self.x), int(self.y)), self.radius + 8, 4)
        if self.hovered:
            pygame.draw.circle(surf, YELLOW, (int(self.x), int(self.y)), self.radius + 5, 3)

        pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius - 5)

        first_letter = self.name[0]
        letter_surf = font_big.render(first_letter, True, BLACK)
        letter_rect = letter_surf.get_rect(center=(self.x, self.y))
        surf.blit(letter_surf, letter_rect)

        name_surf = font.render(self.name, True, GOLD)
        name_rect = name_surf.get_rect(center=(self.x, self.y + self.radius + 20))
        surf.blit(name_surf, name_rect)

        if self.hovered:
            desc_lines = self.description.split('|')
            y_offset = self.y - self.radius - 40
            for line in desc_lines:
                desc_surf = font_small.render(line.strip(), True, LIGHT_GOLD)
                desc_rect = desc_surf.get_rect(center=(self.x, y_offset))
                surf.blit(desc_surf, desc_rect)
                y_offset += 22

    def update(self, mouse_pos):
        dist = math.hypot(mouse_pos[0] - self.x, mouse_pos[1] - self.y)
        self.hovered = dist < self.radius + 10
        return self.hovered

    def check_click(self, mouse_pos):
        dist = math.hypot(mouse_pos[0] - self.x, mouse_pos[1] - self.y)
        now = pygame.time.get_ticks()
        if dist < self.radius:
            if now - self.click_timer < 500:
                return True
            self.click_timer = now
        return False


class SettingsMenu:
    def __init__(self):
        self.active = False
        self.buttons = []
        self.sliders = []
        self.waiting_for_key = None
        self.waiting_for_skill = None
        self.setup_ui()

    def setup_ui(self):
        self.sliders = [Slider(WIDTH // 2 - 150, 150, 300, 0, 1, master_volume, "Master Volume")]
        self.buttons = []
        keys_y = 250
        skill_names = ['Skill 1 (Q)', 'Skill 2 (W)', 'Skill 3 (E)', 'Skill 4 (R)', 'Skill 5 (Z)', 'Skill 6 (X)']
        skill_keys = ['skill1', 'skill2', 'skill3', 'skill4', 'skill5', 'skill6']
        for i, (name, key) in enumerate(zip(skill_names, skill_keys)):
            key_name = pygame.key.name(key_bindings[key]) if key_bindings[key] != 3 else "RMB"
            btn = Button(WIDTH // 2, keys_y + i * 50, 350, 40, f"{name}: {key_name}", DARK_BROWN, BROWN,
                         lambda k=key, n=name: self.start_key_binding(k, n))
            self.buttons.append(btn)
        move_btn = Button(WIDTH // 2, keys_y + 6 * 50, 350, 40,
                          f"Move: {'RMB' if key_bindings['move'] == 3 else pygame.key.name(key_bindings['move'])}",
                          DARK_BROWN, BROWN, lambda: self.start_key_binding('move', 'Move'))
        self.buttons.append(move_btn)
        self.buttons.append(Button(WIDTH // 2, HEIGHT - 100, 200, 50, "Back", DARK_BROWN, BROWN, self.close))

    def start_key_binding(self, key, display_name):
        self.waiting_for_key = key
        self.waiting_for_skill = display_name

    def update(self, mouse_pos, mouse_pressed):
        for slider in self.sliders:
            slider.update(mouse_pos, mouse_pressed)
        for button in self.buttons:
            button.update(mouse_pos)

    def handle_event(self, event, mouse_pos):
        if self.waiting_for_key:
            if event.type == pygame.KEYDOWN and event.key != pygame.K_ESCAPE:
                key_bindings[self.waiting_for_key] = event.key
                self.setup_ui()
                self.waiting_for_key = None
                self.waiting_for_skill = None
                save_config()
                return True
            elif event.type == pygame.MOUSEBUTTONDOWN and self.waiting_for_key == 'move':
                key_bindings['move'] = event.button
                self.setup_ui()
                self.waiting_for_key = None
                self.waiting_for_skill = None
                save_config()
                return True
            return False
        if event.type == pygame.MOUSEBUTTONDOWN:
            for button in self.buttons:
                if button.rect.collidepoint(mouse_pos) and button.action:
                    button.action()
                    return True
        return False

    def draw(self, surf):
        surf.fill(DARK_GRAY)
        title = font_big.render("SETTINGS", True, GOLD)
        surf.blit(title, (WIDTH // 2 - title.get_width() // 2, 50))
        if self.waiting_for_key:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            surf.blit(overlay, (0, 0))
            text1 = font_big.render(f"Press any key for", True, YELLOW)
            text2 = font_big.render(f"{self.waiting_for_skill}", True, GOLD)
            text3 = font_small.render("...", True, WHITE)
            surf.blit(text1, (WIDTH // 2 - text1.get_width() // 2, HEIGHT // 2 - 60))
            surf.blit(text2, (WIDTH // 2 - text2.get_width() // 2, HEIGHT // 2))
            surf.blit(text3, (WIDTH // 2 - 20, HEIGHT // 2 + 60))
        for slider in self.sliders:
            slider.draw(surf)
        for button in self.buttons:
            button.draw(surf)

    def close(self):
        save_config()
        self.active = False


class MultiplayerMenu:
    def __init__(self):
        self.active = False
        self.back_button = None
        self.setup_ui()

    def setup_ui(self):
        self.back_button = Button(WIDTH // 2, HEIGHT - 100, 200, 50, "Back", DARK_BROWN, BROWN, self.close)

    def update(self, mouse_pos, mouse_pressed):
        if self.back_button:
            self.back_button.update(mouse_pos)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and self.back_button and self.back_button.hovered:
            self.close()

    def draw(self, surf):
        surf.fill(DARK_GRAY)
        title = font_big.render("MULTIPLAYER", True, GOLD)
        surf.blit(title, (WIDTH // 2 - title.get_width() // 2, 100))
        coming_soon = font_big.render("COMING SOON", True, RED)
        surf.blit(coming_soon, (WIDTH // 2 - coming_soon.get_width() // 2, HEIGHT // 2 - 50))
        if self.back_button:
            self.back_button.draw(surf)

    def close(self):
        self.active = False


class CharacterSelectMenu:
    def __init__(self):
        self.active = False
        self.cards = []
        self.selected_character = None
        self.back_button = None
        self.setup_ui()

    def setup_ui(self):
        descriptions = {
            "Tinker": "Tech genius|Rockets, Laser, Rearm|High burst damage",
            "KOTL": "Keeper of the Light|Illuminate, Chakra|Support mage",
            "Storm": "Storm Spirit|Ball Lightning, Vortex|Mobile assassin",
            "Shadow Fiend": "Shadow Fiend|Razes, Requiem|Shadow damage",
            "Ember Spirit": "Ember Spirit|Chains, Fist, Remnants|Fire warrior",
            "Invoker": "Invoker|10 spells, Orbs|Master of elements"
        }

        colors = {
            "Tinker": BLUE,
            "KOTL": LIGHT_GOLD,
            "Storm": LIGHTNING_BLUE,
            "Shadow Fiend": SHADOW_COLOR,
            "Ember Spirit": EMBER_COLOR,
            "Invoker": INVOKER_COLOR
        }

        center_x = WIDTH // 2
        center_y = HEIGHT // 2
        radius = 250
        angle_step = 360 / 6
        names = ["Tinker", "KOTL", "Storm", "Shadow Fiend", "Ember Spirit", "Invoker"]

        for i, name in enumerate(names):
            angle = math.radians(i * angle_step - 90)
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            self.cards.append(CharacterCard(name, x, y, colors[name], descriptions[name]))

        self.back_button = Button(WIDTH // 2, HEIGHT - 80, 200, 50, "Back", DARK_BROWN, BROWN, self.close)

    def update(self, mouse_pos, mouse_pressed):
        for card in self.cards:
            card.update(mouse_pos)
            if card.check_click(mouse_pos):
                self.selected_character = card.name
        if self.back_button:
            self.back_button.update(mouse_pos)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_button and self.back_button.hovered:
                self.close()
                return None
            if self.selected_character:
                self.active = False
                return self.selected_character
        return None

    def draw(self, surf):
        surf.fill(DARK_GRAY)
        title = font_big.render("SELECT CHARACTER", True, GOLD)
        surf.blit(title, (WIDTH // 2 - title.get_width() // 2, 80))

        for card in self.cards:
            card.draw(surf)

        if self.back_button:
            self.back_button.draw(surf)
        if self.selected_character:
            select_text = font.render(f"Selected: {self.selected_character}", True, GREEN)
            surf.blit(select_text, (WIDTH // 2 - select_text.get_width() // 2, HEIGHT - 230))

        instruction = font_small.render("Double click to select", True, YELLOW)
        surf.blit(instruction, (WIDTH // 2 - instruction.get_width() // 2, HEIGHT - 180))

    def close(self):
        self.active = False



class Rocket:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 6
        self.speed = 15
        self.target = None
        self.angle = random.uniform(0, math.pi * 2)
        self.damage = 800

    def update(self, enemies, bosses):
        all_enemies = enemies + bosses
        if all_enemies:
            if not self.target or self.target not in all_enemies:
                self.target = random.choice(all_enemies)
            if self.target:
                dx = self.target.x - self.x
                dy = self.target.y - self.y
                dist = math.hypot(dx, dy)
                if dist != 0:
                    self.x += (dx / dist) * self.speed
                    self.y += (dy / dist) * self.speed
        else:
            self.x += math.cos(self.angle) * self.speed
            self.y += math.sin(self.angle) * self.speed

    def check_hit(self, enemies, bosses):
        for enemy in enemies[:]:
            if math.hypot(self.x - enemy.x, self.y - enemy.y) < self.radius + enemy.radius:
                killed = enemy.hit(damage=self.damage)
                return True, killed, enemy, False
        for boss in bosses[:]:
            if math.hypot(self.x - boss.x, self.y - boss.y) < self.radius + boss.radius:
                killed = boss.hit(damage=self.damage)
                return True, killed, boss, True
        return False, False, None, False

    def draw(self, surf):
        pygame.draw.circle(surf, RED, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, YELLOW, (int(self.x), int(self.y)), self.radius - 2)


class Tinker:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT - 150
        self.radius = 22
        self.target_x = self.x
        self.target_y = self.y
        self.speed = 5
        self.max_hp = 100
        self.hp = 100
        self.angle = 0
        self.blink_range = 600
        self.shield_active = False
        self.shield_hp = 0
        self.shield_max_hp = 20
        self.shield_start_time = 0
        self.shield_duration = 15000
        self.skill1_cooldown = 0
        self.skill2_cooldown = 0
        self.skill3_cooldown = 0
        self.skill4_cooldown = 0
        self.skill5_cooldown = 0
        self.skill6_cooldown = 0
        self.skill1_max_cd = 4000
        self.skill2_max_cd = 2000
        self.skill3_max_cd = 8000
        self.skill4_max_cd = 0
        self.skill5_max_cd = 6000
        self.skill6_max_cd = 10000
        self.laser_visible = False
        self.laser_start_time = 0
        self.laser_bounces = []
        self.shiva_active = False
        self.shiva_start_time = 0
        self.shiva_particles = []
        self.blink_active = False
        self.blink_start_time = 0
        self.blink_particles = []
        self.rearming = False
        self.rearm_start_time = 0

    def update(self, mouse_pos, enemies=None, bosses=None):
        mx, my = mouse_pos
        dx = mx - self.x
        dy = my - self.y
        self.angle = math.atan2(dy, dx)
        if not self.rearming:
            move_dx = self.target_x - self.x
            move_dy = self.target_y - self.y
            dist = math.hypot(move_dx, move_dy)
            if dist > self.speed:
                self.x += (move_dx / dist) * self.speed
                self.y += (move_dy / dist) * self.speed
            else:
                self.x = self.target_x
                self.y = self.target_y
            self.x = max(self.radius, min(WIDTH - self.radius, self.x))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y))
        now = pygame.time.get_ticks()
        if self.shield_active:
            if now - self.shield_start_time >= self.shield_duration:
                self.shield_active = False
        if self.skill1_cooldown > 0 and now >= self.skill1_cooldown:
            self.skill1_cooldown = 0
        if self.skill2_cooldown > 0 and now >= self.skill2_cooldown:
            self.skill2_cooldown = 0
        if self.skill3_cooldown > 0 and now >= self.skill3_cooldown:
            self.skill3_cooldown = 0
        if self.skill5_cooldown > 0 and now >= self.skill5_cooldown:
            self.skill5_cooldown = 0
        if self.skill6_cooldown > 0 and now >= self.skill6_cooldown:
            self.skill6_cooldown = 0
        if self.laser_visible and now - self.laser_start_time > 100:
            self.laser_visible = False
        if self.blink_active:
            elapsed = now - self.blink_start_time
            if elapsed >= 400:
                self.blink_active = False
                self.blink_particles = []
            else:
                if len(self.blink_particles) < 80:
                    for _ in range(10):
                        angle = random.uniform(0, math.pi * 2)
                        speed = random.uniform(3, 10)
                        self.blink_particles.append(
                            {'x': self.x, 'y': self.y, 'dx': math.cos(angle) * speed, 'dy': math.sin(angle) * speed,
                             'life': random.randint(15, 40), 'size': random.randint(2, 6)})
                for p in self.blink_particles[:]:
                    p['x'] += p['dx']
                    p['y'] += p['dy']
                    p['life'] -= 1
                    if p['life'] <= 0:
                        self.blink_particles.remove(p)
        if self.shiva_active:
            elapsed = now - self.shiva_start_time
            if elapsed >= 400:
                self.shiva_active = False
                self.shiva_particles = []
            else:
                if len(self.shiva_particles) < 80:
                    for _ in range(10):
                        angle = random.uniform(0, math.pi * 2)
                        speed = random.uniform(3, 10)
                        self.shiva_particles.append(
                            {'x': self.x, 'y': self.y, 'dx': math.cos(angle) * speed, 'dy': math.sin(angle) * speed,
                             'life': random.randint(15, 40), 'size': random.randint(2, 6)})
                for p in self.shiva_particles[:]:
                    p['x'] += p['dx']
                    p['y'] += p['dy']
                    p['life'] -= 1
                    if p['life'] <= 0:
                        self.shiva_particles.remove(p)
        if self.rearming:
            elapsed = now - self.rearm_start_time
            if elapsed >= 800:
                self.rearming = False
                self.skill1_cooldown = 0
                self.skill2_cooldown = 0
                self.skill3_cooldown = 0
                self.skill5_cooldown = 0
                self.skill6_cooldown = 0

    def move_to(self, pos):
        self.target_x, self.target_y = pos

    def take_damage(self, damage):
        if self.shield_active and self.shield_hp > 0:
            absorbed = min(self.shield_hp, damage)
            self.shield_hp -= absorbed
            if self.shield_hp <= 0:
                self.shield_active = False
                self.auto_blink()
            return False
        self.hp -= damage
        if self.hp <= 0:
            return True
        return False

    def auto_blink(self):
        blink_distance = 300
        angle = self.angle
        new_x = self.x + math.cos(angle) * blink_distance
        new_y = self.y + math.sin(angle) * blink_distance
        new_x = max(self.radius, min(WIDTH - self.radius, new_x))
        new_y = max(self.radius, min(HEIGHT - self.radius, new_y))
        self.x = new_x
        self.y = new_y
        self.target_x = new_x
        self.target_y = new_y
        self.blink_active = True
        self.blink_start_time = pygame.time.get_ticks()
        self.blink_particles = []
        if blink_sound:
            blink_sound.play()

    def cast_skill1(self):
        now = pygame.time.get_ticks()
        if self.skill1_cooldown == 0 and not self.rearming:
            self.skill1_cooldown = now + self.skill1_max_cd
            rockets = []
            for _ in range(3):
                rockets.append(Rocket(self.x, self.y))
            if rocket_sound:
                rocket_sound.play()
            return rockets
        return None

    def cast_skill2(self, enemies, bosses):
        now = pygame.time.get_ticks()
        if self.skill2_cooldown == 0 and not self.rearming and (enemies or bosses):
            self.skill2_cooldown = now + self.skill2_max_cd
            all_enemies = enemies + bosses
            start_x, start_y = self.x, self.y
            self.laser_bounces = []
            current_x, current_y = start_x, start_y
            remaining_bounces = 3
            available_targets = all_enemies.copy()
            while remaining_bounces > 0 and available_targets:
                nearest = min(available_targets, key=lambda e: math.hypot(e.x - current_x, e.y - current_y))
                dist_to_nearest = math.hypot(nearest.x - current_x, nearest.y - current_y)
                if dist_to_nearest < 400:
                    self.laser_bounces.append((current_x, current_y, nearest.x, nearest.y))
                    current_x, current_y = nearest.x, nearest.y
                    killed = nearest.hit(damage=500)
                    if killed:
                        if nearest in enemies:
                            enemies.remove(nearest)
                        elif nearest in bosses:
                            bosses.remove(nearest)
                        available_targets.remove(nearest)
                    else:
                        available_targets.remove(nearest)
                    remaining_bounces -= 1
                else:
                    break
            self.laser_visible = True
            self.laser_start_time = now
            if laser_sound:
                laser_sound.play()
            return len(self.laser_bounces)
        return 0

    def cast_skill3(self):
        now = pygame.time.get_ticks()
        if self.skill3_cooldown == 0 and not self.rearming:
            self.skill3_cooldown = now + self.skill3_max_cd
            self.shield_active = True
            self.shield_hp = self.shield_max_hp
            self.shield_start_time = now
            return True
        return None

    def cast_skill4(self):
        if not self.rearming:
            self.rearming = True
            self.rearm_start_time = pygame.time.get_ticks()
            if rearm_sound:
                rearm_sound.play()
            return True
        return False

    def cast_skill5(self, mouse_pos, enemies, bosses):
        now = pygame.time.get_ticks()
        if self.skill5_cooldown == 0 and not self.rearming:
            mx, my = mouse_pos
            mx = max(self.radius, min(WIDTH - self.radius, mx))
            my = max(self.radius, min(HEIGHT - self.radius, my))
            dist = math.hypot(mx - self.x, my - self.y)
            if dist <= self.blink_range:
                self.x = mx
                self.y = my
                self.target_x = mx
                self.target_y = my
                self.skill5_cooldown = now + self.skill5_max_cd
                self.blink_active = True
                self.blink_start_time = now
                self.blink_particles = []
                if blink_sound:
                    blink_sound.play()
                for enemy in enemies[:]:
                    dist_to_enemy = math.hypot(enemy.x - self.x, enemy.y - self.y)
                    if dist_to_enemy < 350:
                        enemy.hit(damage=800)
                        enemy.slowed = True
                        enemy.slow_timer = now + 2000
                        if enemy.hp <= 0:
                            enemies.remove(enemy)
                for boss in bosses[:]:
                    dist_to_boss = math.hypot(boss.x - self.x, boss.y - self.y)
                    if dist_to_boss < 350:
                        boss.hit(damage=800)
                        boss.slowed = True
                        boss.slow_timer = now + 2000
                        if boss.hp <= 0:
                            bosses.remove(boss)
                return True
        return False

    def cast_skill6(self, enemies, bosses):
        now = pygame.time.get_ticks()
        if self.skill6_cooldown == 0 and not self.rearming:
            self.skill6_cooldown = now + self.skill6_max_cd
            self.shiva_active = True
            self.shiva_start_time = now
            self.shiva_particles = []
            if shiva_sound:
                shiva_sound.play()
            hit_count = 0
            for enemy in enemies[:]:
                dist = math.hypot(enemy.x - self.x, enemy.y - self.y)
                if dist < 250:
                    killed = enemy.hit(damage=450)
                    enemy.slowed = True
                    enemy.slow_timer = now + 3000
                    if killed:
                        enemies.remove(enemy)
                    hit_count += 1
            for boss in bosses[:]:
                dist = math.hypot(boss.x - self.x, boss.y - self.y)
                if dist < 250:
                    killed = boss.hit(damage=450)
                    boss.slowed = True
                    boss.slow_timer = now + 3000
                    if killed:
                        bosses.remove(boss)
                    hit_count += 1
            return hit_count
        return 0

    def draw(self, surf):
        bar_width = 200
        bar_height = 12
        hp_width = bar_width * (self.hp / self.max_hp)
        pygame.draw.rect(surf, RED, (self.x - bar_width // 2, self.y - self.radius - 15, bar_width, bar_height))
        pygame.draw.rect(surf, GREEN, (self.x - bar_width // 2, self.y - self.radius - 15, hp_width, bar_height))
        if self.shield_active:
            shield_percent = self.shield_hp / self.shield_max_hp
            shield_width = bar_width * shield_percent
            pygame.draw.rect(surf, LIGHT_BLUE, (self.x - bar_width // 2, self.y - self.radius - 28, shield_width, 8))
            pygame.draw.rect(surf, BLUE, (self.x - bar_width // 2, self.y - self.radius - 28, bar_width, 8), 1)
            shield_text = font_small.render(f"{int(self.shield_hp)}", True, LIGHT_BLUE)
            surf.blit(shield_text, (self.x - 15, self.y - self.radius - 38))
        body_points = []
        for angle_offset in range(0, 360, 45):
            rad = math.radians(angle_offset + math.degrees(self.angle))
            x = self.x + math.cos(rad) * self.radius
            y = self.y + math.sin(rad) * self.radius
            body_points.append((x, y))
        pygame.draw.polygon(surf, BLUE, body_points)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius - 4)
        eye_angle = self.angle
        eye_x = self.x + math.cos(eye_angle) * 12
        eye_y = self.y + math.sin(eye_angle) * 8
        pygame.draw.circle(surf, WHITE, (int(eye_x), int(eye_y)), 6)
        pygame.draw.circle(surf, BLACK, (int(eye_x), int(eye_y)), 3)
        second_eye_x = self.x + math.cos(eye_angle + 0.3) * 12
        second_eye_y = self.y + math.sin(eye_angle + 0.3) * 8
        pygame.draw.circle(surf, WHITE, (int(second_eye_x), int(second_eye_y)), 6)
        pygame.draw.circle(surf, BLACK, (int(second_eye_x), int(second_eye_y)), 3)
        pygame.draw.rect(surf, ORANGE, (self.x - 14, self.y - 22, 28, 12))
        if self.laser_visible and self.laser_bounces:
            for bounce in self.laser_bounces:
                pygame.draw.line(surf, LASER_COLOR, (bounce[0], bounce[1]), (bounce[2], bounce[3]), 5)
                pygame.draw.circle(surf, LASER_COLOR, (int(bounce[2]), int(bounce[3])), 20, 4)
        if self.blink_active:
            for i in range(2):
                radius = 100 + i * 20
                pygame.draw.circle(surf, ORANGE, (int(self.x), int(self.y)), radius, 3)
                pygame.draw.circle(surf, RED, (int(self.x), int(self.y)), radius + 10, 2)
            for p in self.blink_particles:
                pygame.draw.circle(surf, (255, 100, 0), (int(p['x']), int(p['y'])), p['size'])
        if self.shiva_active:
            for i in range(2):
                radius = 150 + i * 20
                pygame.draw.circle(surf, LIGHT_BLUE, (int(self.x), int(self.y)), radius, 2)
            for p in self.shiva_particles:
                pygame.draw.circle(surf, (100, 200, 255), (int(p['x']), int(p['y'])), p['size'])
        if self.rearming:
            remaining = max(0, 800 - (pygame.time.get_ticks() - self.rearm_start_time)) / 1000
            text = font_big.render(f"{remaining:.1f}", True, YELLOW)
            surf.blit(text, (self.x - 30, self.y - 70))



class Shadowraze:
    def __init__(self, x, y, direction, distance, raze_type):
        self.x = x
        self.y = y
        self.radius = 150
        self.direction = direction
        self.distance = distance
        self.active = True
        self.damage = 2000
        self.raze_type = raze_type
        self.start_time = pygame.time.get_ticks()
        self.duration = 300
        self.circle_x = x + direction[0] * distance
        self.circle_y = y + direction[1] * distance
        self.particles = []
        for _ in range(80):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(1, 8)
            self.particles.append(
                {'x': self.circle_x, 'y': self.circle_y, 'dx': math.cos(angle) * speed, 'dy': math.sin(angle) * speed,
                 'life': random.randint(10, 30), 'size': random.randint(2, 6)})

    def check_hit(self, enemies, bosses):
        hit_count = 0
        for enemy in enemies[:]:
            dist = math.hypot(enemy.x - self.circle_x, enemy.y - self.circle_y)
            if dist < self.radius + enemy.radius:
                killed = enemy.hit(damage=self.damage)
                hit_count += 1
                if killed and enemy in enemies:
                    enemies.remove(enemy)
        for boss in bosses[:]:
            dist = math.hypot(boss.x - self.circle_x, boss.y - self.circle_y)
            if dist < self.radius + boss.radius:
                killed = boss.hit(damage=self.damage)
                hit_count += 1
                if killed and boss in bosses:
                    bosses.remove(boss)
        return hit_count

    def draw(self, surf):
        now = pygame.time.get_ticks()
        elapsed = now - self.start_time
        progress = min(1.0, elapsed / self.duration)
        if self.raze_type == 1:
            color = (180, 50, 220)
            inner_color = (220, 100, 255)
        elif self.raze_type == 2:
            color = (200, 70, 240)
            inner_color = (240, 120, 255)
        else:
            color = (220, 90, 255)
            inner_color = (255, 150, 255)
        radius = int(self.radius * (1 - progress * 0.3))
        if radius > 0:
            for i in range(3):
                glow_radius = radius + i * 8
                if glow_radius > 0:
                    pygame.draw.circle(surf, (color[0] // (i + 1), color[1] // (i + 1), color[2] // (i + 1)),
                                       (int(self.circle_x), int(self.circle_y)), glow_radius, 2)
            pygame.draw.circle(surf, color, (int(self.circle_x), int(self.circle_y)), radius, 4)
            pygame.draw.circle(surf, inner_color, (int(self.circle_x), int(self.circle_y)), radius - 10, 2)
            inner_r = max(5, radius - 30)
            pygame.draw.circle(surf, YELLOW, (int(self.circle_x), int(self.circle_y)), inner_r)
            pygame.draw.circle(surf, WHITE, (int(self.circle_x), int(self.circle_y)), inner_r - 5)
            raze_text = f"Raze {self.raze_type}"
            surf.blit(font_small.render(raze_text, True, WHITE), (self.circle_x - 30, self.circle_y - self.radius - 10))
        for p in self.particles[:]:
            p['x'] += p['dx']
            p['y'] += p['dy']
            p['life'] -= 1
            if p['life'] <= 0:
                self.particles.remove(p)
            else:
                life_alpha = p['life'] / 30
                size = int(p['size'] * life_alpha)
                if size > 0:
                    pygame.draw.circle(surf, (200, 50, 255), (int(p['x']), int(p['y'])), size)


class RequiemSoul:
    def __init__(self, x, y, direction, angle):
        self.x = x
        self.y = y
        self.direction = direction
        self.speed = 12
        self.radius = 18
        self.active = True
        self.damage = 8000
        self.returning = False
        self.owner_x = x
        self.owner_y = y
        self.has_hit = False
        self.angle = angle
        self.start_time = pygame.time.get_ticks()
        self.trail = []

    def update(self, owner_x, owner_y):
        self.trail.append((self.x, self.y))
        if len(self.trail) > 10:
            self.trail.pop(0)
        if not self.returning:
            self.x += self.direction[0] * self.speed
            self.y += self.direction[1] * self.speed
            dist_from_owner = math.hypot(self.x - owner_x, self.y - owner_y)
            if dist_from_owner > 800:
                self.returning = True
        else:
            dx = owner_x - self.x
            dy = owner_y - self.y
            dist = math.hypot(dx, dy)
            if dist != 0:
                self.x += (dx / dist) * self.speed
                self.y += (dy / dist) * self.speed
                if dist < 50:
                    self.active = False
        if self.x < -100 or self.x > WIDTH + 100 or self.y < -100 or self.y > HEIGHT + 100:
            self.active = False

    def check_hit(self, enemies, bosses):
        if self.has_hit:
            return False
        for enemy in enemies[:]:
            if math.hypot(self.x - enemy.x, self.y - enemy.y) < self.radius + enemy.radius:
                killed = enemy.hit(damage=self.damage)
                self.has_hit = True
                if killed and enemy in enemies:
                    enemies.remove(enemy)
                return True
        for boss in bosses[:]:
            if math.hypot(self.x - boss.x, self.y - boss.y) < self.radius + boss.radius:
                killed = boss.hit(damage=self.damage)
                self.has_hit = True
                if killed and boss in bosses:
                    bosses.remove(boss)
                return True
        return False

    def draw(self, surf):
        now = pygame.time.get_ticks()
        pulse = (now % 300) / 300
        pulse_radius = self.radius + int(pulse * 5)
        for i, pos in enumerate(self.trail):
            alpha = i / len(self.trail)
            trail_radius = int(self.radius * alpha)
            if trail_radius > 0:
                pygame.draw.circle(surf, (150, 50, 200), (int(pos[0]), int(pos[1])), trail_radius)
        if self.returning:
            color = (180, 50, 220)
            pygame.draw.circle(surf, color, (int(self.x), int(self.y)), pulse_radius)
            pygame.draw.circle(surf, PURPLE, (int(self.x), int(self.y)), self.radius - 3)
            pygame.draw.circle(surf, YELLOW, (int(self.x), int(self.y)), self.radius - 6)
        else:
            color = (220, 100, 255)
            pygame.draw.circle(surf, color, (int(self.x), int(self.y)), pulse_radius)
            pygame.draw.circle(surf, (150, 50, 200), (int(self.x), int(self.y)), self.radius - 3)
            pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius - 8)
        for i in range(2):
            glow_radius = pulse_radius + i * 5
            pygame.draw.circle(surf, (100, 0, 150), (int(self.x), int(self.y)), glow_radius, 2)


class ShadowFiend:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT - 150
        self.radius = 25
        self.target_x = self.x
        self.target_y = self.y
        self.speed = 5
        self.max_hp = 100
        self.hp = 100
        self.angle = 0
        self.razes = []
        self.requiem_souls = []
        self.requiem_charging = False
        self.requiem_start_time = 0
        self.requiem_particles = []
        self.q_cooldown = 0
        self.w_cooldown = 0
        self.e_cooldown = 0
        self.r_cooldown = 0
        self.z_cooldown = 0
        self.x_cooldown = 0
        self.q_max_cd = 4000
        self.w_max_cd = 4000
        self.e_max_cd = 4000
        self.r_max_cd = 60000
        self.z_max_cd = 8000
        self.x_max_cd = 20000

    def update(self, mouse_pos, enemies, bosses):
        mx, my = mouse_pos
        dx = mx - self.x
        dy = my - self.y
        self.angle = math.atan2(dy, dx)
        move_dx = self.target_x - self.x
        move_dy = self.target_y - self.y
        dist = math.hypot(move_dx, move_dy)
        if dist > self.speed:
            self.x += (move_dx / dist) * self.speed
            self.y += (move_dy / dist) * self.speed
        else:
            self.x = self.target_x
            self.y = self.target_y
        self.x = max(self.radius, min(WIDTH - self.radius, self.x))
        self.y = max(self.radius, min(HEIGHT - self.radius, self.y))
        now = pygame.time.get_ticks()
        if self.requiem_charging and now - self.requiem_start_time >= 2000:
            self.requiem_charging = False
            for _ in range(100):
                angle_p = random.uniform(0, math.pi * 2)
                speed = random.uniform(2, 15)
                self.requiem_particles.append(
                    {'x': self.x, 'y': self.y, 'dx': math.cos(angle_p) * speed, 'dy': math.sin(angle_p) * speed,
                     'life': random.randint(30, 60), 'size': random.randint(3, 10)})
            for angle in range(0, 360, 12):
                rad = math.radians(angle)
                direction = (math.cos(rad), math.sin(rad))
                self.requiem_souls.append(RequiemSoul(self.x, self.y, direction, angle))
        for p in self.requiem_particles[:]:
            p['x'] += p['dx']
            p['y'] += p['dy']
            p['life'] -= 1
            if p['life'] <= 0:
                self.requiem_particles.remove(p)
        for raze in self.razes[:]:
            raze.check_hit(enemies, bosses)
            self.razes.remove(raze)
        for soul in self.requiem_souls[:]:
            soul.update(self.x, self.y)
            soul.check_hit(enemies, bosses)
            if not soul.active:
                if soul in self.requiem_souls:
                    self.requiem_souls.remove(soul)
        if self.q_cooldown > 0 and now >= self.q_cooldown:
            self.q_cooldown = 0
        if self.w_cooldown > 0 and now >= self.w_cooldown:
            self.w_cooldown = 0
        if self.e_cooldown > 0 and now >= self.e_cooldown:
            self.e_cooldown = 0
        if self.r_cooldown > 0 and now >= self.r_cooldown:
            self.r_cooldown = 0
        if self.z_cooldown > 0 and now >= self.z_cooldown:
            self.z_cooldown = 0
        if self.x_cooldown > 0 and now >= self.x_cooldown:
            self.x_cooldown = 0

    def move_to(self, pos):
        self.target_x, self.target_y = pos

    def take_damage(self, damage):
        self.hp -= damage
        return self.hp <= 0

    def cast_skill1(self, raze_type):
        now = pygame.time.get_ticks()
        if self.q_cooldown == 0:
            self.q_cooldown = now + self.q_max_cd
            distance = 200 if raze_type == 1 else (450 if raze_type == 2 else 700)
            direction = (math.cos(self.angle), math.sin(self.angle))
            self.razes.append(Shadowraze(self.x, self.y, direction, distance, raze_type))
            if sf_raze_sound:
                sf_raze_sound.play()
            return True
        return False

    def cast_skill2(self, raze_type):
        now = pygame.time.get_ticks()
        if self.w_cooldown == 0:
            self.w_cooldown = now + self.w_max_cd
            distance = 200 if raze_type == 1 else (450 if raze_type == 2 else 700)
            direction = (math.cos(self.angle), math.sin(self.angle))
            self.razes.append(Shadowraze(self.x, self.y, direction, distance, raze_type))
            if sf_raze_sound:
                sf_raze_sound.play()
            return True
        return False

    def cast_skill3(self, raze_type):
        now = pygame.time.get_ticks()
        if self.e_cooldown == 0:
            self.e_cooldown = now + self.e_max_cd
            distance = 200 if raze_type == 1 else (450 if raze_type == 2 else 700)
            direction = (math.cos(self.angle), math.sin(self.angle))
            self.razes.append(Shadowraze(self.x, self.y, direction, distance, raze_type))
            if sf_raze_sound:
                sf_raze_sound.play()
            return True
        return False

    def cast_skill4_requiem(self):
        now = pygame.time.get_ticks()
        if self.r_cooldown == 0 and not self.requiem_charging:
            self.r_cooldown = now + self.r_max_cd
            self.requiem_charging = True
            self.requiem_start_time = now
            if sf_ult_sound:
                sf_ult_sound.play()
            return True
        return False

    def cast_skill5_blink(self, mouse_pos):
        now = pygame.time.get_ticks()
        if self.z_cooldown == 0:
            mx, my = mouse_pos
            mx = max(self.radius, min(WIDTH - self.radius, mx))
            my = max(self.radius, min(HEIGHT - self.radius, my))
            dist = math.hypot(mx - self.x, my - self.y)
            if dist <= 600:
                self.x = mx
                self.y = my
                self.target_x = mx
                self.target_y = my
                self.z_cooldown = now + self.z_max_cd
                if blink_sound:
                    blink_sound.play()
                return True
        return False

    def cast_skill6_refresher(self):
        now = pygame.time.get_ticks()
        if self.x_cooldown == 0:
            self.x_cooldown = now + self.x_max_cd
            self.q_cooldown = 0
            self.w_cooldown = 0
            self.e_cooldown = 0
            self.r_cooldown = 0
            self.z_cooldown = 0
            if refresher_sound:
                refresher_sound.play()
            return True
        return False

    def draw(self, surf):
        bar_width = 200
        bar_height = 12
        hp_width = bar_width * (self.hp / self.max_hp)
        pygame.draw.rect(surf, RED, (self.x - bar_width // 2, self.y - self.radius - 15, bar_width, bar_height))
        pygame.draw.rect(surf, GREEN, (self.x - bar_width // 2, self.y - self.radius - 15, hp_width, bar_height))
        if self.requiem_charging:
            charge_progress = min(1.0, (pygame.time.get_ticks() - self.requiem_start_time) / 2000)
            charge_width = bar_width * charge_progress
            pygame.draw.rect(surf, PURPLE, (self.x - bar_width // 2, self.y - self.radius - 28, charge_width, 8))
            text = font_small.render(f"Requiem charging...", True, PURPLE)
            surf.blit(text, (self.x - 60, self.y - self.radius - 45))
        for p in self.requiem_particles:
            pygame.draw.circle(surf, PURPLE, (int(p['x']), int(p['y'])), p['size'])
        body_points = []
        for angle_offset in range(0, 360, 45):
            rad = math.radians(angle_offset + math.degrees(self.angle))
            x = self.x + math.cos(rad) * self.radius
            y = self.y + math.sin(rad) * self.radius
            body_points.append((x, y))
        pygame.draw.polygon(surf, SHADOW_COLOR, body_points)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius - 4)
        eye_angle = self.angle
        eye_x = self.x + math.cos(eye_angle) * 14
        eye_y = self.y + math.sin(eye_angle) * 10
        pygame.draw.circle(surf, RED, (int(eye_x), int(eye_y)), 6)
        pygame.draw.circle(surf, BLACK, (int(eye_x), int(eye_y)), 3)
        second_eye_x = self.x + math.cos(eye_angle + 0.3) * 14
        second_eye_y = self.y + math.sin(eye_angle + 0.3) * 10
        pygame.draw.circle(surf, RED, (int(second_eye_x), int(second_eye_y)), 6)
        pygame.draw.circle(surf, BLACK, (int(second_eye_x), int(second_eye_y)), 3)
        for raze in self.razes:
            raze.draw(surf)
        for soul in self.requiem_souls:
            soul.draw(surf)



class StaticRemnant:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 35
        self.active = True
        self.damage = 2000
        self.start_time = pygame.time.get_ticks()
        self.duration = 12000

    def update(self, enemies):
        now = pygame.time.get_ticks()
        if now - self.start_time > self.duration:
            self.active = False
            return
        for enemy in enemies[:]:
            dist = math.hypot(enemy.x - self.x, enemy.y - self.y)
            if dist < self.radius + enemy.radius:
                enemy.hit(damage=self.damage)
                if enemy.hp <= 0:
                    enemies.remove(enemy)
                self.active = False
                return

    def draw(self, surf):
        now = pygame.time.get_ticks()
        pulse = (now % 500) / 500
        radius = self.radius + int(pulse * 10)
        pygame.draw.circle(surf, LIGHTNING_BLUE, (int(self.x), int(self.y)), radius, 3)
        pygame.draw.circle(surf, YELLOW, (int(self.x), int(self.y)), 12)
        text = font_small.render("Remnant", True, WHITE)
        surf.blit(text, (self.x - 35, self.y - self.radius - 10))


class ElectricVortex:
    def __init__(self, x, y, enemies):
        self.x = x
        self.y = y
        self.radius = 150
        self.enemies = [e for e in enemies if math.hypot(e.x - x, e.y - y) < self.radius]
        self.active = True
        self.start_time = pygame.time.get_ticks()
        self.duration = 1500
        self.pull_strength = 12

    def update(self):
        now = pygame.time.get_ticks()
        if now - self.start_time > self.duration:
            self.active = False
            return
        for enemy in self.enemies[:]:
            if not enemy or enemy not in self.enemies:
                continue
            dx = self.x - enemy.x
            dy = self.y - enemy.y
            dist = math.hypot(dx, dy)
            if dist != 0 and dist > 5:
                enemy.x += (dx / dist) * self.pull_strength
                enemy.y += (dy / dist) * self.pull_strength

    def draw(self, surf):
        if self.active:
            for i in range(3):
                radius = 25 + i * 10
                pygame.draw.circle(surf, LIGHTNING_BLUE, (int(self.x), int(self.y)), radius, 2)


class OverloadCharge:
    def __init__(self, x, y, target, all_enemies):
        self.x = x
        self.y = y
        self.target = target
        self.all_enemies = all_enemies
        self.speed = 20
        self.radius = 12
        self.active = True
        self.damage = 1200

    def update(self):
        if not self.active:
            return
        if self.target and self.target in self.all_enemies:
            dx = self.target.x - self.x
            dy = self.target.y - self.y
            dist = math.hypot(dx, dy)
            if dist != 0:
                self.x += (dx / dist) * self.speed
                self.y += (dy / dist) * self.speed
                if dist < self.radius + self.target.radius:
                    self.target.hit(damage=self.damage)
                    for enemy in self.all_enemies[:]:
                        if enemy != self.target:
                            dist_to_enemy = math.hypot(enemy.x - self.target.x, enemy.y - self.target.y)
                            if dist_to_enemy < 150:
                                enemy.hit(damage=self.damage // 2)
                    self.active = False
        else:
            self.active = False

    def draw(self, surf):
        pygame.draw.circle(surf, YELLOW, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, LIGHTNING_BLUE, (int(self.x), int(self.y)), self.radius - 2)


class BallLightning:
    def __init__(self, x, y, owner):
        self.x = x
        self.y = y
        self.owner = owner
        self.active = True
        self.damage = 500
        self.start_time = pygame.time.get_ticks()
        self.duration = 8000
        self.last_remnant_x = x
        self.last_remnant_y = y
        self.remnant_distance = 80
        self.radius = 30

    def update(self, mouse_pos, enemies, bosses):
        now = pygame.time.get_ticks()
        if now - self.start_time > self.duration:
            self.active = False
            if storm_ult_sound:
                storm_ult_sound.stop()
            return
        mx, my = mouse_pos
        dx = mx - self.x
        dy = my - self.y
        dist = math.hypot(dx, dy)
        if dist != 0:
            self.x += (dx / dist) * 20
            self.y += (dy / dist) * 20
        self.x = max(self.radius, min(WIDTH - self.radius, self.x))
        self.y = max(self.radius, min(HEIGHT - self.radius, self.y))
        all_enemies = enemies + bosses
        for enemy in all_enemies[:]:
            enemy_dist = math.hypot(enemy.x - self.x, enemy.y - self.y)
            if enemy_dist < self.radius + enemy.radius:
                enemy.hit(damage=self.damage)
                if enemy.hp <= 0:
                    if enemy in enemies:
                        enemies.remove(enemy)
                    elif enemy in bosses:
                        bosses.remove(enemy)
        travel_dist = math.hypot(self.x - self.last_remnant_x, self.y - self.last_remnant_y)
        if travel_dist > self.remnant_distance:
            self.last_remnant_x = self.x
            self.last_remnant_y = self.y
            self.owner.remnants.append(StaticRemnant(self.x, self.y))

    def draw(self, surf):
        now = pygame.time.get_ticks()
        remaining = max(0, self.duration - (now - self.start_time)) / 1000
        for i in range(3):
            radius = self.radius - i * 8
            pygame.draw.circle(surf, (100, 150, 255), (int(self.x), int(self.y)), radius, 3)
        pygame.draw.circle(surf, YELLOW, (int(self.x), int(self.y)), 20)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), 12)
        text = font_small.render(f"BALL LIGHTNING {remaining:.1f}s", True, GOLD)
        surf.blit(text, (self.x - 70, self.y - self.radius - 10))


class StormSpirit:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT - 150
        self.radius = 25
        self.target_x = self.x
        self.target_y = self.y
        self.speed = 6
        self.max_hp = 100
        self.hp = 100
        self.angle = 0
        self.ball_lightning_active = False
        self.ball_lightning_obj = None
        self.ball_lightning_cd = 0
        self.remnants = []
        self.vortices = []
        self.overloads = []
        self.overload_ready = False
        self.skill1_cooldown = 0
        self.skill2_cooldown = 0
        self.skill3_cooldown = 0
        self.skill4_cooldown = 0
        self.skill5_cooldown = 0
        self.skill6_cooldown = 0
        self.skill1_max_cd = 4000
        self.skill2_max_cd = 6000
        self.skill3_max_cd = 2000
        self.skill4_max_cd = 10000
        self.skill5_max_cd = 20000
        self.skill6_max_cd = 15000

    def update(self, mouse_pos, enemies, bosses=None):
        if bosses is None:
            bosses = []
        mx, my = mouse_pos
        now = pygame.time.get_ticks()
        if self.ball_lightning_cd > 0 and now >= self.ball_lightning_cd:
            self.ball_lightning_cd = 0
        if self.ball_lightning_active and self.ball_lightning_obj:
            self.ball_lightning_obj.update(mouse_pos, enemies, bosses)
            if not self.ball_lightning_obj.active:
                self.ball_lightning_active = False
                self.ball_lightning_obj = None
                self.ball_lightning_cd = now + self.skill4_max_cd
                self.skill4_cooldown = self.ball_lightning_cd
                if storm_ult_sound:
                    storm_ult_sound.stop()
            else:
                self.x = self.ball_lightning_obj.x
                self.y = self.ball_lightning_obj.y
                self.target_x = self.x
                self.target_y = self.y
        if not self.ball_lightning_active:
            dx = mx - self.x
            dy = my - self.y
            self.angle = math.atan2(dy, dx)
            move_dx = self.target_x - self.x
            move_dy = self.target_y - self.y
            dist = math.hypot(move_dx, move_dy)
            if dist > self.speed:
                self.x += (move_dx / dist) * self.speed
                self.y += (move_dy / dist) * self.speed
            else:
                self.x = self.target_x
                self.y = self.target_y
            self.x = max(self.radius, min(WIDTH - self.radius, self.x))
            self.y = max(self.radius, min(HEIGHT - self.radius, self.y))
        for remnant in self.remnants[:]:
            remnant.update(enemies)
            if not remnant.active:
                self.remnants.remove(remnant)
        for vortex in self.vortices[:]:
            vortex.update()
            if not vortex.active:
                self.vortices.remove(vortex)
        for overload in self.overloads[:]:
            overload.update()
            if not overload.active:
                self.overloads.remove(overload)

        if self.skill1_cooldown > 0 and now >= self.skill1_cooldown:
            self.skill1_cooldown = 0
        if self.skill2_cooldown > 0 and now >= self.skill2_cooldown:
            self.skill2_cooldown = 0
        if self.skill3_cooldown > 0 and now >= self.skill3_cooldown:
            self.skill3_cooldown = 0
        if self.skill4_cooldown > 0 and now >= self.skill4_cooldown:
            self.skill4_cooldown = 0
        if self.skill5_cooldown > 0 and now >= self.skill5_cooldown:
            self.skill5_cooldown = 0
        if self.skill6_cooldown > 0 and now >= self.skill6_cooldown:
            self.skill6_cooldown = 0

    def move_to(self, pos):
        if not self.ball_lightning_active:
            self.target_x, self.target_y = pos

    def take_damage(self, damage):
        if self.ball_lightning_active:
            return False
        self.hp -= damage
        return self.hp <= 0

    def cast_skill1(self):
        now = pygame.time.get_ticks()
        if self.skill1_cooldown == 0 and not self.ball_lightning_active:
            self.skill1_cooldown = now + self.skill1_max_cd
            self.remnants.append(StaticRemnant(self.x, self.y))
            self.overload_ready = True
            return True
        return False

    def cast_skill2(self, mouse_pos, enemies):
        now = pygame.time.get_ticks()
        if self.skill2_cooldown == 0 and enemies and not self.ball_lightning_active:
            self.skill2_cooldown = now + self.skill2_max_cd
            self.vortices.append(ElectricVortex(mouse_pos[0], mouse_pos[1], enemies))
            self.overload_ready = True
            if storm_pull_sound:
                storm_pull_sound.play()
            return True
        return False

    def cast_skill3(self, mouse_pos, enemies):
        now = pygame.time.get_ticks()
        if self.skill3_cooldown == 0 and not self.ball_lightning_active:
            self.skill3_cooldown = now + self.skill3_max_cd
            self.overload_ready = True
            if enemies:
                nearest = min(enemies, key=lambda e: math.hypot(e.x - mouse_pos[0], e.y - mouse_pos[1]))
                self.overloads.append(OverloadCharge(self.x, self.y, nearest, enemies))
            return True
        return False

    def cast_skill4(self, mouse_pos):
        now = pygame.time.get_ticks()
        if self.skill4_cooldown == 0 and not self.ball_lightning_active and self.ball_lightning_cd == 0:
            self.skill4_cooldown = now + self.skill4_max_cd
            self.ball_lightning_active = True
            self.ball_lightning_obj = BallLightning(self.x, self.y, self)
            if storm_ult_sound:
                storm_ult_sound.play(-1)
            return True
        return False

    def cast_skill5(self, mouse_pos, enemies):
        if self.skill5_cooldown == 0 and enemies and not self.ball_lightning_active:
            self.skill5_cooldown = pygame.time.get_ticks() + self.skill5_max_cd
            nearest = min(enemies, key=lambda e: math.hypot(e.x - mouse_pos[0], e.y - mouse_pos[1]))
            self.overloads.append(OverloadCharge(self.x, self.y, nearest, enemies))
            self.overloads[-1].damage = 2500
            if dagon_sound:
                dagon_sound.play()
            return True
        return False

    def cast_skill6(self, mouse_pos, enemies):
        if self.skill6_cooldown == 0 and enemies and not self.ball_lightning_active:
            self.skill6_cooldown = pygame.time.get_ticks() + self.skill6_max_cd
            nearest = min(enemies, key=lambda e: math.hypot(e.x - mouse_pos[0], e.y - mouse_pos[1]))
            nearest.hit(damage=500)
            nearest.speed = 0
            nearest.hexed = True
            nearest.hex_timer = pygame.time.get_ticks() + 3000
            if hex_sound:
                hex_sound.play()
            return True
        return False

    def draw(self, surf):
        if self.ball_lightning_active and self.ball_lightning_obj:
            self.ball_lightning_obj.draw(surf)
        else:
            bar_width = 200
            bar_height = 12
            hp_width = bar_width * (self.hp / self.max_hp)
            pygame.draw.rect(surf, RED, (self.x - bar_width // 2, self.y - self.radius - 15, bar_width, bar_height))
            pygame.draw.rect(surf, GREEN, (self.x - bar_width // 2, self.y - self.radius - 15, hp_width, bar_height))
            if self.overload_ready:
                pygame.draw.circle(surf, YELLOW, (int(self.x), int(self.y)), self.radius + 5, 3)
            body_points = []
            for angle_offset in range(0, 360, 45):
                rad = math.radians(angle_offset + math.degrees(self.angle))
                x = self.x + math.cos(rad) * self.radius
                y = self.y + math.sin(rad) * self.radius
                body_points.append((x, y))
            pygame.draw.polygon(surf, LIGHTNING_BLUE, body_points)
            pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius - 4)
            eye_angle = self.angle
            eye_x = self.x + math.cos(eye_angle) * 14
            eye_y = self.y + math.sin(eye_angle) * 10
            pygame.draw.circle(surf, WHITE, (int(eye_x), int(eye_y)), 6)
            pygame.draw.circle(surf, BLACK, (int(eye_x), int(eye_y)), 3)
            second_eye_x = self.x + math.cos(eye_angle + 0.3) * 14
            second_eye_y = self.y + math.sin(eye_angle + 0.3) * 10
            pygame.draw.circle(surf, WHITE, (int(second_eye_x), int(second_eye_y)), 6)
            pygame.draw.circle(surf, BLACK, (int(second_eye_x), int(second_eye_y)), 3)
            pygame.draw.rect(surf, ORANGE, (self.x - 16, self.y - 25, 32, 14))
        for remnant in self.remnants:
            remnant.draw(surf)
        for vortex in self.vortices:
            vortex.draw(surf)
        for overload in self.overloads:
            overload.draw(surf)



class Wave:
    def __init__(self, x, y, direction, charge_time):
        self.x = x
        self.y = y
        self.radius = 25
        self.speed = 15
        self.direction = direction
        charge_seconds = min(6.0, charge_time / 1000)
        self.damage = min(1500, 500 + int(charge_seconds * 200))
        self.active = True

    def update(self):
        self.x += self.direction[0] * self.speed
        self.y += self.direction[1] * self.speed

    def draw(self, surf):
        for i in range(4):
            radius = self.radius - i * 6
            pygame.draw.circle(surf, (255, 255, 100), (int(self.x), int(self.y)), radius, 3)


class BlindingLight:
    def __init__(self, x, y, enemies):
        self.x = x
        self.y = y
        self.radius = 250
        self.active = True
        for enemy in enemies:
            dist = math.hypot(enemy.x - x, enemy.y - y)
            if dist < self.radius:
                angle = math.atan2(enemy.y - y, enemy.x - x)
                push_x = x + math.cos(angle) * 200
                push_y = y + math.sin(angle) * 200
                enemy.x = max(enemy.radius, min(WIDTH - enemy.radius, push_x))
                enemy.y = max(enemy.radius, min(HEIGHT - enemy.radius, push_y))
                enemy.hit(damage=500)
                enemy.blinded = True
                enemy.blind_timer = pygame.time.get_ticks() + 3000

    def draw(self, surf):
        for i in range(3):
            radius = self.radius - i * 30
            pygame.draw.circle(surf, (255, 255, 200), (int(self.x), int(self.y)), radius, 3)


class ChakraEffect:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.life = 60
        self.active = True

    def update(self):
        self.life -= 1
        if self.life <= 0:
            self.active = False

    def draw(self, surf):
        for i in range(3):
            radius = 25 + i * 10
            pygame.draw.circle(surf, (100, 255, 100), (int(self.x), int(self.y)), radius, 2)


class Dagon:
    def __init__(self, x, y, target):
        self.x = x
        self.y = y
        self.target = target
        self.speed = 20
        self.radius = 8
        self.active = True
        self.damage = 2500

    def update(self):
        if not self.target or not self.active:
            return
        dx = self.target.x - self.x
        dy = self.target.y - self.y
        dist = math.hypot(dx, dy)
        if dist != 0:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed
            if dist < self.radius + self.target.radius:
                self.target.hit(damage=self.damage)
                self.active = False

    def draw(self, surf):
        pygame.draw.circle(surf, PURPLE, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, YELLOW, (int(self.x), int(self.y)), self.radius - 2)


class HexEffect:
    def __init__(self, enemy, duration=3000):
        self.enemy = enemy
        self.duration = duration
        self.start_time = pygame.time.get_ticks()
        self.old_speed = enemy.speed
        self.old_color = enemy.color
        self.active = True

    def update(self):
        if not self.enemy or not self.active:
            return
        now = pygame.time.get_ticks()
        if now - self.start_time > self.duration:
            self.active = False
            self.enemy.speed = self.old_speed
            self.enemy.color = self.old_color
        else:
            self.enemy.speed = 0
            self.enemy.color = FROG_GREEN

    def draw(self, surf):
        if self.enemy and self.active:
            pygame.draw.circle(surf, FROG_GREEN, (int(self.enemy.x), int(self.enemy.y)), self.enemy.radius + 3, 2)
            text = font_small.render("HEX", True, WHITE)
            surf.blit(text, (self.enemy.x - 15, self.enemy.y - self.enemy.radius - 10))


class WillOWisp:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 40
        self.hp = 8
        self.active = True
        self.last_hypnotize = 0
        self.start_time = pygame.time.get_ticks()
        self.duration = 20000

    def update(self, enemies):
        now = pygame.time.get_ticks()
        if now - self.start_time > self.duration:
            self.active = False
            return
        if now - self.last_hypnotize > 2000:
            self.last_hypnotize = now
            for enemy in enemies:
                dist = math.hypot(enemy.x - self.x, enemy.y - self.y)
                if dist < 400:
                    enemy.hypnotized = True
                    enemy.hypnotize_target = (self.x, self.y)
                    enemy.hypnotize_timer = now + 1500

    def take_damage(self, damage):
        self.hp -= damage
        if self.hp <= 0:
            self.active = False

    def draw(self, surf):
        now = pygame.time.get_ticks()
        remaining = max(0, self.duration - (now - self.start_time)) / 1000
        for i in range(3):
            radius = self.radius - i * 10
            pygame.draw.circle(surf, LIGHT_GOLD, (int(self.x), int(self.y)), radius, 3)
        pygame.draw.circle(surf, YELLOW, (int(self.x), int(self.y)), 15)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), 8)
        hp_text = font_small.render(f"{self.hp}", True, BLACK)
        surf.blit(hp_text, (self.x - 10, self.y - 10))
        text = font_small.render(f"WILL-O-WISP {remaining:.1f}s", True, GOLD)
        surf.blit(text, (self.x - 70, self.y - self.radius - 10))


class KOTL:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT - 150
        self.radius = 25
        self.target_x = self.x
        self.target_y = self.y
        self.speed = 5
        self.max_hp = 100
        self.hp = 100
        self.angle = 0
        self.waves = []
        self.blinding_lights = []
        self.chakra_effects = []
        self.dagon_bolts = []
        self.hex_effects = []
        self.will_o_wisp = None
        self.skill1_cooldown = 0
        self.skill2_cooldown = 0
        self.skill3_cooldown = 0
        self.skill4_cooldown = 0
        self.skill5_cooldown = 0
        self.skill6_cooldown = 0
        self.skill1_max_cd = 6000
        self.skill2_max_cd = 8000
        self.skill3_max_cd = 4000
        self.skill4_max_cd = 40000
        self.skill5_max_cd = 12000
        self.skill6_max_cd = 10000
        self.charging = False
        self.charge_start = 0

    def update(self, mouse_pos, enemies=None, bosses=None):
        mx, my = mouse_pos
        dx = mx - self.x
        dy = my - self.y
        self.angle = math.atan2(dy, dx)
        move_dx = self.target_x - self.x
        move_dy = self.target_y - self.y
        dist = math.hypot(move_dx, move_dy)
        if dist > self.speed:
            self.x += (move_dx / dist) * self.speed
            self.y += (move_dy / dist) * self.speed
        else:
            self.x = self.target_x
            self.y = self.target_y
        self.x = max(self.radius, min(WIDTH - self.radius, self.x))
        self.y = max(self.radius, min(HEIGHT - self.radius, self.y))
        now = pygame.time.get_ticks()
        for wave in self.waves[:]:
            wave.update()
            if wave.x < -100 or wave.x > WIDTH + 100 or wave.y < -100 or wave.y > HEIGHT + 100:
                self.waves.remove(wave)
        for light in self.blinding_lights[:]:
            light.draw(screen)
            self.blinding_lights.remove(light)
        for effect in self.chakra_effects[:]:
            effect.update()
            if not effect.active:
                self.chakra_effects.remove(effect)
        for bolt in self.dagon_bolts[:]:
            bolt.update()
            if not bolt.active:
                self.dagon_bolts.remove(bolt)
        for hex_effect in self.hex_effects[:]:
            hex_effect.update()
            if not hex_effect.active:
                self.hex_effects.remove(hex_effect)
        if self.will_o_wisp and not self.will_o_wisp.active:
            self.will_o_wisp = None
        if self.skill1_cooldown > 0 and now >= self.skill1_cooldown:
            self.skill1_cooldown = 0
        if self.skill2_cooldown > 0 and now >= self.skill2_cooldown:
            self.skill2_cooldown = 0
        if self.skill3_cooldown > 0 and now >= self.skill3_cooldown:
            self.skill3_cooldown = 0
        if self.skill4_cooldown > 0 and now >= self.skill4_cooldown:
            self.skill4_cooldown = 0
        if self.skill5_cooldown > 0 and now >= self.skill5_cooldown:
            self.skill5_cooldown = 0
        if self.skill6_cooldown > 0 and now >= self.skill6_cooldown:
            self.skill6_cooldown = 0

    def move_to(self, pos):
        self.target_x, self.target_y = pos

    def take_damage(self, damage):
        self.hp -= damage
        return self.hp <= 0

    def start_charge_skill1(self):
        if self.skill1_cooldown == 0:
            self.charging = True
            self.charge_start = pygame.time.get_ticks()

    def release_skill1(self, mouse_pos):
        if self.charging:
            self.charging = False
            if illuminate_sound:
                illuminate_sound.play()
            charge_time = min(6000, pygame.time.get_ticks() - self.charge_start)
            dx = mouse_pos[0] - self.x
            dy = mouse_pos[1] - self.y
            dist = math.hypot(dx, dy)
            if dist != 0:
                direction = (dx / dist, dy / dist)
            else:
                direction = (1, 0)
            self.waves.append(Wave(self.x, self.y, direction, charge_time))
            self.skill1_cooldown = pygame.time.get_ticks() + self.skill1_max_cd

    def cast_skill2(self, mouse_pos, enemies):
        if self.skill2_cooldown == 0:
            self.blinding_lights.append(BlindingLight(mouse_pos[0], mouse_pos[1], enemies))
            if light_sound:
                light_sound.play()
            self.skill2_cooldown = pygame.time.get_ticks() + self.skill2_max_cd

    def cast_skill3(self):
        if self.skill3_cooldown == 0:
            self.chakra_effects.append(ChakraEffect(self.x, self.y))
            if chakra_sound:
                chakra_sound.play()
            self.skill1_cooldown = max(0, self.skill1_cooldown - 3000)
            self.skill2_cooldown = max(0, self.skill2_cooldown - 3000)
            self.skill4_cooldown = max(0, self.skill4_cooldown - 3000)
            self.skill5_cooldown = max(0, self.skill5_cooldown - 3000)
            self.skill6_cooldown = max(0, self.skill6_cooldown - 3000)
            self.skill3_cooldown = pygame.time.get_ticks() + self.skill3_max_cd

    def cast_skill4(self, mouse_pos):
        if self.skill4_cooldown == 0:
            self.will_o_wisp = WillOWisp(mouse_pos[0], mouse_pos[1])
            self.skill4_cooldown = pygame.time.get_ticks() + self.skill4_max_cd

    def cast_skill5(self, mouse_pos, enemies):
        if self.skill5_cooldown == 0 and enemies:
            nearest = min(enemies, key=lambda e: math.hypot(e.x - mouse_pos[0], e.y - mouse_pos[1]))
            self.dagon_bolts.append(Dagon(self.x, self.y, nearest))
            if dagon_sound:
                dagon_sound.play()
            self.skill5_cooldown = pygame.time.get_ticks() + self.skill5_max_cd

    def cast_skill6(self, mouse_pos, enemies):
        if self.skill6_cooldown == 0 and enemies:
            nearest = min(enemies, key=lambda e: math.hypot(e.x - mouse_pos[0], e.y - mouse_pos[1]))
            self.hex_effects.append(HexEffect(nearest))
            if hex_sound:
                hex_sound.play()
            self.skill6_cooldown = pygame.time.get_ticks() + self.skill6_max_cd

    def draw(self, surf):
        bar_width = 200
        bar_height = 12
        hp_width = bar_width * (self.hp / self.max_hp)
        pygame.draw.rect(surf, RED, (self.x - bar_width // 2, self.y - self.radius - 15, bar_width, bar_height))
        pygame.draw.rect(surf, GREEN, (self.x - bar_width // 2, self.y - self.radius - 15, hp_width, bar_height))

        
        now = pygame.time.get_ticks()
        if self.skill1_cooldown > 0:
            remaining = max(0, (self.skill1_cooldown - now) // 1000 + 1)
            cd_text = font_small.render(f"Q:{remaining}", True, RED)
            surf.blit(cd_text, (self.x - 30, self.y - self.radius - 25))
        if self.skill2_cooldown > 0:
            remaining = max(0, (self.skill2_cooldown - now) // 1000 + 1)
            cd_text = font_small.render(f"W:{remaining}", True, RED)
            surf.blit(cd_text, (self.x - 15, self.y - self.radius - 25))
        if self.skill3_cooldown > 0:
            remaining = max(0, (self.skill3_cooldown - now) // 1000 + 1)
            cd_text = font_small.render(f"E:{remaining}", True, RED)
            surf.blit(cd_text, (self.x, self.y - self.radius - 25))
        if self.skill4_cooldown > 0:
            remaining = max(0, (self.skill4_cooldown - now) // 1000 + 1)
            cd_text = font_small.render(f"R:{remaining}", True, RED)
            surf.blit(cd_text, (self.x + 15, self.y - self.radius - 25))

        if self.charging:
            charge_progress = min(1.0, (pygame.time.get_ticks() - self.charge_start) / 6000)
            charge_width = bar_width * charge_progress
            pygame.draw.rect(surf, LIGHT_GOLD, (self.x - bar_width // 2, self.y - self.radius - 28, charge_width, 8))
            damage = min(1500, 500 + int(charge_progress * 1000))
            text = font_small.render(f"Charging: {int(damage)}", True, LIGHT_GOLD)
            surf.blit(text, (self.x - 50, self.y - self.radius - 45))
        body_points = []
        for angle_offset in range(0, 360, 45):
            rad = math.radians(angle_offset + math.degrees(self.angle))
            x = self.x + math.cos(rad) * self.radius
            y = self.y + math.sin(rad) * self.radius
            body_points.append((x, y))
        pygame.draw.polygon(surf, LIGHT_GOLD, body_points)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius - 4)
        eye_angle = self.angle
        eye_x = self.x + math.cos(eye_angle) * 14
        eye_y = self.y + math.sin(eye_angle) * 10
        pygame.draw.circle(surf, WHITE, (int(eye_x), int(eye_y)), 6)
        pygame.draw.circle(surf, BLACK, (int(eye_x), int(eye_y)), 3)
        second_eye_x = self.x + math.cos(eye_angle + 0.3) * 14
        second_eye_y = self.y + math.sin(eye_angle + 0.3) * 10
        pygame.draw.circle(surf, WHITE, (int(second_eye_x), int(second_eye_y)), 6)
        pygame.draw.circle(surf, BLACK, (int(second_eye_x), int(second_eye_y)), 3)
        pygame.draw.rect(surf, ORANGE, (self.x - 16, self.y - 25, 32, 14))
        for wave in self.waves:
            wave.draw(surf)
        for effect in self.chakra_effects:
            effect.draw(surf)
        for bolt in self.dagon_bolts:
            bolt.draw(surf)
        for hex_effect in self.hex_effects:
            hex_effect.draw(surf)
        if self.will_o_wisp:
            self.will_o_wisp.draw(surf)



class InvokerOrb:
    def __init__(self, orb_type, x, y):
        self.orb_type = orb_type
        self.x = x
        self.y = y
        self.active = True
        self.start_time = pygame.time.get_ticks()
        self.duration = 20000
        self.angle = 0

    def update(self, owner_x, owner_y):
        self.x = owner_x + math.cos(self.angle) * 40
        self.y = owner_y + math.sin(self.angle) * 40
        self.angle += 0.05
        now = pygame.time.get_ticks()
        if now - self.start_time > self.duration:
            self.active = False

    def draw(self, surf):
        if self.orb_type == 'quas':
            color = (100, 200, 255)
        elif self.orb_type == 'wex':
            color = (255, 100, 100)
        else:
            color = (255, 200, 100)
        pygame.draw.circle(surf, color, (int(self.x), int(self.y)), 12)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), 8)


class InvokerSpell:
    def __init__(self, x, y, spell_type, direction, owner):
        self.x = x
        self.y = y
        self.spell_type = spell_type
        self.direction = direction
        self.active = True
        self.start_time = pygame.time.get_ticks()
        self.owner = owner
        self.damage = 0
        self.radius = 0
        self.duration = 2000
        self.delay = 1700

        if spell_type == 'cold_snap':
            self.damage = 1500
            self.radius = 100
            self.duration = 4000
            if cold_snap_sound:
                cold_snap_sound.play()
        elif spell_type == 'sun_strike':
            self.damage = 3000
            self.radius = 175
            self.duration = 200
            if sun_strike_sound:
                sun_strike_sound.play()
        elif spell_type == 'chaos_meteor':
            self.damage = 2500
            self.radius = 200
            self.duration = 3000
            if chaos_meteor_sound:
                chaos_meteor_sound.play()
        elif spell_type == 'deafening_blast':
            self.damage = 1800
            self.radius = 175
            self.duration = 300
            if deafening_blast_sound:
                deafening_blast_sound.play()
        elif spell_type == 'tornado':
            self.damage = 1000
            self.radius = 150
            self.duration = 2000
            if tornado_sound:
                tornado_sound.play()
        elif spell_type == 'emp':
            self.damage = 1200
            self.radius = 250
            self.duration = 1000
            if emp_sound:
                emp_sound.play()
        else:
            self.damage = 1000
            self.radius = 150
            self.duration = 2000

    def update(self):
        now = pygame.time.get_ticks()
        if self.spell_type == 'sun_strike':
            if now - self.start_time >= self.delay:
                self.active = False
        elif now - self.start_time > self.duration:
            self.active = False

    def check_hit(self, enemies, bosses):
        now = pygame.time.get_ticks()
        if self.spell_type == 'deafening_blast':
            
            for enemy in enemies[:]:
                dist = math.hypot(enemy.x - self.x, enemy.y - self.y)
                if dist < self.radius:
                    angle = math.atan2(enemy.y - self.y, enemy.x - self.x)
                    push_x = self.x + math.cos(angle) * 300
                    push_y = self.y + math.sin(angle) * 300
                    enemy.x = max(enemy.radius, min(WIDTH - enemy.radius, push_x))
                    enemy.y = max(enemy.radius, min(HEIGHT - enemy.radius, push_y))
                    enemy.hit(damage=self.damage)
            for boss in bosses[:]:
                dist = math.hypot(boss.x - self.x, boss.y - self.y)
                if dist < self.radius:
                    angle = math.atan2(boss.y - self.y, boss.x - self.x)
                    push_x = self.x + math.cos(angle) * 300
                    push_y = self.y + math.sin(angle) * 300
                    boss.x = max(boss.radius, min(WIDTH - boss.radius, push_x))
                    boss.y = max(boss.radius, min(HEIGHT - boss.radius, push_y))
                    boss.hit(damage=self.damage)
            return 1

        if self.spell_type == 'sun_strike':
            if now - self.start_time >= self.delay:
                hit_count = 0
                for enemy in enemies[:]:
                    dist = math.hypot(enemy.x - self.x, enemy.y - self.y)
                    if dist < self.radius:
                        enemy.hit(damage=self.damage)
                        hit_count += 1
                for boss in bosses[:]:
                    dist = math.hypot(boss.x - self.x, boss.y - self.y)
                    if dist < self.radius:
                        boss.hit(damage=self.damage)
                        hit_count += 1
                return hit_count
            return 0
        else:
            hit_count = 0
            for enemy in enemies[:]:
                dist = math.hypot(enemy.x - self.x, enemy.y - self.y)
                if dist < self.radius:
                    enemy.hit(damage=self.damage)
                    hit_count += 1
            for boss in bosses[:]:
                dist = math.hypot(boss.x - self.x, boss.y - self.y)
                if dist < self.radius:
                    boss.hit(damage=self.damage)
                    hit_count += 1
            return hit_count

    def draw(self, surf):
        now = pygame.time.get_ticks()
        if self.spell_type == 'sun_strike':
            if now - self.start_time < self.delay:
                progress = (now - self.start_time) / self.delay
                radius = int(self.radius * progress)
                pygame.draw.circle(surf, (255, 100, 0), (int(self.x), int(self.y)), radius)
                pygame.draw.circle(surf, YELLOW, (int(self.x), int(self.y)), max(5, radius // 3))
                surf.blit(font_small.render("Sun Strike", True, GOLD), (self.x - 50, self.y - self.radius - 20))
            else:
                for i in range(3):
                    r = self.radius - i * 40
                    if r > 0:
                        pygame.draw.circle(surf, (255, 200, 100), (int(self.x), int(self.y)), r, 5)
                pygame.draw.circle(surf, (255, 50, 0), (int(self.x), int(self.y)), 30)
                pygame.draw.circle(surf, YELLOW, (int(self.x), int(self.y)), 15)
        elif self.spell_type == 'chaos_meteor':
            for i in range(3):
                radius = self.radius - i * 40
                if radius > 0:
                    pygame.draw.circle(surf, (255, 100, 50), (int(self.x), int(self.y)), radius, 3)
            pygame.draw.circle(surf, (200, 50, 0), (int(self.x), int(self.y)), 40)
            pygame.draw.circle(surf, ORANGE, (int(self.x), int(self.y)), 25)
            surf.blit(font_small.render("Meteor", True, GOLD), (self.x - 30, self.y - 50))
        elif self.spell_type == 'cold_snap':
            pygame.draw.circle(surf, CYAN, (int(self.x), int(self.y)), self.radius, 4)
            for i in range(6):
                angle = now / 200 + i * math.pi * 2 / 6
                x = self.x + math.cos(angle) * (self.radius - 20)
                y = self.y + math.sin(angle) * (self.radius - 20)
                pygame.draw.circle(surf, LIGHT_BLUE, (int(x), int(y)), 8)
            surf.blit(font_small.render("Cold Snap", True, CYAN), (self.x - 45, self.y - self.radius - 10))
        elif self.spell_type == 'tornado':
            pygame.draw.circle(surf, (150, 150, 255), (int(self.x), int(self.y)), self.radius, 3)
            surf.blit(font_small.render("Tornado", True, (150, 150, 255)), (self.x - 35, self.y - self.radius - 10))
        elif self.spell_type == 'deafening_blast':
            for i in range(3):
                radius = self.radius - i * 40
                if radius > 0:
                    pygame.draw.circle(surf, (200, 100, 255), (int(self.x), int(self.y)), radius, 4)
            surf.blit(font_small.render("Deafening Blast", True, (200, 100, 255)),
                      (self.x - 60, self.y - self.radius - 10))
        elif self.spell_type == 'emp':
            pygame.draw.circle(surf, (255, 255, 150), (int(self.x), int(self.y)), self.radius, 3)
            surf.blit(font_small.render("EMP", True, (255, 255, 150)), (self.x - 25, self.y - self.radius - 10))


class Invoker:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT - 150
        self.radius = 25
        self.target_x = self.x
        self.target_y = self.y
        self.speed = 5
        self.max_hp = 100
        self.hp = 100
        self.angle = 0
        self.orbs = []
        self.active_spells = []
        self.skill1_cooldown = 0
        self.skill2_cooldown = 0
        self.skill3_cooldown = 0
        self.skill4_cooldown = 0
        self.skill5_cooldown = 0
        self.skill6_cooldown = 0
        self.skill1_max_cd = 0
        self.skill2_max_cd = 0
        self.skill3_max_cd = 0
        self.skill4_max_cd = 5000  
        self.skill5_max_cd = 8000
        self.skill6_max_cd = 20000

    def update(self, mouse_pos, enemies=None, bosses=None):
        mx, my = mouse_pos
        dx = mx - self.x
        dy = my - self.y
        self.angle = math.atan2(dy, dx)
        move_dx = self.target_x - self.x
        move_dy = self.target_y - self.y
        dist = math.hypot(move_dx, move_dy)
        if dist > self.speed:
            self.x += (move_dx / dist) * self.speed
            self.y += (move_dy / dist) * self.speed
        else:
            self.x = self.target_x
            self.y = self.target_y
        self.x = max(self.radius, min(WIDTH - self.radius, self.x))
        self.y = max(self.radius, min(HEIGHT - self.radius, self.y))
        now = pygame.time.get_ticks()
        for orb in self.orbs[:]:
            orb.update(self.x, self.y)
            if not orb.active:
                self.orbs.remove(orb)
        for spell in self.active_spells[:]:
            spell.update()
            if not spell.active:
                self.active_spells.remove(spell)
        if self.skill1_cooldown > 0 and now >= self.skill1_cooldown:
            self.skill1_cooldown = 0
        if self.skill2_cooldown > 0 and now >= self.skill2_cooldown:
            self.skill2_cooldown = 0
        if self.skill3_cooldown > 0 and now >= self.skill3_cooldown:
            self.skill3_cooldown = 0
        if self.skill4_cooldown > 0 and now >= self.skill4_cooldown:
            self.skill4_cooldown = 0
        if self.skill5_cooldown > 0 and now >= self.skill5_cooldown:
            self.skill5_cooldown = 0
        if self.skill6_cooldown > 0 and now >= self.skill6_cooldown:
            self.skill6_cooldown = 0

    def move_to(self, pos):
        self.target_x, self.target_y = pos

    def take_damage(self, damage):
        self.hp -= damage
        return self.hp <= 0

    def cast_skill1(self):
        if len(self.orbs) < 3:
            self.orbs.append(InvokerOrb('quas', self.x, self.y))
            return True
        return False

    def cast_skill2(self):
        if len(self.orbs) < 3:
            self.orbs.append(InvokerOrb('wex', self.x, self.y))
            return True
        return False

    def cast_skill3(self):
        if len(self.orbs) < 3:
            self.orbs.append(InvokerOrb('exort', self.x, self.y))
            return True
        return False

    def get_spell_from_orbs(self, orbs):
        if len(orbs) < 3:
            return 'cold_snap'
        spell = ''.join([o[0].upper() for o in orbs])
        spell_names = {
            'QQQ': 'cold_snap',
            'WWW': 'emp',
            'EEE': 'sun_strike',
            'QQW': 'ice_wall',
            'WWQ': 'tornado',
            'EEW': 'chaos_meteor',
            'WWE': 'alacrity',
            'QQE': 'forge_spirit',
            'QWE': 'deafening_blast'
        }
        return spell_names.get(spell, 'cold_snap')

    def get_spell_name(self, orbs):
        if len(orbs) < 3:
            return "Need 3 orbs!"
        spell = ''.join([o[0].upper() for o in orbs])
        spell_names = {
            'QQQ': 'Cold Snap',
            'WWW': 'EMP',
            'EEE': 'Sun Strike',
            'QQW': 'Ice Wall',
            'WWQ': 'Tornado',
            'EEW': 'Chaos Meteor',
            'WWE': 'Alacrity',
            'QQE': 'Forge Spirit',
            'QWE': 'Deafening Blast'
        }
        return spell_names.get(spell, 'Unknown')

    def cast_skill4(self, mouse_pos):
        now = pygame.time.get_ticks()
        if self.skill4_cooldown == 0:
            self.skill4_cooldown = now + self.skill4_max_cd
            orb_types = [o.orb_type for o in self.orbs]
            spell_type = self.get_spell_from_orbs(orb_types)
            self.active_spells.append(
                InvokerSpell(mouse_pos[0], mouse_pos[1], spell_type, (math.cos(self.angle), math.sin(self.angle)),
                             self))
            if invoke_sound:
                invoke_sound.play()
            self.orbs = []
            return True
        return False

    def cast_skill5(self, mouse_pos, enemies, bosses):
        now = pygame.time.get_ticks()
        if self.skill5_cooldown == 0:
            self.skill5_cooldown = now + self.skill5_max_cd
            mx, my = mouse_pos
            mx = max(self.radius, min(WIDTH - self.radius, mx))
            my = max(self.radius, min(HEIGHT - self.radius, my))
            dist = math.hypot(mx - self.x, my - self.y)
            if dist <= 600:
                self.x = mx
                self.y = my
                self.target_x = mx
                self.target_y = my
                if blink_sound:
                    blink_sound.play()
                return True
        return False

    def cast_skill6(self):
        now = pygame.time.get_ticks()
        if self.skill6_cooldown == 0:
            self.skill6_cooldown = now + self.skill6_max_cd
            if refresher_sound:
                refresher_sound.play()
            self.skill4_cooldown = 0
            self.skill5_cooldown = 0
            return True
        return False

    def draw(self, surf):
        bar_width = 200
        bar_height = 12
        hp_width = bar_width * (self.hp / self.max_hp)
        pygame.draw.rect(surf, RED, (self.x - bar_width // 2, self.y - self.radius - 15, bar_width, bar_height))
        pygame.draw.rect(surf, GREEN, (self.x - bar_width // 2, self.y - self.radius - 15, hp_width, bar_height))

        
        now = pygame.time.get_ticks()
        if self.skill4_cooldown > 0:
            remaining = max(0, (self.skill4_cooldown - now) // 1000 + 1)
            cd_text = font_small.render(f"R:{remaining}", True, RED)
            surf.blit(cd_text, (self.x - 15, self.y - self.radius - 25))
        if self.skill5_cooldown > 0:
            remaining = max(0, (self.skill5_cooldown - now) // 1000 + 1)
            cd_text = font_small.render(f"Z:{remaining}", True, RED)
            surf.blit(cd_text, (self.x + 5, self.y - self.radius - 25))
        if self.skill6_cooldown > 0:
            remaining = max(0, (self.skill6_cooldown - now) // 1000 + 1)
            cd_text = font_small.render(f"X:{remaining}", True, RED)
            surf.blit(cd_text, (self.x + 25, self.y - self.radius - 25))

        body_points = []
        for angle_offset in range(0, 360, 45):
            rad = math.radians(angle_offset + math.degrees(self.angle))
            x = self.x + math.cos(rad) * self.radius
            y = self.y + math.sin(rad) * self.radius
            body_points.append((x, y))
        pygame.draw.polygon(surf, INVOKER_COLOR, body_points)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius - 4)

        eye_angle = self.angle
        eye_x = self.x + math.cos(eye_angle) * 14
        eye_y = self.y + math.sin(eye_angle) * 10
        pygame.draw.circle(surf, WHITE, (int(eye_x), int(eye_y)), 6)
        pygame.draw.circle(surf, BLACK, (int(eye_x), int(eye_y)), 3)
        second_eye_x = self.x + math.cos(eye_angle + 0.3) * 14
        second_eye_y = self.y + math.sin(eye_angle + 0.3) * 10
        pygame.draw.circle(surf, WHITE, (int(second_eye_x), int(second_eye_y)), 6)
        pygame.draw.circle(surf, BLACK, (int(second_eye_x), int(second_eye_y)), 3)

        for orb in self.orbs:
            orb.draw(surf)

        if self.orbs:
            orb_types = [o.orb_type for o in self.orbs]
            spell_text = self.get_spell_name(orb_types)
            surf.blit(font_small.render(f"Current Spell: {spell_text}", True, GOLD), (self.x - 60, self.y - 45))

        for spell in self.active_spells:
            spell.draw(surf)



class EmberRemnant:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 30
        self.active = True
        self.start_time = pygame.time.get_ticks()
        self.duration = 45000  

    def update(self):
        now = pygame.time.get_ticks()
        if now - self.start_time > self.duration:
            self.active = False

    def draw(self, surf):
        now = pygame.time.get_ticks()
        pulse = (now % 500) / 500
        radius = self.radius + int(pulse * 5)
        pygame.draw.circle(surf, EMBER_COLOR, (int(self.x), int(self.y)), radius, 3)
        pygame.draw.circle(surf, ORANGE, (int(self.x), int(self.y)), 15)
        text = font_small.render("Remnant", True, WHITE)
        surf.blit(text, (self.x - 35, self.y - self.radius - 10))


class SearingChains:
    def __init__(self, x, y, enemies):
        self.x = x
        self.y = y
        self.radius = 200
        self.active = True
        self.start_time = pygame.time.get_ticks()
        self.duration = 2000
        self.chained_enemies = []
        for enemy in enemies:
            dist = math.hypot(enemy.x - x, enemy.y - y)
            if dist < self.radius:
                enemy.chained = True
                enemy.hit(damage=1500)
                self.chained_enemies.append(enemy)

    def update(self):
        now = pygame.time.get_ticks()
        if now - self.start_time > self.duration:
            for enemy in self.chained_enemies:
                if enemy:
                    enemy.chained = False
            self.active = False

    def draw(self, surf):
        for enemy in self.chained_enemies:
            if enemy:
                pygame.draw.line(surf, GOLD, (self.x, self.y), (enemy.x, enemy.y), 3)
        pygame.draw.circle(surf, GOLD, (int(self.x), int(self.y)), self.radius, 2)


class SleightOfFist:
    def __init__(self, x, y, enemies):
        self.x = x
        self.y = y
        self.radius = 400
        self.active = True
        self.start_time = pygame.time.get_ticks()
        self.duration = 1000
        self.hit_enemies = []
        for enemy in enemies:
            dist = math.hypot(enemy.x - x, enemy.y - y)
            if dist < self.radius:
                enemy.hit(damage=2000)
                self.hit_enemies.append(enemy)

    def update(self):
        now = pygame.time.get_ticks()
        if now - self.start_time > self.duration:
            self.active = False

    def draw(self, surf):
        for i in range(3):
            radius = self.radius - i * 50
            if radius > 0:
                pygame.draw.circle(surf, ORANGE, (int(self.x), int(self.y)), radius, 2)


class FlameGuard:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 120
        self.active = True
        self.start_time = pygame.time.get_ticks()
        self.duration = 12000
        self.damage = 500
        self.last_damage_time = 0

    def update(self, enemies, owner_x, owner_y):
        self.x = owner_x
        self.y = owner_y
        now = pygame.time.get_ticks()
        if now - self.start_time > self.duration:
            self.active = False
            return
        if now - self.last_damage_time > 500:
            self.last_damage_time = now
            for enemy in enemies[:]:
                dist = math.hypot(enemy.x - self.x, enemy.y - self.y)
                if dist < self.radius + enemy.radius:
                    enemy.hit(damage=self.damage)

    def draw(self, surf):
        now = pygame.time.get_ticks()
        remaining = max(0, self.duration - (now - self.start_time)) / 1000
        for i in range(3):
            radius = self.radius - i * 20
            if radius > 0:
                pygame.draw.circle(surf, ORANGE, (int(self.x), int(self.y)), radius, 2)
        text = font_small.render(f"Flame Guard {remaining:.1f}s", True, ORANGE)
        surf.blit(text, (self.x - 60, self.y - self.radius - 10))


class EmberSpirit:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT - 150
        self.radius = 25
        self.target_x = self.x
        self.target_y = self.y
        self.speed = 6
        self.max_hp = 100
        self.hp = 100
        self.angle = 0
        self.remnants = []
        self.searing_chains = []
        self.sleight_of_fist = None
        self.flame_guard = None
        self.skill1_cooldown = 0
        self.skill2_cooldown = 0
        self.skill3_cooldown = 0
        self.skill4_cooldown = 0
        self.skill5_cooldown = 0
        self.skill6_cooldown = 0
        self.skill1_max_cd = 8000
        self.skill2_max_cd = 6000
        self.skill3_max_cd = 12000
        self.skill4_max_cd = 1000  
        self.skill5_max_cd = 6000
        self.skill6_max_cd = 10000

    def update(self, mouse_pos, enemies=None, bosses=None):
        mx, my = mouse_pos
        dx = mx - self.x
        dy = my - self.y
        self.angle = math.atan2(dy, dx)
        move_dx = self.target_x - self.x
        move_dy = self.target_y - self.y
        dist = math.hypot(move_dx, move_dy)
        if dist > self.speed:
            self.x += (move_dx / dist) * self.speed
            self.y += (move_dy / dist) * self.speed
        else:
            self.x = self.target_x
            self.y = self.target_y
        self.x = max(self.radius, min(WIDTH - self.radius, self.x))
        self.y = max(self.radius, min(HEIGHT - self.radius, self.y))
        now = pygame.time.get_ticks()

        for remnant in self.remnants[:]:
            remnant.update()
            if not remnant.active:
                self.remnants.remove(remnant)

        for chain in self.searing_chains[:]:
            chain.update()
            if not chain.active:
                self.searing_chains.remove(chain)

        if self.sleight_of_fist and not self.sleight_of_fist.active:
            self.sleight_of_fist = None

        if self.flame_guard:
            self.flame_guard.update(enemies, self.x, self.y)
            if not self.flame_guard.active:
                self.flame_guard = None

        if self.skill1_cooldown > 0 and now >= self.skill1_cooldown:
            self.skill1_cooldown = 0
        if self.skill2_cooldown > 0 and now >= self.skill2_cooldown:
            self.skill2_cooldown = 0
        if self.skill3_cooldown > 0 and now >= self.skill3_cooldown:
            self.skill3_cooldown = 0
        if self.skill4_cooldown > 0 and now >= self.skill4_cooldown:
            self.skill4_cooldown = 0
        if self.skill5_cooldown > 0 and now >= self.skill5_cooldown:
            self.skill5_cooldown = 0
        if self.skill6_cooldown > 0 and now >= self.skill6_cooldown:
            self.skill6_cooldown = 0

    def move_to(self, pos):
        self.target_x, self.target_y = pos

    def take_damage(self, damage):
        if self.flame_guard:
            
            damage = max(1, damage - 20)
        self.hp -= damage
        return self.hp <= 0

    def cast_skill1(self, enemies):
        now = pygame.time.get_ticks()
        if self.skill1_cooldown == 0:
            self.skill1_cooldown = now + self.skill1_max_cd
            self.searing_chains.append(SearingChains(self.x, self.y, enemies))
            if chain_sound:
                chain_sound.play()
            return True
        return False

    def cast_skill2(self, enemies):
        now = pygame.time.get_ticks()
        if self.skill2_cooldown == 0:
            self.skill2_cooldown = now + self.skill2_max_cd
            self.sleight_of_fist = SleightOfFist(self.x, self.y, enemies)
            return True
        return False

    def cast_skill3(self):
        now = pygame.time.get_ticks()
        if self.skill3_cooldown == 0 and not self.flame_guard:
            self.skill3_cooldown = now + self.skill3_max_cd
            self.flame_guard = FlameGuard(self.x, self.y)
            if flame_guard_sound:
                flame_guard_sound.play()
            return True
        return False

    def cast_skill4(self, mouse_pos):
        now = pygame.time.get_ticks()
        if self.skill4_cooldown == 0:
            self.skill4_cooldown = now + self.skill4_max_cd
            self.remnants.append(EmberRemnant(mouse_pos[0], mouse_pos[1]))
            return True
        return False

    def cast_skill5(self, mouse_pos, enemies, bosses):
        now = pygame.time.get_ticks()
        if self.skill5_cooldown == 0 and self.remnants:
            self.skill5_cooldown = now + self.skill5_max_cd
            
            closest = min(self.remnants, key=lambda r: math.hypot(r.x - mouse_pos[0], r.y - mouse_pos[1]))
            self.x = closest.x
            self.y = closest.y
            self.target_x = closest.x
            self.target_y = closest.y
            
            for enemy in enemies[:]:
                if math.hypot(enemy.x - self.x, enemy.y - self.y) < 350:
                    enemy.hit(damage=1500)
                    if enemy.hp <= 0:
                        enemies.remove(enemy)
            for boss in bosses[:]:
                if math.hypot(boss.x - self.x, boss.y - self.y) < 350:
                    boss.hit(damage=1500)
                    if boss.hp <= 0:
                        bosses.remove(boss)
            if blink_sound:
                blink_sound.play()
            return True
        return False

    def cast_skill6(self, enemies, bosses):
        now = pygame.time.get_ticks()
        if self.skill6_cooldown == 0:
            self.skill6_cooldown = now + self.skill6_max_cd
            if shiva_sound:
                shiva_sound.play()
            hit_count = 0
            for enemy in enemies[:]:
                dist = math.hypot(enemy.x - self.x, enemy.y - self.y)
                if dist < 250:
                    killed = enemy.hit(damage=450)
                    if killed:
                        enemies.remove(enemy)
                    hit_count += 1
            for boss in bosses[:]:
                dist = math.hypot(boss.x - self.x, boss.y - self.y)
                if dist < 250:
                    killed = boss.hit(damage=450)
                    if killed:
                        bosses.remove(boss)
                    hit_count += 1
            return hit_count
        return 0

    def draw(self, surf):
        bar_width = 200
        bar_height = 12
        hp_width = bar_width * (self.hp / self.max_hp)
        pygame.draw.rect(surf, RED, (self.x - bar_width // 2, self.y - self.radius - 15, bar_width, bar_height))
        pygame.draw.rect(surf, GREEN, (self.x - bar_width // 2, self.y - self.radius - 15, hp_width, bar_height))

        
        now = pygame.time.get_ticks()
        if self.skill1_cooldown > 0:
            remaining = max(0, (self.skill1_cooldown - now) // 1000 + 1)
            cd_text = font_small.render(f"Q:{remaining}", True, RED)
            surf.blit(cd_text, (self.x - 30, self.y - self.radius - 25))
        if self.skill2_cooldown > 0:
            remaining = max(0, (self.skill2_cooldown - now) // 1000 + 1)
            cd_text = font_small.render(f"W:{remaining}", True, RED)
            surf.blit(cd_text, (self.x - 15, self.y - self.radius - 25))
        if self.skill3_cooldown > 0:
            remaining = max(0, (self.skill3_cooldown - now) // 1000 + 1)
            cd_text = font_small.render(f"E:{remaining}", True, RED)
            surf.blit(cd_text, (self.x, self.y - self.radius - 25))
        if self.skill4_cooldown > 0:
            remaining = max(0, (self.skill4_cooldown - now) // 1000 + 1)
            cd_text = font_small.render(f"R:{remaining}", True, RED)
            surf.blit(cd_text, (self.x + 15, self.y - self.radius - 25))
        if self.skill5_cooldown > 0:
            remaining = max(0, (self.skill5_cooldown - now) // 1000 + 1)
            cd_text = font_small.render(f"Z:{remaining}", True, RED)
            surf.blit(cd_text, (self.x + 30, self.y - self.radius - 25))

        body_points = []
        for angle_offset in range(0, 360, 45):
            rad = math.radians(angle_offset + math.degrees(self.angle))
            x = self.x + math.cos(rad) * self.radius
            y = self.y + math.sin(rad) * self.radius
            body_points.append((x, y))
        pygame.draw.polygon(surf, EMBER_COLOR, body_points)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius - 4)

        eye_angle = self.angle
        eye_x = self.x + math.cos(eye_angle) * 14
        eye_y = self.y + math.sin(eye_angle) * 10
        pygame.draw.circle(surf, YELLOW, (int(eye_x), int(eye_y)), 6)
        pygame.draw.circle(surf, BLACK, (int(eye_x), int(eye_y)), 3)
        second_eye_x = self.x + math.cos(eye_angle + 0.3) * 14
        second_eye_y = self.y + math.sin(eye_angle + 0.3) * 10
        pygame.draw.circle(surf, YELLOW, (int(second_eye_x), int(second_eye_y)), 6)
        pygame.draw.circle(surf, BLACK, (int(second_eye_x), int(second_eye_y)), 3)
        pygame.draw.rect(surf, ORANGE, (self.x - 16, self.y - 25, 32, 14))

        for remnant in self.remnants:
            remnant.draw(surf)
        for chain in self.searing_chains:
            chain.draw(surf)
        if self.sleight_of_fist:
            self.sleight_of_fist.draw(surf)
        if self.flame_guard:
            self.flame_guard.draw(surf)



class Boss:
    def __init__(self, wave, player_x, player_y):
        self.x = random.randint(100, WIDTH - 100)
        self.y = random.randint(50, HEIGHT // 3)
        self.radius = 45
        self.base_speed = 0.6 + wave * 0.04
        self.speed = self.base_speed
        self.hp = 30000 + wave * 1500
        self.max_hp = 30000 + wave * 1500
        self.slowed = False
        self.slow_timer = 0
        self.damage = 40 + wave // 2
        self.angle = 0
        self.hypnotized = False
        self.hypnotize_timer = 0
        self.hypnotize_target = None
        self.blinded = False
        self.blind_timer = 0
        self.color = DARK_RED
        self.chained = False

    def update(self, player_x, player_y):
        now = pygame.time.get_ticks()
        if self.slowed and now > self.slow_timer:
            self.slowed = False
            self.speed = self.base_speed
        if self.blinded and now > self.blind_timer:
            self.blinded = False
        if self.hypnotized and now > self.hypnotize_timer:
            self.hypnotized = False
            self.hypnotize_target = None
        if not self.chained:
            self.speed = self.base_speed * 0.5 if self.slowed else self.base_speed
        if self.hypnotized and self.hypnotize_target:
            dx = self.hypnotize_target[0] - self.x
            dy = self.hypnotize_target[1] - self.y
            dist = math.hypot(dx, dy)
            if dist != 0:
                self.x += (dx / dist) * self.speed
                self.y += (dy / dist) * self.speed
        elif not self.chained:
            dx = player_x - self.x
            dy = player_y - self.y
            dist = math.hypot(dx, dy)
            if dist != 0:
                self.x += (dx / dist) * self.speed
                self.y += (dy / dist) * self.speed

    def draw(self, surf):
        hp_percent = self.hp / self.max_hp
        if hp_percent > 0.6:
            draw_color = DARK_RED
        elif hp_percent > 0.3:
            draw_color = ORANGE
        else:
            draw_color = RED
        if self.blinded:
            draw_color = GRAY
        pygame.draw.circle(surf, draw_color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, GOLD, (int(self.x), int(self.y)), self.radius - 3, 3)
        pygame.draw.circle(surf, BLACK, (int(self.x), int(self.y)), self.radius - 5)
        eye_x = self.x + math.cos(self.angle) * 22
        eye_y = self.y + math.sin(self.angle) * 18
        if self.hypnotized:
            pygame.draw.circle(surf, YELLOW, (int(eye_x), int(eye_y)), 9)
        else:
            pygame.draw.circle(surf, RED, (int(eye_x), int(eye_y)), 9)
        pygame.draw.circle(surf, BLACK, (int(eye_x), int(eye_y)), 5)
        second_eye_x = self.x + math.cos(self.angle + 0.5) * 22
        second_eye_y = self.y + math.sin(self.angle + 0.5) * 18
        if self.hypnotized:
            pygame.draw.circle(surf, YELLOW, (int(second_eye_x), int(second_eye_y)), 9)
        else:
            pygame.draw.circle(surf, RED, (int(second_eye_x), int(second_eye_y)), 9)
        pygame.draw.circle(surf, BLACK, (int(second_eye_x), int(second_eye_y)), 5)
        bar_width = self.radius * 2
        bar_height = 8
        hp_width = bar_width * (self.hp / self.max_hp)
        pygame.draw.rect(surf, RED, (self.x - self.radius, self.y - self.radius - 15, bar_width, bar_height))
        pygame.draw.rect(surf, GREEN, (self.x - self.radius, self.y - self.radius - 15, hp_width, bar_height))
        boss_text = font_small.render("BOSS", True, GOLD)
        surf.blit(boss_text, (self.x - 25, self.y - self.radius + 5))

    def hit(self, damage=1):
        self.hp -= damage
        if self.hp <= 0:
            return True
        return False


class Enemy:
    def __init__(self, wave, player_x, player_y):
        self.x = random.randint(30, WIDTH - 30)
        self.y = random.randint(30, HEIGHT // 3)
        self.radius = 22
        self.base_speed = 1.0 + wave * 0.1
        self.speed = self.base_speed
        self.hp = 8000 + wave * 500
        self.max_hp = 8000 + wave * 500
        self.slowed = False
        self.slow_timer = 0
        self.damage = 25 + wave // 3
        self.angle = 0
        self.hypnotized = False
        self.hypnotize_timer = 0
        self.hypnotize_target = None
        self.blinded = False
        self.blind_timer = 0
        self.color = GREEN
        self.hex_multiplier = 1
        self.hexed = False
        self.hex_timer = 0
        self.chained = False

    def update(self, player_x, player_y):
        now = pygame.time.get_ticks()
        if self.slowed and now > self.slow_timer:
            self.slowed = False
            self.speed = self.base_speed
        if self.blinded and now > self.blind_timer:
            self.blinded = False
        if self.hypnotized and now > self.hypnotize_timer:
            self.hypnotized = False
            self.hypnotize_target = None
        if self.hexed and now > self.hex_timer:
            self.hexed = False
            self.speed = self.base_speed
        if self.hexed or self.chained:
            self.speed = 0
        else:
            self.speed = self.base_speed * 0.3 if self.slowed else self.base_speed
        if self.hypnotized and self.hypnotize_target:
            dx = self.hypnotize_target[0] - self.x
            dy = self.hypnotize_target[1] - self.y
            dist = math.hypot(dx, dy)
            if dist != 0:
                self.x += (dx / dist) * self.speed
                self.y += (dy / dist) * self.speed
        elif not self.chained:
            dx = player_x - self.x
            dy = player_y - self.y
            dist = math.hypot(dx, dy)
            if dist != 0:
                self.x += (dx / dist) * self.speed
                self.y += (dy / dist) * self.speed

    def draw(self, surf):
        hp_percent = self.hp / self.max_hp
        if hp_percent > 0.7:
            draw_color = GREEN
        elif hp_percent > 0.3:
            draw_color = ORANGE
        else:
            draw_color = RED
        if self.blinded:
            draw_color = GRAY
        if self.hexed:
            draw_color = FROG_GREEN
        pygame.draw.circle(surf, draw_color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, BLACK, (int(self.x), int(self.y)), self.radius - 3)
        if self.hypnotized:
            pygame.draw.circle(surf, YELLOW, (int(self.x), int(self.y)), self.radius + 5, 2)
        if self.hexed:
            text = font_small.render("HEX", True, WHITE)
            surf.blit(text, (self.x - 20, self.y - self.radius - 10))
        bar_width = self.radius * 2
        bar_height = 6
        hp_width = bar_width * (self.hp / self.max_hp)
        pygame.draw.rect(surf, RED, (self.x - self.radius, self.y - self.radius - 10, bar_width, bar_height))
        pygame.draw.rect(surf, GREEN, (self.x - self.radius, self.y - self.radius - 10, hp_width, bar_height))

    def hit(self, damage=1):
        if self.hexed:
            damage *= 2
        self.hp -= damage
        if self.hp <= 0:
            return True
        return False



def draw_minimap(character, enemies, bosses, char_type):
    minimap_size = 180
    minimap_x = WIDTH - minimap_size - 10
    minimap_y = HEIGHT - minimap_size - 10
    pygame.draw.rect(screen, DARK_GRAY, (minimap_x, minimap_y, minimap_size, minimap_size))
    pygame.draw.rect(screen, WHITE, (minimap_x, minimap_y, minimap_size, minimap_size), 2)
    player_map_x = minimap_x + (character.x / WIDTH) * minimap_size
    player_map_y = minimap_y + (character.y / HEIGHT) * minimap_size
    if char_type == "Tinker":
        color = BLUE
    elif char_type == "KOTL":
        color = LIGHT_GOLD
    elif char_type == "Storm":
        color = LIGHTNING_BLUE
    elif char_type == "Shadow Fiend":
        color = SHADOW_COLOR
    elif char_type == "Ember Spirit":
        color = EMBER_COLOR
    else:
        color = INVOKER_COLOR
    pygame.draw.circle(screen, color, (int(player_map_x), int(player_map_y)), 4)
    for enemy in enemies:
        enemy_map_x = minimap_x + (enemy.x / WIDTH) * minimap_size
        enemy_map_y = minimap_y + (enemy.y / HEIGHT) * minimap_size
        pygame.draw.circle(screen, RED, (int(enemy_map_x), int(enemy_map_y)), 2)
    for boss in bosses:
        boss_map_x = minimap_x + (boss.x / WIDTH) * minimap_size
        boss_map_y = minimap_y + (boss.y / HEIGHT) * minimap_size
        pygame.draw.circle(screen, GOLD, (int(boss_map_x), int(boss_map_y)), 5)


def game_over_screen(score, wave_number):
    waiting = True
    while waiting:
        screen.fill(DARK_GRAY)
        mouse_pos = pygame.mouse.get_pos()
        title = font_big.render("GAME OVER", True, RED)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 100))
        score_text = font.render(f"Score: {score}", True, WHITE)
        wave_text = font.render(f"Wave: {wave_number}", True, WHITE)
        screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, HEIGHT // 2 - 20))
        screen.blit(wave_text, (WIDTH // 2 - wave_text.get_width() // 2, HEIGHT // 2 + 20))
        button_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 80, 200, 50)
        button_color = GREEN if button_rect.collidepoint(mouse_pos) else GRAY
        pygame.draw.rect(screen, button_color, button_rect)
        pygame.draw.rect(screen, WHITE, button_rect, 2)
        restart_text = font.render("RESTART", True, WHITE)
        screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 95))
        menu_text = font.render("MAIN MENU", True, WHITE)
        menu_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 150, 200, 50)
        menu_color = BLUE if menu_rect.collidepoint(mouse_pos) else GRAY
        pygame.draw.rect(screen, menu_color, menu_rect)
        pygame.draw.rect(screen, WHITE, menu_rect, 2)
        screen.blit(menu_text, (WIDTH // 2 - menu_text.get_width() // 2, HEIGHT // 2 + 165))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False, False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return True, False
                if event.key == pygame.K_ESCAPE:
                    return False, True
            if event.type == pygame.MOUSEBUTTONDOWN:
                if button_rect.collidepoint(mouse_pos):
                    return True, False
                if menu_rect.collidepoint(mouse_pos):
                    return False, True
    return False, False


def draw_map():
    screen.fill(DARK_GRAY)
    for x in range(0, WIDTH, 80):
        for y in range(0, HEIGHT, 80):
            color = (50, 50, 60) if (x + y) % 160 == 0 else (45, 45, 55)
            pygame.draw.rect(screen, color, (x, y, 80, 80))


def singleplayer_game(character_name):
    if character_name == "Tinker":
        character = Tinker()
        char_type = "Tinker"
    elif character_name == "KOTL":
        character = KOTL()
        char_type = "KOTL"
    elif character_name == "Storm":
        character = StormSpirit()
        char_type = "Storm"
    elif character_name == "Shadow Fiend":
        character = ShadowFiend()
        char_type = "Shadow Fiend"
    elif character_name == "Ember Spirit":
        character = EmberSpirit()
        char_type = "Ember Spirit"
    else:
        character = Invoker()
        char_type = "Invoker"

    enemies = []
    bosses = []
    rockets = []
    score = 0
    wave_number = 1
    enemies_to_spawn = 5
    spawn_timer = 0
    damage_timer = 0
    boss_spawned = False
    click_anim = ClickAnimation()
    game_active = True
    waiting_for_game_over = False
    paused = False
    in_settings = False
    settings_menu = None
    charging_skill1 = False

    while game_active:
        draw_map()
        mouse_pos = pygame.mouse.get_pos()
        now = pygame.time.get_ticks()

        if damage_timer <= 0 and not waiting_for_game_over and not paused and not in_settings:
            for enemy in enemies[:]:
                if math.hypot(character.x - enemy.x, character.y - enemy.y) < character.radius + enemy.radius:
                    if character.take_damage(enemy.damage):
                        waiting_for_game_over = True
                        break
                    damage_timer = 50
            for boss in bosses[:]:
                if math.hypot(character.x - boss.x, character.y - boss.y) < character.radius + boss.radius:
                    if character.take_damage(boss.damage):
                        waiting_for_game_over = True
                        break
                    damage_timer = 50
        else:
            damage_timer -= 1

        if character.hp <= 0:
            waiting_for_game_over = True

        if waiting_for_game_over:
            restart, to_menu = game_over_screen(score, wave_number)
            if to_menu:
                return True
            if restart:
                waiting_for_game_over = False
                if character_name == "Tinker":
                    character = Tinker()
                elif character_name == "KOTL":
                    character = KOTL()
                elif character_name == "Storm":
                    character = StormSpirit()
                elif character_name == "Shadow Fiend":
                    character = ShadowFiend()
                elif character_name == "Ember Spirit":
                    character = EmberSpirit()
                else:
                    character = Invoker()
                rockets = []
                enemies = []
                bosses = []
                score = 0
                wave_number = 1
                enemies_to_spawn = 5
                spawn_timer = 0
                damage_timer = 0
                boss_spawned = False
                continue

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if in_settings:
                        in_settings = False
                        paused = True
                    else:
                        paused = not paused
                if not paused and not in_settings:
                    if char_type == "Tinker":
                        if event.key == key_bindings['skill1']:
                            rockets_list = character.cast_skill1()
                            if rockets_list:
                                rockets.extend(rockets_list)
                        if event.key == key_bindings['skill2']:
                            score += character.cast_skill2(enemies, bosses) * 500
                        if event.key == key_bindings['skill3']:
                            character.cast_skill3()
                        if event.key == key_bindings['skill4']:
                            character.cast_skill4()
                        if event.key == key_bindings['skill5']:
                            if character.cast_skill5(mouse_pos, enemies, bosses):
                                pass
                        if event.key == key_bindings['skill6']:
                            score += character.cast_skill6(enemies, bosses) * 50
                    elif char_type == "KOTL":
                        if event.key == key_bindings['skill1']:
                            character.start_charge_skill1()
                            charging_skill1 = True
                        if event.key == key_bindings['skill2']:
                            character.cast_skill2(mouse_pos, enemies)
                        if event.key == key_bindings['skill3']:
                            character.cast_skill3()
                        if event.key == key_bindings['skill4']:
                            character.cast_skill4(mouse_pos)
                        if event.key == key_bindings['skill5']:
                            character.cast_skill5(mouse_pos, enemies)
                        if event.key == key_bindings['skill6']:
                            character.cast_skill6(mouse_pos, enemies)
                    elif char_type == "Storm":
                        if event.key == key_bindings['skill1']:
                            character.cast_skill1()
                        if event.key == key_bindings['skill2']:
                            character.cast_skill2(mouse_pos, enemies)
                        if event.key == key_bindings['skill3']:
                            character.cast_skill3(mouse_pos, enemies)
                        if event.key == key_bindings['skill4']:
                            character.cast_skill4(mouse_pos)
                        if event.key == key_bindings['skill5']:
                            character.cast_skill5(mouse_pos, enemies)
                        if event.key == key_bindings['skill6']:
                            character.cast_skill6(mouse_pos, enemies)
                    elif char_type == "Shadow Fiend":
                        if event.key == key_bindings['skill1']:
                            character.cast_skill1(1)
                        if event.key == key_bindings['skill2']:
                            character.cast_skill2(2)
                        if event.key == key_bindings['skill3']:
                            character.cast_skill3(3)
                        if event.key == key_bindings['skill4']:
                            character.cast_skill4_requiem()
                        if event.key == key_bindings['skill5']:
                            character.cast_skill5_blink(mouse_pos)
                        if event.key == key_bindings['skill6']:
                            character.cast_skill6_refresher()
                    elif char_type == "Ember Spirit":
                        if event.key == key_bindings['skill1']:
                            character.cast_skill1(enemies)
                        if event.key == key_bindings['skill2']:
                            character.cast_skill2(enemies)
                        if event.key == key_bindings['skill3']:
                            character.cast_skill3()
                        if event.key == key_bindings['skill4']:
                            character.cast_skill4(mouse_pos)
                        if event.key == key_bindings['skill5']:
                            character.cast_skill5(mouse_pos, enemies, bosses)
                        if event.key == key_bindings['skill6']:
                            score += character.cast_skill6(enemies, bosses) * 50
                    elif char_type == "Invoker":
                        if event.key == key_bindings['skill1']:
                            character.cast_skill1()
                        if event.key == key_bindings['skill2']:
                            character.cast_skill2()
                        if event.key == key_bindings['skill3']:
                            character.cast_skill3()
                        if event.key == key_bindings['skill4']:
                            character.cast_skill4(mouse_pos)
                        if event.key == key_bindings['skill5']:
                            character.cast_skill5(mouse_pos, enemies, bosses)
                        if event.key == key_bindings['skill6']:
                            character.cast_skill6()
            if event.type == pygame.KEYUP and char_type == "KOTL":
                if event.key == key_bindings['skill1'] and charging_skill1:
                    character.release_skill1(mouse_pos)
                    charging_skill1 = False
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == key_bindings[
                'move'] and not paused and not in_settings:
                character.move_to(mouse_pos)
                click_anim.start(mouse_pos[0], mouse_pos[1])

        if in_settings and settings_menu:
            settings_menu.update(mouse_pos, pygame.mouse.get_pressed())
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False
                settings_menu.handle_event(event, mouse_pos)
            settings_menu.draw(screen)
            pygame.display.flip()
            clock.tick(60)
            continue

        if paused:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            title = font_big.render("PAUSED", True, GOLD)
            screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 200))
            resume_rect = pygame.Rect(WIDTH // 2 - 125, HEIGHT // 2 - 110, 250, 60)
            main_menu_rect = pygame.Rect(WIDTH // 2 - 125, HEIGHT // 2 + 50, 250, 60)
            resume_color = DARK_BROWN if not resume_rect.collidepoint(mouse_pos) else BROWN
            main_menu_color = DARK_BROWN if not main_menu_rect.collidepoint(mouse_pos) else BROWN
            pygame.draw.rect(screen, resume_color, resume_rect)
            pygame.draw.rect(screen, GOLD, resume_rect, 2)
            resume_text = font.render("Resume", True, WHITE)
            screen.blit(resume_text, (resume_rect.centerx - resume_text.get_width() // 2, resume_rect.centery - 15))
            pygame.draw.rect(screen, main_menu_color, main_menu_rect)
            pygame.draw.rect(screen, GOLD, main_menu_rect, 2)
            main_menu_text = font.render("Main Menu", True, WHITE)
            screen.blit(main_menu_text,
                        (main_menu_rect.centerx - main_menu_text.get_width() // 2, main_menu_rect.centery - 15))
            mouse_click = pygame.mouse.get_pressed()
            if mouse_click[0]:
                if resume_rect.collidepoint(mouse_pos):
                    paused = False
                elif main_menu_rect.collidepoint(mouse_pos):
                    return True
            pygame.display.flip()
            clock.tick(60)
            continue

        if char_type in ["Shadow Fiend", "Storm", "Ember Spirit", "Invoker"]:
            character.update(mouse_pos, enemies, bosses)
        else:
            character.update(mouse_pos)

        if char_type == "Tinker":
            for rocket in rockets[:]:
                rocket.update(enemies, bosses)
                hit, killed, target, is_boss = rocket.check_hit(enemies, bosses)
                if hit:
                    if rocket in rockets:
                        rockets.remove(rocket)
                        if is_boss:
                            score += 800
                        else:
                            score += 80
                        if killed:
                            if is_boss and target in bosses:
                                bosses.remove(target)
                                score += 5000
                            elif not is_boss and target in enemies:
                                enemies.remove(target)
                if rocket.x < -100 or rocket.x > WIDTH + 100 or rocket.y < -100 or rocket.y > HEIGHT + 100:
                    if rocket in rockets:
                        rockets.remove(rocket)

        if char_type == "KOTL":
            if character.will_o_wisp:
                character.will_o_wisp.update(enemies)
            for wave in character.waves[:]:
                for enemy in enemies[:]:
                    if math.hypot(wave.x - enemy.x, wave.y - enemy.y) < wave.radius + enemy.radius:
                        enemy.hit(damage=wave.damage)
                        if enemy.hp <= 0:
                            enemies.remove(enemy)
                            score += 100
                    for boss in bosses[:]:
                        if math.hypot(wave.x - boss.x, wave.y - boss.y) < wave.radius + boss.radius:
                            boss.hit(damage=wave.damage)
                            if boss.hp <= 0:
                                bosses.remove(boss)
                                score += 500
            for bolt in character.dagon_bolts[:]:
                bolt.update()
                if not bolt.active:
                    character.dagon_bolts.remove(bolt)
                    score += 400

        if char_type == "Storm":
            for remnant in character.remnants[:]:
                remnant.update(enemies)
                if not remnant.active:
                    character.remnants.remove(remnant)
                    score += 600
            for overload in character.overloads[:]:
                overload.update()
                if not overload.active:
                    character.overloads.remove(overload)
                    score += 500
            for vortex in character.vortices[:]:
                vortex.update()
                if not vortex.active:
                    character.vortices.remove(vortex)

        if char_type == "Shadow Fiend":
            for raze in character.razes[:]:
                raze.check_hit(enemies, bosses)
                character.razes.remove(raze)
                score += 200
            for soul in character.requiem_souls[:]:
                soul.update(character.x, character.y)
                soul.check_hit(enemies, bosses)
                if not soul.active:
                    if soul in character.requiem_souls:
                        character.requiem_souls.remove(soul)
                        score += 150

        if char_type == "Ember Spirit":
            
            pass

        if char_type == "Invoker":
            for spell in character.active_spells[:]:
                score += spell.check_hit(enemies, bosses) * 100
                if not spell.active:
                    character.active_spells.remove(spell)

        for enemy in enemies[:]:
            enemy.update(character.x, character.y)
            if enemy.blinded and random.random() < 0.7:
                continue
        for boss in bosses[:]:
            boss.update(character.x, character.y)

        if len(enemies) == 0 and len(bosses) == 0 and enemies_to_spawn == 0:
            wave_number += 1
            enemies_to_spawn = 5 + wave_number * 2
            score += 500 * wave_number
            character.hp = min(character.max_hp, character.hp + 20)
            if char_type == "Tinker":
                character.skill1_cooldown = 0
                character.skill2_cooldown = 0
                character.skill3_cooldown = 0
                character.skill5_cooldown = 0
                character.skill6_cooldown = 0
            elif char_type == "KOTL":
                character.skill1_cooldown = 0
                character.skill2_cooldown = 0
                character.skill3_cooldown = 0
                character.skill4_cooldown = 0
                character.skill5_cooldown = 0
                character.skill6_cooldown = 0
            elif char_type == "Storm":
                character.skill1_cooldown = 0
                character.skill2_cooldown = 0
                character.skill3_cooldown = 0
                character.skill5_cooldown = 0
                character.skill6_cooldown = 0
            elif char_type == "Shadow Fiend":
                character.q_cooldown = 0
                character.w_cooldown = 0
                character.e_cooldown = 0
                character.r_cooldown = 0
                character.z_cooldown = 0
                character.x_cooldown = 0
            elif char_type in ["Ember Spirit", "Invoker"]:
                character.skill1_cooldown = 0
                character.skill2_cooldown = 0
                character.skill3_cooldown = 0
                character.skill4_cooldown = 0
                character.skill5_cooldown = 0
                character.skill6_cooldown = 0
            boss_spawned = False

        if enemies_to_spawn > 0 and spawn_timer <= 0:
            enemies.append(Enemy(wave_number, character.x, character.y))
            enemies_to_spawn -= 1
            spawn_timer = 25
        if spawn_timer > 0:
            spawn_timer -= 1

        if not boss_spawned and wave_number >= 2 and len(bosses) == 0 and wave_number % 3 == 0:
            bosses.append(Boss(wave_number, character.x, character.y))
            boss_spawned = True

        character.draw(screen)
        if char_type == "Tinker":
            for rocket in rockets:
                rocket.draw(screen)
        for enemy in enemies:
            enemy.draw(screen)
        for boss in bosses:
            boss.draw(screen)

        click_anim.draw(screen)
        draw_minimap(character, enemies, bosses, char_type)

        screen.blit(font.render(f"Score: {score}", True, WHITE), (10, 10))
        screen.blit(font.render(f"Wave: {wave_number}", True, WHITE), (10, 50))
        screen.blit(font.render(f"HP: {character.hp}", True, RED if character.hp < 30 else WHITE), (10, 90))

        hp_bar_width = 300
        hp_bar_height = 20
        hp_width = hp_bar_width * (character.hp / character.max_hp)
        pygame.draw.rect(screen, RED, (WIDTH // 2 - hp_bar_width // 2, 10, hp_bar_width, hp_bar_height))
        pygame.draw.rect(screen, GREEN, (WIDTH // 2 - hp_bar_width // 2, 10, hp_width, hp_bar_height))

        
        cd_y = 50
        cd_x = WIDTH - 150

        if char_type == "Tinker":
            if character.skill1_cooldown > 0:
                remaining = max(0, (character.skill1_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"Q: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill2_cooldown > 0:
                remaining = max(0, (character.skill2_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"W: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill3_cooldown > 0:
                remaining = max(0, (character.skill3_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"E: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill4_cooldown > 0:
                remaining = max(0, (character.skill4_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"R: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill5_cooldown > 0:
                remaining = max(0, (character.skill5_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"Z: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill6_cooldown > 0:
                remaining = max(0, (character.skill6_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"X: {remaining}s", True, RED), (cd_x, cd_y))
        elif char_type == "Invoker":
            if character.skill4_cooldown > 0:
                remaining = max(0, (character.skill4_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"R(Invoke): {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill5_cooldown > 0:
                remaining = max(0, (character.skill5_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"Z(Blink): {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill6_cooldown > 0:
                remaining = max(0, (character.skill6_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"X(Refresh): {remaining}s", True, RED), (cd_x, cd_y))
        elif char_type == "Ember Spirit":
            if character.skill1_cooldown > 0:
                remaining = max(0, (character.skill1_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"Q: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill2_cooldown > 0:
                remaining = max(0, (character.skill2_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"W: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill3_cooldown > 0:
                remaining = max(0, (character.skill3_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"E: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill4_cooldown > 0:
                remaining = max(0, (character.skill4_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"R: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill5_cooldown > 0:
                remaining = max(0, (character.skill5_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"Z: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill6_cooldown > 0:
                remaining = max(0, (character.skill6_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"X: {remaining}s", True, RED), (cd_x, cd_y))
        elif char_type == "Storm":
            if character.skill1_cooldown > 0:
                remaining = max(0, (character.skill1_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"Q: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill2_cooldown > 0:
                remaining = max(0, (character.skill2_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"W: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill3_cooldown > 0:
                remaining = max(0, (character.skill3_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"E: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill4_cooldown > 0:
                remaining = max(0, (character.skill4_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"R: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill5_cooldown > 0:
                remaining = max(0, (character.skill5_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"Z: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill6_cooldown > 0:
                remaining = max(0, (character.skill6_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"X: {remaining}s", True, RED), (cd_x, cd_y))
        elif char_type == "Shadow Fiend":
            if character.q_cooldown > 0:
                remaining = max(0, (character.q_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"Q: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.w_cooldown > 0:
                remaining = max(0, (character.w_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"W: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.e_cooldown > 0:
                remaining = max(0, (character.e_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"E: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.r_cooldown > 0:
                remaining = max(0, (character.r_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"R: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.z_cooldown > 0:
                remaining = max(0, (character.z_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"Z: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.x_cooldown > 0:
                remaining = max(0, (character.x_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"X: {remaining}s", True, RED), (cd_x, cd_y))
        elif char_type == "KOTL":
            if character.skill1_cooldown > 0:
                remaining = max(0, (character.skill1_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"Q: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill2_cooldown > 0:
                remaining = max(0, (character.skill2_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"W: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill3_cooldown > 0:
                remaining = max(0, (character.skill3_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"E: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill4_cooldown > 0:
                remaining = max(0, (character.skill4_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"R: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill5_cooldown > 0:
                remaining = max(0, (character.skill5_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"Z: {remaining}s", True, RED), (cd_x, cd_y))
                cd_y += 25
            if character.skill6_cooldown > 0:
                remaining = max(0, (character.skill6_cooldown - now) // 1000 + 1)
                screen.blit(font_small.render(f"X: {remaining}s", True, RED), (cd_x, cd_y))

        move_key = "RMB" if key_bindings['move'] == 3 else pygame.key.name(key_bindings['move'])
        if char_type == "Tinker":
            tips = [
                f"{move_key} - move",
                f"{pygame.key.name(key_bindings['skill1'])} - Rockets",
                f"{pygame.key.name(key_bindings['skill2'])} - Laser",
                f"{pygame.key.name(key_bindings['skill3'])} - Matrix",
                f"{pygame.key.name(key_bindings['skill4'])} - Rearm",
                f"{pygame.key.name(key_bindings['skill5'])} - Blink",
                f"{pygame.key.name(key_bindings['skill6'])} - Shiva"
            ]
        elif char_type == "KOTL":
            tips = [
                f"{move_key} - move",
                f"{pygame.key.name(key_bindings['skill1'])} - Illuminate",
                f"{pygame.key.name(key_bindings['skill2'])} - Blinding Light",
                f"{pygame.key.name(key_bindings['skill3'])} - Chakra",
                f"{pygame.key.name(key_bindings['skill4'])} - Will-O-Wisp",
                f"{pygame.key.name(key_bindings['skill5'])} - Dagon",
                f"{pygame.key.name(key_bindings['skill6'])} - Hex"
            ]
        elif char_type == "Storm":
            tips = [
                f"{move_key} - move",
                f"{pygame.key.name(key_bindings['skill1'])} - Remnant",
                f"{pygame.key.name(key_bindings['skill2'])} - Vortex",
                f"{pygame.key.name(key_bindings['skill3'])} - Overload",
                f"{pygame.key.name(key_bindings['skill4'])} - Ball Lightning",
                f"{pygame.key.name(key_bindings['skill5'])} - Dagon",
                f"{pygame.key.name(key_bindings['skill6'])} - Hex"
            ]
        elif char_type == "Ember Spirit":
            tips = [
                f"{move_key} - move",
                f"{pygame.key.name(key_bindings['skill1'])} - Searing Chains",
                f"{pygame.key.name(key_bindings['skill2'])} - Sleight of Fist",
                f"{pygame.key.name(key_bindings['skill3'])} - Flame Guard",
                f"{pygame.key.name(key_bindings['skill4'])} - Place Remnant",
                f"{pygame.key.name(key_bindings['skill5'])} - Dash to Remnant",
                f"{pygame.key.name(key_bindings['skill6'])} - Shiva's Guard"
            ]
        elif char_type == "Invoker":
            tips = [
                f"{move_key} - move",
                f"{pygame.key.name(key_bindings['skill1'])} - Quas (blue orb)",
                f"{pygame.key.name(key_bindings['skill2'])} - Wex (red orb)",
                f"{pygame.key.name(key_bindings['skill3'])} - Exort (yellow orb)",
                f"{pygame.key.name(key_bindings['skill4'])} - Invoke Spell",
                f"{pygame.key.name(key_bindings['skill5'])} - Blink",
                f"{pygame.key.name(key_bindings['skill6'])} - Refresher Orb"
            ]
        else:
            tips = [
                f"{move_key} - move",
                f"{pygame.key.name(key_bindings['skill1'])} - Raze",
                f"{pygame.key.name(key_bindings['skill2'])} - Raze",
                f"{pygame.key.name(key_bindings['skill3'])} - Raze",
                f"{pygame.key.name(key_bindings['skill4'])} - Requiem",
                f"{pygame.key.name(key_bindings['skill5'])} - Blink",
                f"{pygame.key.name(key_bindings['skill6'])} - Refresher"
            ]
        for i, tip in enumerate(tips):
            screen.blit(font_small.render(tip, True, WHITE), (10, HEIGHT - 180 + i * 20))

        screen.blit(font_small.render("ESC - Menu", True, YELLOW), (WIDTH - 150, HEIGHT - 30))

        pygame.display.flip()
        clock.tick(60)

    return False


def main_menu():
    settings_menu = SettingsMenu()
    multiplayer_menu = MultiplayerMenu()
    character_select = CharacterSelectMenu()
    buttons = [
        Button(WIDTH // 2, 350, 300, 60, "Singleplayer", DARK_BROWN, BROWN),
        Button(WIDTH // 2, 430, 300, 60, "Multiplayer", DARK_BROWN, BROWN),
        Button(WIDTH // 2, 510, 300, 60, "Settings", DARK_BROWN, BROWN),
        Button(WIDTH // 2, 590, 300, 60, "Quit", DARK_BROWN, BROWN)
    ]

    def start_single():
        character_select.active = True

    def open_settings():
        settings_menu.active = True

    def open_multiplayer():
        multiplayer_menu.active = True

    def quit_game():
        nonlocal running
        running = False

    buttons[0].action = start_single
    buttons[1].action = open_multiplayer
    buttons[2].action = open_settings
    buttons[3].action = quit_game

    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()

        if character_select.active:
            character_select.update(mouse_pos, mouse_pressed)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    return
                result = character_select.handle_event(event)
                if result == "Tinker":
                    singleplayer_game("Tinker")
                    character_select.active = False
                elif result == "KOTL":
                    singleplayer_game("KOTL")
                    character_select.active = False
                elif result == "Storm":
                    singleplayer_game("Storm")
                    character_select.active = False
                elif result == "Shadow Fiend":
                    singleplayer_game("Shadow Fiend")
                    character_select.active = False
                elif result == "Ember Spirit":
                    singleplayer_game("Ember Spirit")
                    character_select.active = False
                elif result == "Invoker":
                    singleplayer_game("Invoker")
                    character_select.active = False
            character_select.draw(screen)
            pygame.display.flip()
            clock.tick(60)
            continue

        if settings_menu.active:
            settings_menu.update(mouse_pos, mouse_pressed)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    return
                settings_menu.handle_event(event, mouse_pos)
            settings_menu.draw(screen)
            pygame.display.flip()
            clock.tick(60)
            continue

        if multiplayer_menu.active:
            multiplayer_menu.update(mouse_pos, mouse_pressed)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    return
                multiplayer_menu.handle_event(event)
            multiplayer_menu.draw(screen)
            pygame.display.flip()
            clock.tick(60)
            continue

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                for button in buttons:
                    button.check_click(mouse_pos)

        mouse_pos = pygame.mouse.get_pos()
        for button in buttons:
            button.update(mouse_pos)

        screen.fill(DARK_GRAY)
        title = font_title.render("DOTO 2", True, GOLD)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 150))

        for button in buttons:
            button.draw(screen)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main_menu()
