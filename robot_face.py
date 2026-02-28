# import pygame
# import math
# import random

# # --- CONFIGURATION ---
# WIDTH, HEIGHT = 800, 480
# BG_COLOR = (5, 0, 5)             
# EYE_COLOR = (220, 20, 20)        
# PUPIL_COLOR = (0, 0, 0)          
# IRIS_COLOR = (80, 0, 0)          
# HIGHLIGHT_COLOR = (255, 150, 150)

# # Fonts
# pygame.font.init()
# try:
#     FONT_404 = pygame.font.SysFont("consolas", 25, bold=True)
#     FONT_Q = pygame.font.SysFont("arial", 120, bold=True)
# except:
#     FONT_404 = pygame.font.SysFont(None, 25)
#     FONT_Q = pygame.font.SysFont(None, 120)

# class CatEyes:
#     def __init__(self, screen):
#         self.screen = screen
#         self.state = "NEUTRAL"
#         self.target_state = "NEUTRAL"
        
#         # Blink Variables
#         self.blink_timer = 0
#         self.blink_interval = 180
#         self.is_blinking = False
#         self.blink_progress = 0
        
#         # Animation Variables
#         self.dizzy_angle = 0
#         self.transition_speed = 0.2
        
#         # Tracking Variables
#         self.look_x = 0
#         self.look_y = 0
#         self.target_look_x = 0
#         self.target_look_y = 0
        
#         # Default Eye Parameters
#         self.current_params = {
#             'eye_width': 120, 'eye_height': 130,
#             'pupil_width': 18, 'pupil_height': 110,
#             'eye_tilt': 15, 'lid_top': 20, 'lid_bottom': 0
#         }
#         self.target_params = self.current_params.copy()
        
#         # Thought Bubble Variables
#         self.thought_type = None    # 'STORM', 'SUN', 'MOON', 'FISH', 'MUSIC'
#         self.thought_timer = 0
#         self.thought_duration = 0
#         self.thought_anim = 0       # Animation counter
        
#     def set_state(self, new_state):
#         if self.state != new_state:
#             self.state = new_state 
#             self.target_state = new_state
#             self.target_params = self.get_state_params(new_state)
    
#     def get_state_params(self, state):
#         params = {
#             'NEUTRAL': {'eye_width': 120, 'eye_height': 130, 'pupil_width': 18, 'pupil_height': 110, 'eye_tilt': 15, 'lid_top': 20, 'lid_bottom': 0},
#             'ANGRY':   {'eye_width': 110, 'eye_height': 125, 'pupil_width': 10, 'pupil_height': 95, 'eye_tilt': 35, 'lid_top': 55, 'lid_bottom': 0},
#             'HAPPY':   {'eye_width': 130, 'eye_height': 120, 'pupil_width': 22, 'pupil_height': 90, 'eye_tilt': 10, 'lid_top': 0, 'lid_bottom': 50},
#             'PLAYFUL': {'eye_width': 130, 'eye_height': 140, 'pupil_width': 14, 'pupil_height': 125, 'eye_tilt': 5, 'lid_top': 0, 'lid_bottom': 0},
#             'SLEEPY':  {'eye_width': 140, 'eye_height': 70,  'pupil_width': 25, 'pupil_height': 40,  'eye_tilt': 10, 'lid_top': 65, 'lid_bottom': 10},
#             'DIZZY':   {'eye_width': 130, 'eye_height': 130, 'pupil_width': 15, 'pupil_height': 15,  'eye_tilt': 0, 'lid_top': 0, 'lid_bottom': 0},
#             'SURPRISED':{'eye_width': 110, 'eye_height': 180, 'pupil_width': 30, 'pupil_height': 130, 'eye_tilt': 0, 'lid_top': -20, 'lid_bottom': -20},
#             'CURIOUS': {'eye_width': 125, 'eye_height': 155, 'pupil_width': 18, 'pupil_height': 110, 'eye_tilt': -10,'lid_top': 0, 'lid_bottom': 0},
#             'CONFUSED': {'eye_width': 130, 'eye_height': 130, 'pupil_width': 15, 'pupil_height': 15, 'eye_tilt': 20, 'lid_top': 10, 'lid_bottom': 0},
#             'SCARED':  {'eye_width': 100, 'eye_height': 170, 'pupil_width': 8, 'pupil_height': 60,   'eye_tilt': 0, 'lid_top': -15, 'lid_bottom': -15},
#             'SYSTEM_FAIL': {'eye_width': 140, 'eye_height': 100, 'pupil_width': 0, 'pupil_height': 0, 'eye_tilt': 0, 'lid_top': 0, 'lid_bottom': 0}
#         }
#         return params.get(state, params['NEUTRAL'])
    
#     def update(self):
#         # 1. Smooth Transition
#         for key in self.current_params:
#             diff = self.target_params[key] - self.current_params[key]
#             self.current_params[key] += diff * self.transition_speed
        
#         # 2. Eye Look / Dizzy Logic
#         if self.state == 'DIZZY':
#             self.dizzy_angle += 0.15
#         elif self.state == 'CONFUSED':
#             self.dizzy_angle += 0.08  # Slower spiral for confused
#         else:
#             self.look_x += (self.target_look_x - self.look_x) * 0.1
#             self.look_y += (self.target_look_y - self.look_y) * 0.1
        
#         # 3. Blink Logic
#         self.blink_timer += 1
#         if self.blink_timer > self.blink_interval:
#             self.is_blinking = True
#             self.blink_progress += 0.3
#             if self.blink_progress >= 1.0:
#                 self.blink_progress = 0
#                 self.is_blinking = False
#                 self.blink_timer = 0
#                 self.blink_interval = 120 + (pygame.time.get_ticks() % 180)
        
#         self.draw()
    
#     def set_thought(self, thought_type, duration_ms=4000):
#         """Show a thought bubble above the eyes.
#         Types: 'STORM', 'SUN', 'MOON', 'FISH', 'MUSIC' or None to clear.
#         """
#         self.thought_type = thought_type
#         self.thought_timer = pygame.time.get_ticks()
#         self.thought_duration = duration_ms
#         self.thought_anim = 0
    
#     def draw(self):
#         cx, cy = WIDTH // 2, HEIGHT // 2
#         spacing = 140
        
#         self.draw_eye(cx - spacing, cy, flip=True)
#         self.draw_eye(cx + spacing, cy, flip=False)

#         if self.state == 'CURIOUS':
#             q_surf = FONT_Q.render("?", True, EYE_COLOR)
#             q_rect = q_surf.get_rect(center=(cx, cy - 180))
#             self.screen.blit(q_surf, q_rect)
        
#         # --- THOUGHT BUBBLES ---
#         if self.thought_type:
#             elapsed = pygame.time.get_ticks() - self.thought_timer
#             if elapsed > self.thought_duration:
#                 self.thought_type = None
#             else:
#                 self.thought_anim += 1
#                 # Small trailing dots leading up to the thought
#                 bubble_y = cy - 200
#                 pygame.draw.circle(self.screen, (80, 80, 80), (cx + 40, cy - 120), 5)
#                 pygame.draw.circle(self.screen, (100, 100, 100), (cx + 30, cy - 145), 8)
#                 pygame.draw.circle(self.screen, (120, 120, 120), (cx + 15, cy - 170), 11)
                
#                 if self.thought_type == 'STORM':
#                     self._draw_storm(cx, bubble_y)
#                 elif self.thought_type == 'SUN':
#                     self._draw_sun(cx, bubble_y)
#                 elif self.thought_type == 'MOON':
#                     self._draw_moon(cx, bubble_y)
#                 elif self.thought_type == 'FISH':
#                     self._draw_fish(cx, bubble_y)
#                 elif self.thought_type == 'MUSIC':
#                     self._draw_music(cx, bubble_y)
    
#     # --- THOUGHT: STORM CLOUD + LIGHTNING ---
#     def _draw_storm(self, cx, cy):
#         cloud_color = (100, 100, 120)
#         # Cloud body (overlapping circles)
#         pygame.draw.circle(self.screen, cloud_color, (cx - 20, cy), 22)
#         pygame.draw.circle(self.screen, cloud_color, (cx + 5, cy - 10), 26)
#         pygame.draw.circle(self.screen, cloud_color, (cx + 25, cy), 20)
#         pygame.draw.circle(self.screen, cloud_color, (cx, cy + 5), 24)
        
#         # Lightning bolt (flickers)
#         if (self.thought_anim // 8) % 3 != 0:  # Flash pattern
#             bolt_color = (255, 255, 50)
#             bolt = [
#                 (cx + 2, cy + 18),
#                 (cx - 8, cy + 34),
#                 (cx, cy + 32),
#                 (cx - 6, cy + 48),
#                 (cx + 10, cy + 28),
#                 (cx + 3, cy + 30),
#             ]
#             pygame.draw.lines(self.screen, bolt_color, False, bolt, 3)
    
#     # --- THOUGHT: SUNSHINE ---
#     def _draw_sun(self, cx, cy):
#         sun_color = (255, 220, 50)
#         glow_color = (255, 180, 30)
#         # Sun circle
#         pygame.draw.circle(self.screen, sun_color, (cx, cy), 18)
#         pygame.draw.circle(self.screen, glow_color, (cx, cy), 12)
        
#         # Rotating rays
#         angle_offset = self.thought_anim * 0.05
#         for i in range(8):
#             a = angle_offset + (i * math.pi / 4)
#             x1 = cx + math.cos(a) * 22
#             y1 = cy + math.sin(a) * 22
#             x2 = cx + math.cos(a) * 34
#             y2 = cy + math.sin(a) * 34
#             pygame.draw.line(self.screen, sun_color, (int(x1), int(y1)), (int(x2), int(y2)), 2)
    
