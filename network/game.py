import pygame
import math
import random
import os
import json
import sys
import socket
import threading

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

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
DARK_GRAY = (30, 30, 30)
MID_GRAY = (80, 80, 80)
GRAY = (120, 120, 120)
LIGHT_GRAY = (180, 180, 180)
ALMOST_WHITE = (230, 230, 230)

RED = WHITE
GREEN = ALMOST_WHITE
BLUE = LIGHT_GRAY
YELLOW = WHITE
ORANGE = LIGHT_GRAY
PURPLE = GRAY
LASER_COLOR = WHITE
LIGHT_BLUE = LIGHT_GRAY
DARK_RED = MID_GRAY
GOLD = WHITE
BROWN = MID_GRAY
DARK_BROWN = DARK_GRAY
LIGHT_GOLD = ALMOST_WHITE
FROG_GREEN = LIGHT_GRAY
SHADOW_COLOR = DARK_GRAY

SERVER_IP = "193.233.20.178"
SERVER_PORT = 5555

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
    return "ПКМ" if key_bindings['move'] == 3 else pygame.key.name(key_bindings['move']).upper()


PVP_DAMAGE = {
    'Tinker':       {'rocket': 12, 'laser': 20, 'blink': 18, 'shiva': 10},
    'KOTL':         {'wave': 15, 'blinding': 8, 'dagon': 35, 'hex': 5},
    'Shadow Fiend': {'raze': 15, 'requiem': 25},
}


class NetworkClient:
    def __init__(self):
        self.sock = None
        self.connected = False
        self.my_id = None
        self.players = {}
        self.lock = threading.Lock()
        self.buffer = b''
        self.running = False
        self.chat_log = []
        self.thread = None

    def connect(self, host, port, name, char):
        self.disconnect()
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(5)
            self.sock.connect((host, port))
            self.sock.settimeout(None)
        except Exception as e:
            print(f"[client] не смог подключиться: {e}")
            self.sock = None
            self.connected = False
            return False

        self.connected = True
        self.running = True
        self.buffer = b''
        self.players = {}
        self.my_id = None
        self.chat_log = []

        self.send({'type': 'join', 'name': name, 'char': char})

        self.thread = threading.Thread(target=self._recv_loop, daemon=True)
        self.thread.start()
        return True

    def _recv_loop(self):
        while self.running:
            try:
                data = self.sock.recv(4096)
                if not data:
                    break
                self.buffer += data
                while b'\n' in self.buffer:
                    line, self.buffer = self.buffer.split(b'\n', 1)
                    if not line.strip():
                        continue
                    try:
                        msg = json.loads(line.decode('utf-8'))
                    except Exception:
                        continue
                    self._handle_message(msg)
            except Exception:
                break
        self.connected = False

    def _handle_message(self, msg):
        t = msg.get('type')
        with self.lock:
            if t == 'welcome':
                self.my_id = msg['id']
                for pid, p in msg['players'].items():
                    self.players[int(pid)] = p
            elif t == 'player_joined':
                self.players[msg['id']] = {
                    'name': msg['name'], 'char': msg['char'],
                    'x': msg['x'], 'y': msg['y'], 'hp': 100, 'max_hp': 100,
                    'kills': 0, 'deaths': 0, 'angle': 0
                }
            elif t == 'player_left':
                self.players.pop(msg['id'], None)
            elif t == 'state':
                pid = msg['id']
                if pid in self.players:
                    self.players[pid]['x'] = msg['x']
                    self.players[pid]['y'] = msg['y']
                    self.players[pid]['angle'] = msg.get('angle', 0)
            elif t == 'kill':
                killer = msg['killer']
                victim = msg['victim']
                if killer in self.players:
                    self.players[killer]['kills'] = self.players[killer].get('kills', 0) + 1
                if victim in self.players:
                    self.players[victim]['deaths'] = self.players[victim].get('deaths', 0) + 1
                    self.players[victim]['hp'] = 0
                self.chat_log.append((msg.get('killer_name', '?'),
                                      f"убил {msg.get('victim_name', '?')}",
                                      pygame.time.get_ticks()))
                if len(self.chat_log) > 6:
                    self.chat_log.pop(0)
            elif t == 'respawn':
                pid = msg['id']
                if pid in self.players:
                    self.players[pid]['x'] = msg['x']
                    self.players[pid]['y'] = msg['y']
                    self.players[pid]['hp'] = msg['hp']
            elif t == 'hp_update':
                if self.my_id in self.players:
                    self.players[self.my_id]['hp'] = msg['hp']
            elif t == 'stat_update':
                pid = msg['id']
                if pid in self.players:
                    self.players[pid]['hp'] = msg.get('hp', self.players[pid].get('hp', 100))
                    self.players[pid]['max_hp'] = msg.get('max_hp', self.players[pid].get('max_hp', 100))
                    self.players[pid]['kills'] = msg.get('kills', self.players[pid].get('kills', 0))
                    self.players[pid]['deaths'] = msg.get('deaths', self.players[pid].get('deaths', 0))
            elif t == 'chat':
                self.chat_log.append((msg.get('name', '?'), msg.get('text', ''),
                                      pygame.time.get_ticks()))
                if len(self.chat_log) > 6:
                    self.chat_log.pop(0)
            elif t == 'cc':
                pid = msg.get('target')
                kind = msg.get('kind')
                duration = msg.get('duration', 200)
                if pid in self.players:
                    now = pygame.time.get_ticks()
                    if kind == 'stun':
                        self.players[pid]['stun_until'] = now + duration
                        self.players[pid]['cast_interrupt'] = True
                    elif kind == 'fear':
                        self.players[pid]['fear_until'] = now + duration
                        self.players[pid]['fear_from'] = (msg.get('from_x', 0), msg.get('from_y', 0))
                        self.players[pid]['cast_interrupt'] = True
                    elif kind == 'pull':
                        self.players[pid]['stun_until'] = now + duration
                        self.players[pid]['cast_interrupt'] = True

    def send(self, data):
        if not self.connected or not self.sock:
            return
        try:
            self.sock.sendall((json.dumps(data) + '\n').encode('utf-8'))
        except Exception:
            self.connected = False

    def disconnect(self):
        self.running = False
        self.connected = False
        try:
            if self.sock:
                try:
                    self.sock.shutdown(socket.SHUT_RDWR)
                except Exception:
                    pass
                self.sock.close()
        except Exception:
            pass
        self.sock = None
        self.my_id = None
        self.players = {}
        self.buffer = b''
        self.chat_log = []
        self.thread = None


