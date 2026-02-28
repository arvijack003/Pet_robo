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
