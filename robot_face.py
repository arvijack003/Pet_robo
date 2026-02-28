"""
robot_face.py — Thin re-export + standalone demo.

All face classes live in facial_features/.
All idle scene classes live in scenes/.
This file re-exports everything for backward compatibility and
provides a demo main() for testing.
"""

import pygame
import math
import random

# Re-export face classes (backward compatible)
from facial_features.base_face import CatEyes
from facial_features.robo_face import RoboEyes
from facial_features.anime_face import AnimeEyes
from facial_features.cyberpunk_face import CyberpunkEyes
from facial_features.mech_face import MechEyes

# Re-export scene classes
from scenes.scene_manager import IdleSceneManager

from config import WIDTH, HEIGHT, BG_COLOR


# ══════════════════════════════════════════════════════════════════════════════
#  DEMO MAIN
# ══════════════════════════════════════════════════════════════════════════════

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Pet Robot – Face Demo")
    clock = pygame.time.Clock()

    scene_mgr = IdleSceneManager(WIDTH, HEIGHT)

    # Face style toggle — all 5 styles
    face_styles = [
        ('Cat', CatEyes),
        ('Robo', RoboEyes),
        ('Anime', AnimeEyes),
        ('Cyber', CyberpunkEyes),
        ('Mech', MechEyes),
    ]
    style_idx = 0
    eyes = face_styles[style_idx][1](screen)

    states = ['NEUTRAL', 'ANGRY', 'HAPPY', 'SLEEPY', 'SURPRISED',
              'CURIOUS', 'CONFUSED', 'SCARED', 'DIZZY', 'PLAYFUL', 'SYSTEM_FAIL']
    state_idx = 0
    eyes.set_state(states[state_idx])

    font = pygame.font.SysFont("consolas", 16)
    show_bg = True
    timer = 0

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    state_idx = (state_idx + 1) % len(states)
                    eyes.set_state(states[state_idx])
                if event.key == pygame.K_b:
                    show_bg = not show_bg
                if event.key == pygame.K_t:
                    thoughts = ['STORM', 'SUN', 'MOON', 'FISH', 'MUSIC']
                    eyes.set_thought(random.choice(thoughts), 4000)
                if event.key == pygame.K_n:
                    scene_mgr.next_scene()
                    reaction = scene_mgr.get_current_reaction()
                    eyes.set_state(reaction['face'])
                    eyes.set_thought(reaction['thought'], 4000)
                if event.key == pygame.K_f:
                    # Toggle face style
                    style_idx = (style_idx + 1) % len(face_styles)
                    old_state = eyes.state
                    old_idle = eyes.idle_anim
                    eyes = face_styles[style_idx][1](screen)
                    eyes.set_state(old_state)
                    eyes.set_idle_anim(old_idle)
                # Idle animation test keys
                if event.key == pygame.K_d:
                    eyes.set_idle_anim('DROOL' if eyes.idle_anim != 'DROOL' else None)
                if event.key == pygame.K_z:
                    eyes.set_idle_anim('ZZZ' if eyes.idle_anim != 'ZZZ' else None)
                if event.key == pygame.K_r:
                    eyes.set_idle_anim('TEAR' if eyes.idle_anim != 'TEAR' else None)
                if event.key == pygame.K_k:
                    eyes.set_idle_anim('SPARKLE' if eyes.idle_anim != 'SPARKLE' else None)
                if event.key == pygame.K_w:
                    eyes.set_idle_anim('WANDER' if eyes.idle_anim != 'WANDER' else None)

        # Track mouse
        mx, my = pygame.mouse.get_pos()
        cx, cy = WIDTH // 2, HEIGHT // 2
        eyes.target_look_x = (mx - cx) / (WIDTH / 2)
        eyes.target_look_y = (my - cy) / (HEIGHT / 2)

        # Draw background
        if show_bg:
            scene_mgr.update()
            scene_mgr.draw(screen)
        else:
            screen.fill(BG_COLOR)

        # Draw face
        eyes.update()

        # HUD
        scene_name = scene_mgr.get_current_name()
        anim_label = eyes.idle_anim or 'None'
        face_label = face_styles[style_idx][0]
        hud = font.render(
            f"Face: {face_label}  State: {states[state_idx]}  Scene: {scene_name}  |  F=face  SPACE=state  N=scene",
            True, (255, 255, 255) if scene_name != "Rain" else (200, 200, 200)
        )
        screen.blit(hud, (10, 10))

        pygame.display.flip()
        clock.tick(60)
        timer += 1

    pygame.quit()


if __name__ == "__main__":
    main()