import pygame
import math
import random
import os
import json
import sys

pygame.init()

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
LIGHT_BLUE = (173, 216, 230)
DARK_RED = (139, 0, 0)
GOLD = (255, 215, 0)
BROWN = (101, 67, 33)
DARK_BROWN = (61, 43, 31)
LIGHT_GOLD = (255, 235, 150)
FROG_GREEN = (50, 200, 50)
SHADOW_COLOR = (80, 0, 100)

key_bindings = {
    'move': 3,
    'skill1': pygame.K_q,
    'skill2': pygame.K_w,
    'skill3': pygame.K_e,
    'skill4': pygame.K_r,
    'skill5': pygame.K_z,
    'skill6': pygame.K_x
}

config_file = 'config.json'


def load_config():
    global key_bindings
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
                if 'key_bindings' in config:
                    key_bindings.update(config['key_bindings'])
        except Exception:
            pass


def save_config():
    config = {'key_bindings': key_bindings}
    with open(config_file, 'w') as f:
        json.dump(config, f)


load_config()


def move_key_name():
    return "RMB" if key_bindings['move'] == 3 else pygame.key.name(key_bindings['move'])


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
            elapsed = pygame.time.get_ticks() - self.start_time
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


class CharacterCard:
    def __init__(self, name, x, y, color, description):
        self.name = name
        self.x = x
        self.y = y
        self.radius = 55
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
        name_rect = name_surf.get_rect(center=(self.x, self.y + self.radius + 25))
        surf.blit(name_surf, name_rect)
        if self.hovered:
            desc_lines = [line.strip() for line in self.description.split('|')]
            total_height = len(desc_lines) * 22
            start_y = self.y - self.radius - 25 - total_height
            for i, line in enumerate(desc_lines):
                desc_surf = font_small.render(line, True, LIGHT_GOLD)
                desc_rect = desc_surf.get_rect(center=(self.x, start_y + i * 22))
                surf.blit(desc_surf, desc_rect)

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
        self.waiting_for_key = None
        self.waiting_for_skill = None
        self.setup_ui()

    def setup_ui(self):
        self.buttons = []
        keys_y = 180
        skill_names = ['Skill 1 (Q)', 'Skill 2 (W)', 'Skill 3 (E)', 'Skill 4 (R)', 'Skill 5 (Z)', 'Skill 6 (X)']
        skill_keys = ['skill1', 'skill2', 'skill3', 'skill4', 'skill5', 'skill6']
        for i, (name, key) in enumerate(zip(skill_names, skill_keys)):
            key_name = pygame.key.name(key_bindings[key])
            btn = Button(WIDTH // 2, keys_y + i * 55, 350, 40, f"{name}: {key_name}", DARK_BROWN, BROWN,
                         lambda k=key, n=name: self.start_key_binding(k, n))
            self.buttons.append(btn)
        move_btn = Button(WIDTH // 2, keys_y + 6 * 55, 350, 40, f"Move: {move_key_name()}",
                           DARK_BROWN, BROWN, lambda: self.start_key_binding('move', 'Move'))
        self.buttons.append(move_btn)
        self.buttons.append(Button(WIDTH // 2, HEIGHT - 100, 200, 50, "Back", DARK_BROWN, BROWN, self.close))

    def start_key_binding(self, key, display_name):
        self.waiting_for_key = key
        self.waiting_for_skill = display_name

    def update(self, mouse_pos, mouse_pressed):
        for button in self.buttons:
            button.update(mouse_pos)

    def handle_event(self, event, mouse_pos):
        if self.waiting_for_key:
            if event.type == pygame.KEYDOWN and event.key != pygame.K_ESCAPE:
                key_bindings[self.waiting_for_key] = event.key
                self.waiting_for_key = None
                self.waiting_for_skill = None
                save_config()
                self.setup_ui()
                return True
            elif event.type == pygame.MOUSEBUTTONDOWN and self.waiting_for_key == 'move':
                key_bindings['move'] = event.button
                self.waiting_for_key = None
                self.waiting_for_skill = None
                save_config()
                self.setup_ui()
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
        surf.blit(title, (WIDTH // 2 - title.get_width() // 2, 60))
        for button in self.buttons:
            button.draw(surf)
        if self.waiting_for_key:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            surf.blit(overlay, (0, 0))
            text1 = font_big.render("Press any key for", True, YELLOW)
            text2 = font_big.render(f"{self.waiting_for_skill}", True, GOLD)
            text3 = font_small.render("...", True, WHITE)
            surf.blit(text1, (WIDTH // 2 - text1.get_width() // 2, HEIGHT // 2 - 90))
            surf.blit(text2, (WIDTH // 2 - text2.get_width() // 2, HEIGHT // 2))
            surf.blit(text3, (WIDTH // 2 - 10, HEIGHT // 2 + 80))

    def close(self):
        save_config()
        self.active = False


class MultiplayerMenu:
    def __init__(self):
        self.active = False
        self.back_button = Button(WIDTH // 2, HEIGHT - 100, 200, 50, "Back", DARK_BROWN, BROWN, self.close)

    def update(self, mouse_pos, mouse_pressed):
        self.back_button.update(mouse_pos)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and self.back_button.hovered:
            self.close()

    def draw(self, surf):
        surf.fill(DARK_GRAY)
        title = font_big.render("MULTIPLAYER", True, GOLD)
        surf.blit(title, (WIDTH // 2 - title.get_width() // 2, 100))
        coming_soon = font_big.render("COMING SOON", True, RED)
        surf.blit(coming_soon, (WIDTH // 2 - coming_soon.get_width() // 2, HEIGHT // 2 - 50))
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
            "Shadow Fiend": "Nevermore|Razes, Requiem|Shadow damage"
        }
        colors = {
            "Tinker": BLUE,
            "KOTL": LIGHT_GOLD,
            "Shadow Fiend": SHADOW_COLOR
        }
        names = ["Tinker", "KOTL", "Shadow Fiend"]
        center_x, center_y = WIDTH // 2, HEIGHT // 2
        spacing = 320
        xs = [center_x - spacing, center_x, center_x + spacing]
        self.cards = [CharacterCard(name, x, center_y, colors[name], descriptions[name]) for name, x in
                      zip(names, xs)]
        self.back_button = Button(WIDTH // 2, HEIGHT - 60, 200, 50, "Back", DARK_BROWN, BROWN, self.close)

    def update(self, mouse_pos, mouse_pressed):
        for card in self.cards:
            card.update(mouse_pos)
            if card.check_click(mouse_pos):
                self.selected_character = card.name
        self.back_button.update(mouse_pos)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_button.hovered:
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
        self.back_button.draw(surf)
        if self.selected_character:
            select_text = font.render(f"Selected: {self.selected_character}", True, GREEN)
            surf.blit(select_text, (WIDTH // 2 - select_text.get_width() // 2, HEIGHT - 170))
        instruction = font_small.render("Double click to select", True, YELLOW)
        surf.blit(instruction, (WIDTH // 2 - instruction.get_width() // 2, HEIGHT - 125))

    def close(self):
        self.active = False


class Mob:
    def __init__(self, x, y, radius, hp, speed, damage, slow_factor=0.5):
        self.x = x
        self.y = y
        self.radius = radius
        self.hp = hp
        self.max_hp = hp
        self.base_speed = speed
        self.speed = speed
        self.damage = damage
        self.slow_factor = slow_factor
        self.slowed = False
        self.slow_timer = 0
        self.hypnotized = False
        self.hypnotize_timer = 0
        self.hypnotize_target = None
        self.blinded = False
        self.blind_timer = 0
        self.hexed = False
        self.hex_timer = 0
        self.angle = 0
        self.color = WHITE

    def update_status(self):
        now = pygame.time.get_ticks()
        if self.slowed and now > self.slow_timer:
            self.slowed = False
        if self.blinded and now > self.blind_timer:
            self.blinded = False
        if self.hypnotized and now > self.hypnotize_timer:
            self.hypnotized = False
            self.hypnotize_target = None
        if self.hexed and now > self.hex_timer:
            self.hexed = False
        if self.hexed:
            self.speed = 0
        else:
            self.speed = self.base_speed * self.slow_factor if self.slowed else self.base_speed

    def chase(self, target_x, target_y):
        if self.hypnotized and self.hypnotize_target:
            target_x, target_y = self.hypnotize_target
        dx = target_x - self.x
        dy = target_y - self.y
        dist = math.hypot(dx, dy)
        if dist != 0:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed

    def hit(self, damage=1):
        if self.hexed:
            damage *= 2
        self.hp -= damage
        return self.hp <= 0


class Enemy(Mob):
    def __init__(self, wave, player_x, player_y):
        x = random.randint(30, WIDTH - 30)
        y = random.randint(30, HEIGHT // 3)
        hp = 8000 + wave * 500
        speed = 1.0 + wave * 0.1
        damage = 25 + wave // 3
        super().__init__(x, y, 22, hp, speed, damage, slow_factor=0.3)
        self.color = GREEN

    def update(self, player_x, player_y):
        self.update_status()
        self.chase(player_x, player_y)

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
        pygame.draw.rect(surf, GREEN, (self.x - self.radius, self.y - self.radius - 10, max(0, hp_width), bar_height))


class Boss(Mob):
    def __init__(self, wave, player_x, player_y):
        x = random.randint(100, WIDTH - 100)
        y = random.randint(50, HEIGHT // 3)
        hp = 30000 + wave * 1500
        speed = 0.6 + wave * 0.04
        damage = 40 + wave // 2
        super().__init__(x, y, 45, hp, speed, damage, slow_factor=0.5)
        self.color = DARK_RED

    def update(self, player_x, player_y):
        self.update_status()
        self.chase(player_x, player_y)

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
        if self.hexed:
            draw_color = FROG_GREEN
        pygame.draw.circle(surf, draw_color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, GOLD, (int(self.x), int(self.y)), self.radius - 3, 3)
        pygame.draw.circle(surf, BLACK, (int(self.x), int(self.y)), self.radius - 5)
        eye_x = self.x + math.cos(self.angle) * 22
        eye_y = self.y + math.sin(self.angle) * 18
        eye_color = YELLOW if self.hypnotized else RED
        pygame.draw.circle(surf, eye_color, (int(eye_x), int(eye_y)), 9)
        pygame.draw.circle(surf, BLACK, (int(eye_x), int(eye_y)), 5)
        second_eye_x = self.x + math.cos(self.angle + 0.5) * 22
        second_eye_y = self.y + math.sin(self.angle + 0.5) * 18
        pygame.draw.circle(surf, eye_color, (int(second_eye_x), int(second_eye_y)), 9)
        pygame.draw.circle(surf, BLACK, (int(second_eye_x), int(second_eye_y)), 5)
        if self.hexed:
            text = font_small.render("HEX", True, WHITE)
            surf.blit(text, (self.x - 20, self.y - self.radius - 25))
        bar_width = self.radius * 2
        bar_height = 8
        hp_width = bar_width * (self.hp / self.max_hp)
        pygame.draw.rect(surf, RED, (self.x - self.radius, self.y - self.radius - 15, bar_width, bar_height))
        pygame.draw.rect(surf, GREEN, (self.x - self.radius, self.y - self.radius - 15, max(0, hp_width), bar_height))
        boss_text = font_small.render("BOSS", True, GOLD)
        surf.blit(boss_text, (self.x - 25, self.y - self.radius + 5))


class Character:
    def __init__(self, radius, max_hp, speed):
        self.x = WIDTH // 2
        self.y = HEIGHT - 150
        self.radius = radius
        self.target_x = self.x
        self.target_y = self.y
        self.speed = speed
        self.max_hp = max_hp
        self.hp = max_hp
        self.angle = 0
        self.cooldowns = {}
        self.max_cooldowns = {}

    def face_and_move(self, mouse_pos):
        mx, my = mouse_pos
        self.angle = math.atan2(my - self.y, mx - self.x)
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

    def update_cooldowns(self):
        now = pygame.time.get_ticks()
        for key in self.cooldowns:
            if self.cooldowns[key] > 0 and now >= self.cooldowns[key]:
                self.cooldowns[key] = 0

    def is_ready(self, key):
        return self.cooldowns.get(key, 0) == 0

    def trigger_cooldown(self, key):
        self.cooldowns[key] = pygame.time.get_ticks() + self.max_cooldowns.get(key, 0)

    def cooldown_remaining(self, key):
        cd = self.cooldowns.get(key, 0)
        if cd <= 0:
            return 0
        return max(0, (cd - pygame.time.get_ticks()) // 1000 + 1)

    def reset_all_cooldowns(self):
        for key in self.cooldowns:
            self.cooldowns[key] = 0

    def move_to(self, pos):
        self.target_x, self.target_y = pos

    def take_damage(self, damage):
        self.hp -= damage
        return self.hp <= 0

    def draw_hp_bar(self, surf):
        bar_width = 200
        bar_height = 12
        hp_width = bar_width * (self.hp / self.max_hp)
        pygame.draw.rect(surf, RED, (self.x - bar_width // 2, self.y - self.radius - 15, bar_width, bar_height))
        pygame.draw.rect(surf, GREEN, (self.x - bar_width // 2, self.y - self.radius - 15, max(0, hp_width),
                                        bar_height))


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
        all_targets = enemies + bosses
        if all_targets:
            if not self.target or self.target not in all_targets:
                self.target = random.choice(all_targets)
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


class Tinker(Character):
    def __init__(self):
        super().__init__(22, 100, 5)
        self.blink_range = 600
        self.shield_active = False
        self.shield_hp = 0
        self.shield_max_hp = 20
        self.shield_start_time = 0
        self.shield_duration = 15000
        self.cooldowns = {'skill1': 0, 'skill2': 0, 'skill3': 0, 'skill5': 0, 'skill6': 0}
        self.max_cooldowns = {'skill1': 4000, 'skill2': 2000, 'skill3': 8000, 'skill5': 6000, 'skill6': 10000}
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

    def _spawn_burst(self, particle_list):
        for _ in range(10):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(3, 10)
            particle_list.append({'x': self.x, 'y': self.y, 'dx': math.cos(angle) * speed,
                                   'dy': math.sin(angle) * speed, 'life': random.randint(15, 40),
                                   'size': random.randint(2, 6)})

    def _update_particles(self, particle_list):
        for p in particle_list[:]:
            p['x'] += p['dx']
            p['y'] += p['dy']
            p['life'] -= 1
            if p['life'] <= 0:
                particle_list.remove(p)

    def update(self, mouse_pos, enemies=None, bosses=None):
        if not self.rearming:
            self.face_and_move(mouse_pos)
        else:
            mx, my = mouse_pos
            self.angle = math.atan2(my - self.y, mx - self.x)
        now = pygame.time.get_ticks()
        self.update_cooldowns()
        if self.shield_active and now - self.shield_start_time >= self.shield_duration:
            self.shield_active = False
        if self.laser_visible and now - self.laser_start_time > 100:
            self.laser_visible = False
        if self.blink_active:
            if now - self.blink_start_time >= 400:
                self.blink_active = False
                self.blink_particles = []
            else:
                if len(self.blink_particles) < 80:
                    self._spawn_burst(self.blink_particles)
                self._update_particles(self.blink_particles)
        if self.shiva_active:
            if now - self.shiva_start_time >= 400:
                self.shiva_active = False
                self.shiva_particles = []
            else:
                if len(self.shiva_particles) < 80:
                    self._spawn_burst(self.shiva_particles)
                self._update_particles(self.shiva_particles)
        if self.rearming and now - self.rearm_start_time >= 800:
            self.rearming = False
            self.reset_all_cooldowns()

    def take_damage(self, damage):
        if self.shield_active and self.shield_hp > 0:
            absorbed = min(self.shield_hp, damage)
            self.shield_hp -= absorbed
            if self.shield_hp <= 0:
                self.shield_active = False
                self.auto_blink()
            return False
        self.hp -= damage
        return self.hp <= 0

    def auto_blink(self):
        blink_distance = 300
        new_x = max(self.radius, min(WIDTH - self.radius, self.x + math.cos(self.angle) * blink_distance))
        new_y = max(self.radius, min(HEIGHT - self.radius, self.y + math.sin(self.angle) * blink_distance))
        self.x = new_x
        self.y = new_y
        self.target_x = new_x
        self.target_y = new_y
        self.blink_active = True
        self.blink_start_time = pygame.time.get_ticks()
        self.blink_particles = []

    def cast_skill1(self):
        if self.is_ready('skill1') and not self.rearming:
            self.trigger_cooldown('skill1')
            return [Rocket(self.x, self.y) for _ in range(3)]
        return None

    def cast_skill2(self, enemies, bosses):
        if self.is_ready('skill2') and not self.rearming and (enemies or bosses):
            self.trigger_cooldown('skill2')
            now = pygame.time.get_ticks()
            all_targets = enemies + bosses
            self.laser_bounces = []
            current_x, current_y = self.x, self.y
            remaining_bounces = 3
            available = all_targets.copy()
            while remaining_bounces > 0 and available:
                nearest = min(available, key=lambda e: math.hypot(e.x - current_x, e.y - current_y))
                dist_to_nearest = math.hypot(nearest.x - current_x, nearest.y - current_y)
                if dist_to_nearest >= 400:
                    break
                self.laser_bounces.append((current_x, current_y, nearest.x, nearest.y))
                current_x, current_y = nearest.x, nearest.y
                killed = nearest.hit(damage=500)
                available.remove(nearest)
                if killed:
                    if nearest in enemies:
                        enemies.remove(nearest)
                    elif nearest in bosses:
                        bosses.remove(nearest)
                remaining_bounces -= 1
            self.laser_visible = True
            self.laser_start_time = now
            return len(self.laser_bounces)
        return 0

    def cast_skill3(self):
        if self.is_ready('skill3') and not self.rearming:
            self.trigger_cooldown('skill3')
            self.shield_active = True
            self.shield_hp = self.shield_max_hp
            self.shield_start_time = pygame.time.get_ticks()
            return True
        return None

    def cast_skill4(self):
        if not self.rearming:
            self.rearming = True
            self.rearm_start_time = pygame.time.get_ticks()
            return True
        return False

    def cast_skill5(self, mouse_pos, enemies, bosses):
        if self.is_ready('skill5') and not self.rearming:
            mx = max(self.radius, min(WIDTH - self.radius, mouse_pos[0]))
            my = max(self.radius, min(HEIGHT - self.radius, mouse_pos[1]))
            if math.hypot(mx - self.x, my - self.y) <= self.blink_range:
                self.x, self.y = mx, my
                self.target_x, self.target_y = mx, my
                self.trigger_cooldown('skill5')
                now = pygame.time.get_ticks()
                self.blink_active = True
                self.blink_start_time = now
                self.blink_particles = []
                for enemy in enemies[:]:
                    if math.hypot(enemy.x - self.x, enemy.y - self.y) < 350:
                        enemy.hit(damage=800)
                        enemy.slowed = True
                        enemy.slow_timer = now + 2000
                        if enemy.hp <= 0:
                            enemies.remove(enemy)
                for boss in bosses[:]:
                    if math.hypot(boss.x - self.x, boss.y - self.y) < 350:
                        boss.hit(damage=800)
                        boss.slowed = True
                        boss.slow_timer = now + 2000
                        if boss.hp <= 0:
                            bosses.remove(boss)
                return True
        return False

    def cast_skill6(self, enemies, bosses):
        if self.is_ready('skill6') and not self.rearming:
            self.trigger_cooldown('skill6')
            now = pygame.time.get_ticks()
            self.shiva_active = True
            self.shiva_start_time = now
            self.shiva_particles = []
            hit_count = 0
            for enemy in enemies[:]:
                if math.hypot(enemy.x - self.x, enemy.y - self.y) < 250:
                    killed = enemy.hit(damage=450)
                    enemy.slowed = True
                    enemy.slow_timer = now + 3000
                    hit_count += 1
                    if killed:
                        enemies.remove(enemy)
            for boss in bosses[:]:
                if math.hypot(boss.x - self.x, boss.y - self.y) < 250:
                    killed = boss.hit(damage=450)
                    boss.slowed = True
                    boss.slow_timer = now + 3000
                    hit_count += 1
                    if killed:
                        bosses.remove(boss)
            return hit_count
        return 0

    def draw(self, surf):
        self.draw_hp_bar(surf)
        if self.shield_active:
            bar_width = 200
            shield_percent = self.shield_hp / self.shield_max_hp
            pygame.draw.rect(surf, LIGHT_BLUE,
                              (self.x - bar_width // 2, self.y - self.radius - 28, bar_width * shield_percent, 8))
            pygame.draw.rect(surf, BLUE, (self.x - bar_width // 2, self.y - self.radius - 28, bar_width, 8), 1)
            shield_text = font_small.render(f"{int(self.shield_hp)}", True, LIGHT_BLUE)
            surf.blit(shield_text, (self.x - 15, self.y - self.radius - 45))
        body_points = []
        for angle_offset in range(0, 360, 45):
            rad = math.radians(angle_offset) + self.angle
            body_points.append((self.x + math.cos(rad) * self.radius, self.y + math.sin(rad) * self.radius))
        pygame.draw.polygon(surf, BLUE, body_points)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius - 4)
        for offset in (0, 0.3):
            eye_x = self.x + math.cos(self.angle + offset) * 12
            eye_y = self.y + math.sin(self.angle + offset) * 8
            pygame.draw.circle(surf, WHITE, (int(eye_x), int(eye_y)), 6)
            pygame.draw.circle(surf, BLACK, (int(eye_x), int(eye_y)), 3)
        pygame.draw.rect(surf, ORANGE, (self.x - 14, self.y - 22, 28, 12))
        if self.laser_visible:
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
                pygame.draw.circle(surf, LIGHT_BLUE, (int(self.x), int(self.y)), 150 + i * 20, 2)
            for p in self.shiva_particles:
                pygame.draw.circle(surf, (100, 200, 255), (int(p['x']), int(p['y'])), p['size'])
        if self.rearming:
            remaining = max(0, 800 - (pygame.time.get_ticks() - self.rearm_start_time)) / 1000
            text = font_big.render(f"{remaining:.1f}", True, YELLOW)
            surf.blit(text, (self.x - 30, self.y - 80))


class Shadowraze:
    def __init__(self, x, y, direction, distance, raze_type):
        self.circle_x = x + direction[0] * distance
        self.circle_y = y + direction[1] * distance
        self.radius = 45
        self.raze_type = raze_type
        self.damage = 2000
        self.start_time = pygame.time.get_ticks()
        self.duration = 300
        self.active = True
        self.has_hit = False
        self.particles = []
        for _ in range(50):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(1, 6)
            self.particles.append({'x': self.circle_x, 'y': self.circle_y, 'dx': math.cos(angle) * speed,
                                    'dy': math.sin(angle) * speed, 'life': random.randint(10, 25),
                                    'size': random.randint(2, 5)})

    def update(self):
        if pygame.time.get_ticks() - self.start_time > self.duration:
            self.active = False

    def check_hit(self, enemies, bosses):
        hit_count = 0
        for enemy in enemies[:]:
            if math.hypot(enemy.x - self.circle_x, enemy.y - self.circle_y) < self.radius + enemy.radius:
                killed = enemy.hit(damage=self.damage)
                hit_count += 1
                if killed:
                    enemies.remove(enemy)
        for boss in bosses[:]:
            if math.hypot(boss.x - self.circle_x, boss.y - self.circle_y) < self.radius + boss.radius:
                killed = boss.hit(damage=self.damage)
                hit_count += 1
                if killed:
                    bosses.remove(boss)
        return hit_count

    def draw(self, surf):
        elapsed = pygame.time.get_ticks() - self.start_time
        progress = min(1.0, elapsed / self.duration)
        colors = {1: ((180, 50, 220), (220, 100, 255)), 2: ((200, 70, 240), (240, 120, 255)),
                  3: ((220, 90, 255), (255, 150, 255))}
        color, inner_color = colors.get(self.raze_type, colors[1])
        radius = int(self.radius * (1 - progress * 0.3))
        if radius > 0:
            for i in range(3):
                glow_radius = radius + i * 5
                pygame.draw.circle(surf, (color[0] // (i + 1), color[1] // (i + 1), color[2] // (i + 1)),
                                    (int(self.circle_x), int(self.circle_y)), glow_radius, 2)
            pygame.draw.circle(surf, color, (int(self.circle_x), int(self.circle_y)), radius, 4)
            pygame.draw.circle(surf, inner_color, (int(self.circle_x), int(self.circle_y)), max(1, radius - 8), 2)
            inner_r = max(3, radius - 18)
            pygame.draw.circle(surf, YELLOW, (int(self.circle_x), int(self.circle_y)), inner_r)
            pygame.draw.circle(surf, WHITE, (int(self.circle_x), int(self.circle_y)), max(1, inner_r - 4))
            raze_text = font_small.render(f"Raze {self.raze_type}", True, WHITE)
            surf.blit(raze_text, (self.circle_x - 30, self.circle_y - self.radius - 15))
        for p in self.particles[:]:
            p['x'] += p['dx']
            p['y'] += p['dy']
            p['life'] -= 1
            if p['life'] <= 0:
                self.particles.remove(p)
            else:
                size = int(p['size'] * (p['life'] / 25))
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


class ShadowFiend(Character):
    def __init__(self):
        super().__init__(25, 100, 5)
        self.razes = []
        self.requiem_souls = []
        self.requiem_charging = False
        self.requiem_start_time = 0
        self.requiem_particles = []
        self.cooldowns = {'skill1': 0, 'skill2': 0, 'skill3': 0, 'skill4': 0, 'skill5': 0, 'skill6': 0}
        self.max_cooldowns = {'skill1': 4000, 'skill2': 4000, 'skill3': 4000, 'skill4': 15000, 'skill5': 8000,
                               'skill6': 20000}

    def update(self, mouse_pos, enemies=None, bosses=None):
        enemies = enemies if enemies is not None else []
        bosses = bosses if bosses is not None else []

        now = pygame.time.get_ticks()

        if self.requiem_charging:
            mx, my = mouse_pos
            self.angle = math.atan2(my - self.y, mx - self.x)
            self.target_x = self.x
            self.target_y = self.y
        else:
            self.face_and_move(mouse_pos)

        self.update_cooldowns()

        if self.requiem_charging and now - self.requiem_start_time >= 2000:
            self.requiem_charging = False
            for _ in range(100):
                angle = random.uniform(0, math.pi * 2)
                speed = random.uniform(2, 15)
                self.requiem_particles.append({'x': self.x, 'y': self.y, 'dx': math.cos(angle) * speed,
                                                'dy': math.sin(angle) * speed, 'life': random.randint(30, 60),
                                                'size': random.randint(3, 10)})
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
            raze.update()
            if not raze.active:
                self.razes.remove(raze)
        for soul in self.requiem_souls[:]:
            soul.update(self.x, self.y)
            soul.check_hit(enemies, bosses)
            if not soul.active:
                if soul in self.requiem_souls:
                    self.requiem_souls.remove(soul)

    def move_to(self, pos):
        if self.requiem_charging:
            return
        self.target_x, self.target_y = pos

    def _cast_raze(self, key, distance, raze_type):
        if self.is_ready(key) and not self.requiem_charging:
            self.trigger_cooldown(key)
            direction = (math.cos(self.angle), math.sin(self.angle))
            self.razes.append(Shadowraze(self.x, self.y, direction, distance, raze_type))
            return True
        return False

    def cast_skill1(self):
        return self._cast_raze('skill1', 80, 1)

    def cast_skill2(self):
        return self._cast_raze('skill2', 180, 2)

    def cast_skill3(self):
        return self._cast_raze('skill3', 300, 3)

    def cast_skill4_requiem(self):
        if self.is_ready('skill4') and not self.requiem_charging:
            self.trigger_cooldown('skill4')
            self.requiem_charging = True
            self.requiem_start_time = pygame.time.get_ticks()
            return True
        return False

    def cast_skill5_blink(self, mouse_pos):
        if self.is_ready('skill5') and not self.requiem_charging:
            mx = max(self.radius, min(WIDTH - self.radius, mouse_pos[0]))
            my = max(self.radius, min(HEIGHT - self.radius, mouse_pos[1]))
            if math.hypot(mx - self.x, my - self.y) <= 600:
                self.x, self.y = mx, my
                self.target_x, self.target_y = mx, my
                self.trigger_cooldown('skill5')
                return True
        return False

    def cast_skill6_refresher(self):
        if self.is_ready('skill6') and not self.requiem_charging:
            self.trigger_cooldown('skill6')
            for key in ('skill1', 'skill2', 'skill3', 'skill4', 'skill5'):
                self.cooldowns[key] = 0
            return True
        return False

    def draw(self, surf):
        self.draw_hp_bar(surf)
        if self.requiem_charging:
            bar_width = 200
            progress = min(1.0, (pygame.time.get_ticks() - self.requiem_start_time) / 2000)
            pygame.draw.rect(surf, PURPLE,
                              (self.x - bar_width // 2, self.y - self.radius - 28, bar_width * progress, 8))
            text = font_small.render("Requiem charging...", True, PURPLE)
            surf.blit(text, (self.x - 65, self.y - self.radius - 45))
        for p in self.requiem_particles:
            pygame.draw.circle(surf, PURPLE, (int(p['x']), int(p['y'])), p['size'])
        body_points = []
        for angle_offset in range(0, 360, 45):
            rad = math.radians(angle_offset) + self.angle
            body_points.append((self.x + math.cos(rad) * self.radius, self.y + math.sin(rad) * self.radius))
        pygame.draw.polygon(surf, SHADOW_COLOR, body_points)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius - 4)
        for offset in (0, 0.3):
            eye_x = self.x + math.cos(self.angle + offset) * 14
            eye_y = self.y + math.sin(self.angle + offset) * 10
            pygame.draw.circle(surf, RED, (int(eye_x), int(eye_y)), 6)
            pygame.draw.circle(surf, BLACK, (int(eye_x), int(eye_y)), 3)
        for raze in self.razes:
            raze.draw(surf)
        for soul in self.requiem_souls:
            soul.draw(surf)


class Wave:
    def __init__(self, x, y, direction, charge_time):
        self.x = x
        self.y = y
        self.start_x = x
        self.start_y = y
        self.thickness = 35
        self.length = 250
        self.speed = 18
        self.direction = direction
        self.max_distance = 900
        charge_seconds = min(6.0, charge_time / 1000)
        self.damage = min(5000, 1500 + int(charge_seconds * 600))
        self.active = True
        self.hit_ids = set()
        self.perp_x = -direction[1]
        self.perp_y = direction[0]

    def update(self):
        self.x += self.direction[0] * self.speed
        self.y += self.direction[1] * self.speed
        traveled = math.hypot(self.x - self.start_x, self.y - self.start_y)
        if traveled >= self.max_distance or self.x < -200 or self.x > WIDTH + 200 or \
                self.y < -200 or self.y > HEIGHT + 200:
            self.active = False

    def check_hit(self, enemies, bosses):
        enemy_hits = 0
        boss_hits = 0
        half_th = self.thickness // 2
        half_len = self.length // 2

        for enemy in enemies[:]:
            if id(enemy) in self.hit_ids:
                continue
            dx = enemy.x - self.x
            dy = enemy.y - self.y
            along = dx * self.direction[0] + dy * self.direction[1]
            across = dx * self.perp_x + dy * self.perp_y
            if abs(along) < half_th + enemy.radius and abs(across) < half_len + enemy.radius:
                self.hit_ids.add(id(enemy))
                killed = enemy.hit(damage=self.damage)
                enemy_hits += 1
                if killed:
                    enemies.remove(enemy)

        for boss in bosses[:]:
            if id(boss) in self.hit_ids:
                continue
            dx = boss.x - self.x
            dy = boss.y - self.y
            along = dx * self.direction[0] + dy * self.direction[1]
            across = dx * self.perp_x + dy * self.perp_y
            if abs(along) < half_th + boss.radius and abs(across) < half_len + boss.radius:
                self.hit_ids.add(id(boss))
                killed = boss.hit(damage=self.damage)
                boss_hits += 1
                if killed:
                    bosses.remove(boss)
        return enemy_hits, boss_hits

    def draw(self, surf):
        half_th = self.thickness // 2
        half_len = self.length // 2

        corners_local = [
            (-half_th, -half_len),
            (half_th, -half_len),
            (half_th, half_len),
            (-half_th, half_len),
        ]

        def to_world(cx, cy):
            rx = self.x + cx * self.direction[0] + cy * self.perp_x
            ry = self.y + cx * self.direction[1] + cy * self.perp_y
            return rx, ry

        for i in range(3):
            expand = i * 5
            layer = []
            for cx, cy in corners_local:
                lx = cx - math.copysign(expand, cx) if cx != 0 else -expand
                ly = cy - math.copysign(expand, cy) if cy != 0 else -expand
                layer.append(to_world(lx, ly))
            col = (255 - i * 50, 255 - i * 50, 100 + i * 40)
            pygame.draw.polygon(surf, col, layer, 3)

        main_corners = [to_world(cx, cy) for cx, cy in corners_local]
        pygame.draw.polygon(surf, (255, 255, 120), main_corners, 2)

        s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        pygame.draw.polygon(s, (255, 255, 150, 100), main_corners)
        surf.blit(s, (0, 0))

        core_corners = [
            to_world(-3, -half_len),
            to_world(3, -half_len),
            to_world(3, half_len),
            to_world(-3, half_len),
        ]
        pygame.draw.polygon(surf, (255, 255, 255), core_corners)


class BlindingLight:
    def __init__(self, x, y, enemies, bosses):
        self.x = x
        self.y = y
        self.radius = 250
        self.active = True
        self.start_time = pygame.time.get_ticks()
        self.duration = 500
        for target in enemies + bosses:
            dist = math.hypot(target.x - x, target.y - y)
            if dist < self.radius:
                angle = math.atan2(target.y - y, target.x - x)
                push_x = x + math.cos(angle) * 200
                push_y = y + math.sin(angle) * 200
                target.x = max(target.radius, min(WIDTH - target.radius, push_x))
                target.y = max(target.radius, min(HEIGHT - target.radius, push_y))
                target.hit(damage=500)
                target.blinded = True
                target.blind_timer = pygame.time.get_ticks() + 3000

    def update(self):
        if pygame.time.get_ticks() - self.start_time > self.duration:
            self.active = False

    def draw(self, surf):
        progress = (pygame.time.get_ticks() - self.start_time) / self.duration
        radius = self.radius * (0.3 + 0.7 * progress)
        for i in range(3):
            r = radius - i * 30
            if r > 0:
                pygame.draw.circle(surf, (255, 255, 200), (int(self.x), int(self.y)), int(r), 3)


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
            pygame.draw.circle(surf, (100, 255, 100), (int(self.x), int(self.y)), 25 + i * 10, 2)


class Dagon:
    def __init__(self, x, y, target, owner=None):
        self.x = x
        self.y = y
        self.target = target
        self.owner = owner
        self.speed = 20
        self.radius = 8
        self.active = True
        self.damage = 2500
        self.self_heal = 50

    def update(self):
        if not self.active:
            return
        if self.target is None:
            self.active = False
            return
        dx = self.target.x - self.x
        dy = self.target.y - self.y
        dist = math.hypot(dx, dy)
        if dist != 0:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed
            if dist < self.radius + self.target.radius:
                self.target.hit(damage=self.damage)
                if self.owner is not None:
                    self.owner.hp = min(self.owner.max_hp, self.owner.hp + self.self_heal)
                self.active = False

    def draw(self, surf):
        pygame.draw.circle(surf, PURPLE, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, YELLOW, (int(self.x), int(self.y)), self.radius - 2)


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

    def update(self, enemies, bosses):
        now = pygame.time.get_ticks()
        if now - self.start_time > self.duration:
            self.active = False
            return
        if now - self.last_hypnotize > 2000:
            self.last_hypnotize = now
            for target in enemies + bosses:
                if math.hypot(target.x - self.x, target.y - self.y) < 400:
                    target.hypnotized = True
                    target.hypnotize_target = (self.x, self.y)
                    target.hypnotize_timer = now + 1500

    def draw(self, surf):
        remaining = max(0, self.duration - (pygame.time.get_ticks() - self.start_time)) / 1000
        for i in range(3):
            pygame.draw.circle(surf, LIGHT_GOLD, (int(self.x), int(self.y)), self.radius - i * 10, 3)
        pygame.draw.circle(surf, YELLOW, (int(self.x), int(self.y)), 15)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), 8)
        text = font_small.render(f"WILL-O-WISP {remaining:.1f}s", True, GOLD)
        surf.blit(text, (self.x - 70, self.y - self.radius - 15))


class KOTL(Character):
    def __init__(self):
        super().__init__(25, 100, 5)
        self.waves = []
        self.blinding_lights = []
        self.chakra_effects = []
        self.dagon_bolts = []
        self.will_o_wisp = None
        self.cooldowns = {'skill1': 0, 'skill2': 0, 'skill3': 0, 'skill4': 0, 'skill5': 0, 'skill6': 0}
        self.max_cooldowns = {'skill1': 6000, 'skill2': 8000, 'skill3': 4000, 'skill4': 40000, 'skill5': 12000,
                              'skill6': 10000}
        self.charging = False
        self.charge_start = 0

    def update(self, mouse_pos, enemies=None, bosses=None):
        enemies = enemies if enemies is not None else []
        bosses = bosses if bosses is not None else []
        self.face_and_move(mouse_pos)
        self.update_cooldowns()
        for wave in self.waves[:]:
            wave.update()
            if not wave.active:
                self.waves.remove(wave)
        for light in self.blinding_lights[:]:
            light.update()
            if not light.active:
                self.blinding_lights.remove(light)
        for effect in self.chakra_effects[:]:
            effect.update()
            if not effect.active:
                self.chakra_effects.remove(effect)
        if self.will_o_wisp:
            self.will_o_wisp.update(enemies, bosses)
            if not self.will_o_wisp.active:
                self.will_o_wisp = None

    def start_charge_skill1(self):
        if self.is_ready('skill1'):
            self.charging = True
            self.charge_start = pygame.time.get_ticks()

    def release_skill1(self, mouse_pos):
        if self.charging:
            self.charging = False
            charge_time = min(6000, pygame.time.get_ticks() - self.charge_start)
            dx = mouse_pos[0] - self.x
            dy = mouse_pos[1] - self.y
            dist = math.hypot(dx, dy)
            direction = (dx / dist, dy / dist) if dist != 0 else (1, 0)
            self.waves.append(Wave(self.x, self.y, direction, charge_time))
            self.trigger_cooldown('skill1')

    def cast_skill2(self, mouse_pos, enemies, bosses):
        if self.is_ready('skill2'):
            self.trigger_cooldown('skill2')
            self.blinding_lights.append(BlindingLight(mouse_pos[0], mouse_pos[1], enemies, bosses))
            return True
        return False

    def cast_skill3(self):
        if self.is_ready('skill3'):
            self.chakra_effects.append(ChakraEffect(self.x, self.y))
            for key in ('skill1', 'skill2', 'skill4', 'skill5', 'skill6'):
                if self.cooldowns.get(key, 0) > 0:
                    self.cooldowns[key] = max(0, self.cooldowns[key] - 3000)
            self.trigger_cooldown('skill3')
            return True
        return False

    def cast_skill4(self, mouse_pos):
        if self.is_ready('skill4'):
            self.will_o_wisp = WillOWisp(mouse_pos[0], mouse_pos[1])
            self.trigger_cooldown('skill4')
            return True
        return False

    def cast_skill5(self, mouse_pos, enemies, bosses):
        if self.is_ready('skill5'):
            targets = enemies + bosses
            if targets:
                nearest = min(targets, key=lambda e: math.hypot(e.x - mouse_pos[0], e.y - mouse_pos[1]))
                self.dagon_bolts.append(Dagon(self.x, self.y, nearest, owner=self))
                self.trigger_cooldown('skill5')
                return True
        return False

    def cast_skill6(self, mouse_pos, enemies, bosses):
        if self.is_ready('skill6'):
            targets = enemies + bosses
            if targets:
                nearest = min(targets, key=lambda e: math.hypot(e.x - mouse_pos[0], e.y - mouse_pos[1]))
                nearest.hit(damage=500)
                nearest.hexed = True
                nearest.hex_timer = pygame.time.get_ticks() + 3000
                self.trigger_cooldown('skill6')
                return True
        return False

    def draw(self, surf):
        self.draw_hp_bar(surf)
        if self.charging:
            bar_width = 200
            progress = min(1.0, (pygame.time.get_ticks() - self.charge_start) / 6000)
            pygame.draw.rect(surf, LIGHT_GOLD,
                              (self.x - bar_width // 2, self.y - self.radius - 28, bar_width * progress, 8))
            damage = min(1500, 500 + int(progress * 1000))
            text = font_small.render(f"Charging: {damage}", True, LIGHT_GOLD)
            surf.blit(text, (self.x - 55, self.y - self.radius - 45))
        body_points = []
        for angle_offset in range(0, 360, 45):
            rad = math.radians(angle_offset) + self.angle
            body_points.append((self.x + math.cos(rad) * self.radius, self.y + math.sin(rad) * self.radius))
        pygame.draw.polygon(surf, LIGHT_GOLD, body_points)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius - 4)
        for offset in (0, 0.3):
            eye_x = self.x + math.cos(self.angle + offset) * 14
            eye_y = self.y + math.sin(self.angle + offset) * 10
            pygame.draw.circle(surf, WHITE, (int(eye_x), int(eye_y)), 6)
            pygame.draw.circle(surf, BLACK, (int(eye_x), int(eye_y)), 3)
        pygame.draw.rect(surf, ORANGE, (self.x - 16, self.y - 25, 32, 14))
        for wave in self.waves:
            wave.draw(surf)
        for light in self.blinding_lights:
            light.draw(surf)
        for effect in self.chakra_effects:
            effect.draw(surf)
        for bolt in self.dagon_bolts:
            bolt.draw(surf)
        if self.will_o_wisp:
            self.will_o_wisp.draw(surf)


SKILL_NAMES = {
    "Tinker": [('skill1', 'Rockets'), ('skill2', 'Laser'), ('skill3', 'Matrix'), ('skill4', 'Rearm'),
               ('skill5', 'Blink'), ('skill6', 'Shiva')],
    "KOTL": [('skill1', 'Illuminate'), ('skill2', 'Blinding Light'), ('skill3', 'Chakra'),
             ('skill4', 'Will-O-Wisp'), ('skill5', 'Dagon'), ('skill6', 'Hex')],
    "Shadow Fiend": [('skill1', 'Raze Near'), ('skill2', 'Raze Mid'), ('skill3', 'Raze Far'),
                     ('skill4', 'Requiem'), ('skill5', 'Blink'), ('skill6', 'Refresher')]
}

CHAR_COLORS = {"Tinker": BLUE, "KOTL": LIGHT_GOLD, "Shadow Fiend": SHADOW_COLOR}


def draw_minimap(character, enemies, bosses, char_type):
    minimap_size = 180
    minimap_x = WIDTH - minimap_size - 10
    minimap_y = HEIGHT - minimap_size - 10
    pygame.draw.rect(screen, DARK_GRAY, (minimap_x, minimap_y, minimap_size, minimap_size))
    pygame.draw.rect(screen, WHITE, (minimap_x, minimap_y, minimap_size, minimap_size), 2)
    player_map_x = minimap_x + (character.x / WIDTH) * minimap_size
    player_map_y = minimap_y + (character.y / HEIGHT) * minimap_size
    pygame.draw.circle(screen, CHAR_COLORS.get(char_type, WHITE), (int(player_map_x), int(player_map_y)), 4)
    for enemy in enemies:
        pygame.draw.circle(screen, RED, (int(minimap_x + (enemy.x / WIDTH) * minimap_size),
                                          int(minimap_y + (enemy.y / HEIGHT) * minimap_size)), 2)
    for boss in bosses:
        pygame.draw.circle(screen, GOLD, (int(minimap_x + (boss.x / WIDTH) * minimap_size),
                                           int(minimap_y + (boss.y / HEIGHT) * minimap_size)), 5)


def game_over_screen(score, wave_number):
    button_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 80, 200, 50)
    menu_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 150, 200, 50)
    while True:
        screen.fill(DARK_GRAY)
        mouse_pos = pygame.mouse.get_pos()
        title = font_big.render("GAME OVER", True, RED)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 100))
        score_text = font.render(f"Score: {score}", True, WHITE)
        wave_text = font.render(f"Wave: {wave_number}", True, WHITE)
        screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, HEIGHT // 2 - 20))
        screen.blit(wave_text, (WIDTH // 2 - wave_text.get_width() // 2, HEIGHT // 2 + 20))
        button_color = GREEN if button_rect.collidepoint(mouse_pos) else GRAY
        pygame.draw.rect(screen, button_color, button_rect)
        pygame.draw.rect(screen, WHITE, button_rect, 2)
        restart_text = font.render("RESTART", True, WHITE)
        screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 95))
        menu_color = BLUE if menu_rect.collidepoint(mouse_pos) else GRAY
        pygame.draw.rect(screen, menu_color, menu_rect)
        pygame.draw.rect(screen, WHITE, menu_rect, 2)
        menu_text = font.render("MAIN MENU", True, WHITE)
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
        clock.tick(60)


def draw_map():
    screen.fill(DARK_GRAY)
    for x in range(0, WIDTH, 80):
        for y in range(0, HEIGHT, 80):
            color = (50, 50, 60) if (x + y) % 160 == 0 else (45, 45, 55)
            pygame.draw.rect(screen, color, (x, y, 80, 80))


def make_character(character_name):
    if character_name == "Tinker":
        return Tinker(), "Tinker"
    if character_name == "KOTL":
        return KOTL(), "KOTL"
    return ShadowFiend(), "Shadow Fiend"


def singleplayer_game(character_name):
    character, char_type = make_character(character_name)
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
    paused = False

    resume_rect = pygame.Rect(WIDTH // 2 - 125, HEIGHT // 2 - 110, 250, 60)
    main_menu_rect = pygame.Rect(WIDTH // 2 - 125, HEIGHT // 2 + 50, 250, 60)

    while True:
        draw_map()
        mouse_pos = pygame.mouse.get_pos()
        now = pygame.time.get_ticks()
        events = pygame.event.get()

        for event in events:
            if event.type == pygame.QUIT:
                return False

        player_died = False
        if damage_timer <= 0 and not paused:
            for enemy in enemies[:]:
                if math.hypot(character.x - enemy.x, character.y - enemy.y) < character.radius + enemy.radius:
                    if character.take_damage(enemy.damage):
                        player_died = True
                    damage_timer = 50
                    break
            if not player_died:
                for boss in bosses[:]:
                    if math.hypot(character.x - boss.x, character.y - boss.y) < character.radius + boss.radius:
                        if character.take_damage(boss.damage):
                            player_died = True
                        damage_timer = 50
                        break
        else:
            damage_timer -= 1

        if player_died:
            restart, to_menu = game_over_screen(score, wave_number)
            if to_menu:
                return True
            if not restart:
                return False
            character, char_type = make_character(character_name)
            enemies, bosses, rockets = [], [], []
            score = 0
            wave_number = 1
            enemies_to_spawn = 5
            spawn_timer = 0
            damage_timer = 0
            boss_spawned = False
            paused = False
            continue

        for event in events:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                paused = not paused
            elif not paused:
                if event.type == pygame.KEYDOWN:
                    if char_type == "Tinker":
                        if event.key == key_bindings['skill1']:
                            new_rockets = character.cast_skill1()
                            if new_rockets:
                                rockets.extend(new_rockets)
                        elif event.key == key_bindings['skill2']:
                            score += character.cast_skill2(enemies, bosses) * 500
                        elif event.key == key_bindings['skill3']:
                            character.cast_skill3()
                        elif event.key == key_bindings['skill4']:
                            character.cast_skill4()
                        elif event.key == key_bindings['skill5']:
                            character.cast_skill5(mouse_pos, enemies, bosses)
                        elif event.key == key_bindings['skill6']:
                            score += character.cast_skill6(enemies, bosses) * 50
                    elif char_type == "KOTL":
                        if event.key == key_bindings['skill1']:
                            character.start_charge_skill1()
                        elif event.key == key_bindings['skill2']:
                            character.cast_skill2(mouse_pos, enemies, bosses)
                        elif event.key == key_bindings['skill3']:
                            character.cast_skill3()
                        elif event.key == key_bindings['skill4']:
                            character.cast_skill4(mouse_pos)
                        elif event.key == key_bindings['skill5']:
                            character.cast_skill5(mouse_pos, enemies, bosses)
                        elif event.key == key_bindings['skill6']:
                            character.cast_skill6(mouse_pos, enemies, bosses)
                    elif char_type == "Shadow Fiend":
                        if event.key == key_bindings['skill1']:
                            character.cast_skill1()
                        elif event.key == key_bindings['skill2']:
                            character.cast_skill2()
                        elif event.key == key_bindings['skill3']:
                            character.cast_skill3()
                        elif event.key == key_bindings['skill4']:
                            character.cast_skill4_requiem()
                        elif event.key == key_bindings['skill5']:
                            character.cast_skill5_blink(mouse_pos)
                        elif event.key == key_bindings['skill6']:
                            character.cast_skill6_refresher()
                elif event.type == pygame.KEYUP:
                    if char_type == "KOTL" and event.key == key_bindings['skill1']:
                        character.release_skill1(mouse_pos)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == key_bindings['move']:
                        character.move_to(mouse_pos)
                        click_anim.start(mouse_pos[0], mouse_pos[1])
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if resume_rect.collidepoint(mouse_pos):
                    paused = False
                elif main_menu_rect.collidepoint(mouse_pos):
                    return True

        if paused:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            title = font_big.render("PAUSED", True, GOLD)
            screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 200))
            for rect, label in ((resume_rect, "Resume"), (main_menu_rect, "Main Menu")):
                color = BROWN if rect.collidepoint(mouse_pos) else DARK_BROWN
                pygame.draw.rect(screen, color, rect)
                pygame.draw.rect(screen, GOLD, rect, 2)
                text = font.render(label, True, WHITE)
                screen.blit(text, (rect.centerx - text.get_width() // 2, rect.centery - 15))
            pygame.display.flip()
            clock.tick(60)
            continue

        character.update(mouse_pos, enemies, bosses)

        if char_type == "Tinker":
            for rocket in rockets[:]:
                rocket.update(enemies, bosses)
                hit, killed, target, is_boss = rocket.check_hit(enemies, bosses)
                if hit:
                    rockets.remove(rocket)
                    score += 800 if is_boss else 80
                    if killed:
                        if is_boss and target in bosses:
                            bosses.remove(target)
                            score += 5000
                        elif not is_boss and target in enemies:
                            enemies.remove(target)
                elif rocket.x < -100 or rocket.x > WIDTH + 100 or rocket.y < -100 or rocket.y > HEIGHT + 100:
                    rockets.remove(rocket)
        elif char_type == "KOTL":
            for wave in character.waves:
                enemy_hits, boss_hits = wave.check_hit(enemies, bosses)
                score += enemy_hits * 100 + boss_hits * 500
            for bolt in character.dagon_bolts[:]:
                bolt.update()
                if not bolt.active:
                    character.dagon_bolts.remove(bolt)
                    score += 400
        elif char_type == "Shadow Fiend":
            for raze in character.razes:
                if not raze.has_hit:
                    score += raze.check_hit(enemies, bosses) * 200
                    raze.has_hit = True
            for soul in character.requiem_souls:
                if soul.check_hit(enemies, bosses):
                    score += 300

        for enemy in enemies:
            enemy.update(character.x, character.y)
        for boss in bosses:
            boss.update(character.x, character.y)

        if not enemies and not bosses and enemies_to_spawn == 0:
            wave_number += 1
            enemies_to_spawn = 5 + wave_number * 2
            score += 500 * wave_number
            character.hp = min(character.max_hp, character.hp + 20)
            character.reset_all_cooldowns()
            boss_spawned = False

        if enemies_to_spawn > 0 and spawn_timer <= 0:
            enemies.append(Enemy(wave_number, character.x, character.y))
            enemies_to_spawn -= 1
            spawn_timer = 25
        if spawn_timer > 0:
            spawn_timer -= 1

        if not boss_spawned and wave_number >= 2 and not bosses and wave_number % 3 == 0:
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
        pygame.draw.rect(screen, GREEN, (WIDTH // 2 - hp_bar_width // 2, 10, max(0, hp_width), hp_bar_height))

        cd_x = WIDTH - 220
        cd_y = 50
        for key, name in SKILL_NAMES[char_type]:
            if key in character.cooldowns:
                remaining = character.cooldown_remaining(key)
                if remaining > 0:
                    label = pygame.key.name(key_bindings[key]).upper()
                    screen.blit(font_small.render(f"{label}: {remaining}s", True, RED), (cd_x, cd_y))
                    cd_y += 25

        tips = [f"{move_key_name()} - move"] + [f"{pygame.key.name(key_bindings[k])} - {n}"
                                                 for k, n in SKILL_NAMES[char_type]]
        tips_start_y = HEIGHT - 30 - (len(tips) + 1) * 22
        for i, tip in enumerate(tips):
            screen.blit(font_small.render(tip, True, WHITE), (10, tips_start_y + i * 22))

        screen.blit(font_small.render("ESC - Menu", True, YELLOW), (WIDTH - 150, HEIGHT - 30))

        pygame.display.flip()
        clock.tick(60)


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

    running = True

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

    while running:
        mouse_pos = pygame.mouse.get_pos()
        mouse_pressed = pygame.mouse.get_pressed()

        if character_select.active:
            character_select.update(mouse_pos, mouse_pressed)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                result = character_select.handle_event(event)
                if result in ("Tinker", "KOTL", "Shadow Fiend"):
                    if not singleplayer_game(result):
                        return
                    character_select.active = False
            character_select.draw(screen)
            pygame.display.flip()
            clock.tick(60)
            continue

        if settings_menu.active:
            settings_menu.update(mouse_pos, mouse_pressed)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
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
