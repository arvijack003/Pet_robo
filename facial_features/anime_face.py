import pygame
import math
import random
from config import (
    WIDTH, HEIGHT, BG_COLOR,
    EYE_COLOR, PUPIL_COLOR, IRIS_COLOR, HIGHLIGHT_COLOR,
)

from facial_features.base_face import CatEyes, _collect_lid_rects, FONT_404, FONT_Q

class AnimeEyes(CatEyes):
    """
    Kawaii anime-style face with large sparkly eyes, blush marks,
    and expressive mouth shapes (w, ~, o, >.<).
    """

    def __init__(self, screen):
        super().__init__(screen)
        self._sparkle_angle = 0.0
        self._blush_alpha = 0
        self._sweat_y = 0.0
        self._anger_flash = 0

    def get_state_params(self, state):
        params = {
            'NEUTRAL':     {'eye_width': 110, 'eye_height': 120, 'pupil_width': 50, 'pupil_height': 50,  'eye_tilt': 0,   'lid_top': 0,   'lid_bottom': 0,  'mouth_width': 35, 'mouth_height': 6,  'mouth_curve': 0.0},
            'ANGRY':       {'eye_width': 100, 'eye_height': 90,  'pupil_width': 35, 'pupil_height': 35,  'eye_tilt': 25,  'lid_top': 45,  'lid_bottom': 0,  'mouth_width': 40, 'mouth_height': 8,  'mouth_curve': -1.0},
            'HAPPY':       {'eye_width': 115, 'eye_height': 110, 'pupil_width': 55, 'pupil_height': 55,  'eye_tilt': 0,   'lid_top': 0,   'lid_bottom': 50, 'mouth_width': 45, 'mouth_height': 12, 'mouth_curve': 1.0},
            'PLAYFUL':     {'eye_width': 120, 'eye_height': 125, 'pupil_width': 48, 'pupil_height': 48,  'eye_tilt': -5,  'lid_top': 0,   'lid_bottom': 15, 'mouth_width': 50, 'mouth_height': 14, 'mouth_curve': 0.8},
            'SLEEPY':      {'eye_width': 115, 'eye_height': 50,  'pupil_width': 40, 'pupil_height': 25,  'eye_tilt': 0,   'lid_top': 60,  'lid_bottom': 15, 'mouth_width': 25, 'mouth_height': 3,  'mouth_curve': -0.2},
            'DIZZY':       {'eye_width': 105, 'eye_height': 105, 'pupil_width': 20, 'pupil_height': 20,  'eye_tilt': 0,   'lid_top': 0,   'lid_bottom': 0,  'mouth_width': 30, 'mouth_height': 8,  'mouth_curve': -0.5},
            'SURPRISED':   {'eye_width': 120, 'eye_height': 150, 'pupil_width': 30, 'pupil_height': 30,  'eye_tilt': 0,   'lid_top': -15, 'lid_bottom': -15,'mouth_width': 25, 'mouth_height': 28, 'mouth_curve': 0.0},
            'CURIOUS':     {'eye_width': 115, 'eye_height': 130, 'pupil_width': 45, 'pupil_height': 45,  'eye_tilt': -8,  'lid_top': 0,   'lid_bottom': 0,  'mouth_width': 30, 'mouth_height': 5,  'mouth_curve': 0.3},
            'CONFUSED':    {'eye_width': 105, 'eye_height': 110, 'pupil_width': 20, 'pupil_height': 20,  'eye_tilt': 15,  'lid_top': 10,  'lid_bottom': 0,  'mouth_width': 35, 'mouth_height': 6,  'mouth_curve': -0.3},
            'SCARED':      {'eye_width': 100, 'eye_height': 140, 'pupil_width': 18, 'pupil_height': 18,  'eye_tilt': 0,   'lid_top': -10, 'lid_bottom': -10,'mouth_width': 30, 'mouth_height': 20, 'mouth_curve': -0.6},
            'SYSTEM_FAIL': {'eye_width': 110, 'eye_height': 90,  'pupil_width': 0,  'pupil_height': 0,   'eye_tilt': 0,   'lid_top': 0,   'lid_bottom': 0,  'mouth_width': 45, 'mouth_height': 3,  'mouth_curve': 0.0},
        }
        return params.get(state, params['NEUTRAL'])

    def update(self):
        self._sparkle_angle += 0.04
        # Blush for happy/playful states
        target_blush = 120 if self.state in ('HAPPY', 'PLAYFUL') else 0
        self._blush_alpha += (target_blush - self._blush_alpha) * 0.08
        # Sweat drop for scared
        if self.state == 'SCARED':
            self._sweat_y = (self._sweat_y + 1.5) % 50
        else:
            self._sweat_y = 0
        # Anger flash
        if self.state == 'ANGRY':
            self._anger_flash += 1
        else:
            self._anger_flash = 0
        super().update()

    def draw(self):
        cx, cy = WIDTH // 2, HEIGHT // 2
        spacing = 140
        self.draw_eye(cx - spacing, cy, flip=True)
        self.draw_eye(cx + spacing, cy, flip=False)
        self._draw_mouth(cx, cy + 150)

        # Blush marks (pink ovals under eyes)
        if self._blush_alpha > 5:
            bs = pygame.Surface((50, 20), pygame.SRCALPHA)
            pygame.draw.ellipse(bs, (255, 120, 150, int(self._blush_alpha)), (0, 0, 50, 20))
            self.screen.blit(bs, (cx - spacing - 25, cy + 55))
            self.screen.blit(bs, (cx + spacing - 25, cy + 55))

        # Anger cross mark (top-right of right eye)
        if self.state == 'ANGRY' and (self._anger_flash // 6) % 2 == 0:
            ax, ay = cx + spacing + 50, cy - 60
            c1 = (*EYE_COLOR, 220)
            s = pygame.Surface((30, 30), pygame.SRCALPHA)
            pygame.draw.line(s, c1, (5, 5), (25, 25), 4)
            pygame.draw.line(s, c1, (25, 5), (5, 25), 4)
            self.screen.blit(s, (ax - 15, ay - 15))

        # Sweat drop for scared
        if self.state == 'SCARED':
            sx, sy = cx + spacing + 55, cy - 40 + self._sweat_y
            alpha = max(0, 200 - int(self._sweat_y * 4))
            ds = pygame.Surface((14, 22), pygame.SRCALPHA)
            pygame.draw.polygon(ds, (150, 200, 255, alpha), [(7, 0), (2, 12), (12, 12)])
            pygame.draw.circle(ds, (150, 200, 255, alpha), (7, 14), 6)
            self.screen.blit(ds, (sx, sy))

        # Curious ? mark
        if self.state == 'CURIOUS':
            self.q_anim += 1
            qx, qy = cx + spacing + 60, cy - 100
            bob = math.sin(self.q_anim * 0.06) * 8
            alpha = int(180 + 60 * math.sin(self.q_anim * 0.04))
            try:
                q_font = pygame.font.SysFont("arial", 48, bold=True)
            except:
                q_font = pygame.font.SysFont(None, 48)
            q_surf = q_font.render("?", True, EYE_COLOR)
            q_surf.set_alpha(alpha)
            self.screen.blit(q_surf, q_surf.get_rect(center=(qx, int(qy + bob))))
        else:
            self.q_anim = 0

        # Thought bubbles & idle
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
            # X eyes
            margin = 20
            pygame.draw.line(surf, EYE_COLOR, (c - eye_w//2 + margin, c - eye_h//2 + margin),
                             (c + eye_w//2 - margin, c + eye_h//2 - margin), 5)
            pygame.draw.line(surf, EYE_COLOR, (c + eye_w//2 - margin, c - eye_h//2 + margin),
                             (c - eye_w//2 + margin, c + eye_h//2 - margin), 5)
        elif self.state == 'DIZZY':
            # Spiral eyes
            for t_step in range(80):
                t = t_step * 0.12
                r = t * 3.5
                sx = c + int(math.cos(self.dizzy_angle + t) * r + lx * 10)
                sy = c + int(math.sin(self.dizzy_angle + t) * r + ly * 10)
                alpha = max(30, 255 - t_step * 3)
                pygame.draw.circle(surf, (*EYE_COLOR, alpha), (sx, sy), 2)
        else:
            # Thick outline
            pygame.draw.ellipse(surf, EYE_COLOR, (c - eye_w//2 - 3, c - eye_h//2 - 3, eye_w + 6, eye_h + 6))
            # White fill
            pygame.draw.ellipse(surf, (255, 255, 255), (c - eye_w//2, c - eye_h//2, eye_w, eye_h))

            # Large iris (fills most of eye)
            iris_r = int(min(eye_w, eye_h) * 0.38)
            ix = int(c + lx * 12)
            iy = int(c + ly * 10)
            # Gradient iris: dark outer ring → bright inner
            for ring in range(iris_r, 0, -2):
                t = ring / iris_r
                r_c = int(IRIS_COLOR[0] + (EYE_COLOR[0] - IRIS_COLOR[0]) * (1 - t))
                g_c = int(IRIS_COLOR[1] + (EYE_COLOR[1] - IRIS_COLOR[1]) * (1 - t))
                b_c = int(IRIS_COLOR[2] + (EYE_COLOR[2] - IRIS_COLOR[2]) * (1 - t))
                pygame.draw.circle(surf, (r_c, g_c, b_c), (ix, iy), ring)

            # Pupil
            pupil_r = max(4, int(p['pupil_width'] * 0.35))
            pygame.draw.circle(surf, (20, 10, 30), (ix, iy), pupil_r)

            # Sparkle highlights (the signature anime look)
            if not self.is_blinking or self.blink_progress < 0.3:
                # Big main sparkle (top-left)
                sp1x = int(ix - iris_r * 0.35)
                sp1y = int(iy - iris_r * 0.35)
                pygame.draw.circle(surf, (255, 255, 255), (sp1x, sp1y), max(3, iris_r // 5))
                # Smaller secondary sparkle (bottom-right)
                sp2x = int(ix + iris_r * 0.25)
                sp2y = int(iy + iris_r * 0.3)
                pygame.draw.circle(surf, (255, 255, 255), (sp2x, sp2y), max(2, iris_r // 8))
                # Rotating diamond sparkle
                da = self._sparkle_angle
                d_dist = iris_r * 0.15
                dx_s = int(ix - iris_r * 0.1 + math.cos(da) * d_dist)
                dy_s = int(iy - iris_r * 0.05 + math.sin(da) * d_dist)
                ds = max(2, iris_r // 10)
                diamond = [(dx_s, dy_s - ds*2), (dx_s + ds, dy_s),
                           (dx_s, dy_s + ds*2), (dx_s - ds, dy_s)]
                pygame.draw.polygon(surf, (255, 255, 240, 200), diamond)

        # Eyelid masking
        lid_top = p['lid_top']
        lid_bottom = p['lid_bottom']
        if lid_top > 0 or lid_bottom > 0:
            erase = pygame.Surface((size, size), pygame.SRCALPHA)
            erase.fill((255, 255, 255, 255))
            for rect_info in _collect_lid_rects(c, eye_h, lid_top, lid_bottom, size):
                pygame.draw.rect(erase, (0, 0, 0, 0), rect_info)
            surf.blit(erase, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

        tilt = -p['eye_tilt'] if flip else p['eye_tilt']
        rotated = pygame.transform.rotozoom(surf, tilt, 1.0)
        self.screen.blit(rotated, rotated.get_rect(center=(x, y)))

    def _draw_mouth(self, cx, cy):
        p = self.current_params
        mw = int(p['mouth_width'])
        mh = int(p['mouth_height'])
        curve = p['mouth_curve']

        if self.state == 'SYSTEM_FAIL':
            # Wobbly line
            pts = []
            for i in range(9):
                px = cx - mw + (2 * mw * i / 8)
                py = cy + math.sin(i * 1.2 + pygame.time.get_ticks() * 0.01) * 4
                pts.append((int(px), int(py)))
            pygame.draw.lines(self.screen, EYE_COLOR, False, pts, 2)
            return

        # Surprised: small circle "o"
        if mh > 18:
            pygame.draw.ellipse(self.screen, EYE_COLOR,
                                (cx - mh//3, cy - mh//3, mh*2//3, mh*2//3), 2)
            return

        # Happy/Playful: "w" mouth (cat mouth)
        if curve > 0.5:
            w = mw
            pts = [
                (cx - w, cy), (cx - w//2, cy + int(mh * 0.7)),
                (cx, cy - int(mh * 0.3)),
                (cx + w//2, cy + int(mh * 0.7)), (cx + w, cy)
            ]
            pygame.draw.lines(self.screen, EYE_COLOR, False, pts, 3)
            return

        # Angry: ">.<" jagged
        if curve < -0.5:
            pts = [(cx - mw, cy + mh//3), (cx - mw//3, cy - mh//3),
                   (cx, cy + mh//3), (cx + mw//3, cy - mh//3),
                   (cx + mw, cy + mh//3)]
            pygame.draw.lines(self.screen, EYE_COLOR, False, pts, 3)
            return

        # Neutral: gentle "~" wave
        pts = []
        for i in range(17):
            t = i / 16
            px = cx - mw + (2 * mw * t)
            py = cy + math.sin(t * math.pi * 2) * (mh * 0.4) - curve * 8
            pts.append((int(px), int(py)))
        if len(pts) > 1:
            pygame.draw.lines(self.screen, EYE_COLOR, False, pts, max(2, mh // 3))