#     # --- THOUGHT: MOON + STARS ---
#     def _draw_moon(self, cx, cy):
#         moon_color = (220, 220, 180)
#         # Crescent moon (full circle + overlapping dark circle)
#         pygame.draw.circle(self.screen, moon_color, (cx - 15, cy), 16)
#         pygame.draw.circle(self.screen, BG_COLOR, (cx - 8, cy - 4), 14)
        
#         # Twinkling stars
#         star_positions = [(cx + 15, cy - 12), (cx + 25, cy + 5), (cx + 8, cy + 15)]
#         for i, (sx, sy) in enumerate(star_positions):
#             # Twinkle effect: stars grow and shrink
#             twinkle = abs(math.sin(self.thought_anim * 0.08 + i * 1.5))
#             size = int(2 + twinkle * 3)
#             star_color = (255, 255, int(180 + twinkle * 75))
#             pygame.draw.circle(self.screen, star_color, (sx, sy), size)
    
#     # --- THOUGHT: FISH ---
#     def _draw_fish(self, cx, cy):
#         fish_color = (255, 140, 50)
#         tail_color = (255, 100, 30)
#         # Fish bounces up and down
#         bob = int(math.sin(self.thought_anim * 0.1) * 6)
#         fy = cy + bob
        
#         # Fish body (ellipse)
#         body_rect = pygame.Rect(cx - 18, fy - 8, 36, 16)
#         pygame.draw.ellipse(self.screen, fish_color, body_rect)
        
#         # Tail (triangle)
#         tail = [(cx - 18, fy), (cx - 30, fy - 10), (cx - 30, fy + 10)]
#         pygame.draw.polygon(self.screen, tail_color, tail)
        
#         # Eye
#         pygame.draw.circle(self.screen, (255, 255, 255), (cx + 8, fy - 2), 4)
#         pygame.draw.circle(self.screen, (0, 0, 0), (cx + 9, fy - 2), 2)
        
#         # Little bubbles
#         for i in range(3):
#             bx = cx + 20 + i * 8
#             by = fy - 12 - i * 7 + int(math.sin(self.thought_anim * 0.15 + i) * 3)
#             pygame.draw.circle(self.screen, (150, 200, 255), (bx, by), 3 - i, 1)
    
#     # --- THOUGHT: MUSIC NOTES ---
#     def _draw_music(self, cx, cy):
#         note_color = (200, 150, 255)
#         # Two floating notes that sway
#         for i, offset_x in enumerate([-18, 18]):
#             sway = math.sin(self.thought_anim * 0.08 + i * 2) * 8
#             bob = math.cos(self.thought_anim * 0.06 + i) * 5
#             nx = int(cx + offset_x + sway)
#             ny = int(cy + bob)
            
#             # Note head (filled circle)
#             pygame.draw.circle(self.screen, note_color, (nx, ny), 5)
#             # Stem
#             pygame.draw.line(self.screen, note_color, (nx + 5, ny), (nx + 5, ny - 18), 2)
#             # Flag
#             flag = [(nx + 5, ny - 18), (nx + 14, ny - 14), (nx + 5, ny - 10)]
#             pygame.draw.polygon(self.screen, note_color, flag)
    
#     def draw_eye(self, x, y, flip):
#         p = self.current_params
#         size = 400
#         surf = pygame.Surface((size, size), pygame.SRCALPHA)
#         c = size // 2
        
#         if self.state in ('DIZZY', 'CONFUSED'):
#             offset = 0 if flip else math.pi 
#             lx = math.cos(self.dizzy_angle + offset) * 0.6
#             ly = math.sin(self.dizzy_angle + offset) * 0.6
#         else:
#             lx = self.look_x
#             ly = self.look_y

#         eye_w = p['eye_width']
#         eye_h = p['eye_height']
        
#         if self.is_blinking:
#             blink_factor = 1 - abs(self.blink_progress - 0.5) * 2
#             eye_h *= (1 - blink_factor * 0.95)

#         points = []
#         if self.state == 'SYSTEM_FAIL':
#             rect_w, rect_h = eye_w, eye_h
#             points = [(c - rect_w//2, c - rect_h//2), (c + rect_w//2, c - rect_h//2), 
#                       (c + rect_w//2, c + rect_h//2), (c - rect_w//2, c + rect_h//2)]
#         else:
#             segments = 40
#             for i in range(segments + 1):
#                 angle = (i / segments) * math.pi * 2
#                 px = c + math.cos(angle) * eye_w * 0.5
#                 py = c + math.sin(angle) * eye_h * 0.5
#                 points.append((px, py))
        
#         pygame.draw.polygon(surf, EYE_COLOR, points)
        
#         if self.state == 'SYSTEM_FAIL':
#             text_surf = FONT_404.render("404", True, PUPIL_COLOR)
#             text_rect = text_surf.get_rect(center=(c, c))
#             surf.blit(text_surf, text_rect)
#         else:
#             # Iris & Pupil
#             iris_w, iris_h = eye_w * 0.7, eye_h * 0.7
#             pygame.draw.ellipse(surf, IRIS_COLOR, (c - iris_w//2 + lx * 12, c - iris_h//2 + ly * 12, iris_w, iris_h))
            
#             pupil_w, pupil_h = p['pupil_width'], min(p['pupil_height'], eye_h * 0.85)
#             pygame.draw.ellipse(surf, PUPIL_COLOR, (c - pupil_w//2 + lx * 15, c - pupil_h//2 + ly * 15, pupil_w, pupil_h))

#             if not self.is_blinking or self.blink_progress < 0.3:
#                 pygame.draw.circle(surf, HIGHLIGHT_COLOR, (int(c - eye_w * 0.2 + lx * 5), int(c - eye_h * 0.2 + ly * 5)), 8)

#         # Eyelids
#         if p['lid_top'] > 0:
#             pygame.draw.rect(surf, BG_COLOR, (c - size//2, c - size//2, size, size//2 - eye_h//2 + p['lid_top']))
#         if p['lid_bottom'] > 0:
#             top_y = c + eye_h//2 - p['lid_bottom']
#             pygame.draw.rect(surf, BG_COLOR, (c - size//2, top_y, size, size - top_y))

#         tilt = -p['eye_tilt'] if flip else p['eye_tilt']
#         rotated = pygame.transform.rotozoom(surf, tilt, 1.0)
#         self.screen.blit(rotated, rotated.get_rect(center=(x, y)))


# # ══════════════════════════════════════════════════════════════════════════════
# #  IDLE RAIN SCENE — atmospheric background for idle state
# # ══════════════════════════════════════════════════════════════════════════════

# # Palette for the rain scene
# _SKY_TOP    = (8,  12, 22)
# _SKY_BOT    = (22, 30, 48)
# _GROUND_C   = (18, 22, 30)
# _RAIN_C     = (120, 170, 255)
# _PUDDLE_C   = (60, 100, 180)


# class _Rain:
#     """Falling raindrops with ground ripples."""

#     def __init__(self, width, height):
#         self.w = width
#         self.h = height
#         self.drops = []
#         self.ripples = []
#         self.intensity = 0.0

#         for _ in range(40):
#             self._spawn(random_y=True)

#     def _spawn(self, random_y=False):
#         y = random.randint(0, self.h) if random_y else random.randint(-60, -5)
#         self.drops.append({
#             'x': random.randint(-40, self.w + 20),
#             'y': y,
#             'spd': random.uniform(7, 16) * (0.4 + self.intensity * 0.6),
#             'len': random.uniform(10, 28),
#             'a':   random.randint(50, 160),
#         })

#     def _ripple(self, x):
#         self.ripples.append({
#             'x': x, 'y': self.h - 4,
#             'r': 1.0, 'max_r': random.randint(10, 20),
#             'a': 140,
#         })

#     def update(self):
#         target = min(250, int(self.intensity * 250))
#         while len(self.drops) < target:
#             self._spawn()

#         wind = 1.8
#         kept = []
#         for d in self.drops:
#             d['x'] += wind
#             d['y'] += d['spd']
#             if d['y'] < self.h:
#                 kept.append(d)
#             else:
#                 if random.random() < 0.4:
#                     self._ripple(int(d['x']))
#                 self._spawn()
#         self.drops = kept

#         kept_r = []
#         for r in self.ripples:
#             r['r'] += 1.1
#             r['a'] -= 9
#             if r['a'] > 0 and r['r'] < r['max_r']:
#                 kept_r.append(r)
#         self.ripples = kept_r

#     def draw(self, surf):
#         wind = 1.8
#         ds = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
#         for d in self.drops:
#             tx = d['x'] - wind * (d['len'] / d['spd'])
#             ty = d['y'] - d['len']
#             pygame.draw.line(
#                 ds, (*_RAIN_C, int(d['a'])),
#                 (int(tx), int(ty)), (int(d['x']), int(d['y'])), 1,
#             )
#         surf.blit(ds, (0, 0))

#         rs = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
#         for r in self.ripples:
#             pygame.draw.ellipse(
#                 rs, (*_PUDDLE_C, int(r['a'])),
#                 (r['x'] - r['r'], r['y'] - r['r'] // 3,
#                  r['r'] * 2, max(1, int(r['r'] * 2 // 3))), 1,
#             )
#         surf.blit(rs, (0, 0))


# class _Lightning:
#     """Occasional lightning flashes with jagged bolts."""

#     def __init__(self, width, height):
#         self.w = width
#         self.h = height
#         self.alpha = 0
#         self.bolt = []
#         self.timer = 0
#         self.next = random.randint(400, 900)