net = NetworkClient()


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
                    pygame.draw.circle(surf, WHITE, (self.x, self.y), r, 1)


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
        pygame.draw.rect(surf, WHITE, self.rect, 2)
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
            pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius + 8, 4)
        if self.hovered:
            pygame.draw.circle(surf, LIGHT_GRAY, (int(self.x), int(self.y)), self.radius + 5, 3)
        pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius - 5)
        first_letter = self.name[0]
        letter_surf = font_big.render(first_letter, True, BLACK)
        letter_rect = letter_surf.get_rect(center=(self.x, self.y))
        surf.blit(letter_surf, letter_rect)
        name_surf = font.render(self.name, True, WHITE)
        name_rect = name_surf.get_rect(center=(self.x, self.y + self.radius + 25))
        surf.blit(name_surf, name_rect)
        if self.hovered:
            desc_lines = [line.strip() for line in self.description.split('|')]
            total_height = len(desc_lines) * 22
            start_y = self.y - self.radius - 25 - total_height
            for i, line in enumerate(desc_lines):
                desc_surf = font_small.render(line, True, ALMOST_WHITE)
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
        skill_names = ['Skill 1', 'Skill 2', 'Skill 3', 'Skill 4', 'Skill 5', 'Skill 6']
        skill_keys = ['skill1', 'skill2', 'skill3', 'skill4', 'skill5', 'skill6']
        for i, (name, key) in enumerate(zip(skill_names, skill_keys)):
            key_name = pygame.key.name(key_bindings[key]).upper()
            btn = Button(WIDTH // 2, keys_y + i * 55, 350, 40, f"{name}: {key_name}", DARK_GRAY, MID_GRAY,
                         lambda k=key, n=name: self.start_key_binding(k, n))
            self.buttons.append(btn)
        move_btn = Button(WIDTH // 2, keys_y + 6 * 55, 350, 40, f"Move: {move_key_name()}",
                          DARK_GRAY, MID_GRAY, lambda: self.start_key_binding('move', 'Move'))
        self.buttons.append(move_btn)
        self.buttons.append(Button(WIDTH // 2, HEIGHT - 100, 200, 50, "Назад", DARK_GRAY, MID_GRAY, self.close))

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
        title = font_big.render("SETTINGS", True, WHITE)
        surf.blit(title, (WIDTH // 2 - title.get_width() // 2, 60))
        for button in self.buttons:
            button.draw(surf)
        if self.waiting_for_key:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            surf.blit(overlay, (0, 0))
            text1 = font_big.render("Нажми клавишу для", True, WHITE)
            text2 = font_big.render(f"{self.waiting_for_skill}", True, WHITE)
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
        self.cards = []
        self.selected_character = None
        self.back_button = Button(WIDTH // 2, HEIGHT - 60, 200, 50, "Назад", DARK_GRAY, MID_GRAY, self.close)
        self.connect_button = None
        self.name_input = ""
        self.name_active = False
        self.status_message = ""
        self.setup_ui()

    def setup_ui(self):
        descriptions = {
            "Tinker": "Tech genius|Rockets, Laser, Rearm|High burst damage",
            "KOTL": "Keeper of the Light|Illuminate, Chakra|Support mage",
            "Shadow Fiend": "Nevermore|Razes, Requiem|Shadow damage"
        }
        colors = {
            "Tinker": LIGHT_GRAY,
            "KOTL": ALMOST_WHITE,
            "Shadow Fiend": GRAY
        }
        names = ["Tinker", "KOTL", "Shadow Fiend"]
        center_x, center_y = WIDTH // 2, HEIGHT // 2 - 100
        spacing = 320
        xs = [center_x - spacing, center_x, center_x + spacing]
        self.cards = [CharacterCard(name, x, center_y, colors[name], descriptions[name])
                      for name, x in zip(names, xs)]
        self.connect_button = Button(WIDTH // 2, HEIGHT - 130, 280, 50,
                                     "ШПИЛИТЬ", DARK_GRAY, MID_GRAY, self.start_connect)

    def start_connect(self):
        if not self.selected_character:
            self.status_message = "Сначала выбери героя!"
            return

        name = self.name_input.strip() if self.name_input.strip() else f"Игрок{random.randint(100, 999)}"
        self.status_message = "Подключаюсь..."

        screen.fill(DARK_GRAY)
        msg = font_big.render("ПОДКЛЮЧАЮСЬ...", True, WHITE)
        screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, HEIGHT // 2 - 30))
        sub = font.render(f"{SERVER_IP}:{SERVER_PORT}", True, WHITE)
        screen.blit(sub, (WIDTH // 2 - sub.get_width() // 2, HEIGHT // 2 + 30))
        pygame.display.flip()

        ok = net.connect(SERVER_IP, SERVER_PORT, name, self.selected_character)
        if not ok:
            self.status_message = "Сервер недоступен"
            return

        wait_start = pygame.time.get_ticks()
        while net.my_id is None and net.connected:
            if pygame.time.get_ticks() - wait_start > 4000:
                break
            pygame.event.pump()
            clock.tick(30)

        if net.my_id is None:
            net.disconnect()
            self.status_message = "Сервер не ответил"
            return

        self.active = False
        self.status_message = ""
        self.name_active = False

    def update(self, mouse_pos, mouse_pressed):
        for card in self.cards:
            card.update(mouse_pos)
            if card.check_click(mouse_pos):
                self.selected_character = card.name
                for c in self.cards:
                    c.selected = False
                card.selected = True
        self.back_button.update(mouse_pos)
        self.connect_button.update(mouse_pos)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_button.hovered:
                self.close()
                return
            if self.connect_button.hovered:
                self.start_connect()
        if event.type == pygame.KEYDOWN and self.name_active:
            if event.key == pygame.K_RETURN:
                self.name_active = False
                self.start_connect()
            elif event.key == pygame.K_BACKSPACE:
                self.name_input = self.name_input[:-1]
            elif event.key == pygame.K_ESCAPE:
                self.name_active = False
            else:
                ch = event.unicode
                if ch.isprintable() and len(self.name_input) < 12:
                    self.name_input += ch

    def draw(self, surf):
        surf.fill(DARK_GRAY)
        title = font_big.render("MULTIPLAYER", True, WHITE)
        surf.blit(title, (WIDTH // 2 - title.get_width() // 2, 40))

        server_info = font_small.render(f"Сервер: {SERVER_IP}:{SERVER_PORT}", True, LIGHT_GRAY)
        surf.blit(server_info, (WIDTH // 2 - server_info.get_width() // 2, 110))

        for card in self.cards:
            card.draw(surf)

        name_rect = pygame.Rect(WIDTH // 2 - 150, HEIGHT - 220, 300, 45)
        color = WHITE if self.name_active else GRAY
        pygame.draw.rect(surf, BLACK, name_rect)
        pygame.draw.rect(surf, color, name_rect, 2)
        placeholder = "Введи ник"
        name_text = font.render(self.name_input if self.name_input else placeholder,
                                True, WHITE if self.name_input else GRAY)
        surf.blit(name_text, (name_rect.x + 10, name_rect.y + 10))

        self.connect_button.draw(surf)
        self.back_button.draw(surf)

        if self.status_message:
            msg = font_small.render(self.status_message, True, WHITE)
            surf.blit(msg, (WIDTH // 2 - msg.get_width() // 2, HEIGHT - 100))
        if self.selected_character:
            sel = font.render(f"Выбран: {self.selected_character}", True, WHITE)
            surf.blit(sel, (WIDTH // 2 - sel.get_width() // 2, HEIGHT - 290))
        hint = font_small.render("zxc???1000-7", True, WHITE)
        surf.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 260))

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
            "Tinker": LIGHT_GRAY,
            "KOTL": ALMOST_WHITE,
            "Shadow Fiend": GRAY
        }
        names = ["Tinker", "KOTL", "Shadow Fiend"]
        center_x, center_y = WIDTH // 2, HEIGHT // 2
        spacing = 320
        xs = [center_x - spacing, center_x, center_x + spacing]
        self.cards = [CharacterCard(name, x, center_y, colors[name], descriptions[name]) for name, x in
                      zip(names, xs)]
        self.back_button = Button(WIDTH // 2, HEIGHT - 60, 200, 50, "Назад", DARK_GRAY, MID_GRAY, self.close)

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
        title = font_big.render("SELECT CHARACTER", True, WHITE)
        surf.blit(title, (WIDTH // 2 - title.get_width() // 2, 80))
        for card in self.cards:
            card.draw(surf)
        self.back_button.draw(surf)
        if self.selected_character:
            select_text = font.render(f"Выбран: {self.selected_character}", True, WHITE)
            surf.blit(select_text, (WIDTH // 2 - select_text.get_width() // 2, HEIGHT - 170))
        instruction = font_small.render("Двойной клик — выбрать", True, WHITE)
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
        self.stun_until = 0
        self.fear_until = 0
        self.fear_from = None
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
        if self.hexed or now < self.stun_until:
            self.speed = 0
        else:
            self.speed = self.base_speed * self.slow_factor if self.slowed else self.base_speed

    def chase(self, target_x, target_y):
        now = pygame.time.get_ticks()
        if now < self.fear_until and self.fear_from:
            dx = self.x - self.fear_from[0]
            dy = self.y - self.fear_from[1]
            dist = math.hypot(dx, dy)
            if dist != 0:
                self.x += (dx / dist) * self.speed * 1.5
                self.y += (dy / dist) * self.speed * 1.5
            return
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
        self.color = WHITE

    def update(self, player_x, player_y):
        self.update_status()
        self.chase(player_x, player_y)

    def draw(self, surf):
        hp_percent = self.hp / self.max_hp
        draw_color = LIGHT_GRAY if hp_percent > 0.5 else GRAY
        if self.blinded:
            draw_color = MID_GRAY
        if self.hexed:
            draw_color = ALMOST_WHITE
        if pygame.time.get_ticks() < self.stun_until:
            draw_color = WHITE
        pygame.draw.circle(surf, draw_color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, BLACK, (int(self.x), int(self.y)), self.radius - 3)
        if self.hypnotized:
            pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius + 5, 2)
        if self.hexed:
            text = font_small.render("HEX", True, WHITE)
            surf.blit(text, (self.x - 20, self.y - self.radius - 10))
        if pygame.time.get_ticks() < self.stun_until:
            text = font_small.render("STUN", True, WHITE)
            surf.blit(text, (self.x - 25, self.y - self.radius - 25))
        if pygame.time.get_ticks() < self.fear_until:
            text = font_small.render("FEAR", True, WHITE)
            surf.blit(text, (self.x - 25, self.y + self.radius + 5))
        bar_width = self.radius * 2
        bar_height = 6
        hp_width = bar_width * (self.hp / self.max_hp)
        pygame.draw.rect(surf, BLACK, (self.x - self.radius, self.y - self.radius - 10, bar_width, bar_height))
        pygame.draw.rect(surf, WHITE, (self.x - self.radius, self.y - self.radius - 10, max(0, hp_width), bar_height))


class Boss(Mob):
    def __init__(self, wave, player_x, player_y):
        x = random.randint(100, WIDTH - 100)
        y = random.randint(50, HEIGHT // 3)
        hp = 30000 + wave * 1500
        speed = 0.6 + wave * 0.04
        damage = 40 + wave // 2
        super().__init__(x, y, 45, hp, speed, damage, slow_factor=0.5)
        self.color = MID_GRAY

    def update(self, player_x, player_y):
        self.update_status()
        self.chase(player_x, player_y)

    def draw(self, surf):
        hp_percent = self.hp / self.max_hp
        draw_color = GRAY if hp_percent > 0.3 else LIGHT_GRAY
        if self.blinded:
            draw_color = MID_GRAY
        if self.hexed:
            draw_color = ALMOST_WHITE
        pygame.draw.circle(surf, draw_color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius - 3, 3)
        pygame.draw.circle(surf, BLACK, (int(self.x), int(self.y)), self.radius - 5)
        eye_x = self.x + math.cos(self.angle) * 22
        eye_y = self.y + math.sin(self.angle) * 18
        pygame.draw.circle(surf, WHITE, (int(eye_x), int(eye_y)), 9)
        pygame.draw.circle(surf, BLACK, (int(eye_x), int(eye_y)), 5)
        second_eye_x = self.x + math.cos(self.angle + 0.5) * 22
        second_eye_y = self.y + math.sin(self.angle + 0.5) * 18
        pygame.draw.circle(surf, WHITE, (int(second_eye_x), int(second_eye_y)), 9)
        pygame.draw.circle(surf, BLACK, (int(second_eye_x), int(second_eye_y)), 5)
        if self.hexed:
            text = font_small.render("HEX", True, WHITE)
            surf.blit(text, (self.x - 20, self.y - self.radius - 25))
        bar_width = self.radius * 2
        bar_height = 8
        hp_width = bar_width * (self.hp / self.max_hp)
        pygame.draw.rect(surf, BLACK, (self.x - self.radius, self.y - self.radius - 15, bar_width, bar_height))
        pygame.draw.rect(surf, WHITE, (self.x - self.radius, self.y - self.radius - 15, max(0, hp_width), bar_height))
        boss_text = font_small.render("BOSS", True, WHITE)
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
        self.cast_interrupted = False
        self.stun_until = 0
        self.fear_until = 0
        self.fear_from = None

    def face_and_move(self, mouse_pos):
        now = pygame.time.get_ticks()
        mx, my = mouse_pos
        self.angle = math.atan2(my - self.y, mx - self.x)
        if now < self.stun_until:
            return
        if now < self.fear_until and self.fear_from:
            dx = self.x - self.fear_from[0]
            dy = self.y - self.fear_from[1]
            dist = math.hypot(dx, dy)
            if dist != 0:
                self.x += (dx / dist) * self.speed * 1.5
                self.y += (dy / dist) * self.speed * 1.5
            return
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
        pygame.draw.rect(surf, BLACK, (self.x - bar_width // 2, self.y - self.radius - 15, bar_width, bar_height))
        pygame.draw.rect(surf, WHITE, (self.x - bar_width // 2, self.y - self.radius - 15, max(0, hp_width), bar_height))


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
                enemy.stun_until = pygame.time.get_ticks() + 200
                return True, killed, enemy, False
        for boss in bosses[:]:
            if math.hypot(self.x - boss.x, self.y - boss.y) < self.radius + boss.radius:
                killed = boss.hit(damage=self.damage)
                boss.stun_until = pygame.time.get_ticks() + 200
                return True, killed, boss, True
        return False, False, None, False

    def draw(self, surf):
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, BLACK, (int(self.x), int(self.y)), self.radius - 2)


class Tinker(Character):
    def __init__(self):
        super().__init__(22, 100, 5)
        self.blink_range = 600
        self.shield_active = False
        self.shield_hp = 0
        self.shield_max_hp = 20
        self.shield_start_time = 0
        self.shield_duration = 15000
        self.cooldowns = {'skill1': 0, 'skill2': 0, 'skill3': 0, 'skill4': 0, 'skill5': 0, 'skill6': 0}
        self.max_cooldowns = {'skill1': 4000, 'skill2': 2000, 'skill3': 8000, 'skill4': 8000, 'skill5': 6000, 'skill6': 10000}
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
        if self.is_ready('skill1') and not self.rearming and pygame.time.get_ticks() >= self.stun_until:
            self.trigger_cooldown('skill1')
            return [Rocket(self.x, self.y) for _ in range(3)]
        return None

    def cast_skill2(self, enemies, bosses):
        if self.is_ready('skill2') and not self.rearming and (enemies or bosses) and pygame.time.get_ticks() >= self.stun_until:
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
        if self.is_ready('skill3') and not self.rearming and pygame.time.get_ticks() >= self.stun_until:
            self.trigger_cooldown('skill3')
            self.shield_active = True
            self.shield_hp = self.shield_max_hp
            self.shield_start_time = pygame.time.get_ticks()
            return True
        return None

    def cast_skill4(self):
        if not self.rearming and self.is_ready('skill4') and pygame.time.get_ticks() >= self.stun_until:
            self.rearming = True
            self.rearm_start_time = pygame.time.get_ticks()
            self.trigger_cooldown('skill4')
            return True
        return False

    def cast_skill5(self, mouse_pos, enemies, bosses):
        if self.is_ready('skill5') and not self.rearming and pygame.time.get_ticks() >= self.stun_until:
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
        if self.is_ready('skill6') and not self.rearming and pygame.time.get_ticks() >= self.stun_until:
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
            pygame.draw.rect(surf, LIGHT_GRAY,
                              (self.x - bar_width // 2, self.y - self.radius - 28, bar_width * shield_percent, 8))
            pygame.draw.rect(surf, WHITE, (self.x - bar_width // 2, self.y - self.radius - 28, bar_width, 8), 1)
        body_points = []
        for angle_offset in range(0, 360, 45):
            rad = math.radians(angle_offset) + self.angle
            body_points.append((self.x + math.cos(rad) * self.radius, self.y + math.sin(rad) * self.radius))
        pygame.draw.polygon(surf, LIGHT_GRAY, body_points)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius - 4)
        for offset in (0, 0.3):
            eye_x = self.x + math.cos(self.angle + offset) * 12
            eye_y = self.y + math.sin(self.angle + offset) * 8
            pygame.draw.circle(surf, WHITE, (int(eye_x), int(eye_y)), 6)
            pygame.draw.circle(surf, BLACK, (int(eye_x), int(eye_y)), 3)
        pygame.draw.rect(surf, GRAY, (self.x - 14, self.y - 22, 28, 12))
        if self.laser_visible:
            for bounce in self.laser_bounces:
                pygame.draw.line(surf, WHITE, (bounce[0], bounce[1]), (bounce[2], bounce[3]), 5)
                pygame.draw.circle(surf, WHITE, (int(bounce[2]), int(bounce[3])), 20, 4)
        if self.blink_active:
            for i in range(2):
                radius = 100 + i * 20
                pygame.draw.circle(surf, LIGHT_GRAY, (int(self.x), int(self.y)), radius, 3)
                pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), radius + 10, 2)
        if self.shiva_active:
            for i in range(2):
                pygame.draw.circle(surf, LIGHT_GRAY, (int(self.x), int(self.y)), 150 + i * 20, 2)
        if self.rearming:
            remaining = max(0, 800 - (pygame.time.get_ticks() - self.rearm_start_time)) / 1000
            text = font_big.render(f"{remaining:.1f}", True, WHITE)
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
        radius = int(self.radius * (1 - progress * 0.3))
        if radius > 0:
            for i in range(3):
                glow_radius = radius + i * 5
                shade = 200 - i * 40
                pygame.draw.circle(surf, (shade, shade, shade),
                                    (int(self.circle_x), int(self.circle_y)), glow_radius, 2)
            pygame.draw.circle(surf, WHITE, (int(self.circle_x), int(self.circle_y)), radius, 4)
            inner_r = max(3, radius - 18)
            pygame.draw.circle(surf, BLACK, (int(self.circle_x), int(self.circle_y)), inner_r)
            pygame.draw.circle(surf, WHITE, (int(self.circle_x), int(self.circle_y)), max(1, inner_r - 4))
            raze_text = font_small.render(f"RAZE {self.raze_type}", True, WHITE)
            surf.blit(raze_text, (self.circle_x - 30, self.circle_y - self.radius - 15))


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
                enemy.hit(damage=self.damage)
                enemy.fear_until = pygame.time.get_ticks() + 3000
                enemy.fear_from = (self.owner_x, self.owner_y)
                self.has_hit = True
                return True
        for boss in bosses[:]:
            if math.hypot(self.x - boss.x, self.y - boss.y) < self.radius + boss.radius:
                boss.hit(damage=self.damage)
                boss.fear_until = pygame.time.get_ticks() + 3000
                boss.fear_from = (self.owner_x, self.owner_y)
                self.has_hit = True
                return True
        return False

    def draw(self, surf):
        for i, pos in enumerate(self.trail):
            alpha = i / len(self.trail)
            trail_radius = int(self.radius * alpha)
            if trail_radius > 0:
                shade = int(80 + 100 * alpha)
                pygame.draw.circle(surf, (shade, shade, shade), (int(pos[0]), int(pos[1])), trail_radius)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, BLACK, (int(self.x), int(self.y)), self.radius - 3)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius - 8)
        for i in range(2):
            glow_radius = self.radius + i * 5
            pygame.draw.circle(surf, GRAY, (int(self.x), int(self.y)), glow_radius, 2)


class ShadowFiend(Character):
    def __init__(self):
        super().__init__(25, 100, 5)
        self.razes = []
        self.requiem_souls = []
        self.requiem_charging = False
        self.requiem_start_time = 0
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
            for angle in range(0, 360, 12):
                rad = math.radians(angle)
                direction = (math.cos(rad), math.sin(rad))
                self.requiem_souls.append(RequiemSoul(self.x, self.y, direction, angle))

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
        if self.is_ready(key) and not self.requiem_charging and pygame.time.get_ticks() >= self.stun_until:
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
        if self.is_ready('skill4') and not self.requiem_charging and pygame.time.get_ticks() >= self.stun_until:
            self.trigger_cooldown('skill4')
            self.requiem_charging = True
            self.requiem_start_time = pygame.time.get_ticks()
            return True
        return False

    def cast_skill5_blink(self, mouse_pos):
        if self.is_ready('skill5') and not self.requiem_charging and pygame.time.get_ticks() >= self.stun_until:
            mx = max(self.radius, min(WIDTH - self.radius, mouse_pos[0]))
            my = max(self.radius, min(HEIGHT - self.radius, mouse_pos[1]))
            if math.hypot(mx - self.x, my - self.y) <= 600:
                self.x, self.y = mx, my
                self.target_x, self.target_y = mx, my
                self.trigger_cooldown('skill5')
                return True
        return False

    def cast_skill6_refresher(self):
        if self.is_ready('skill6') and not self.requiem_charging and pygame.time.get_ticks() >= self.stun_until:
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
            pygame.draw.rect(surf, GRAY,
                              (self.x - bar_width // 2, self.y - self.radius - 28, bar_width * progress, 8))
            text = font_small.render("REQUIEM CHARGING", True, WHITE)
            surf.blit(text, (self.x - 90, self.y - self.radius - 45))
        body_points = []
        for angle_offset in range(0, 360, 45):
            rad = math.radians(angle_offset) + self.angle
            body_points.append((self.x + math.cos(rad) * self.radius, self.y + math.sin(rad) * self.radius))
        pygame.draw.polygon(surf, GRAY, body_points)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius - 4)
        for offset in (0, 0.3):
            eye_x = self.x + math.cos(self.angle + offset) * 14
            eye_y = self.y + math.sin(self.angle + offset) * 10
            pygame.draw.circle(surf, BLACK, (int(eye_x), int(eye_y)), 6)
            pygame.draw.circle(surf, WHITE, (int(eye_x), int(eye_y)), 3)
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
            shade = 200 - i * 40
            pygame.draw.polygon(surf, (shade, shade, shade), layer, 3)

        main_corners = [to_world(cx, cy) for cx, cy in corners_local]
        pygame.draw.polygon(surf, WHITE, main_corners, 2)

        s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        pygame.draw.polygon(s, (255, 255, 255, 100), main_corners)
        surf.blit(s, (0, 0))

        core_corners = [
            to_world(-3, -half_len),
            to_world(3, -half_len),
            to_world(3, half_len),
            to_world(-3, half_len),
        ]
        pygame.draw.polygon(surf, WHITE, core_corners)


class BlindingLight:
    def __init__(self, x, y, enemies, bosses):
        self.x = x
        self.y = y
        self.radius = 250
        self.active = True
        self.start_time = pygame.time.get_ticks()
        self.duration = 500
        self.pull_duration = 800
        self.pvp_hit_ids = set()

        for target in enemies + bosses:
            dist = math.hypot(target.x - x, target.y - y)
            if dist < self.radius:
                dx = x - target.x
                dy = y - target.y
                dist2 = math.hypot(dx, dy)
                if dist2 != 0:
                    pull_dist = min(dist2, 150)
                    target.x += (dx / dist2) * pull_dist
                    target.y += (dy / dist2) * pull_dist
                target.hit(damage=500)
                target.blinded = True
                target.blind_timer = pygame.time.get_ticks() + 3000
                target.stun_until = pygame.time.get_ticks() + self.pull_duration

    def update(self):
        if pygame.time.get_ticks() - self.start_time > self.duration:
            self.active = False

    def draw(self, surf):
        progress = (pygame.time.get_ticks() - self.start_time) / self.duration
        radius = self.radius * (0.3 + 0.7 * progress)
        for i in range(3):
            r = radius - i * 30
            if r > 0:
                pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), int(r), 3)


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
            pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), 25 + i * 10, 2)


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
        self.pvp_target = None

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
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, BLACK, (int(self.x), int(self.y)), self.radius - 2)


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
            pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius - i * 10, 3)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), 15)
        pygame.draw.circle(surf, BLACK, (int(self.x), int(self.y)), 8)
        text = font_small.render(f"WISP {remaining:.1f}s", True, WHITE)
        surf.blit(text, (self.x - 50, self.y - self.radius - 15))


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
        if self.is_ready('skill1') and pygame.time.get_ticks() >= self.stun_until:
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
        if self.is_ready('skill2') and pygame.time.get_ticks() >= self.stun_until:
            self.trigger_cooldown('skill2')
            self.blinding_lights.append(BlindingLight(mouse_pos[0], mouse_pos[1], enemies, bosses))
            return True
        return False

    def cast_skill3(self):
        if self.is_ready('skill3') and pygame.time.get_ticks() >= self.stun_until:
            self.chakra_effects.append(ChakraEffect(self.x, self.y))
            for key in ('skill1', 'skill2', 'skill4', 'skill5', 'skill6'):
                if self.cooldowns.get(key, 0) > 0:
                    self.cooldowns[key] = max(0, self.cooldowns[key] - 3000)
            self.trigger_cooldown('skill3')
            return True
        return False

    def cast_skill4(self, mouse_pos):
        if self.is_ready('skill4') and pygame.time.get_ticks() >= self.stun_until:
            self.will_o_wisp = WillOWisp(mouse_pos[0], mouse_pos[1])
            self.trigger_cooldown('skill4')
            return True
        return False

    def cast_skill5(self, mouse_pos, enemies, bosses):
        if self.is_ready('skill5') and pygame.time.get_ticks() >= self.stun_until:
            targets = enemies + bosses
            if targets:
                nearest = min(targets, key=lambda e: math.hypot(e.x - mouse_pos[0], e.y - mouse_pos[1]))
                self.dagon_bolts.append(Dagon(self.x, self.y, nearest, owner=self))
                self.trigger_cooldown('skill5')
                return True
            else:
                self.dagon_bolts.append(Dagon(self.x, self.y, None, owner=self))
                self.trigger_cooldown('skill5')
                return True
        return False

    def cast_skill6(self, mouse_pos, enemies, bosses):
        if self.is_ready('skill6') and pygame.time.get_ticks() >= self.stun_until:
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
            pygame.draw.rect(surf, LIGHT_GRAY,
                              (self.x - bar_width // 2, self.y - self.radius - 28, bar_width * progress, 8))
            text = font_small.render("CHARGING", True, WHITE)
            surf.blit(text, (self.x - 40, self.y - self.radius - 45))
        body_points = []
        for angle_offset in range(0, 360, 45):
            rad = math.radians(angle_offset) + self.angle
            body_points.append((self.x + math.cos(rad) * self.radius, self.y + math.sin(rad) * self.radius))
        pygame.draw.polygon(surf, ALMOST_WHITE, body_points)
        pygame.draw.circle(surf, WHITE, (int(self.x), int(self.y)), self.radius - 4)
        for offset in (0, 0.3):
            eye_x = self.x + math.cos(self.angle + offset) * 14
            eye_y = self.y + math.sin(self.angle + offset) * 10
            pygame.draw.circle(surf, BLACK, (int(eye_x), int(eye_y)), 6)
            pygame.draw.circle(surf, WHITE, (int(eye_x), int(eye_y)), 3)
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
    "Tinker": [('skill1', 'Rockets'), ('skill2', 'Laser'), ('skill3', 'Matrix'),
               ('skill4', 'Rearm'), ('skill5', 'Blink'), ('skill6', 'Shiva')],
    "KOTL": [('skill1', 'Illuminate'), ('skill2', 'Blinding Light'), ('skill3', 'Chakra'),
             ('skill4', 'Will-O-Wisp'), ('skill5', 'Dagon'), ('skill6', 'Hex')],
    "Shadow Fiend": [('skill1', 'Raze Near'), ('skill2', 'Raze Mid'), ('skill3', 'Raze Far'),
                     ('skill4', 'Requiem'), ('skill5', 'Blink'), ('skill6', 'Refresher')]
}

CHAR_COLORS = {"Tinker": LIGHT_GRAY, "KOTL": ALMOST_WHITE, "Shadow Fiend": GRAY}


def draw_minimap(character, enemies, bosses, char_type):
    minimap_size = 180
    minimap_x = WIDTH - minimap_size - 10
    minimap_y = HEIGHT - minimap_size - 10
    pygame.draw.rect(screen, DARK_GRAY, (minimap_x, minimap_y, minimap_size, minimap_size))
    pygame.draw.rect(screen, WHITE, (minimap_x, minimap_y, minimap_size, minimap_size), 2)
    player_map_x = minimap_x + (character.x / WIDTH) * minimap_size
    player_map_y = minimap_y + (character.y / HEIGHT) * minimap_size
    pygame.draw.circle(screen, WHITE, (int(player_map_x), int(player_map_y)), 4)
    for enemy in enemies:
        pygame.draw.circle(screen, LIGHT_GRAY, (int(minimap_x + (enemy.x / WIDTH) * minimap_size),
                                                 int(minimap_y + (enemy.y / HEIGHT) * minimap_size)), 2)
    for boss in bosses:
        pygame.draw.circle(screen, WHITE, (int(minimap_x + (boss.x / WIDTH) * minimap_size),
                                            int(minimap_y + (boss.y / HEIGHT) * minimap_size)), 5)


def draw_map():
    screen.fill(DARK_GRAY)
    for x in range(0, WIDTH, 80):
        for y in range(0, HEIGHT, 80):
            color = (40, 40, 40) if (x + y) % 160 == 0 else (30, 30, 30)
            pygame.draw.rect(screen, color, (x, y, 80, 80))


def make_character(character_name):
    if character_name == "Tinker":
        return Tinker(), "Tinker"
    if character_name == "KOTL":
        return KOTL(), "KOTL"
    return ShadowFiend(), "Shadow Fiend"


def game_over_screen(score, wave_number):
    button_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 80, 200, 50)
    menu_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 150, 200, 50)
    while True:
        screen.fill(DARK_GRAY)
        mouse_pos = pygame.mouse.get_pos()
        title = font_big.render("GAME OVER", True, WHITE)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 100))
        score_text = font.render(f"Score: {score}", True, WHITE)
        wave_text = font.render(f"Wave: {wave_number}", True, WHITE)
        screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, HEIGHT // 2 - 20))
        screen.blit(wave_text, (WIDTH // 2 - wave_text.get_width() // 2, HEIGHT // 2 + 20))
        button_color = LIGHT_GRAY if button_rect.collidepoint(mouse_pos) else GRAY
        pygame.draw.rect(screen, button_color, button_rect)
        pygame.draw.rect(screen, WHITE, button_rect, 2)
        restart_text = font.render("RESTART", True, WHITE)
        screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 95))
        menu_color = LIGHT_GRAY if menu_rect.collidepoint(mouse_pos) else GRAY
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
            title = font_big.render("PAUSED", True, WHITE)
            screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 200))
            for rect, label in ((resume_rect, "Resume"), (main_menu_rect, "Main Menu")):
                color = MID_GRAY if rect.collidepoint(mouse_pos) else DARK_GRAY
                pygame.draw.rect(screen, color, rect)
                pygame.draw.rect(screen, WHITE, rect, 2)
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
        screen.blit(font.render(f"HP: {character.hp}", True, WHITE), (10, 90))

        hp_bar_width = 300
        hp_bar_height = 20
        hp_width = hp_bar_width * (character.hp / character.max_hp)
        pygame.draw.rect(screen, BLACK, (WIDTH // 2 - hp_bar_width // 2, 10, hp_bar_width, hp_bar_height))
        pygame.draw.rect(screen, WHITE, (WIDTH // 2 - hp_bar_width // 2, 10, max(0, hp_width), hp_bar_height))

        cd_x = WIDTH - 220
        cd_y = 50
        for key, name in SKILL_NAMES[char_type]:
            if key in character.cooldowns:
                remaining = character.cooldown_remaining(key)
                if remaining > 0:
                    label = pygame.key.name(key_bindings[key]).upper()
                    screen.blit(font_small.render(f"{label}: {remaining}s", True, WHITE), (cd_x, cd_y))
                    cd_y += 25

        tips = [f"{move_key_name()} - move"] + [f"{pygame.key.name(key_bindings[k]).upper()} - {n}"
                                                 for k, n in SKILL_NAMES[char_type]]
        tips_start_y = HEIGHT - 30 - (len(tips) + 1) * 22
        for i, tip in enumerate(tips):
            screen.blit(font_small.render(tip, True, WHITE), (10, tips_start_y + i * 22))

        screen.blit(font_small.render("ESC - Menu", True, WHITE), (WIDTH - 150, HEIGHT - 30))

        pygame.display.flip()
        clock.tick(60)


def multiplayer_game():
    if not net.connected or net.my_id is None:
        return True

    with net.lock:
        my_data = dict(net.players.get(net.my_id, {}))
    my_char_name = my_data.get('char', 'Tinker')
    character, char_type = make_character(my_char_name)

    character.x = my_data.get('x', WIDTH // 2)
    character.y = my_data.get('y', HEIGHT - 150)
    character.target_x = character.x
    character.target_y = character.y

    click_anim = ClickAnimation()
    last_send = 0
    respawn_timer = 0
    dead = False
    show_scoreboard = True
    rockets = []

    while True:
        draw_map()
        mouse_pos = pygame.mouse.get_pos()
        now = pygame.time.get_ticks()

        with net.lock:
            players_snapshot = {k: dict(v) for k, v in net.players.items()}
            my_id = net.my_id
            chat_log = list(net.chat_log)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                net.disconnect()
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    net.disconnect()
                    return True
                if event.key == pygame.K_F1:
                    show_scoreboard = not show_scoreboard
                if not dead:
                    if char_type == "Tinker":
                        if event.key == key_bindings['skill1']:
                            new_rockets = character.cast_skill1()
                            if new_rockets:
                                rockets.extend(new_rockets)
                        elif event.key == key_bindings['skill3']:
                            character.cast_skill3()
                        elif event.key == key_bindings['skill4']:
                            character.cast_skill4()
                        elif event.key == key_bindings['skill5']:
                            character.cast_skill5(mouse_pos, [], [])
                        elif event.key == key_bindings['skill6']:
                            character.cast_skill6([], [])
                    elif char_type == "KOTL":
                        if event.key == key_bindings['skill1']:
                            character.start_charge_skill1()
                        elif event.key == key_bindings['skill2']:
                            character.cast_skill2(mouse_pos, [], [])
                        elif event.key == key_bindings['skill3']:
                            character.cast_skill3()
                        elif event.key == key_bindings['skill4']:
                            character.cast_skill4(mouse_pos)
                        elif event.key == key_bindings['skill5']:
                            character.cast_skill5(mouse_pos, [], [])
                        elif event.key == key_bindings['skill6']:
                            targets = [(pid, p) for pid, p in players_snapshot.items()
                                       if pid != my_id and p.get('hp', 0) > 0]
                            if targets and character.is_ready('skill6') and \
                               pygame.time.get_ticks() >= character.stun_until:
                                pid, p = min(targets,
                                             key=lambda t: math.hypot(t[1].get('x', 0) - mouse_pos[0],
                                                                      t[1].get('y', 0) - mouse_pos[1]))
                                net.send({'type': 'damage', 'target': pid,
                                          'damage': PVP_DAMAGE['KOTL']['hex']})
                                net.send({'type': 'cc', 'target': pid, 'kind': 'stun', 'duration': 3000})
                                character.trigger_cooldown('skill6')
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
            if event.type == pygame.KEYUP:
                if char_type == "KOTL" and event.key == key_bindings['skill1']:
                    character.release_skill1(mouse_pos)
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == key_bindings['move'] and not dead:
                    character.move_to(mouse_pos)
                    click_anim.start(mouse_pos[0], mouse_pos[1])

        my_data = players_snapshot.get(my_id, {})
        my_hp = my_data.get('hp', 100)
        my_max_hp = my_data.get('max_hp', 100)
        my_kills = my_data.get('kills', 0)
        my_deaths = my_data.get('deaths', 0)

        if 'stun_until' in my_data:
            character.stun_until = max(character.stun_until, my_data['stun_until'])
        if 'fear_until' in my_data:
            character.fear_until = my_data['fear_until']
            character.fear_from = my_data.get('fear_from')

        if my_hp <= 0 and not dead:
            dead = True
            respawn_timer = 60
        if dead:
            respawn_timer -= 1
            if respawn_timer <= 0:
                net.send({'type': 'respawn'})
                dead = False

        if not dead:
            character.update(mouse_pos, [], [])
            character.x = max(character.radius, min(WIDTH - character.radius, character.x))
            character.y = max(character.radius, min(HEIGHT - character.radius, character.y))

            if now - last_send > 50:
                net.send({'type': 'state',
                          'x': character.x, 'y': character.y,
                          'angle': character.angle})
                last_send = now

        if not dead and char_type == "Tinker":
            pvp_targets = [(pid, p) for pid, p in players_snapshot.items()
                           if pid != my_id and p.get('hp', 0) > 0]

            for rocket in rockets[:]:
                if pvp_targets:
                    pid, tgt = min(pvp_targets,
                                   key=lambda t: math.hypot(rocket.x - t[1].get('x', 0),
                                                            rocket.y - t[1].get('y', 0)))
                    dx = tgt.get('x', 0) - rocket.x
                    dy = tgt.get('y', 0) - rocket.y
                    dist = math.hypot(dx, dy)
                    if dist != 0:
                        rocket.x += (dx / dist) * rocket.speed
                        rocket.y += (dy / dist) * rocket.speed
                else:
                    rocket.x += math.cos(rocket.angle) * rocket.speed
                    rocket.y += math.sin(rocket.angle) * rocket.speed

                hit_player = False
                for pid, p in pvp_targets:
                    if math.hypot(rocket.x - p.get('x', 0), rocket.y - p.get('y', 0)) < rocket.radius + 25:
                        net.send({'type': 'damage', 'target': pid,
                                  'damage': PVP_DAMAGE['Tinker']['rocket']})
                        net.send({'type': 'cc', 'target': pid, 'kind': 'stun', 'duration': 200})
                        hit_player = True
                        break
                if hit_player or rocket.x < -100 or rocket.x > WIDTH + 100 or \
                   rocket.y < -100 or rocket.y > HEIGHT + 100:
                    if rocket in rockets:
                        rockets.remove(rocket)

        if not dead and char_type == "Shadow Fiend":
            for raze in character.razes:
                if not raze.has_hit:
                    for pid, p in players_snapshot.items():
                        if pid == my_id:
                            continue
                        if p.get('hp', 0) <= 0:
                            continue
                        if math.hypot(raze.circle_x - p.get('x', 0),
                                      raze.circle_y - p.get('y', 0)) < raze.radius + 25:
                            net.send({'type': 'damage', 'target': pid,
                                      'damage': PVP_DAMAGE['Shadow Fiend']['raze']})
                            raze.has_hit = True
                            break

            for soul in character.requiem_souls:
                if not soul.has_hit:
                    for pid, p in players_snapshot.items():
                        if pid == my_id:
                            continue
                        if p.get('hp', 0) <= 0:
                            continue
                        if math.hypot(soul.x - p.get('x', 0), soul.y - p.get('y', 0)) < soul.radius + 25:
                            net.send({'type': 'damage', 'target': pid,
                                      'damage': PVP_DAMAGE['Shadow Fiend']['requiem']})
                            net.send({'type': 'cc', 'target': pid, 'kind': 'fear',
                                      'duration': 3000,
                                      'from_x': character.x, 'from_y': character.y})
                            soul.has_hit = True
                            break

        if not dead and char_type == "KOTL":
            for wave in character.waves:
                for pid, p in players_snapshot.items():
                    if pid == my_id:
                        continue
                    if p.get('hp', 0) <= 0:
                        continue
                    if pid in wave.hit_ids:
                        continue
                    dx = p.get('x', 0) - wave.x
                    dy = p.get('y', 0) - wave.y
                    along = dx * wave.direction[0] + dy * wave.direction[1]
                    across = dx * wave.perp_x + dy * wave.perp_y
                    if abs(along) < wave.thickness // 2 + 25 and abs(across) < wave.length // 2 + 25:
                        wave.hit_ids.add(pid)
                        net.send({'type': 'damage', 'target': pid,
                                  'damage': PVP_DAMAGE['KOTL']['wave']})

            for light in character.blinding_lights:
                for pid, p in players_snapshot.items():
                    if pid == my_id or p.get('hp', 0) <= 0:
                        continue
                    if pid in light.pvp_hit_ids:
                        continue
                    if math.hypot(light.x - p.get('x', 0), light.y - p.get('y', 0)) < light.radius:
                        light.pvp_hit_ids.add(pid)
                        net.send({'type': 'damage', 'target': pid,
                                  'damage': PVP_DAMAGE['KOTL']['blinding']})
                        net.send({'type': 'cc', 'target': pid, 'kind': 'pull', 'duration': 800})

            for bolt in character.dagon_bolts[:]:
                if bolt.pvp_target is None:
                    targets = [(pid, p) for pid, p in players_snapshot.items()
                               if pid != my_id and p.get('hp', 0) > 0]
                    if targets:
                        pid, p = min(targets,
                                     key=lambda t: math.hypot(bolt.x - t[1].get('x', 0),
                                                              bolt.y - t[1].get('y', 0)))
                        bolt.pvp_target = (pid, p)
                if bolt.pvp_target:
                    pid, p = bolt.pvp_target
                    dx = p.get('x', 0) - bolt.x
                    dy = p.get('y', 0) - bolt.y
                    dist = math.hypot(dx, dy)
                    if dist > 0:
                        bolt.x += (dx / dist) * bolt.speed
                        bolt.y += (dy / dist) * bolt.speed
                        if dist < bolt.radius + 25:
                            net.send({'type': 'damage', 'target': pid,
                                      'damage': PVP_DAMAGE['KOTL']['dagon']})
                            bolt.active = False
                if not bolt.active:
                    character.dagon_bolts.remove(bolt)

        for pid, p in players_snapshot.items():
            if pid == my_id:
                continue
            px, py = p.get('x', 0), p.get('y', 0)
            php = p.get('hp', 100)
            pmax = p.get('max_hp', 100)
            pcolor = CHAR_COLORS.get(p.get('char', 'Tinker'), WHITE)

            pygame.draw.circle(screen, BLACK, (int(px + 3), int(py + 3)), 25)
            pygame.draw.circle(screen, pcolor, (int(px), int(py)), 25)
            pygame.draw.circle(screen, WHITE, (int(px), int(py)), 18)
            name_surf = font_small.render(p.get('name', '?'), True, WHITE)
            screen.blit(name_surf, (px - name_surf.get_width() // 2, py - 50))
            bar_w = 60
            bar_h = 6
            pygame.draw.rect(screen, BLACK, (px - bar_w // 2, py - 40, bar_w, bar_h))
            pygame.draw.rect(screen, WHITE,
                             (px - bar_w // 2, py - 40, bar_w * max(0, php) / max(1, pmax), bar_h))
            kd = font_small.render(f"K:{p.get('kills', 0)} D:{p.get('deaths', 0)}", True, WHITE)
            screen.blit(kd, (px - kd.get_width() // 2, py + 32))
            if php <= 0:
                s = pygame.Surface((60, 60), pygame.SRCALPHA)
                pygame.draw.circle(s, (0, 0, 0, 150), (30, 30), 25)
                screen.blit(s, (px - 30, py - 30))
                dead_text = font_small.render("DEAD", True, WHITE)
                screen.blit(dead_text, (px - dead_text.get_width() // 2, py - 8))

        if not dead:
            character.draw(screen)
            if char_type == "Tinker":
                for rocket in rockets:
                    rocket.draw(screen)
        else:
            dead_text = font_big.render(f"RESPAWN IN {max(0, respawn_timer // 60)}...", True, WHITE)
            screen.blit(dead_text, (WIDTH // 2 - dead_text.get_width() // 2, HEIGHT // 2))

        click_anim.draw(screen)

        screen.blit(font.render(f"HP: {int(my_hp)}/{my_max_hp}", True, WHITE), (10, 10))
        screen.blit(font.render(f"Kills: {my_kills}", True, WHITE), (10, 50))
        screen.blit(font.render(f"Deaths: {my_deaths}", True, WHITE), (10, 90))

        bonus_dmg = 1.0 + my_kills * 0.05 - my_deaths * 0.03
        bonus_dmg = max(0.3, bonus_dmg)
        bonus_text = font_small.render(f"Damage: {int(bonus_dmg * 100)}%", True, WHITE)
        screen.blit(bonus_text, (10, 130))

        if show_scoreboard:
            board_w = 500
            board_h = 40 + (len(players_snapshot) + 1) * 30
            bx = WIDTH // 2 - board_w // 2
            by = 100
            s = pygame.Surface((board_w, board_h), pygame.SRCALPHA)
            s.fill((0, 0, 0, 180))
            screen.blit(s, (bx, by))
            pygame.draw.rect(screen, WHITE, (bx, by, board_w, board_h), 2)

            title = font.render("SCOREBOARD", True, WHITE)
            screen.blit(title, (bx + board_w // 2 - title.get_width() // 2, by + 5))

            header = font_small.render(f"{'Name':<15}{'Hero':<15}{'K':<5}{'D':<5}", True, WHITE)
            screen.blit(header, (bx + 15, by + 40))

            sorted_players = sorted(players_snapshot.items(), key=lambda x: -x[1].get('kills', 0))
            for i, (pid, p) in enumerate(sorted_players):
                row = font_small.render(
                    f"{p.get('name', '?')[:14]:<15}{p.get('char', '?')[:14]:<15}"
                    f"{p.get('kills', 0):<5}{p.get('deaths', 0):<5}",
                    True, WHITE
                )
                screen.blit(row, (bx + 15, by + 65 + i * 25))

        log_y = HEIGHT - 200
        for i, (name, text, _) in enumerate(chat_log[-4:]):
            msg = font_small.render(f"{name}: {text}", True, WHITE)
            screen.blit(msg, (WIDTH - 400, log_y + i * 20))

        tips = [f"{move_key_name()} - move"] + [f"{pygame.key.name(key_bindings[k]).upper()} - {n}"
                                                 for k, n in SKILL_NAMES[char_type]]
        tips_start_y = HEIGHT - 30 - (len(tips) + 2) * 22
        for i, tip in enumerate(tips):
            screen.blit(font_small.render(tip, True, WHITE), (10, tips_start_y + i * 22))
        screen.blit(font_small.render("F1 - Scoreboard | ESC - exit", True, WHITE),
                    (10, tips_start_y + (len(tips)) * 22 + 5))

        pygame.display.flip()
        clock.tick(60)


def main_menu():
    settings_menu = SettingsMenu()
    multiplayer_menu = MultiplayerMenu()
    character_select = CharacterSelectMenu()
    buttons = [
        Button(WIDTH // 2, 350, 300, 60, "Singleplayer", DARK_GRAY, MID_GRAY),
        Button(WIDTH // 2, 430, 300, 60, "Multiplayer", DARK_GRAY, MID_GRAY),
        Button(WIDTH // 2, 510, 300, 60, "Settings", DARK_GRAY, MID_GRAY),
        Button(WIDTH // 2, 590, 300, 60, "Quit", DARK_GRAY, MID_GRAY)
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
                if event.type == pygame.MOUSEBUTTONDOWN:
                    name_rect = pygame.Rect(WIDTH // 2 - 150, HEIGHT - 220, 300, 45)
                    multiplayer_menu.name_active = name_rect.collidepoint(mouse_pos)
                multiplayer_menu.handle_event(event)
            multiplayer_menu.draw(screen)
            pygame.display.flip()
            clock.tick(60)

            if not multiplayer_menu.active and net.connected and net.my_id is not None:
                if not multiplayer_game():
                    return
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
        title = font_title.render("DOTO 2", True, WHITE)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 150))
        for button in buttons:
            button.draw(screen)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main_menu()
