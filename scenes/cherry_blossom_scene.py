import pygame
import math
import random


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

