import pygame
import math
import random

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

