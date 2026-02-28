import pygame
import math
import random
from config import (
    WIDTH, HEIGHT, BG_COLOR,
    EYE_COLOR, PUPIL_COLOR, IRIS_COLOR, HIGHLIGHT_COLOR,
)

from facial_features.base_face import CatEyes, _collect_lid_rects, FONT_404, FONT_Q


class CyberpunkEyes(CatEyes):
    """
    Neon / holographic cyberpunk face.
    Hexagonal glow frames, rainbow iris, data-stream pupil,
    neon waveform mouth, digital shutter blink.
    """

    # Data-stream characters to scroll inside the pupil
    _DATA_CHARS = "01アイウエオカキクケコ><{}[]"

    def __init__(self, screen):
        super().__init__(screen)
        self._hue_offset = 0.0       # rainbow cycle
        self._data_scroll = 0        # data stream offset
        self._wave_phase = 0.0       # waveform mouth
        self._neon_flicker = 0       # neon streak
        self._glitch_timer = 0

    def get_state_params(self, state):
        params = {
            'NEUTRAL':     {'eye_width': 120, 'eye_height': 100, 'pupil_width': 24, 'pupil_height': 24,  'eye_tilt': 0,   'lid_top': 0,   'lid_bottom': 0,  'mouth_width': 55, 'mouth_height': 5,  'mouth_curve': 0.0},
            'ANGRY':       {'eye_width': 130, 'eye_height': 85,  'pupil_width': 18, 'pupil_height': 18,  'eye_tilt': 18,  'lid_top': 35,  'lid_bottom': 0,  'mouth_width': 60, 'mouth_height': 8,  'mouth_curve': -0.9},
            'HAPPY':       {'eye_width': 125, 'eye_height': 110, 'pupil_width': 28, 'pupil_height': 28,  'eye_tilt': 0,   'lid_top': 0,   'lid_bottom': 40, 'mouth_width': 65, 'mouth_height': 10, 'mouth_curve': 1.0},
            'PLAYFUL':     {'eye_width': 125, 'eye_height': 115, 'pupil_width': 22, 'pupil_height': 22,  'eye_tilt': -5,  'lid_top': 0,   'lid_bottom': 10, 'mouth_width': 60, 'mouth_height': 12, 'mouth_curve': 0.8},
            'SLEEPY':      {'eye_width': 130, 'eye_height': 45,  'pupil_width': 20, 'pupil_height': 20,  'eye_tilt': 0,   'lid_top': 55,  'lid_bottom': 10, 'mouth_width': 35, 'mouth_height': 3,  'mouth_curve': -0.2},
            'DIZZY':       {'eye_width': 115, 'eye_height': 105, 'pupil_width': 14, 'pupil_height': 14,  'eye_tilt': 0,   'lid_top': 0,   'lid_bottom': 0,  'mouth_width': 45, 'mouth_height': 8,  'mouth_curve': -0.5},
            'SURPRISED':   {'eye_width': 115, 'eye_height': 145, 'pupil_width': 30, 'pupil_height': 30,  'eye_tilt': 0,   'lid_top': -15, 'lid_bottom': -15,'mouth_width': 35, 'mouth_height': 25, 'mouth_curve': 0.0},
            'CURIOUS':     {'eye_width': 120, 'eye_height': 120, 'pupil_width': 22, 'pupil_height': 22,  'eye_tilt': -8,  'lid_top': 0,   'lid_bottom': 0,  'mouth_width': 45, 'mouth_height': 5,  'mouth_curve': 0.3},
            'CONFUSED':    {'eye_width': 115, 'eye_height': 105, 'pupil_width': 14, 'pupil_height': 14,  'eye_tilt': 15,  'lid_top': 10,  'lid_bottom': 0,  'mouth_width': 50, 'mouth_height': 6,  'mouth_curve': -0.3},
            'SCARED':      {'eye_width': 105, 'eye_height': 135, 'pupil_width': 12, 'pupil_height': 12,  'eye_tilt': 0,   'lid_top': -10, 'lid_bottom': -10,'mouth_width': 40, 'mouth_height': 18, 'mouth_curve': -0.6},
            'SYSTEM_FAIL': {'eye_width': 130, 'eye_height': 90,  'pupil_width': 0,  'pupil_height': 0,   'eye_tilt': 0,   'lid_top': 0,   'lid_bottom': 0,  'mouth_width': 55, 'mouth_height': 3,  'mouth_curve': 0.0},
        }
        return params.get(state, params['NEUTRAL'])

    @staticmethod
    def _hue_to_rgb(h):
        """Convert hue (0-1) to RGB tuple."""
        h = h % 1.0
        i = int(h * 6)
        f = h * 6 - i
        q = int(255 * (1 - f))
        t = int(255 * f)
        if i == 0: return (255, t, 0)
        if i == 1: return (q, 255, 0)
        if i == 2: return (0, 255, t)
        if i == 3: return (0, q, 255)
        if i == 4: return (t, 0, 255)
        return (255, 0, q)

    def update(self):
        self._hue_offset = (self._hue_offset + 0.003) % 1.0
        self._data_scroll += 1
        self._wave_phase += 0.15
        self._neon_flicker += 1
        if self.state == 'SYSTEM_FAIL':
            self._glitch_timer += 1
        else:
            self._glitch_timer = 0
        super().update()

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
            self._draw_glitch_eye(surf, c, eye_w, eye_h)
        else:
            self._draw_hex_eye(surf, c, eye_w, eye_h, lx, ly, p, flip)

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

    def _draw_hex_eye(self, surf, c, eye_w, eye_h, lx, ly, p, flip):
        """Hexagonal neon eye with holographic iris."""
        # 1) Hexagonal frame
        hex_pts = []
        for i in range(6):
            a = i * math.pi / 3 - math.pi / 6
            hex_pts.append((
                int(c + math.cos(a) * eye_w * 0.52),
                int(c + math.sin(a) * eye_h * 0.52)
            ))

        # Neon glow (outer)
        neon_color = self._hue_to_rgb(self._hue_offset)
        glow_surf = pygame.Surface((eye_w + 20, eye_h + 20), pygame.SRCALPHA)
        glow_pts = [(int(eye_w//2 + 10 + math.cos(i * math.pi/3 - math.pi/6) * (eye_w * 0.54)),
                      int(eye_h//2 + 10 + math.sin(i * math.pi/3 - math.pi/6) * (eye_h * 0.54)))
                     for i in range(6)]
        pygame.draw.polygon(glow_surf, (*neon_color, 40), glow_pts)
        surf.blit(glow_surf, (c - eye_w//2 - 10, c - eye_h//2 - 10))

        # Dark fill
        pygame.draw.polygon(surf, (10, 5, 20), hex_pts)
        # Neon border (double line)
        pygame.draw.polygon(surf, neon_color, hex_pts, 2)
        inner_pts = []
        for i in range(6):
            a = i * math.pi / 3 - math.pi / 6
            inner_pts.append((
                int(c + math.cos(a) * eye_w * 0.48),
                int(c + math.sin(a) * eye_h * 0.48)
            ))
        pygame.draw.polygon(surf, (*neon_color, 80), inner_pts, 1)

        # 2) Holographic ring iris — rainbow color cycling
        iris_cx = int(c + lx * 14)
        iris_cy = int(c + ly * 11)
        iris_r = int(min(eye_w, eye_h) * 0.28)

        for r_off in range(0, iris_r, 6):
            r = iris_r - r_off
            hue = (self._hue_offset + r_off * 0.03) % 1.0
            ring_c = self._hue_to_rgb(hue)
            ring_s = pygame.Surface((r * 2 + 4, r * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(ring_s, (*ring_c, 70 + r_off * 2), (r + 2, r + 2), r, 2)
            surf.blit(ring_s, (iris_cx - r - 2, iris_cy - r - 2))

        # 3) Pupil — vertical diamond with data stream
        pupil_r = max(5, int(p['pupil_width'] * 0.45))
        diamond = [(iris_cx, iris_cy - pupil_r * 2),
                    (iris_cx + pupil_r, iris_cy),
                    (iris_cx, iris_cy + pupil_r * 2),
                    (iris_cx - pupil_r, iris_cy)]
        pygame.draw.polygon(surf, (0, 0, 0), diamond)
        pygame.draw.polygon(surf, neon_color, diamond, 1)

        # Data characters scrolling inside pupil
        if pupil_r > 5:
            try:
                df = pygame.font.SysFont("consolas", max(8, pupil_r // 2))
            except:
                df = pygame.font.SysFont(None, max(8, pupil_r // 2))
            for di in range(3):
                ci = (self._data_scroll // 4 + di) % len(self._DATA_CHARS)
                ch = self._DATA_CHARS[ci]
                dy = iris_cy - pupil_r + di * pupil_r + (self._data_scroll % 4) * (pupil_r // 4)
                if abs(dy - iris_cy) < pupil_r * 1.5:
                    cs = df.render(ch, True, (*neon_color, 150))
                    surf.blit(cs, cs.get_rect(center=(iris_cx, dy)))

        # 4) Neon streak highlight
        if not self.is_blinking and (self._neon_flicker % 120) < 80:
            streak_x = int(c - eye_w * 0.4 + ((self._neon_flicker % 80) / 80) * eye_w * 0.8)
            ss = pygame.Surface((3, eye_h), pygame.SRCALPHA)
            for sy in range(eye_h):
                dist = abs(sy - eye_h // 2) / max(1, eye_h // 2)
                sa = int(60 * (1 - dist))
                if sa > 0:
                    pygame.draw.line(ss, (*neon_color, sa), (0, sy), (2, sy))
            surf.blit(ss, (streak_x, c - eye_h // 2))

    def _draw_glitch_eye(self, surf, c, eye_w, eye_h):
        """Digital glitch effect for SYSTEM_FAIL."""
        # Flickering hex outline
        flicker = 150 + int(60 * math.sin(self._glitch_timer * 0.7))
        neon = (flicker, int(flicker * 0.3), int(flicker * 0.9))
        hex_pts = []
        for i in range(6):
            a = i * math.pi / 3 - math.pi / 6
            jx = random.randint(-3, 3) if (self._glitch_timer // 3) % 2 == 0 else 0
            jy = random.randint(-3, 3) if (self._glitch_timer // 3) % 2 == 0 else 0
            hex_pts.append((int(c + math.cos(a) * eye_w * 0.5 + jx),
                            int(c + math.sin(a) * eye_h * 0.5 + jy)))
        pygame.draw.polygon(surf, (10, 5, 15), hex_pts)
        pygame.draw.polygon(surf, neon, hex_pts, 2)

        # Glitch blocks
        random.seed(self._glitch_timer // 3)
        for _ in range(random.randint(3, 8)):
            gx = c + random.randint(-eye_w//2, eye_w//2 - 10)
            gy = c + random.randint(-eye_h//2, eye_h//2 - 5)
            gw, gh = random.randint(5, 25), random.randint(2, 6)
            gc = random.choice([(255, 0, 255), (0, 255, 255), (255, 255, 0), (0, 0, 0)])
            pygame.draw.rect(surf, (*gc, random.randint(60, 180)), (gx, gy, gw, gh))
        random.seed()

    def _draw_mouth(self, cx, cy):
        p = self.current_params
        mw = int(p['mouth_width'])
        mh = int(p['mouth_height'])
        curve = p['mouth_curve']
        neon = self._hue_to_rgb(self._hue_offset)

        if self.state == 'SYSTEM_FAIL':
            # Glitchy waveform
            random.seed(self._glitch_timer // 3)
            pts = []
            for i in range(13):
                px = cx - mw + (2 * mw * i / 12)
                py = cy + random.randint(-8, 8)
                pts.append((int(px), int(py)))
            random.seed()
            if len(pts) > 1:
                pygame.draw.lines(self.screen, neon, False, pts, 2)
            return

        # Surprised: neon circle
        if mh > 18:
            pygame.draw.circle(self.screen, neon, (cx, cy), mh // 3, 2)
            pygame.draw.circle(self.screen, (*neon, 40), (cx, cy), mh // 3 + 4, 1)
            return

        # Neon waveform
        pts = []
        amplitude = max(2, mh * 0.6)
        if curve < -0.3:
            amplitude *= 1.5  # More jagged when angry
        for i in range(25):
            t = i / 24
            px = cx - mw + (2 * mw * t)
            base_y = cy - curve * 12
            wave = math.sin(self._wave_phase + t * math.pi * 4) * amplitude
            py = base_y + wave
            pts.append((int(px), int(py)))
        if len(pts) > 1:
            pygame.draw.lines(self.screen, neon, False, pts, 2)
            # Glow underneath
            glow_pts = [(p[0], p[1] + 2) for p in pts]
            gs = pygame.Surface((mw * 2 + 10, mh + 20), pygame.SRCALPHA)
            shifted = [(p[0] - cx + mw + 5, p[1] - cy + mh // 2 + 10) for p in glow_pts]
            valid = [(max(0, min(mw*2+9, x)), max(0, min(mh+19, y))) for x, y in shifted]
            if len(valid) > 1:
                pygame.draw.lines(gs, (*neon, 30), False, valid, 4)
                self.screen.blit(gs, (cx - mw - 5, cy - mh // 2 - 10))
