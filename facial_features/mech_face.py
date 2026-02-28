import pygame
import math
import random
from config import (
    WIDTH, HEIGHT, BG_COLOR,
    EYE_COLOR, PUPIL_COLOR, IRIS_COLOR, HIGHLIGHT_COLOR,
)

from facial_features.base_face import CatEyes, _collect_lid_rects, FONT_404, FONT_Q


class MechEyes(CatEyes):
    """
    Industrial / military HUD face.
    Angular diamond eyes with aperture-blade iris, targeting reticle pupil,
    status indicator dots, segmented status-bar mouth.
    """

    def __init__(self, screen):
        super().__init__(screen)
        self._aperture_angle = 0.0    # blade rotation
        self._reticle_angle = 0.0     # outer ring rotation
        self._status_pulse = 0        # indicator blink
        self._bar_fill = 0.5          # mouth bar fill (0-1)
        self._glitch_timer = 0
        self._warning_flash = 0

    def get_state_params(self, state):
        params = {
            'NEUTRAL':     {'eye_width': 120, 'eye_height': 110, 'pupil_width': 20, 'pupil_height': 20,  'eye_tilt': 0,   'lid_top': 0,   'lid_bottom': 0,  'mouth_width': 55, 'mouth_height': 6,  'mouth_curve': 0.5},
            'ANGRY':       {'eye_width': 130, 'eye_height': 90,  'pupil_width': 14, 'pupil_height': 14,  'eye_tilt': 22,  'lid_top': 40,  'lid_bottom': 0,  'mouth_width': 60, 'mouth_height': 8,  'mouth_curve': 0.8},
            'HAPPY':       {'eye_width': 120, 'eye_height': 115, 'pupil_width': 24, 'pupil_height': 24,  'eye_tilt': 0,   'lid_top': 0,   'lid_bottom': 35, 'mouth_width': 60, 'mouth_height': 8,  'mouth_curve': 0.7},
            'PLAYFUL':     {'eye_width': 125, 'eye_height': 120, 'pupil_width': 22, 'pupil_height': 22,  'eye_tilt': -5,  'lid_top': 0,   'lid_bottom': 10, 'mouth_width': 55, 'mouth_height': 10, 'mouth_curve': 0.6},
            'SLEEPY':      {'eye_width': 130, 'eye_height': 50,  'pupil_width': 18, 'pupil_height': 18,  'eye_tilt': 0,   'lid_top': 55,  'lid_bottom': 10, 'mouth_width': 40, 'mouth_height': 4,  'mouth_curve': 0.2},
            'DIZZY':       {'eye_width': 115, 'eye_height': 110, 'pupil_width': 12, 'pupil_height': 12,  'eye_tilt': 0,   'lid_top': 0,   'lid_bottom': 0,  'mouth_width': 45, 'mouth_height': 6,  'mouth_curve': 0.3},
            'SURPRISED':   {'eye_width': 115, 'eye_height': 145, 'pupil_width': 28, 'pupil_height': 28,  'eye_tilt': 0,   'lid_top': -15, 'lid_bottom': -15,'mouth_width': 40, 'mouth_height': 22, 'mouth_curve': 0.9},
            'CURIOUS':     {'eye_width': 120, 'eye_height': 125, 'pupil_width': 20, 'pupil_height': 20,  'eye_tilt': -8,  'lid_top': 0,   'lid_bottom': 0,  'mouth_width': 45, 'mouth_height': 5,  'mouth_curve': 0.5},
            'CONFUSED':    {'eye_width': 115, 'eye_height': 105, 'pupil_width': 14, 'pupil_height': 14,  'eye_tilt': 15,  'lid_top': 10,  'lid_bottom': 0,  'mouth_width': 50, 'mouth_height': 6,  'mouth_curve': 0.4},
            'SCARED':      {'eye_width': 105, 'eye_height': 135, 'pupil_width': 10, 'pupil_height': 10,  'eye_tilt': 0,   'lid_top': -10, 'lid_bottom': -10,'mouth_width': 45, 'mouth_height': 15, 'mouth_curve': 0.2},
            'SYSTEM_FAIL': {'eye_width': 130, 'eye_height': 90,  'pupil_width': 0,  'pupil_height': 0,   'eye_tilt': 0,   'lid_top': 0,   'lid_bottom': 0,  'mouth_width': 55, 'mouth_height': 4,  'mouth_curve': 0.0},
        }
        return params.get(state, params['NEUTRAL'])

    def update(self):
        self._aperture_angle += 0.015
        self._reticle_angle -= 0.025
        self._status_pulse += 1
        # Smooth bar fill towards mouth_curve target
        target = max(0.05, min(1.0, self.current_params.get('mouth_curve', 0.5)))
        self._bar_fill += (target - self._bar_fill) * 0.08
        if self.state == 'ANGRY':
            self._warning_flash += 1
        else:
            self._warning_flash = 0
        if self.state == 'SYSTEM_FAIL':
            self._glitch_timer += 1
        else:
            self._glitch_timer = 0
        super().update()

    def draw(self):
        cx, cy = WIDTH // 2, HEIGHT // 2
        spacing = 140
        self.draw_eye(cx - spacing, cy, flip=True)
        self.draw_eye(cx + spacing, cy, flip=False)

        # Status indicator dots beside each eye
        self._draw_indicators(cx - spacing - 80, cy)
        self._draw_indicators(cx + spacing + 80, cy)

        # Warning chevrons for ANGRY
        if self.state == 'ANGRY' and (self._warning_flash // 8) % 2 == 0:
            for side in [-1, 1]:
                chx = cx + side * (spacing + 65)
                chy = cy - 70
                pts = [(chx, chy), (chx + side * 15, chy - 10), (chx + side * 15, chy - 6),
                       (chx + side * 3, chy), (chx + side * 15, chy + 6), (chx + side * 15, chy + 10)]
                s = pygame.Surface((40, 30), pygame.SRCALPHA)
                local = [(p[0] - chx + 20, p[1] - chy + 15) for p in pts]
                pygame.draw.polygon(s, (*EYE_COLOR, 200), local)
                self.screen.blit(s, (chx - 20, chy - 15))

        self._draw_mouth(cx, cy + 150)

        # Curious ? / thought bubbles / idle (from parent)
        if self.state == 'CURIOUS':
            self.q_anim += 1
            qx, qy = cx + spacing + 60, cy - 100
            bob = math.sin(self.q_anim * 0.06) * 8
            alpha = int(180 + 60 * math.sin(self.q_anim * 0.04))
            try:
                qf = pygame.font.SysFont("consolas", 40, bold=True)
            except:
                qf = pygame.font.SysFont(None, 40)
            qs = qf.render("?", True, EYE_COLOR)
            qs.set_alpha(alpha)
            self.screen.blit(qs, qs.get_rect(center=(qx, int(qy + bob))))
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
                if self.thought_type == 'STORM': self._draw_storm(cx, bubble_y)
                elif self.thought_type == 'SUN': self._draw_sun(cx, bubble_y)
                elif self.thought_type == 'MOON': self._draw_moon(cx, bubble_y)
                elif self.thought_type == 'FISH': self._draw_fish(cx, bubble_y)
                elif self.thought_type == 'MUSIC': self._draw_music(cx, bubble_y)
        self._draw_idle_anim(cx, cy)

    def _draw_indicators(self, x, cy):
        """Draw 3 status indicator dots (green/amber/red)."""
        colors = [(0, 200, 80), (220, 180, 0), (200, 40, 40)]
        # Which indicator is active depends on state
        active_map = {
            'NEUTRAL': 0, 'HAPPY': 0, 'PLAYFUL': 0, 'CURIOUS': 0,
            'SLEEPY': 1, 'CONFUSED': 1, 'DIZZY': 1,
            'ANGRY': 2, 'SCARED': 2, 'SYSTEM_FAIL': 2, 'SURPRISED': 1,
        }
        active = active_map.get(self.state, 0)
        for i, color in enumerate(colors):
            dy = cy - 20 + i * 16
            if i == active:
                pulse = 0.6 + 0.4 * abs(math.sin(self._status_pulse * 0.08))
                c = tuple(int(v * pulse) for v in color)
                pygame.draw.circle(self.screen, c, (x, dy), 5)
                # Glow
                gs = pygame.Surface((16, 16), pygame.SRCALPHA)
                pygame.draw.circle(gs, (*color, 40), (8, 8), 7)
                self.screen.blit(gs, (x - 8, dy - 8))
            else:
                dim = tuple(v // 5 for v in color)
                pygame.draw.circle(self.screen, dim, (x, dy), 4)

    def draw_eye(self, x, y, flip):
        p = self.current_params
        size = 400
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        c = size // 2

        if self.state in ('DIZZY', 'CONFUSED'):
            offset = 0 if flip else math.pi
            lx = math.cos(self.dizzy_angle + offset) * 0.6
            ly = math.sin(self.dizzy_angle + offset) * 0.6
        else:
            lx = self.look_x
            ly = self.look_y

        eye_w = int(p['eye_width'])
        eye_h = int(p['eye_height'])
        if self.is_blinking:
            blink_factor = 1 - abs(self.blink_progress - 0.5) * 2
            eye_h = max(4, int(eye_h * (1 - blink_factor * 0.95)))

        if self.state == 'SYSTEM_FAIL':
            self._draw_static_eye(surf, c, eye_w, eye_h)
        else:
            self._draw_diamond_eye(surf, c, eye_w, eye_h, lx, ly, p)

        # Eyelid masking
        lid_top, lid_bottom = p['lid_top'], p['lid_bottom']
        if lid_top > 0 or lid_bottom > 0:
            erase = pygame.Surface((size, size), pygame.SRCALPHA)
            erase.fill((255, 255, 255, 255))
            for ri in _collect_lid_rects(c, eye_h, lid_top, lid_bottom, size):
                pygame.draw.rect(erase, (0, 0, 0, 0), ri)
            surf.blit(erase, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

        tilt = -p['eye_tilt'] if flip else p['eye_tilt']
        rotated = pygame.transform.rotozoom(surf, tilt, 1.0)
        self.screen.blit(rotated, rotated.get_rect(center=(x, y)))

    def _draw_diamond_eye(self, surf, c, eye_w, eye_h, lx, ly, p):
        """Angular diamond eye with aperture iris and targeting reticle."""
        # 1) Diamond frame with corner brackets
        hw, hh = eye_w // 2, eye_h // 2
        diamond = [(c, c - hh), (c + hw, c), (c, c + hh), (c - hw, c)]
        pygame.draw.polygon(surf, (20, 15, 25), diamond)
        pygame.draw.polygon(surf, EYE_COLOR, diamond, 2)

        # Corner bracket accents
        bracket_len = 12
        for pt, (dx, dy) in zip(diamond, [(0, 1), (-1, 0), (0, -1), (1, 0)]):
            bx, by = pt
            pygame.draw.line(surf, (*EYE_COLOR, 140),
                             (bx, by), (bx + dx * bracket_len, by + dy * bracket_len), 2)

        # 2) Aperture iris — 6 interlocking blades
        iris_cx = int(c + lx * 13)
        iris_cy = int(c + ly * 10)
        iris_r = int(min(eye_w, eye_h) * 0.28)
        num_blades = 6
        # Aperture opening based on pupil size (larger pupil = more open)
        opening = max(0.2, min(0.9, p['pupil_width'] / 30.0))

        for i in range(num_blades):
            a = self._aperture_angle + (i * math.pi * 2 / num_blades)
            # Each blade is a small trapezoid
            inner_r = iris_r * opening
            outer_r = iris_r
            a1 = a - 0.3
            a2 = a + 0.3
            blade_pts = [
                (iris_cx + int(math.cos(a1) * inner_r), iris_cy + int(math.sin(a1) * inner_r)),
                (iris_cx + int(math.cos(a1) * outer_r), iris_cy + int(math.sin(a1) * outer_r)),
                (iris_cx + int(math.cos(a2) * outer_r), iris_cy + int(math.sin(a2) * outer_r)),
                (iris_cx + int(math.cos(a2) * inner_r), iris_cy + int(math.sin(a2) * inner_r)),
            ]
            bs = pygame.Surface((iris_r * 3, iris_r * 3), pygame.SRCALPHA)
            local = [(p[0] - iris_cx + iris_r * 3 //2, p[1] - iris_cy + iris_r * 3 //2)
                      for p in blade_pts]
            pygame.draw.polygon(bs, (*IRIS_COLOR, 120), local)
            pygame.draw.polygon(bs, (*EYE_COLOR, 80), local, 1)
            surf.blit(bs, (iris_cx - iris_r * 3 //2, iris_cy - iris_r * 3 //2))

        # 3) Targeting reticle pupil
        reticle_r = max(5, int(p['pupil_width'] * 0.4))
        # Outer rotating ring
        for i in range(4):
            a = self._reticle_angle + i * math.pi / 2
            arc_start = a - 0.3
            arc_end = a + 0.3
            pts_arc = []
            for step in range(8):
                t = arc_start + (arc_end - arc_start) * step / 7
                pts_arc.append((
                    iris_cx + int(math.cos(t) * (reticle_r + 8)),
                    iris_cy + int(math.sin(t) * (reticle_r + 8))
                ))
            if len(pts_arc) > 1:
                pygame.draw.lines(surf, EYE_COLOR, False, pts_arc, 1)

        # Center dot
        pygame.draw.circle(surf, EYE_COLOR, (iris_cx, iris_cy), reticle_r)
        pygame.draw.circle(surf, PUPIL_COLOR, (iris_cx, iris_cy), max(2, reticle_r - 3))

        # Cardinal tick marks
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            t1 = reticle_r + 2
            t2 = reticle_r + 7
            pygame.draw.line(surf, (*HIGHLIGHT_COLOR, 180),
                             (iris_cx + dx * t1, iris_cy + dy * t1),
                             (iris_cx + dx * t2, iris_cy + dy * t2), 1)

    def _draw_static_eye(self, surf, c, eye_w, eye_h):
        """Static overlay for SYSTEM_FAIL."""
        hw, hh = eye_w // 2, eye_h // 2
        diamond = [(c, c - hh), (c + hw, c), (c, c + hh), (c - hw, c)]
        flicker = 130 + int(40 * math.sin(self._glitch_timer * 0.6))
        pygame.draw.polygon(surf, (flicker // 6, flicker // 5, flicker // 4), diamond)
        pygame.draw.polygon(surf, (flicker, flicker // 3, flicker // 4), diamond, 2)

        # Static noise
        random.seed(self._glitch_timer // 2)
        for _ in range(30):
            nx = c + random.randint(-hw + 5, hw - 5)
            ny = c + random.randint(-hh + 5, hh - 5)
            v = random.randint(40, 200)
            pygame.draw.circle(surf, (v, v, v, 120), (nx, ny), 1)
        random.seed()

        # "FAIL" text
        try:
            ff = pygame.font.SysFont("consolas", 18, bold=True)
        except:
            ff = pygame.font.SysFont(None, 18)
        fs = ff.render("FAIL", True, (flicker, flicker // 4, flicker // 4))
        surf.blit(fs, fs.get_rect(center=(c, c)))

    def _draw_mouth(self, cx, cy):
        p = self.current_params
        mw = int(p['mouth_width'])
        mh = int(p['mouth_height'])

        if self.state == 'SYSTEM_FAIL':
            # Flickering broken bar
            flicker = 130 + int(40 * math.sin(self._glitch_timer * 0.5))
            pygame.draw.rect(self.screen, (flicker // 4, flicker // 5, flicker // 3),
                             (cx - mw, cy - 2, mw * 2, 4))
            return

        # Surprised: open brackets
        if mh > 18:
            br_w = mh // 2
            br_h = mh
            # Left bracket [
            pygame.draw.lines(self.screen, EYE_COLOR, False,
                              [(cx - br_w + 5, cy - br_h//2), (cx - br_w, cy - br_h//2),
                               (cx - br_w, cy + br_h//2), (cx - br_w + 5, cy + br_h//2)], 2)
            # Right bracket ]
            pygame.draw.lines(self.screen, EYE_COLOR, False,
                              [(cx + br_w - 5, cy - br_h//2), (cx + br_w, cy - br_h//2),
                               (cx + br_w, cy + br_h//2), (cx + br_w - 5, cy + br_h//2)], 2)
            # ! in center
            pygame.draw.line(self.screen, EYE_COLOR, (cx, cy - br_h//3), (cx, cy + br_h//6), 2)
            pygame.draw.circle(self.screen, EYE_COLOR, (cx, cy + br_h//4), 2)
            return

        # Segmented status bar
        num_segs = 12
        seg_gap = 2
        total_w = mw * 2
        seg_w = max(3, (total_w - (num_segs - 1) * seg_gap) // num_segs)
        start_x = cx - total_w // 2
        filled = int(self._bar_fill * num_segs)

        for i in range(num_segs):
            bx = start_x + i * (seg_w + seg_gap)
            # Color gradient: green → amber → red
            if i < num_segs * 0.4:
                base = (0, 180, 60)
            elif i < num_segs * 0.7:
                base = (200, 160, 0)
            else:
                base = (200, 40, 30)

            if i < filled:
                color = base
            else:
                color = tuple(v // 6 for v in base)

            pygame.draw.rect(self.screen, color,
                             (bx, cy - mh // 2, seg_w, mh), border_radius=1)

        # Frame around the bar
        pygame.draw.rect(self.screen, (*EYE_COLOR, 60),
                         (start_x - 2, cy - mh // 2 - 2, total_w + 4, mh + 4), 1)
