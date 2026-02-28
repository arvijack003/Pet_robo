"""
Capture screenshots of each face style in key emotional states.
Saves PNGs to assets/ for use in README.md.
"""
import pygame
import os
import sys

# Must init before importing face classes (they use pygame.font.init)
pygame.init()

from robot_face import CatEyes, RoboEyes, AnimeEyes, CyberpunkEyes, MechEyes
from config import WIDTH, HEIGHT, BG_COLOR

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Screenshot Capture")

FACE_STYLES = [
    ("cat", CatEyes),
    ("robo", RoboEyes),
    ("anime", AnimeEyes),
    ("cyber", CyberpunkEyes),
    ("mech", MechEyes),
]

STATES_TO_CAPTURE = ["NEUTRAL", "HAPPY", "ANGRY", "SURPRISED", "PLAYFUL", "SLEEPY", "SCARED"]


def warm_up(face, state, frames=90):
    """Run the face for N frames so animations settle in."""
    face.set_state(state)
    for _ in range(frames):
        screen.fill(BG_COLOR)
        face.update()


def capture(face, name, state):
    """Capture one screenshot."""
    screen.fill(BG_COLOR)
    face.update()
    path = os.path.join(ASSETS_DIR, f"{name}_{state.lower()}.png")
    pygame.image.save(screen, path)
    print(f"  Saved: {path}")


def capture_all_faces_row():
    """Capture all 5 faces in NEUTRAL state side-by-side in one image."""
    total_w = WIDTH * 5
    row_surf = pygame.Surface((total_w, HEIGHT))

    for i, (name, FaceClass) in enumerate(FACE_STYLES):
        face = FaceClass(screen)
        warm_up(face, "NEUTRAL", 60)
        screen.fill(BG_COLOR)
        face.update()
        row_surf.blit(screen, (i * WIDTH, 0))

    path = os.path.join(ASSETS_DIR, "all_faces_neutral.png")
    pygame.image.save(row_surf, path)
    print(f"  Saved row: {path}")


def capture_emotions_row(FaceClass, name):
    """Capture one face across all states in one horizontal strip."""
    states = STATES_TO_CAPTURE
    total_w = WIDTH * len(states)
    row_surf = pygame.Surface((total_w, HEIGHT))

    face = FaceClass(screen)
    for i, state in enumerate(states):
        warm_up(face, state, 90)
        screen.fill(BG_COLOR)
        face.update()
        row_surf.blit(screen, (i * WIDTH, 0))

    path = os.path.join(ASSETS_DIR, f"{name}_emotions.png")
    pygame.image.save(row_surf, path)
    print(f"  Saved emotions: {path}")


print("=== Capturing individual face + state screenshots ===")
for name, FaceClass in FACE_STYLES:
    print(f"\n[{name.upper()}]")
    face = FaceClass(screen)
    for state in STATES_TO_CAPTURE:
        warm_up(face, state, 90)
        capture(face, name, state)

print("\n=== Capturing all-faces neutral row ===")
capture_all_faces_row()

print("\n=== Capturing emotion strips ===")
for name, FaceClass in FACE_STYLES:
    print(f"\n[{name.upper()}]")
    capture_emotions_row(FaceClass, name)

pygame.quit()
print("\nDone! All screenshots saved to assets/")