#     def update(self):
#         self.timer += 1
#         if self.timer >= self.next:
#             self.alpha = 255
#             self.timer = 0
#             self.next = random.randint(400, 900)
#             self.bolt = []
#             bx = random.randint(self.w // 3, 2 * self.w // 3)
#             by = 0
#             while by < self.h // 2:
#                 bx += random.randint(-30, 30)
#                 by += random.randint(20, 50)
#                 self.bolt.append((bx, by))
#         if self.alpha > 0:
#             self.alpha = max(0, self.alpha - 22)

#     def draw(self, surf):
#         if self.alpha <= 0:
#             return
#         flash = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
#         flash.fill((200, 220, 255, self.alpha // 8))
#         surf.blit(flash, (0, 0))
#         if len(self.bolt) > 1 and self.alpha > 100:
#             ls = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
#             pygame.draw.lines(ls, (255, 255, 180, self.alpha), False, self.bolt, 2)
#             surf.blit(ls, (0, 0))


# class _Puddle:
#     """Growing puddle at the bottom of the screen."""

#     def __init__(self, width, height):
#         self.w = width
#         self.h = height
#         self.size = 0.0

#     def grow(self, amount=0.3):
#         self.size = min(self.size + amount, 90)

#     def reset(self):
#         self.size = 0.0

#     def draw(self, surf):
#         if self.size < 2:
#             return
#         cx, cy = self.w // 2, self.h - 12
#         s = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
#         pygame.draw.ellipse(
#             s, (*_PUDDLE_C, 80),
#             (int(cx - self.size * 2), int(cy - self.size * 0.3),
#              int(self.size * 4), int(self.size * 0.6)),
#         )
#         pygame.draw.ellipse(
#             s, (*_PUDDLE_C, 40),
#             (int(cx - self.size * 2.5), int(cy - self.size * 0.35),
#              int(self.size * 5), int(self.size * 0.7)), 1,
#         )
#         surf.blit(s, (0, 0))


# class IdleRainScene:
#     """
#     Self-contained idle animation: rainy city-scape background.

#     Usage:
#         scene = IdleRainScene(WIDTH, HEIGHT)
#         # Each frame while idle:
#         scene.update()
#         scene.draw(screen)
#     """

#     def __init__(self, width, height):
#         self.w = width
#         self.h = height
#         self.rain = _Rain(width, height)
#         self.lightning = _Lightning(width, height)
#         self.puddle = _Puddle(width, height)
#         self.frame = 0
#         self.intensity = 0.0          # Current rain intensity (0–1)
#         self._target_intensity = 0.6  # What we ramp towards
#         self._buildings = self._generate_buildings()

#     # ── Public API ────────────────────────────────────────────────────────

#     def set_intensity(self, val):
#         """Set target rain intensity (0.0 – 1.0)."""
#         self._target_intensity = max(0.0, min(1.0, val))

#     def reset(self):
#         """Reset the scene to initial state."""
#         self.rain = _Rain(self.w, self.h)
#         self.lightning = _Lightning(self.w, self.h)
#         self.puddle.reset()
#         self.frame = 0
#         self.intensity = 0.0

#     def update(self):
#         """Advance all sub-systems by one frame."""
#         self.frame += 1
#         # Ramp intensity smoothly
#         self.intensity += (self._target_intensity - self.intensity) * 0.008
#         self.rain.intensity = self.intensity
#         self.rain.update()
#         self.lightning.update()
#         if self.intensity > 0.3:
#             self.puddle.grow(0.06 * self.intensity)

#     def draw(self, surf):
#         """Render the full background scene onto *surf*."""
#         self._draw_background(surf)
#         self.puddle.draw(surf)
#         self.rain.draw(surf)
#         self.lightning.draw(surf)

#     # ── Internal helpers ──────────────────────────────────────────────────

#     def _generate_buildings(self):
#         """Create stable building silhouettes."""
#         return [
#             (0,   200, 120, 280), (115, 220, 90,  260),
#             (200, 180, 70,  300), (265, 210, 100, 270),
#             (360, 170, 80,  310), (435, 200, 110, 280),
#             (540, 185, 95,  295), (630, 215, 75,  265),
#             (700, 195, 130, 285), (825, 205, 80,  275),
#         ]

#     def _draw_background(self, surf):
#         """Sky gradient + city silhouette + ground."""
#         # Sky gradient
#         for y in range(self.h):
#             t = y / self.h
#             r = int(_SKY_TOP[0] + (_SKY_BOT[0] - _SKY_TOP[0]) * t)
#             g = int(_SKY_TOP[1] + (_SKY_BOT[1] - _SKY_TOP[1]) * t)
#             b = int(_SKY_TOP[2] + (_SKY_BOT[2] - _SKY_TOP[2]) * t)
#             pygame.draw.line(surf, (r, g, b), (0, y), (self.w, y))

#         # Building silhouettes with lit windows
#         bc = (14, 18, 28)
#         for bld in self._buildings:
#             # Clamp building to screen width
#             if bld[0] >= self.w:
#                 continue
#             pygame.draw.rect(surf, bc, bld)
#             random.seed(bld[0])  # Stable windows per building
#             for _ in range(4):
#                 wx = bld[0] + random.randint(4, bld[2] - 10)
#                 wy = bld[1] + random.randint(6, bld[3] // 2)
#                 if random.random() < 0.6:
#                     wc = (80, 70, 40) if random.random() < 0.5 else (40, 60, 80)
#                     pygame.draw.rect(surf, wc, (wx, wy, 8, 5))
#             random.seed()  # Restore randomness

#         # Ground strip
#         pygame.draw.rect(surf, _GROUND_C, (0, self.h - 20, self.w, 20))
#         pygame.draw.rect(surf, (12, 16, 24), (0, self.h - 20, self.w, 2))

#         # Distant rain mist
#         if self.intensity > 0.2:
#             mist = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
#             mist.fill((80, 110, 160, int(30 * self.intensity)))
#             surf.blit(mist, (0, 0))


import pygame
import math
import random
from config import (
    WIDTH, HEIGHT, BG_COLOR,
    EYE_COLOR, PUPIL_COLOR, IRIS_COLOR, HIGHLIGHT_COLOR,
)

# Fonts
pygame.font.init()
try:
    FONT_404 = pygame.font.SysFont("consolas", 25, bold=True)
    FONT_Q = pygame.font.SysFont("arial", 120, bold=True)
except:
    FONT_404 = pygame.font.SysFont(None, 25)
    FONT_Q = pygame.font.SysFont(None, 120)


