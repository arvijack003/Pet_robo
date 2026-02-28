import pygame
import math
import random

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

