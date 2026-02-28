import pygame
import math
import random
from config import (
    WIDTH, HEIGHT, BG_COLOR,
    EYE_COLOR, PUPIL_COLOR, IRIS_COLOR, HIGHLIGHT_COLOR,
)

from facial_features.base_face import CatEyes, _collect_lid_rects, FONT_404, FONT_Q

# Neon palette — Ghost of Tsushima meets cyberpunk
_NEON_COLORS = [
    (0, 255, 200),    # Cyan/teal
    (255, 0, 180),    # Hot magenta  
    (160, 0, 255),    # Purple
    (0, 180, 255),    # Electric blue
    (255, 100, 0),    # Ember orange
]


class RoboEyes(CatEyes):
    """
    Ghost of Tsushima × Cyberpunk robotic face.
    Sharp asymmetric slash-shaped eyes with neon multicolor glow,
    wind particle trails, ink-stroke energy lines.
    """

    def __init__(self, screen):
        super().__init__(screen)
        self._neon_phase = 0.0        # color cycling
        self._wind_particles = []     # floating ember / wind particles
        self._energy_pulse = 0.0
        self._guard_angle = 0.0
        self._flare_pos = 0.0
        self._glitch_timer = 0
        self._eq_phase = 0.0
        self._ink_strokes = []        # decorative slash marks
        self._frame = 0
        # Spawn initial wind particles
        for _ in range(12):
            self._spawn_particle()

    def _spawn_particle(self, from_left=False):
        """Spawn a floating ember/wind particle."""
        self._wind_particles.append({
            'x': -20 if from_left else random.randint(0, 400),
            'y': random.randint(100, 300),
            'vx': random.uniform(0.8, 2.5),
            'vy': random.uniform(-0.5, 0.5),
            'size': random.uniform(1.0, 3.0),
            'life': random.randint(60, 180),
            'color_idx': random.randint(0, len(_NEON_COLORS) - 1),
            'alpha': random.randint(80, 200),
        })

    def _neon(self, offset=0.0, alpha=255):
        """Get current neon color with optional phase offset."""
        phase = (self._neon_phase + offset) % 1.0
        idx = phase * (len(_NEON_COLORS) - 1)
        i = int(idx)
        t = idx - i
        c1 = _NEON_COLORS[i % len(_NEON_COLORS)]
        c2 = _NEON_COLORS[(i + 1) % len(_NEON_COLORS)]
        r = int(c1[0] + (c2[0] - c1[0]) * t)
        g = int(c1[1] + (c2[1] - c1[1]) * t)
        b = int(c1[2] + (c2[2] - c1[2]) * t)
        if alpha < 255:
            return (r, g, b, alpha)
        return (r, g, b)

    def get_state_params(self, state):
        params = {
            'NEUTRAL':     {'eye_width': 155, 'eye_height': 50,  'pupil_width': 22, 'pupil_height': 22,  'eye_tilt': 10,  'lid_top': 0,   'lid_bottom': 0,  'mouth_width': 50, 'mouth_height': 4,  'mouth_curve': 0.0},
            'ANGRY':       {'eye_width': 170, 'eye_height': 32,  'pupil_width': 14, 'pupil_height': 14,  'eye_tilt': 28,  'lid_top': 12,  'lid_bottom': 0,  'mouth_width': 55, 'mouth_height': 6,  'mouth_curve': -0.9},
            'HAPPY':       {'eye_width': 135, 'eye_height': 90,  'pupil_width': 28, 'pupil_height': 28,  'eye_tilt': 3,   'lid_top': 0,   'lid_bottom': 20, 'mouth_width': 65, 'mouth_height': 10, 'mouth_curve': 1.0},
            'PLAYFUL':     {'eye_width': 140, 'eye_height': 80,  'pupil_width': 22, 'pupil_height': 22,  'eye_tilt': -3,  'lid_top': 0,   'lid_bottom': 10, 'mouth_width': 60, 'mouth_height': 12, 'mouth_curve': 0.8},
            'SLEEPY':      {'eye_width': 165, 'eye_height': 14,  'pupil_width': 18, 'pupil_height': 18,  'eye_tilt': 6,   'lid_top': 18,  'lid_bottom': 6,  'mouth_width': 35, 'mouth_height': 2,  'mouth_curve': -0.2},
            'DIZZY':       {'eye_width': 125, 'eye_height': 70,  'pupil_width': 14, 'pupil_height': 14,  'eye_tilt': 0,   'lid_top': 0,   'lid_bottom': 0,  'mouth_width': 40, 'mouth_height': 8,  'mouth_curve': -0.5},
            'SURPRISED':   {'eye_width': 115, 'eye_height': 110, 'pupil_width': 32, 'pupil_height': 32,  'eye_tilt': 0,   'lid_top': -10, 'lid_bottom': -10,'mouth_width': 35, 'mouth_height': 25, 'mouth_curve': 0.0},
            'CURIOUS':     {'eye_width': 140, 'eye_height': 80,  'pupil_width': 22, 'pupil_height': 22,  'eye_tilt': -6,  'lid_top': 0,   'lid_bottom': 0,  'mouth_width': 40, 'mouth_height': 5,  'mouth_curve': 0.3},
            'CONFUSED':    {'eye_width': 135, 'eye_height': 60,  'pupil_width': 14, 'pupil_height': 14,  'eye_tilt': 18,  'lid_top': 8,   'lid_bottom': 0,  'mouth_width': 45, 'mouth_height': 6,  'mouth_curve': -0.3},
            'SCARED':      {'eye_width': 110, 'eye_height': 105, 'pupil_width': 10, 'pupil_height': 10,  'eye_tilt': 0,   'lid_top': -6,  'lid_bottom': -6, 'mouth_width': 40, 'mouth_height': 18, 'mouth_curve': -0.6},
            'SYSTEM_FAIL': {'eye_width': 155, 'eye_height': 45,  'pupil_width': 0,  'pupil_height': 0,   'eye_tilt': 0,   'lid_top': 0,   'lid_bottom': 0,  'mouth_width': 55, 'mouth_height': 3,  'mouth_curve': 0.0},
        }
        return params.get(state, params['NEUTRAL'])

    def update(self):
        self._frame += 1
        self._neon_phase = (self._neon_phase + 0.004) % 1.0
        self._energy_pulse += 0.07
        self._guard_angle += 0.03
        self._flare_pos = (self._flare_pos + 0.01) % 1.0
        self._eq_phase += 0.12

        if self.state == 'SYSTEM_FAIL':
            self._glitch_timer += 1
        else:
            self._glitch_timer = 0

        # Update wind particles
        if random.random() < 0.15:
            self._spawn_particle(from_left=True)
        kept = []
        for p in self._wind_particles:
            p['x'] += p['vx']
            p['y'] += p['vy'] + math.sin(p['x'] * 0.02) * 0.3
            p['life'] -= 1
            if p['life'] > 0 and p['x'] < 450:
                kept.append(p)
        self._wind_particles = kept

        super().update()

    def draw(self):
        cx, cy = WIDTH // 2, HEIGHT // 2
        spacing = 140

        # Wind particles (behind eyes)
        self._draw_wind_particles()

        self.draw_eye(cx - spacing, cy, flip=True)
        self.draw_eye(cx + spacing, cy, flip=False)
        self._draw_mouth(cx, cy + 150)

        # ---- HAPPY: rising neon sparkle stars + warm under-eye glow ----
        if self.state == 'HAPPY':
            # Neon sparkle stars rising around eyes
            random.seed(self._frame // 6)
            for _ in range(6):
                sx = cx + random.randint(-spacing - 60, spacing + 60)
                base_y = cy + random.randint(-80, 30)
                rise = (self._frame * 1.2 + random.random() * 200) % 160
                sy = int(base_y - rise)
                fade = max(0, 255 - int(rise * 2.5))
                if fade > 20:
                    col = self._neon(random.random())
                    sz = random.randint(3, 7)
                    ss = pygame.Surface((sz * 4, sz * 4), pygame.SRCALPHA)
                    # 4-point star
                    star_c = sz * 2
                    star_pts = [(star_c, star_c - sz), (star_c + sz // 3, star_c),
                                (star_c, star_c + sz), (star_c - sz // 3, star_c)]
                    pygame.draw.polygon(ss, (*col, fade), star_pts)
                    star_pts2 = [(star_c - sz, star_c), (star_c, star_c - sz // 3),
                                 (star_c + sz, star_c), (star_c, star_c + sz // 3)]
                    pygame.draw.polygon(ss, (*col, fade), star_pts2)
                    self.screen.blit(ss, (sx - star_c, sy - star_c))
            random.seed()

            # Warm arc glow under each eye
            pulse = 0.6 + 0.4 * math.sin(self._energy_pulse * 1.2)
            for side in [-1, 1]:
                ex = cx + side * spacing
                ey = cy + 50
                arc_s = pygame.Surface((100, 30), pygame.SRCALPHA)
                for ai in range(3):
                    arc_col = self._neon(ai * 0.15, int(50 * pulse))
                    pygame.draw.arc(arc_s, arc_col,
                                    (10 - ai * 3, 5, 80 + ai * 6, 20 + ai * 2),
                                    math.pi * 0.1, math.pi * 0.9, 2)
                self.screen.blit(arc_s, (ex - 50, ey))

            # Radiating burst lines from center
            burst_s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            for i in range(8):
                a = self._energy_pulse * 0.5 + i * math.pi / 4
                ray_len = 30 + 15 * math.sin(self._frame * 0.08 + i)
                x1 = cx + int(math.cos(a) * 60)
                y1 = cy + int(math.sin(a) * 40)
                x2 = cx + int(math.cos(a) * (60 + ray_len))
                y2 = cy + int(math.sin(a) * (40 + ray_len * 0.6))
                ray_col = self._neon(i * 0.1, int(40 * pulse))
                pygame.draw.line(burst_s, ray_col, (x1, y1), (x2, y2), 1)
            self.screen.blit(burst_s, (0, 0))

        # ---- PLAYFUL: bouncing energy orbs + winking-style tail flicks ----
        if self.state == 'PLAYFUL':
            pulse = 0.5 + 0.5 * math.sin(self._energy_pulse * 1.5)
            # Bouncing neon orbs
            for i in range(3):
                phase = self._frame * 0.04 + i * math.pi * 2 / 3
                bx = cx + int(math.sin(phase) * (spacing + 40))
                by = cy + int(abs(math.sin(phase * 2)) * -60) + 20
                orb_sz = int(5 + 3 * pulse)
                orb_col = self._neon(i * 0.25)
                os = pygame.Surface((orb_sz * 4, orb_sz * 4), pygame.SRCALPHA)
                oc = orb_sz * 2
                pygame.draw.circle(os, (*orb_col, int(180 * pulse)), (oc, oc), orb_sz)
                pygame.draw.circle(os, (*orb_col, int(50 * pulse)), (oc, oc), orb_sz * 2)
                self.screen.blit(os, (bx - oc, by - oc))

            # Tail-flick energy trail from each eye tip
            for side in [-1, 1]:
                tx = cx + side * (spacing + 70)
                trail_s = pygame.Surface((60, 30), pygame.SRCALPHA)
                for ti in range(5):
                    trail_x = 30 + side * ti * 6
                    trail_y = 15 + int(math.sin(self._frame * 0.1 + ti * 0.5) * 8)
                    t_alpha = max(0, 150 - ti * 30)
                    t_col = self._neon(ti * 0.15, t_alpha)
                    pygame.draw.circle(trail_s, t_col, (trail_x, trail_y), max(1, 4 - ti))
                self.screen.blit(trail_s, (tx - 30, cy - 15))

        # Ink slash decorations for ANGRY
        if self.state == 'ANGRY' and (self._frame // 4) % 3 == 0:
            for side in [-1, 1]:
                sx = cx + side * (spacing + 60)
                sy = cy - 50
                slash_s = pygame.Surface((40, 40), pygame.SRCALPHA)
                col = self._neon(0.3, 150)
                pygame.draw.line(slash_s, col, (5, 35), (35, 5), 3)
                pygame.draw.line(slash_s, col, (10, 35), (38, 8), 2)
                self.screen.blit(slash_s, (sx - 20, sy - 20))

        # Curious / thought / idle inherited
        if self.state == 'CURIOUS':
            self.q_anim += 1
            qx, qy = cx + spacing + 60, cy - 100
            bob = math.sin(self.q_anim * 0.06) * 8
            try:
                qf = pygame.font.SysFont("arial", 48, bold=True)
            except:
                qf = pygame.font.SysFont(None, 48)
            qs = qf.render("?", True, self._neon())
            qs.set_alpha(int(180 + 60 * math.sin(self.q_anim * 0.04)))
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

    def _draw_wind_particles(self):
        """Draw floating ember / wind particles across the screen."""
        for p in self._wind_particles:
            fade = min(1.0, p['life'] / 40)
            col = _NEON_COLORS[p['color_idx']]
            alpha = int(p['alpha'] * fade)
            sz = int(p['size'])
            if alpha > 5 and sz > 0:
                ps = pygame.Surface((sz * 4, sz * 4), pygame.SRCALPHA)
                # Core
                pygame.draw.circle(ps, (*col, alpha), (sz * 2, sz * 2), sz)
                # Glow
                pygame.draw.circle(ps, (*col, alpha // 3), (sz * 2, sz * 2), sz * 2)
                self.screen.blit(ps, (int(p['x']) - sz * 2, int(p['y']) - sz * 2))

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
        eye_h = max(2, int(p['eye_height']))

        if self.is_blinking:
            blink_factor = 1 - abs(self.blink_progress - 0.5) * 2
            eye_h = max(2, int(eye_h * (1 - blink_factor * 0.95)))

        if self.state == 'SYSTEM_FAIL':
            self._draw_glitch_eye(surf, c, eye_w, eye_h)
        else:
            self._draw_blade_eye(surf, c, eye_w, eye_h, lx, ly, p, flip)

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

    def _draw_blade_eye(self, surf, c, eye_w, eye_h, lx, ly, p, flip):
        """Sharp asymmetric slash eye with neon multicolor glow."""
        hw = eye_w // 2
        hh = eye_h // 2
        pulse = 0.6 + 0.4 * math.sin(self._energy_pulse)
        neon1 = self._neon(0.0)     # Primary color
        neon2 = self._neon(0.3)     # Secondary color
        neon3 = self._neon(0.6)     # Tertiary

        # 1) Dynamic blade shape — sharp slit when narrow, oval when tall
        # Roundness factor: 0 = pure blade, 1 = near-oval
        aspect = min(1.0, eye_h / max(1, eye_w))   # taller → more round
        roundness = min(1.0, aspect * 1.8)          # 0 at slit, ~1 at oval

        top_pts = []
        bot_pts = []
        segs = 24
        for i in range(segs + 1):
            t = i / segs
            px = c - hw + eye_w * t

            taper = math.sin(t * math.pi)
            # Skew reduces as shape becomes more oval
            skew = 0.2 * (1 - roundness) * math.sin(t * math.pi * 2)
            # Top-bottom asymmetry also reduces with roundness
            top_h = taper * hh * (0.65 + 0.35 * roundness + skew)
            bot_h = taper * hh * (1.35 - 0.35 * roundness - skew)

            top_pts.append((int(px), int(c - top_h)))
            bot_pts.append((int(px), int(c + bot_h)))

        blade = top_pts + list(reversed(bot_pts))

        # 2) Multi-layer neon glow (outermost first)
        for glow_i, (offset, alpha_base, expand) in enumerate([
            (0.6, 12, 18), (0.3, 20, 10), (0.0, 30, 4)
        ]):
            gc = self._neon(offset, int(alpha_base * pulse))
            gs = pygame.Surface((eye_w + expand * 2, eye_h + expand * 2), pygame.SRCALPHA)
            glow_pts = [(p[0] - c + hw + expand, p[1] - c + hh + expand) for p in blade]
            if len(glow_pts) > 2:
                pygame.draw.polygon(gs, gc, glow_pts)
            surf.blit(gs, (c - hw - expand, c - hh - expand))

        # Dark fill
        pygame.draw.polygon(surf, (5, 2, 10), blade)

        # Neon edge — dual colored outlines
        edge_s = pygame.Surface((400, 400), pygame.SRCALPHA)
        pygame.draw.polygon(edge_s, (*neon1, int(200 * pulse)), blade, 2)
        surf.blit(edge_s, (0, 0))
        # Second inner edge in contrasting color
        inner_blade = []
        for px, py in blade:
            dx = px - c
            dy = py - c
            shrink = 0.92
            inner_blade.append((int(c + dx * shrink), int(c + dy * shrink)))
        edge_s2 = pygame.Surface((400, 400), pygame.SRCALPHA)
        pygame.draw.polygon(edge_s2, (*neon2, int(80 * pulse)), inner_blade, 1)
        surf.blit(edge_s2, (0, 0))

        # 3) Inner energy veins — branching lines inside the blade
        vein_s = pygame.Surface((400, 400), pygame.SRCALPHA)
        center_y = c
        for vi in range(3):
            vein_color = self._neon(vi * 0.2, int(50 * pulse))
            v_pts = []
            for i in range(0, eye_w - 20, 8):
                t = i / max(1, eye_w - 20)
                vx = c - hw + 10 + i
                vy = center_y + math.sin(t * math.pi * 3 + vi * 2 + self._energy_pulse) * (hh * 0.3)
                v_pts.append((int(vx), int(vy)))
            if len(v_pts) > 1:
                pygame.draw.lines(vein_s, vein_color, False, v_pts, 1)
        surf.blit(vein_s, (0, 0))

        # 4) Iris — rotating guard arcs with multicolor segments
        iris_cx = int(c + lx * 20)
        iris_cy = int(c + ly * 8)
        iris_r = int(min(eye_w * 0.16, eye_h * 0.45))

        for i in range(6):
            a = self._guard_angle + (i * math.pi / 3)
            arc_col = self._neon(i * 0.15, int(160 * pulse))
            pts = []
            for step in range(6):
                t = (a - 0.3) + 0.6 * step / 5
                pts.append((
                    iris_cx + int(math.cos(t) * iris_r),
                    iris_cy + int(math.sin(t) * iris_r)
                ))
            if len(pts) > 1:
                pygame.draw.lines(surf, arc_col, False, pts, 2)

        # Inner glow core
        core_s = pygame.Surface((iris_r * 4, iris_r * 4), pygame.SRCALPHA)
        core_c = iris_r * 2
        for r in range(max(2, iris_r), 0, -2):
            a = max(0, min(255, int(60 * (1 - r / max(1, iris_r)) * pulse)))
            if a > 0:
                col = self._neon(r * 0.02)
                pygame.draw.circle(core_s, (*col, a), (core_c, core_c), r, 1)
        surf.blit(core_s, (iris_cx - core_c, iris_cy - core_c))

        # 5) Pupil — vertical slit with neon center
        pupil_h = max(3, int(p['pupil_height'] * 0.7))
        pupil_w = max(2, int(p['pupil_width'] * 0.18))
        slit = [(iris_cx, iris_cy - pupil_h),
                (iris_cx + pupil_w, iris_cy),
                (iris_cx, iris_cy + pupil_h),
                (iris_cx - pupil_w, iris_cy)]
        pygame.draw.polygon(surf, neon1, slit)
        # Hot white center
        pygame.draw.circle(surf, (255, 255, 255), (iris_cx, iris_cy), max(1, pupil_w // 2))

        # 6) Ki energy sweep
        if not self.is_blinking:
            sweep_x = int(c - hw + self._flare_pos * eye_w)
            sweep_h = int(hh * math.sin(self._flare_pos * math.pi) * 1.6)
            if sweep_h > 2:
                ss = pygame.Surface((6, sweep_h * 2), pygame.SRCALPHA)
                sweep_col = self._neon(self._flare_pos)
                for sy in range(sweep_h * 2):
                    dist = abs(sy - sweep_h) / max(1, sweep_h)
                    sa = int(55 * (1 - dist) * pulse)
                    if sa > 0:
                        pygame.draw.line(ss, (*sweep_col, sa), (0, sy), (5, sy))
                surf.blit(ss, (sweep_x, c - sweep_h))

        # 7) Blade tip sparks — neon points at the sharp ends
        for tip_side in [-1, 1]:
            tip_x = c + tip_side * (hw + 3)
            spark_col = self._neon(0.5 if tip_side > 0 else 0.0, int(180 * pulse))
            ts = pygame.Surface((12, 12), pygame.SRCALPHA)
            pygame.draw.circle(ts, spark_col, (6, 6), 3)
            pygame.draw.circle(ts, (*self._neon(0.1), int(40 * pulse)), (6, 6), 6)
            surf.blit(ts, (tip_x - 6, c - 6))

    def _draw_glitch_eye(self, surf, c, eye_w, eye_h):
        """Broken blade with neon glitch artifacts."""
        hw, hh = eye_w // 2, eye_h // 2
        flicker = 180 + int(40 * math.sin(self._glitch_timer * 0.8))

        # Jagged broken blade
        random.seed(self._glitch_timer // 5)
        pts = []
        for i in range(13):
            t = i / 12
            px = c - hw + eye_w * t
            taper = math.sin(t * math.pi)
            jitter = random.randint(-10, 10) if 0.1 < t < 0.9 else 0
            pts.append((int(px), int(c - taper * hh + jitter)))
        for i in range(12, -1, -1):
            t = i / 12
            px = c - hw + eye_w * t
            taper = math.sin(t * math.pi)
            jitter = random.randint(-10, 10) if 0.1 < t < 0.9 else 0
            pts.append((int(px), int(c + taper * hh + jitter)))

        col_idx = (self._glitch_timer // 3) % len(_NEON_COLORS)
        base_c = _NEON_COLORS[col_idx]
        pygame.draw.polygon(surf, (base_c[0] // 2, base_c[1] // 2, base_c[2] // 2), pts)
        pygame.draw.polygon(surf, base_c, pts, 2)
        random.seed()

        # ERR text
        err_surf = FONT_404.render("ERR", True, (0, 0, 0))
        surf.blit(err_surf, err_surf.get_rect(center=(c, c)))

        # Glitch blocks in neon colors
        random.seed(self._glitch_timer // 4)
        for _ in range(random.randint(3, 7)):
            gx = c + random.randint(-hw, hw - 10)
            gy = c + random.randint(-hh, hh - 3)
            gw, gh = random.randint(8, 30), random.randint(2, 6)
            gc = random.choice(_NEON_COLORS)
            pygame.draw.rect(surf, (*gc, random.randint(80, 200)), (gx, gy, gw, gh))
        random.seed()

    def _draw_mouth(self, cx, cy):
        p = self.current_params
        mw = int(p['mouth_width'])
        mh = int(p['mouth_height'])
        curve = p['mouth_curve']

        if self.state == 'SYSTEM_FAIL':
            random.seed(self._glitch_timer // 3)
            pts = []
            for i in range(11):
                px = cx - mw + (2 * mw * i / 10)
                py = cy + random.randint(-int(mh * 2), int(mh * 2))
                pts.append((int(px), int(py)))
            random.seed()
            if len(pts) > 1:
                col = _NEON_COLORS[(self._glitch_timer // 5) % len(_NEON_COLORS)]
                pygame.draw.lines(self.screen, col, False, pts, 2)
            return

        if mh > 18:
            # Surprised: neon hexagonal O
            hex_w, hex_h = mw * 0.5, mh * 0.5
            pts = []
            for i in range(6):
                a = i * math.pi / 3 - math.pi / 6
                pts.append((int(cx + math.cos(a) * hex_w), int(cy + math.sin(a) * hex_h)))
            pygame.draw.polygon(self.screen, self._neon(), pts, 2)
            return

        # Neon equaliser bars with multicolor
        num_bars = 9
        bar_gap = 3
        total_w = mw * 2
        bar_w = max(3, (total_w - (num_bars - 1) * bar_gap) // num_bars)
        start_x = cx - total_w // 2

        for i in range(num_bars):
            center_dist = abs(i - num_bars // 2) / (num_bars // 2)
            if curve >= 0:
                h_factor = 1.0 - center_dist * 0.6
            else:
                h_factor = 0.4 + center_dist * 0.6

            anim = math.sin(self._eq_phase + i * 0.7) * 0.3
            bar_h = max(2, int(mh * (h_factor + anim)))

            bx = start_x + i * (bar_w + bar_gap)
            by = cy - bar_h // 2

            # Each bar gets a slightly shifted neon color
            bar_col = self._neon(i * 0.08)
            brightness = 0.6 + 0.4 * h_factor
            final_col = (
                min(255, int(bar_col[0] * brightness)),
                min(255, int(bar_col[1] * brightness)),
                min(255, int(bar_col[2] * brightness)),
            )
            pygame.draw.rect(self.screen, final_col, (bx, by, bar_w, bar_h),
                             border_radius=1)