class CatEyes:
    def __init__(self, screen):
        self.screen = screen
        self.state = "NEUTRAL"
        self.target_state = "NEUTRAL"
        
        # Blink Variables
        self.blink_timer = 0
        self.blink_interval = 180
        self.is_blinking = False
        self.blink_progress = 0
        
        # Animation Variables
        self.dizzy_angle = 0
        self.transition_speed = 0.2
        
        # Tracking Variables
        self.look_x = 0
        self.look_y = 0
        self.target_look_x = 0
        self.target_look_y = 0
        
        # Default Eye Parameters
        self.current_params = {
            'eye_width': 120, 'eye_height': 130,
            'pupil_width': 18, 'pupil_height': 110,
            'eye_tilt': 15, 'lid_top': 20, 'lid_bottom': 0,
            'mouth_width': 40, 'mouth_height': 2, 'mouth_curve': 0.0
        }
        self.target_params = self.current_params.copy()
        
        # Thought Bubble Variables
        self.thought_type = None
        self.thought_timer = 0
        self.thought_duration = 0
        self.thought_anim = 0
        
        # Curious "?" animation counter
        self.q_anim = 0
        
        # Idle animation
        self.idle_anim = None   # 'DROOL', 'ZZZ', 'TEAR', 'SPARKLE', 'WANDER'
        self.idle_frame = 0
        self.idle_particles = []  # generic particle list for animations
        self.wander_timer = 0
        
    def set_state(self, new_state):
        if self.state != new_state:
            self.state = new_state 
            self.target_state = new_state
            self.target_params = self.get_state_params(new_state)
    
    def get_state_params(self, state):
        params = {
            'NEUTRAL':     {'eye_width': 120, 'eye_height': 130, 'pupil_width': 18, 'pupil_height': 110, 'eye_tilt': 15,  'lid_top': 20,  'lid_bottom': 0,  'mouth_width': 40, 'mouth_height': 2,  'mouth_curve': 0.0},
            'ANGRY':       {'eye_width': 110, 'eye_height': 125, 'pupil_width': 10, 'pupil_height': 95,  'eye_tilt': 35,  'lid_top': 55,  'lid_bottom': 0,  'mouth_width': 50, 'mouth_height': 4,  'mouth_curve': -0.8},
            'HAPPY':       {'eye_width': 130, 'eye_height': 120, 'pupil_width': 22, 'pupil_height': 90,  'eye_tilt': 10,  'lid_top': 0,   'lid_bottom': 50, 'mouth_width': 60, 'mouth_height': 10, 'mouth_curve': 1.0},
            'PLAYFUL':     {'eye_width': 130, 'eye_height': 140, 'pupil_width': 14, 'pupil_height': 125, 'eye_tilt': 5,   'lid_top': 0,   'lid_bottom': 0,  'mouth_width': 55, 'mouth_height': 12, 'mouth_curve': 0.8},
            'SLEEPY':      {'eye_width': 140, 'eye_height': 70,  'pupil_width': 25, 'pupil_height': 40,  'eye_tilt': 10,  'lid_top': 65,  'lid_bottom': 10, 'mouth_width': 30, 'mouth_height': 2,  'mouth_curve': -0.2},
            'DIZZY':       {'eye_width': 130, 'eye_height': 130, 'pupil_width': 15, 'pupil_height': 15,  'eye_tilt': 0,   'lid_top': 0,   'lid_bottom': 0,  'mouth_width': 35, 'mouth_height': 8,  'mouth_curve': -0.5},
            'SURPRISED':   {'eye_width': 110, 'eye_height': 180, 'pupil_width': 30, 'pupil_height': 130, 'eye_tilt': 0,   'lid_top': -20, 'lid_bottom': -20,'mouth_width': 30, 'mouth_height': 25, 'mouth_curve': 0.0},
            'CURIOUS':     {'eye_width': 125, 'eye_height': 155, 'pupil_width': 18, 'pupil_height': 110, 'eye_tilt': -10, 'lid_top': 0,   'lid_bottom': 0,  'mouth_width': 35, 'mouth_height': 5,  'mouth_curve': 0.3},
            'CONFUSED':    {'eye_width': 130, 'eye_height': 130, 'pupil_width': 15, 'pupil_height': 15,  'eye_tilt': 20,  'lid_top': 10,  'lid_bottom': 0,  'mouth_width': 40, 'mouth_height': 6,  'mouth_curve': -0.3},
            'SCARED':      {'eye_width': 100, 'eye_height': 170, 'pupil_width': 8,  'pupil_height': 60,  'eye_tilt': 0,   'lid_top': -15, 'lid_bottom': -15,'mouth_width': 35, 'mouth_height': 20, 'mouth_curve': -0.6},
            'SYSTEM_FAIL': {'eye_width': 140, 'eye_height': 100, 'pupil_width': 0,  'pupil_height': 0,   'eye_tilt': 0,   'lid_top': 0,   'lid_bottom': 0,  'mouth_width': 50, 'mouth_height': 3,  'mouth_curve': 0.0}
        }
        return params.get(state, params['NEUTRAL'])
    
    def update(self):
        for key in self.current_params:
            diff = self.target_params[key] - self.current_params[key]
            self.current_params[key] += diff * self.transition_speed
        
        if self.state == 'DIZZY':
            self.dizzy_angle += 0.15
        elif self.state == 'CONFUSED':
            self.dizzy_angle += 0.08
        else:
            self.look_x += (self.target_look_x - self.look_x) * 0.1
            self.look_y += (self.target_look_y - self.look_y) * 0.1
        
        self.blink_timer += 1
        if self.blink_timer > self.blink_interval:
            self.is_blinking = True
            self.blink_progress += 0.3
            if self.blink_progress >= 1.0:
                self.blink_progress = 0
                self.is_blinking = False
                self.blink_timer = 0
                self.blink_interval = 120 + (pygame.time.get_ticks() % 180)
        
        self.draw()
    
    def set_thought(self, thought_type, duration_ms=4000):
        self.thought_type = thought_type
        self.thought_timer = pygame.time.get_ticks()
        self.thought_duration = duration_ms
        self.thought_anim = 0
    
    def draw(self):
        cx, cy = WIDTH // 2, HEIGHT // 2
        spacing = 140
        
        self.draw_eye(cx - spacing, cy, flip=True)
        self.draw_eye(cx + spacing, cy, flip=False)
        
        # Draw mouth below the eyes
        self._draw_mouth(cx, cy + 150)

        if self.state == 'CURIOUS':
            self.q_anim += 1
            # Northeast of the face
            qx = cx + spacing + 60
            qy = cy - 100
            bob = math.sin(self.q_anim * 0.06) * 8
            alpha = int(180 + 60 * math.sin(self.q_anim * 0.04))
            scale = 1.0 + 0.08 * math.sin(self.q_anim * 0.05)
            font_size = int(48 * scale)
            try:
                q_font = pygame.font.SysFont("arial", font_size, bold=True)
            except:
                q_font = pygame.font.SysFont(None, font_size)
            # Glow
            glow = q_font.render("?", True, EYE_COLOR)
            glow.set_alpha(alpha // 3)
            self.screen.blit(glow, glow.get_rect(center=(qx + 2, int(qy + bob) + 2)))
            # Main
            q_surf = q_font.render("?", True, EYE_COLOR)
            q_surf.set_alpha(alpha)
            self.screen.blit(q_surf, q_surf.get_rect(center=(qx, int(qy + bob))))
        else:
            self.q_anim = 0
        
        if self.thought_type:
            elapsed = pygame.time.get_ticks() - self.thought_timer
            if elapsed > self.thought_duration:
                self.thought_type = None
            else:
                self.thought_anim += 1
                bubble_y = cy - 200
                pygame.draw.circle(self.screen, (80, 80, 80), (cx + 40, cy - 120), 5)
                pygame.draw.circle(self.screen, (100, 100, 100), (cx + 30, cy - 145), 8)
                pygame.draw.circle(self.screen, (120, 120, 120), (cx + 15, cy - 170), 11)
                
                if self.thought_type == 'STORM':
                    self._draw_storm(cx, bubble_y)
                elif self.thought_type == 'SUN':
                    self._draw_sun(cx, bubble_y)
                elif self.thought_type == 'MOON':
                    self._draw_moon(cx, bubble_y)
                elif self.thought_type == 'FISH':
                    self._draw_fish(cx, bubble_y)
                elif self.thought_type == 'MUSIC':
                    self._draw_music(cx, bubble_y)
        
        # Idle animation overlay
        self._draw_idle_anim(cx, cy)
    
    def _draw_storm(self, cx, cy):
        cloud_color = (100, 100, 120)
        pygame.draw.circle(self.screen, cloud_color, (cx - 20, cy), 22)
        pygame.draw.circle(self.screen, cloud_color, (cx + 5, cy - 10), 26)
        pygame.draw.circle(self.screen, cloud_color, (cx + 25, cy), 20)
        pygame.draw.circle(self.screen, cloud_color, (cx, cy + 5), 24)
        if (self.thought_anim // 8) % 3 != 0:
            bolt_color = (255, 255, 50)
            bolt = [
                (cx + 2, cy + 18), (cx - 8, cy + 34),
                (cx, cy + 32), (cx - 6, cy + 48),
                (cx + 10, cy + 28), (cx + 3, cy + 30),
            ]
            pygame.draw.lines(self.screen, bolt_color, False, bolt, 3)
    
    def _draw_sun(self, cx, cy):
        sun_color = (255, 220, 50)
        glow_color = (255, 180, 30)
        pygame.draw.circle(self.screen, sun_color, (cx, cy), 18)
        pygame.draw.circle(self.screen, glow_color, (cx, cy), 12)
        angle_offset = self.thought_anim * 0.05
        for i in range(8):
            a = angle_offset + (i * math.pi / 4)
            x1 = cx + math.cos(a) * 22
            y1 = cy + math.sin(a) * 22
            x2 = cx + math.cos(a) * 34
            y2 = cy + math.sin(a) * 34
            pygame.draw.line(self.screen, sun_color, (int(x1), int(y1)), (int(x2), int(y2)), 2)
    
    def _draw_moon(self, cx, cy):
        moon_color = (220, 220, 180)
        pygame.draw.circle(self.screen, moon_color, (cx - 15, cy), 16)
        pygame.draw.circle(self.screen, BG_COLOR, (cx - 8, cy - 4), 14)
        star_positions = [(cx + 15, cy - 12), (cx + 25, cy + 5), (cx + 8, cy + 15)]
        for i, (sx, sy) in enumerate(star_positions):
            twinkle = abs(math.sin(self.thought_anim * 0.08 + i * 1.5))
            size = int(2 + twinkle * 3)
            star_color = (255, 255, int(180 + twinkle * 75))
            pygame.draw.circle(self.screen, star_color, (sx, sy), size)
    
    def _draw_fish(self, cx, cy):
        fish_color = (255, 140, 50)
        tail_color = (255, 100, 30)
        bob = int(math.sin(self.thought_anim * 0.1) * 6)
        fy = cy + bob
        body_rect = pygame.Rect(cx - 18, fy - 8, 36, 16)
        pygame.draw.ellipse(self.screen, fish_color, body_rect)
        tail = [(cx - 18, fy), (cx - 30, fy - 10), (cx - 30, fy + 10)]
        pygame.draw.polygon(self.screen, tail_color, tail)
        pygame.draw.circle(self.screen, (255, 255, 255), (cx + 8, fy - 2), 4)
        pygame.draw.circle(self.screen, (0, 0, 0), (cx + 9, fy - 2), 2)
        for i in range(3):
            bx = cx + 20 + i * 8
            by = fy - 12 - i * 7 + int(math.sin(self.thought_anim * 0.15 + i) * 3)
            pygame.draw.circle(self.screen, (150, 200, 255), (bx, by), 3 - i, 1)
    
    def _draw_music(self, cx, cy):
        note_color = (200, 150, 255)
        for i, offset_x in enumerate([-18, 18]):
            sway = math.sin(self.thought_anim * 0.08 + i * 2) * 8
            bob = math.cos(self.thought_anim * 0.06 + i) * 5
            nx = int(cx + offset_x + sway)
            ny = int(cy + bob)
            pygame.draw.circle(self.screen, note_color, (nx, ny), 5)
            pygame.draw.line(self.screen, note_color, (nx + 5, ny), (nx + 5, ny - 18), 2)
            flag = [(nx + 5, ny - 18), (nx + 14, ny - 14), (nx + 5, ny - 10)]
            pygame.draw.polygon(self.screen, note_color, flag)
    
    def _draw_mouth(self, cx, cy):
        """Draw the mouth centred at (cx, cy) using current interpolated params."""
        p = self.current_params
        mw = p['mouth_width']
        mh = p['mouth_height']
        curve = p['mouth_curve']
        
        # SYSTEM_FAIL: glitchy zigzag line
        if self.state == 'SYSTEM_FAIL':
            seg = 8
            pts = []
            for i in range(seg + 1):
                px = cx - mw + (2 * mw * i / seg)
                py = cy + ((i % 2) * 2 - 1) * mh
                pts.append((int(px), int(py)))
            pygame.draw.lines(self.screen, EYE_COLOR, False, pts, 2)
            return
        
        # SURPRISED: open "O" ellipse
        if mh > 18:
            pygame.draw.ellipse(
                self.screen, EYE_COLOR,
                (int(cx - mw // 2), int(cy - mh // 2), int(mw), int(mh)), 2
            )
            return
        
        # General case: curved mouth using a quadratic Bézier approximation
        left  = (int(cx - mw), int(cy))
        right = (int(cx + mw), int(cy))
        ctrl_y = cy - curve * 30
        
        steps = 16
        pts = []
        for i in range(steps + 1):
            t = i / steps
            x = (1 - t)**2 * left[0] + 2 * (1 - t) * t * cx + t**2 * right[0]
            y = (1 - t)**2 * left[1] + 2 * (1 - t) * t * ctrl_y + t**2 * right[1]
            pts.append((int(x), int(y)))
        
        if len(pts) > 1:
            thickness = max(2, int(mh * 0.4))
            pygame.draw.lines(self.screen, EYE_COLOR, False, pts, thickness)
    
    def set_idle_anim(self, anim_type):
        """Set the idle animation type: 'DROOL', 'ZZZ', 'TEAR', 'SPARKLE', 'WANDER', or None."""
        if self.idle_anim != anim_type:
            self.idle_anim = anim_type
            self.idle_frame = 0
            self.idle_particles = []
    
    def _draw_idle_anim(self, cx, cy):
        """Draw the active idle animation overlay."""
        if not self.idle_anim:
            return
        self.idle_frame += 1
        
        if self.idle_anim == 'DROOL':
            self._anim_drool(cx, cy + 150)  # mouth position
        elif self.idle_anim == 'ZZZ':
            self._anim_zzz(cx, cy)
        elif self.idle_anim == 'TEAR':
            self._anim_tear(cx - 140, cy)  # left eye
        elif self.idle_anim == 'SPARKLE':
            self._anim_sparkle(cx, cy)
        elif self.idle_anim == 'WANDER':
            self._anim_wander()
    
    def _anim_drool(self, cx, mouth_y):
        """Drool drops falling from mouth corners — hunger indicator."""
        drool_color = (150, 200, 255)
        # Spawn new drops periodically
        if self.idle_frame % 40 == 0:
            for offset in [-25, 25]:
                self.idle_particles.append({
                    'x': cx + offset + random.randint(-3, 3),
                    'y': float(mouth_y + 4),
                    'speed': random.uniform(0.6, 1.2),
                    'size': random.uniform(2, 4),
                    'alpha': 200,
                })
        # Update and draw
        kept = []
        for d in self.idle_particles:
            d['y'] += d['speed']
            d['alpha'] -= 2
            if d['alpha'] > 0 and d['y'] < mouth_y + 80:
                s = pygame.Surface((int(d['size'] * 2 + 4), int(d['size'] * 3 + 4)), pygame.SRCALPHA)
                pygame.draw.ellipse(s, (*drool_color, int(d['alpha'])),
                                    (0, 0, int(d['size'] * 2), int(d['size'] * 3)))
                self.screen.blit(s, (int(d['x'] - d['size']), int(d['y'])))
                kept.append(d)
        self.idle_particles = kept
    
    def _anim_zzz(self, cx, cy):
        """Floating 'z' letters drifting upward — sleepy indicator."""
        # Spawn a new z every ~50 frames
        if self.idle_frame % 50 == 0:
            self.idle_particles.append({
                'x': float(cx + 160 + random.randint(-10, 10)),
                'y': float(cy - 80),
                'size': random.randint(16, 28),
                'alpha': 220,
                'drift': random.uniform(-0.3, 0.3),
            })
        kept = []
        for z in self.idle_particles:
            z['y'] -= 0.6
            z['x'] += z['drift']
            z['alpha'] -= 1.5
            if z['alpha'] > 0:
                try:
                    zf = pygame.font.SysFont("arial", z['size'], bold=True)
                except:
                    zf = pygame.font.SysFont(None, z['size'])
                zs = zf.render("z", True, EYE_COLOR)
                zs.set_alpha(int(z['alpha']))
                self.screen.blit(zs, (int(z['x']), int(z['y'])))
                kept.append(z)
        self.idle_particles = kept
    
    def _anim_tear(self, eye_x, eye_y):
        """Single teardrop under the left eye — low affection indicator."""
        tear_color = (140, 200, 255)
        # Slow dripping cycle
        cycle = self.idle_frame % 120
        if cycle < 80:
            # Tear forming
            progress = cycle / 80.0
            tear_y = eye_y + 50 + progress * 10
            size = 2 + progress * 3
            alpha = int(100 + progress * 155)
            s = pygame.Surface((12, 16), pygame.SRCALPHA)
            # Teardrop shape: triangle top + circle bottom
            pygame.draw.polygon(s, (*tear_color, alpha),
                                [(6, 0), (3, 8), (9, 8)])
            pygame.draw.circle(s, (*tear_color, alpha), (6, 9), int(size))
            self.screen.blit(s, (int(eye_x + 15), int(tear_y)))
        # else: pause before next tear
    
    def _anim_sparkle(self, cx, cy):
        """Sparkle particles around the eyes — high playfulness indicator."""
        sparkle_color = (255, 255, 150)
        # Spawn sparkles
        if self.idle_frame % 8 == 0:
            angle = random.uniform(0, math.pi * 2)
            dist = random.uniform(80, 180)
            self.idle_particles.append({
                'x': cx + math.cos(angle) * dist,
                'y': cy + math.sin(angle) * dist * 0.6,
                'life': 30,
                'max_life': 30,
                'size': random.uniform(2, 5),
            })
        kept = []
        for sp in self.idle_particles:
            sp['life'] -= 1
            if sp['life'] > 0:
                t = sp['life'] / sp['max_life']
                alpha = int(255 * t)
                sz = sp['size'] * (0.5 + t * 0.5)
                sx, sy = int(sp['x']), int(sp['y'])
                # Draw a 4-pointed star
                r = int(sz)
                pts = [
                    (sx, sy - r * 2), (sx - r, sy),
                    (sx, sy + r * 2), (sx + r, sy),
                ]
                s = pygame.Surface((r * 4 + 4, r * 4 + 4), pygame.SRCALPHA)
                local_pts = [(p[0] - sx + r * 2 + 2, p[1] - sy + r * 2 + 2) for p in pts]
                pygame.draw.polygon(s, (*sparkle_color, alpha), local_pts)
                self.screen.blit(s, (sx - r * 2 - 2, sy - r * 2 - 2))
                kept.append(sp)
        self.idle_particles = kept
    
    def _anim_wander(self):
        """Slow random eye wandering — normal idle."""
        self.wander_timer += 1
        if self.wander_timer > 90:  # Change target every ~1.5s
            self.wander_timer = 0
            self.target_look_x = random.uniform(-0.6, 0.6)
            self.target_look_y = random.uniform(-0.3, 0.3)
    
    def draw_eye(self, x, y, flip):
        """
        Draw a single eye using a fully transparent SRCALPHA surface.
        Eyelids are implemented via alpha-masking on the eye surface itself,
        so no BG_COLOR rectangles are ever blitted — the background shows through.
        """
        p = self.current_params
        size = 400
        # --- Eye canvas (fully transparent) ---
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        c = size // 2

        # --- Pupil / look offset ---
        if self.state in ('DIZZY', 'CONFUSED'):
            offset = 0 if flip else math.pi
            lx = math.cos(self.dizzy_angle + offset) * 0.6
            ly = math.sin(self.dizzy_angle + offset) * 0.6
        else:
            lx = self.look_x
            ly = self.look_y

        eye_w = p['eye_width']
        eye_h = p['eye_height']

        if self.is_blinking:
            blink_factor = 1 - abs(self.blink_progress - 0.5) * 2
            eye_h *= (1 - blink_factor * 0.95)

        # --- Build eye shape points ---
        if self.state == 'SYSTEM_FAIL':
            points = [
                (c - eye_w//2, c - eye_h//2), (c + eye_w//2, c - eye_h//2),
                (c + eye_w//2, c + eye_h//2), (c - eye_w//2, c + eye_h//2)
            ]
        else:
            segments = 40
            points = []
            for i in range(segments + 1):
                angle = (i / segments) * math.pi * 2
                px = c + math.cos(angle) * eye_w * 0.5
                py = c + math.sin(angle) * eye_h * 0.5
                points.append((px, py))

        # --- Draw eye body ---
        pygame.draw.polygon(surf, EYE_COLOR, points)

        if self.state == 'SYSTEM_FAIL':
            text_surf = FONT_404.render("404", True, PUPIL_COLOR)
            text_rect = text_surf.get_rect(center=(c, c))
            surf.blit(text_surf, text_rect)
        else:
            iris_w = eye_w * 0.7
            iris_h = eye_h * 0.7
            pygame.draw.ellipse(
                surf, IRIS_COLOR,
                (c - iris_w//2 + lx * 12, c - iris_h//2 + ly * 12, iris_w, iris_h)
            )

            pupil_w = p['pupil_width']
            pupil_h = min(p['pupil_height'], eye_h * 0.85)
            pygame.draw.ellipse(
                surf, PUPIL_COLOR,
                (c - pupil_w//2 + lx * 15, c - pupil_h//2 + ly * 15, pupil_w, pupil_h)
            )

            if not self.is_blinking or self.blink_progress < 0.3:
                pygame.draw.circle(
                    surf, HIGHLIGHT_COLOR,
                    (int(c - eye_w * 0.2 + lx * 5), int(c - eye_h * 0.2 + ly * 5)), 8
                )

        # ---------------------------------------------------------------
        # EYELID MASKING — fully transparent technique
        # Instead of painting BG_COLOR rectangles (which leave artifacts
        # over any background), we carve out the lid regions by setting
        # those pixels' alpha to 0 using a mask surface.
        # ---------------------------------------------------------------
        lid_top    = p['lid_top']
        lid_bottom = p['lid_bottom']

        if lid_top > 0 or lid_bottom > 0:
            # Create an alpha-only mask: opaque where we want to ERASE
            mask = pygame.Surface((size, size), pygame.SRCALPHA)
            mask.fill((0, 0, 0, 0))  # fully transparent

            if lid_top > 0:
                # The top lid clips down from the top edge to just inside the eye
                top_clip_bottom = c - eye_h // 2 + int(lid_top)
                if top_clip_bottom > 0:
                    pygame.draw.rect(mask, (0, 0, 0, 255), (0, 0, size, top_clip_bottom))

            if lid_bottom > 0:
                # The bottom lid clips up from the bottom edge
                bot_clip_top = c + eye_h // 2 - int(lid_bottom)
                if bot_clip_top < size:
                    pygame.draw.rect(mask, (0, 0, 0, 255), (0, bot_clip_top, size, size - bot_clip_top))

            # Use the mask to zero out alpha on those regions of `surf`
            # We do this by blitting with BLEND_RGBA_MULT:
            # anywhere mask alpha=255 → surf alpha *= 0 → transparent
            # anywhere mask alpha=0   → surf alpha unchanged
            # We invert: make opaque regions in mask become "erase" commands.
            erase = pygame.Surface((size, size), pygame.SRCALPHA)
            erase.fill((255, 255, 255, 255))  # fully opaque white
            # Paste the eraser shape
            for rect_info in _collect_lid_rects(c, eye_h, lid_top, lid_bottom, size):
                pygame.draw.rect(erase, (0, 0, 0, 0), rect_info)

            # Apply: multiply surf's alpha by erase surface
            surf.blit(erase, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

        # --- Rotate & blit (no background fill — fully transparent) ---
        tilt = -p['eye_tilt'] if flip else p['eye_tilt']
        rotated = pygame.transform.rotozoom(surf, tilt, 1.0)
        self.screen.blit(rotated, rotated.get_rect(center=(x, y)))


def _collect_lid_rects(c, eye_h, lid_top, lid_bottom, size):
    """
    Return a list of pygame.Rect-compatible tuples that represent the
    VISIBLE (non-erased) area. We use BLEND_RGBA_MULT so we blit a white
    surface with transparent holes where the lids should be.
    
    Returned rects are the KEEP zones — everything else becomes transparent.
    We actually return the LID zones as (0,0,0,0)-colored rectangles
    drawn onto a fully opaque white surface, which zeroes the alpha there.
    """
    rects = []
    if lid_top > 0:
        top_clip_bottom = c - eye_h // 2 + int(lid_top)
        if top_clip_bottom > 0:
            rects.append((0, 0, size, top_clip_bottom))
    if lid_bottom > 0:
        bot_clip_top = c + eye_h // 2 - int(lid_bottom)
        if bot_clip_top < size:
            rects.append((0, bot_clip_top, size, size - bot_clip_top))
    return rects


# ══════════════════════════════════════════════════════════════════════════════
#  IDLE RAIN SCENE
# ══════════════════════════════════════════════════════════════════════════════

_SKY_TOP  = (8,  12, 22)
_SKY_BOT  = (22, 30, 48)
_GROUND_C = (18, 22, 30)
_RAIN_C   = (120, 170, 255)
_PUDDLE_C = (60, 100, 180)


class _Rain:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.drops = []
        self.ripples = []
        self.intensity = 0.0
        for _ in range(40):
            self._spawn(random_y=True)

    def _spawn(self, random_y=False):
        y = random.randint(0, self.h) if random_y else random.randint(-60, -5)
        self.drops.append({
            'x': random.randint(-40, self.w + 20),
            'y': y,
            'spd': random.uniform(7, 16) * (0.4 + self.intensity * 0.6),
            'len': random.uniform(10, 28),
            'a':   random.randint(50, 160),
        })

    def _ripple(self, x):
        self.ripples.append({
            'x': x, 'y': self.h - 4,
            'r': 1.0, 'max_r': random.randint(10, 20), 'a': 140,
        })

    def update(self):
        target = min(250, int(self.intensity * 250))
        while len(self.drops) < target:
            self._spawn()
        wind = 1.8
        kept = []
        for d in self.drops:
            d['x'] += wind
            d['y'] += d['spd']
            if d['y'] < self.h:
                kept.append(d)
            else:
                if random.random() < 0.4:
                    self._ripple(int(d['x']))
                self._spawn()
        self.drops = kept
        kept_r = []
        for r in self.ripples:
            r['r'] += 1.1
            r['a'] -= 9
            if r['a'] > 0 and r['r'] < r['max_r']:
                kept_r.append(r)
        self.ripples = kept_r

    def draw(self, surf):
        wind = 1.8
        ds = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        for d in self.drops:
            tx = d['x'] - wind * (d['len'] / d['spd'])
            ty = d['y'] - d['len']
            pygame.draw.line(ds, (*_RAIN_C, int(d['a'])),
                             (int(tx), int(ty)), (int(d['x']), int(d['y'])), 1)
        surf.blit(ds, (0, 0))
        rs = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        for r in self.ripples:
            pygame.draw.ellipse(
                rs, (*_PUDDLE_C, int(r['a'])),
                (r['x'] - r['r'], r['y'] - r['r'] // 3,
                 r['r'] * 2, max(1, int(r['r'] * 2 // 3))), 1)
        surf.blit(rs, (0, 0))


class _Lightning:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.alpha = 0
        self.bolt = []
        self.timer = 0
        self.next = random.randint(400, 900)

    def update(self):
        self.timer += 1
        if self.timer >= self.next:
            self.alpha = 255
            self.timer = 0
            self.next = random.randint(400, 900)
            self.bolt = []
            bx = random.randint(self.w // 3, 2 * self.w // 3)
            by = 0
            while by < self.h // 2:
                bx += random.randint(-30, 30)
                by += random.randint(20, 50)
                self.bolt.append((bx, by))
        if self.alpha > 0:
            self.alpha = max(0, self.alpha - 22)

    def draw(self, surf):
        if self.alpha <= 0:
            return
        flash = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        flash.fill((200, 220, 255, self.alpha // 8))
        surf.blit(flash, (0, 0))
        if len(self.bolt) > 1 and self.alpha > 100:
            ls = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
            pygame.draw.lines(ls, (255, 255, 180, self.alpha), False, self.bolt, 2)
            surf.blit(ls, (0, 0))


class _Puddle:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.size = 0.0

    def grow(self, amount=0.3):
        self.size = min(self.size + amount, 90)

    def reset(self):
        self.size = 0.0

    def draw(self, surf):
        if self.size < 2:
            return
        cx, cy = self.w // 2, self.h - 12
        s = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        pygame.draw.ellipse(
            s, (*_PUDDLE_C, 80),
            (int(cx - self.size * 2), int(cy - self.size * 0.3),
             int(self.size * 4), int(self.size * 0.6)))
        pygame.draw.ellipse(
            s, (*_PUDDLE_C, 40),
            (int(cx - self.size * 2.5), int(cy - self.size * 0.35),
             int(self.size * 5), int(self.size * 0.7)), 1)
        surf.blit(s, (0, 0))


class IdleRainScene:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.rain = _Rain(width, height)
        self.lightning = _Lightning(width, height)
        self.puddle = _Puddle(width, height)
        self.frame = 0
        self.intensity = 0.0
        self._target_intensity = 0.6
        self._buildings = self._generate_buildings()

    def set_intensity(self, val):
        self._target_intensity = max(0.0, min(1.0, val))

    def reset(self):
        self.rain = _Rain(self.w, self.h)
        self.lightning = _Lightning(self.w, self.h)
        self.puddle.reset()
        self.frame = 0
        self.intensity = 0.0

    def update(self):
        self.frame += 1
        self.intensity += (self._target_intensity - self.intensity) * 0.008
        self.rain.intensity = self.intensity
        self.rain.update()
        self.lightning.update()
        if self.intensity > 0.3:
            self.puddle.grow(0.06 * self.intensity)

    def draw(self, surf):
        self._draw_background(surf)
        self.puddle.draw(surf)
        self.rain.draw(surf)
        self.lightning.draw(surf)

    def _generate_buildings(self):
        return [
            (0,   200, 120, 280), (115, 220, 90,  260),
            (200, 180, 70,  300), (265, 210, 100, 270),
            (360, 170, 80,  310), (435, 200, 110, 280),
            (540, 185, 95,  295), (630, 215, 75,  265),
            (700, 195, 130, 285), (825, 205, 80,  275),
        ]

    def _draw_background(self, surf):
        for y in range(self.h):
            t = y / self.h
            r = int(_SKY_TOP[0] + (_SKY_BOT[0] - _SKY_TOP[0]) * t)
            g = int(_SKY_TOP[1] + (_SKY_BOT[1] - _SKY_TOP[1]) * t)
            b = int(_SKY_TOP[2] + (_SKY_BOT[2] - _SKY_TOP[2]) * t)
            pygame.draw.line(surf, (r, g, b), (0, y), (self.w, y))

        bc = (14, 18, 28)
        for bld in self._buildings:
            if bld[0] >= self.w:
                continue
            pygame.draw.rect(surf, bc, bld)
            random.seed(bld[0])
            for _ in range(4):
                wx = bld[0] + random.randint(4, bld[2] - 10)
                wy = bld[1] + random.randint(6, bld[3] // 2)
                if random.random() < 0.6:
                    wc = (80, 70, 40) if random.random() < 0.5 else (40, 60, 80)
                    pygame.draw.rect(surf, wc, (wx, wy, 8, 5))
            random.seed()

        pygame.draw.rect(surf, _GROUND_C, (0, self.h - 20, self.w, 20))
        pygame.draw.rect(surf, (12, 16, 24), (0, self.h - 20, self.w, 2))

        if self.intensity > 0.2:
            mist = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
            mist.fill((80, 110, 160, int(30 * self.intensity)))
            surf.blit(mist, (0, 0))


# ══════════════════════════════════════════════════════════════════════════════
#  CHERRY BLOSSOM SCENE
# ══════════════════════════════════════════════════════════════════════════════

_BLOSSOM_SKY_TOP = (255, 182, 193)   # Light pink
_BLOSSOM_SKY_BOT = (255, 218, 185)   # Peach
_BLOSSOM_GROUND  = (90, 70, 50)      # Warm brown earth
_BLOSSOM_GRASS   = (120, 160, 90)    # Soft green

class _Petal:
    """A single cherry blossom petal that drifts and rotates."""

    def __init__(self, width, height, start_y=None):
        self.w = width
        self.h = height
        self.x = random.randint(-20, width + 20)
        self.y = start_y if start_y is not None else random.randint(-40, -5)
        self.size = random.uniform(3, 7)
        self.speed = random.uniform(0.8, 2.5)
        self.drift = random.uniform(-0.6, 0.6)
        self.wobble_phase = random.uniform(0, math.pi * 2)
        self.wobble_speed = random.uniform(0.02, 0.06)
        self.rotation = random.uniform(0, math.pi * 2)
        self.rot_speed = random.uniform(-0.03, 0.03)
        self.alpha = random.randint(160, 240)
        # Pink hue variation
        self.color = (
            random.randint(235, 255),
            random.randint(140, 200),
            random.randint(170, 210),
        )

    def update(self):
        self.y += self.speed
        self.x += self.drift + math.sin(self.wobble_phase) * 0.8
        self.wobble_phase += self.wobble_speed
        self.rotation += self.rot_speed

    def is_alive(self):
        return self.y < self.h + 10

    def draw(self, surf):
        ps = pygame.Surface((int(self.size * 3), int(self.size * 3)), pygame.SRCALPHA)
        cx, cy = ps.get_width() // 2, ps.get_height() // 2
        # Draw a small ellipse petal
        pygame.draw.ellipse(ps, (*self.color, self.alpha),
                            (cx - int(self.size), cy - int(self.size * 0.5),
                             int(self.size * 2), int(self.size)))
        rotated = pygame.transform.rotate(ps, math.degrees(self.rotation))
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        surf.blit(rotated, rect)


class IdleCherryBlossomScene:
    """Cherry blossom scene with drifting petals and a tree silhouette."""

    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.petals = []
        self.frame = 0
        self.ground_petals = []  # Accumulated petals on ground
        for _ in range(30):
            self.petals.append(_Petal(width, height, random.randint(0, height)))

    def reset(self):
        self.petals = []
        self.ground_petals = []
        self.frame = 0
        for _ in range(30):
            self.petals.append(_Petal(self.w, self.h, random.randint(0, self.h)))

    def update(self):
        self.frame += 1
        # Spawn new petals
        if random.random() < 0.3:
            self.petals.append(_Petal(self.w, self.h))

        kept = []
        for p in self.petals:
            p.update()
            if p.is_alive():
                kept.append(p)
            else:
                # Petal landed — add to ground decoration
                if len(self.ground_petals) < 80:
                    self.ground_petals.append((int(p.x), self.h - random.randint(8, 30), p.color))
        self.petals = kept

    def draw(self, surf):
        self._draw_sky(surf)
        self._draw_tree(surf)
        self._draw_ground(surf)
        # Ground petals
        for gx, gy, gc in self.ground_petals:
            pygame.draw.ellipse(surf, gc, (gx - 3, gy, 6, 3))
        # Floating petals
        for p in self.petals:
            p.draw(surf)

    def _draw_sky(self, surf):
        for y in range(self.h):
            t = y / self.h
            r = int(_BLOSSOM_SKY_TOP[0] + (_BLOSSOM_SKY_BOT[0] - _BLOSSOM_SKY_TOP[0]) * t)
            g = int(_BLOSSOM_SKY_TOP[1] + (_BLOSSOM_SKY_BOT[1] - _BLOSSOM_SKY_TOP[1]) * t)
            b = int(_BLOSSOM_SKY_TOP[2] + (_BLOSSOM_SKY_BOT[2] - _BLOSSOM_SKY_TOP[2]) * t)
            pygame.draw.line(surf, (r, g, b), (0, y), (self.w, y))

    def _draw_tree(self, surf):
        trunk_color = (80, 50, 30)
        branch_color = (100, 65, 40)
        # Main trunk on the right side
        tx = int(self.w * 0.82)
        pygame.draw.line(surf, trunk_color, (tx, self.h), (tx - 15, int(self.h * 0.35)), 8)
        # Branches
        branches = [
            ((tx - 15, int(self.h * 0.35)), (tx - 100, int(self.h * 0.22)), 5),
            ((tx - 15, int(self.h * 0.35)), (tx + 40, int(self.h * 0.20)), 5),
            ((tx - 8, int(self.h * 0.50)), (tx - 80, int(self.h * 0.40)), 4),
            ((tx - 8, int(self.h * 0.50)), (tx + 50, int(self.h * 0.38)), 4),
            ((tx - 12, int(self.h * 0.60)), (tx - 60, int(self.h * 0.52)), 3),
        ]
        for start, end, thick in branches:
            pygame.draw.line(surf, branch_color, start, end, thick)
        # Leaf clusters (pink blobs at branch ends)
        bloom_color = (255, 160, 180, 120)
        bs = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        bloom_positions = [b[1] for b in branches]
        for bx, by in bloom_positions:
            for _ in range(5):
                ox = random.randint(-18, 18)
                oy = random.randint(-14, 14)
                sz = random.randint(10, 22)
                pygame.draw.circle(bs, bloom_color, (bx + ox, by + oy), sz)
        surf.blit(bs, (0, 0))

    def _draw_ground(self, surf):
        ground_y = self.h - 35
        # Grass strip
        pygame.draw.rect(surf, _BLOSSOM_GRASS, (0, ground_y, self.w, 35))
        # Darker edge
        pygame.draw.line(surf, (90, 130, 70), (0, ground_y), (self.w, ground_y), 2)
        # Soil at very bottom
        pygame.draw.rect(surf, _BLOSSOM_GROUND, (0, self.h - 10, self.w, 10))


# ══════════════════════════════════════════════════════════════════════════════
#  SUNNY BEACH SCENE
# ══════════════════════════════════════════════════════════════════════════════

_BEACH_SKY_TOP = (100, 180, 255)   # Bright blue
_BEACH_SKY_BOT = (200, 230, 255)   # Pale horizon
_OCEAN_COLOR   = (30, 100, 180)
_OCEAN_LIGHT   = (60, 150, 220)
_SAND_COLOR    = (230, 210, 170)
_SAND_DARK     = (210, 190, 150)
_SUN_COLOR     = (255, 240, 80)
_SUN_GLOW      = (255, 200, 50)
_CLOUD_COLOR   = (255, 255, 255)

class _Cloud:
    """A gentle drifting cloud."""

    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.x = random.randint(-100, width + 100)
        self.y = random.randint(20, int(height * 0.25))
        self.speed = random.uniform(0.15, 0.5)
        self.blobs = []
        # Generate cloud shape as a cluster of circles
        num = random.randint(3, 5)
        for i in range(num):
            ox = i * random.randint(14, 22)
            oy = random.randint(-8, 8)
            sz = random.randint(14, 28)
            self.blobs.append((ox, oy, sz))

    def update(self):
        self.x += self.speed
        if self.x > self.w + 150:
            self.x = -150
            self.y = random.randint(20, int(self.h * 0.25))

    def draw(self, surf):
        cs = pygame.Surface((200, 80), pygame.SRCALPHA)
        for ox, oy, sz in self.blobs:
            pygame.draw.circle(cs, (*_CLOUD_COLOR, 200), (50 + ox, 40 + oy), sz)
        surf.blit(cs, (int(self.x) - 50, int(self.y) - 40))


class IdleBeachScene:
    """Sunny beach scene with rolling waves, sun, and clouds."""

    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.frame = 0
        self.clouds = [_Cloud(width, height) for _ in range(4)]

    def reset(self):
        self.frame = 0
        self.clouds = [_Cloud(self.w, self.h) for _ in range(4)]

    def update(self):
        self.frame += 1
        for c in self.clouds:
            c.update()

    def draw(self, surf):
        self._draw_sky(surf)
        self._draw_sun(surf)
        for c in self.clouds:
            c.draw(surf)
        self._draw_ocean(surf)
        self._draw_sand(surf)

    def _draw_sky(self, surf):
        for y in range(self.h):
            t = y / self.h
            r = int(_BEACH_SKY_TOP[0] + (_BEACH_SKY_BOT[0] - _BEACH_SKY_TOP[0]) * t)
            g = int(_BEACH_SKY_TOP[1] + (_BEACH_SKY_BOT[1] - _BEACH_SKY_TOP[1]) * t)
            b = int(_BEACH_SKY_TOP[2] + (_BEACH_SKY_BOT[2] - _BEACH_SKY_TOP[2]) * t)
            pygame.draw.line(surf, (r, g, b), (0, y), (self.w, y))

    def _draw_sun(self, surf):
        sx, sy = int(self.w * 0.15), int(self.h * 0.12)
        # Glow layers
        gs = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        for radius, alpha in [(60, 20), (45, 35), (32, 60)]:
            pygame.draw.circle(gs, (*_SUN_GLOW, alpha), (sx, sy), radius)
        surf.blit(gs, (0, 0))
        # Core sun
        pygame.draw.circle(surf, _SUN_COLOR, (sx, sy), 24)
        # Rays
        ray_offset = self.frame * 0.02
        for i in range(12):
            a = ray_offset + (i * math.pi / 6)
            x1 = sx + math.cos(a) * 28
            y1 = sy + math.sin(a) * 28
            x2 = sx + math.cos(a) * 42
            y2 = sy + math.sin(a) * 42
            pygame.draw.line(surf, _SUN_COLOR, (int(x1), int(y1)), (int(x2), int(y2)), 2)

    def _draw_ocean(self, surf):
        ocean_top = int(self.h * 0.52)
        ocean_bot = int(self.h * 0.72)
        ocean_height = ocean_bot - ocean_top

        # Ocean gradient
        for y in range(ocean_top, ocean_bot):
            t = (y - ocean_top) / ocean_height
            r = int(_OCEAN_COLOR[0] + (_OCEAN_LIGHT[0] - _OCEAN_COLOR[0]) * t * 0.5)
            g = int(_OCEAN_COLOR[1] + (_OCEAN_LIGHT[1] - _OCEAN_COLOR[1]) * t * 0.5)
            b = int(_OCEAN_COLOR[2] + (_OCEAN_LIGHT[2] - _OCEAN_COLOR[2]) * t * 0.5)
            pygame.draw.line(surf, (r, g, b), (0, y), (self.w, y))

        # Animated waves
        ws = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        for wave_i in range(4):
            wave_y = ocean_top + wave_i * (ocean_height // 4)
            pts = []
            for x in range(0, self.w + 10, 4):
                offset = math.sin(x * 0.015 + self.frame * 0.03 + wave_i * 1.5) * 6
                offset += math.sin(x * 0.008 + self.frame * 0.02) * 3
                pts.append((x, int(wave_y + offset)))
            if len(pts) > 1:
                wave_alpha = 80 - wave_i * 15
                pygame.draw.lines(ws, (*_CLOUD_COLOR, wave_alpha), False, pts, 2)

        # Shimmer highlights
        for _ in range(8):
            sx = (self.frame * 2 + random.randint(0, self.w)) % self.w
            sy = random.randint(ocean_top + 5, ocean_bot - 5)
            shimmer_alpha = random.randint(30, 80)
            pygame.draw.circle(ws, (255, 255, 255, shimmer_alpha), (sx, sy), 2)
        surf.blit(ws, (0, 0))

    def _draw_sand(self, surf):
        sand_top = int(self.h * 0.72)
        # Sand gradient
        for y in range(sand_top, self.h):
            t = (y - sand_top) / (self.h - sand_top)
            r = int(_SAND_COLOR[0] + (_SAND_DARK[0] - _SAND_COLOR[0]) * t)
            g = int(_SAND_COLOR[1] + (_SAND_DARK[1] - _SAND_COLOR[1]) * t)
            b = int(_SAND_COLOR[2] + (_SAND_DARK[2] - _SAND_COLOR[2]) * t)
            pygame.draw.line(surf, (r, g, b), (0, y), (self.w, y))

        # Wet sand line where water meets beach
        wet_y = sand_top + 3
        pygame.draw.line(surf, (180, 170, 140), (0, wet_y), (self.w, wet_y), 2)

        # Subtle sand grains
        gs = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        random.seed(42)  # Stable grain pattern
        for _ in range(60):
            gx = random.randint(0, self.w)
            gy = random.randint(sand_top + 8, self.h - 5)
            pygame.draw.circle(gs, (200, 185, 145, 60), (gx, gy), 1)
        random.seed()
        surf.blit(gs, (0, 0))


# ══════════════════════════════════════════════════════════════════════════════
#  SCENE MANAGER — cycles through all idle background scenes
# ══════════════════════════════════════════════════════════════════════════════

_SCENE_NAMES = ["Rain", "Cherry Blossom", "Sunny Beach"]

_SCENE_REACTIONS = {
    "Rain":           {"face": "SLEEPY",  "thought": "MOON"},
    "Cherry Blossom": {"face": "HAPPY",   "thought": "SUN"},
    "Sunny Beach":    {"face": "PLAYFUL", "thought": "MUSIC"},
}


class IdleSceneManager:
    """
    Wraps all idle background scenes and cycles between them.

    Usage:
        mgr = IdleSceneManager(WIDTH, HEIGHT)
        mgr.update()
        mgr.draw(screen)
        reaction = mgr.get_current_reaction()  # {'face': ..., 'thought': ...}
    """

    CYCLE_FRAMES = 30 * 60  # ~30 seconds at 60 FPS

    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.scenes = [
            IdleRainScene(width, height),
            IdleCherryBlossomScene(width, height),
            IdleBeachScene(width, height),
        ]
        self.scene_idx = 0
        self.frame = 0

    def reset(self):
        for s in self.scenes:
            s.reset()
        self.frame = 0

    def next_scene(self):
        """Manually advance to the next scene."""
        self.scene_idx = (self.scene_idx + 1) % len(self.scenes)
        self.scenes[self.scene_idx].reset()
        self.frame = 0

    def update(self):
        self.frame += 1
        if self.frame >= self.CYCLE_FRAMES:
            self.next_scene()
        self.scenes[self.scene_idx].update()

    def draw(self, surf):
        self.scenes[self.scene_idx].draw(surf)

    def get_current_reaction(self):
        """Return the face reaction dict for the current scene."""
        name = _SCENE_NAMES[self.scene_idx]
        return _SCENE_REACTIONS[name]

    def get_current_name(self):
        return _SCENE_NAMES[self.scene_idx]


# ══════════════════════════════════════════════════════════════════════════════
#  DEMO MAIN
# ══════════════════════════════════════════════════════════════════════════════

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Cat Eyes – Scene Demo")
    clock = pygame.time.Clock()

    scene_mgr = IdleSceneManager(WIDTH, HEIGHT)
    eyes  = CatEyes(screen)

    states = ['NEUTRAL', 'ANGRY', 'HAPPY', 'SLEEPY', 'SURPRISED',
              'CURIOUS', 'CONFUSED', 'SCARED', 'DIZZY', 'PLAYFUL', 'SYSTEM_FAIL']
    state_idx = 0
    eyes.set_state(states[state_idx])

    font = pygame.font.SysFont("consolas", 16)
    show_bg = True
    timer   = 0

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    state_idx = (state_idx + 1) % len(states)
                    eyes.set_state(states[state_idx])
                if event.key == pygame.K_b:
                    show_bg = not show_bg
                if event.key == pygame.K_t:
                    thoughts = ['STORM', 'SUN', 'MOON', 'FISH', 'MUSIC']
                    eyes.set_thought(random.choice(thoughts), 4000)
                if event.key == pygame.K_n:
                    scene_mgr.next_scene()
                    reaction = scene_mgr.get_current_reaction()
                    eyes.set_state(reaction['face'])
                    eyes.set_thought(reaction['thought'], 4000)
                # Idle animation test keys
                if event.key == pygame.K_d:
                    eyes.set_idle_anim('DROOL' if eyes.idle_anim != 'DROOL' else None)
                if event.key == pygame.K_z:
                    eyes.set_idle_anim('ZZZ' if eyes.idle_anim != 'ZZZ' else None)
                if event.key == pygame.K_r:
                    eyes.set_idle_anim('TEAR' if eyes.idle_anim != 'TEAR' else None)
                if event.key == pygame.K_k:
                    eyes.set_idle_anim('SPARKLE' if eyes.idle_anim != 'SPARKLE' else None)
                if event.key == pygame.K_w:
                    eyes.set_idle_anim('WANDER' if eyes.idle_anim != 'WANDER' else None)

        # Track mouse
        mx, my = pygame.mouse.get_pos()
        cx, cy = WIDTH // 2, HEIGHT // 2
        eyes.target_look_x = (mx - cx) / (WIDTH / 2)
        eyes.target_look_y = (my - cy) / (HEIGHT / 2)

        # Draw background
        if show_bg:
            scene_mgr.update()
            scene_mgr.draw(screen)
        else:
            screen.fill(BG_COLOR)

        # Draw eyes
        eyes.update()

        # HUD
        scene_name = scene_mgr.get_current_name()
        anim_label = eyes.idle_anim or 'None'
        hud = font.render(
            f"Scene: {scene_name}  Anim: {anim_label}  |  N=scene  D/Z/R/K/W=anims",
            True, (255, 255, 255) if scene_name != "Rain" else (200, 200, 200)
        )
        screen.blit(hud, (10, 10))

        pygame.display.flip()
        clock.tick(60)
        timer += 1

    pygame.quit()


if __name__ == "__main__":
    main()