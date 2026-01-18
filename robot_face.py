import pygame
import math

# --- CONFIGURATION ---
WIDTH, HEIGHT = 800, 480
BG_COLOR = (5, 0, 5)             
EYE_COLOR = (220, 20, 20)        
PUPIL_COLOR = (0, 0, 0)          
IRIS_COLOR = (80, 0, 0)          
HIGHLIGHT_COLOR = (255, 150, 150)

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
            'eye_tilt': 15, 'lid_top': 20, 'lid_bottom': 0
        }
        self.target_params = self.current_params.copy()
        
    def set_state(self, new_state):
        if self.state != new_state:
            self.state = new_state 
            self.target_state = new_state
            self.target_params = self.get_state_params(new_state)
    
    def get_state_params(self, state):
        params = {
            'NEUTRAL': {'eye_width': 120, 'eye_height': 130, 'pupil_width': 18, 'pupil_height': 110, 'eye_tilt': 15, 'lid_top': 20, 'lid_bottom': 0},
            'ANGRY':   {'eye_width': 110, 'eye_height': 125, 'pupil_width': 10, 'pupil_height': 95, 'eye_tilt': 35, 'lid_top': 55, 'lid_bottom': 0},
            'HAPPY':   {'eye_width': 130, 'eye_height': 120, 'pupil_width': 22, 'pupil_height': 90, 'eye_tilt': 10, 'lid_top': 0, 'lid_bottom': 50},
            'PLAYFUL': {'eye_width': 130, 'eye_height': 140, 'pupil_width': 14, 'pupil_height': 125, 'eye_tilt': 5, 'lid_top': 0, 'lid_bottom': 0},
            'SLEEPY':  {'eye_width': 140, 'eye_height': 70,  'pupil_width': 25, 'pupil_height': 40,  'eye_tilt': 10, 'lid_top': 65, 'lid_bottom': 10},
            'DIZZY':   {'eye_width': 130, 'eye_height': 130, 'pupil_width': 15, 'pupil_height': 15,  'eye_tilt': 0, 'lid_top': 0, 'lid_bottom': 0},
            'SURPRISED':{'eye_width': 110, 'eye_height': 180, 'pupil_width': 30, 'pupil_height': 130, 'eye_tilt': 0, 'lid_top': -20, 'lid_bottom': -20},
            'CURIOUS': {'eye_width': 125, 'eye_height': 155, 'pupil_width': 18, 'pupil_height': 110, 'eye_tilt': -10,'lid_top': 0, 'lid_bottom': 0},
            'SCARED':  {'eye_width': 100, 'eye_height': 170, 'pupil_width': 8, 'pupil_height': 60,   'eye_tilt': 0, 'lid_top': -15, 'lid_bottom': -15},
            'SYSTEM_FAIL': {'eye_width': 140, 'eye_height': 100, 'pupil_width': 0, 'pupil_height': 0, 'eye_tilt': 0, 'lid_top': 0, 'lid_bottom': 0}
        }
        return params.get(state, params['NEUTRAL'])
    
    def update(self):
        # 1. Smooth Transition
        for key in self.current_params:
            diff = self.target_params[key] - self.current_params[key]
            self.current_params[key] += diff * self.transition_speed
        
        # 2. Eye Look / Dizzy Logic
        if self.state == 'DIZZY':
            self.dizzy_angle += 0.15
        else:
            self.look_x += (self.target_look_x - self.look_x) * 0.1
            self.look_y += (self.target_look_y - self.look_y) * 0.1
        
        # 3. Blink Logic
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
    
    def draw(self):
        cx, cy = WIDTH // 2, HEIGHT // 2
        spacing = 140
        
        self.draw_eye(cx - spacing, cy, flip=True)
        self.draw_eye(cx + spacing, cy, flip=False)

        if self.state == 'CURIOUS':
            q_surf = FONT_Q.render("?", True, EYE_COLOR)
            q_rect = q_surf.get_rect(center=(cx, cy - 180))
            self.screen.blit(q_surf, q_rect)
    
    def draw_eye(self, x, y, flip):
        p = self.current_params
        size = 400
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        c = size // 2
        
        if self.state == 'DIZZY':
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

        points = []
        if self.state == 'SYSTEM_FAIL':
            rect_w, rect_h = eye_w, eye_h
            points = [(c - rect_w//2, c - rect_h//2), (c + rect_w//2, c - rect_h//2), 
                      (c + rect_w//2, c + rect_h//2), (c - rect_w//2, c + rect_h//2)]
        else:
            segments = 40
            for i in range(segments + 1):
                angle = (i / segments) * math.pi * 2
                px = c + math.cos(angle) * eye_w * 0.5
                py = c + math.sin(angle) * eye_h * 0.5
                points.append((px, py))
        
        pygame.draw.polygon(surf, EYE_COLOR, points)
        
        if self.state == 'SYSTEM_FAIL':
            text_surf = FONT_404.render("404", True, PUPIL_COLOR)
            text_rect = text_surf.get_rect(center=(c, c))
            surf.blit(text_surf, text_rect)
        else:
            # Iris & Pupil
            iris_w, iris_h = eye_w * 0.7, eye_h * 0.7
            pygame.draw.ellipse(surf, IRIS_COLOR, (c - iris_w//2 + lx * 12, c - iris_h//2 + ly * 12, iris_w, iris_h))
            
            pupil_w, pupil_h = p['pupil_width'], min(p['pupil_height'], eye_h * 0.85)
            pygame.draw.ellipse(surf, PUPIL_COLOR, (c - pupil_w//2 + lx * 15, c - pupil_h//2 + ly * 15, pupil_w, pupil_h))

            if not self.is_blinking or self.blink_progress < 0.3:
                pygame.draw.circle(surf, HIGHLIGHT_COLOR, (int(c - eye_w * 0.2 + lx * 5), int(c - eye_h * 0.2 + ly * 5)), 8)

        # Eyelids
        if p['lid_top'] > 0:
            pygame.draw.rect(surf, BG_COLOR, (c - size//2, c - size//2, size, size//2 - eye_h//2 + p['lid_top']))
        if p['lid_bottom'] > 0:
            top_y = c + eye_h//2 - p['lid_bottom']
            pygame.draw.rect(surf, BG_COLOR, (c - size//2, top_y, size, size - top_y))

        tilt = -p['eye_tilt'] if flip else p['eye_tilt']
        rotated = pygame.transform.rotozoom(surf, tilt, 1.0)
        self.screen.blit(rotated, rotated.get_rect(center=(x, y)))
