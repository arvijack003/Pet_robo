import pygame
import random

from scenes.rain_scene import IdleRainScene
from scenes.cherry_blossom_scene import IdleCherryBlossomScene
from scenes.beach_scene import IdleBeachScene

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
