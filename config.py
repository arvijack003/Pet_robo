"""
Centralized config loader for Pet Robot.
Reads pet_config.yaml and exposes values as module-level constants.

Usage:
    from config import DISPLAY, COLORS, IDLE, INPUT
    # or individual values:
    from config import WIDTH, HEIGHT, EYE_COLOR, BG_COLOR
"""

import os
import yaml

_CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pet_config.yaml")

def _load():
    with open(_CONFIG_PATH, "r") as f:
        return yaml.safe_load(f)

_cfg = _load()

# --- Display ---
DISPLAY = _cfg["display"]
WIDTH = DISPLAY["width"]
HEIGHT = DISPLAY["height"]
FPS = DISPLAY["fps"]
BG_COLOR = tuple(DISPLAY["bg_color"])
FACE_STYLE = DISPLAY.get("face_style", "cat")

# --- Colors ---
COLORS = _cfg["colors"]
EYE_COLOR = tuple(COLORS["eye_color"])
PUPIL_COLOR = tuple(COLORS["pupil_color"])
IRIS_COLOR = tuple(COLORS["iris_color"])
HIGHLIGHT_COLOR = tuple(COLORS["highlight_color"])

# --- Idle ---
IDLE = _cfg["idle"]
IDLE_THRESHOLD_SEC = IDLE["threshold_sec"]
IDLE_SCENE_CYCLE_SEC = IDLE["scene_cycle_sec"]

# --- Input ---
INPUT = _cfg["input"]
INPUT_COOLDOWN_MS = INPUT["cooldown_ms"]
CLAP_THRESHOLD = INPUT["clap_threshold"]
SILENCE_THRESHOLD = INPUT["silence_threshold"]
VOICE_LISTEN_DURATION = INPUT["voice_listen_duration"]
AUTONOMOUS_CHECK_INTERVAL = INPUT["autonomous_check_interval"]


def reload():
    """Re-read config from disk (for live-tweaking)."""
    global _cfg
    global WIDTH, HEIGHT, FPS, BG_COLOR, FACE_STYLE
    global EYE_COLOR, PUPIL_COLOR, IRIS_COLOR, HIGHLIGHT_COLOR
    global IDLE_THRESHOLD_SEC, IDLE_SCENE_CYCLE_SEC
    global INPUT_COOLDOWN_MS, CLAP_THRESHOLD, SILENCE_THRESHOLD
    global VOICE_LISTEN_DURATION, AUTONOMOUS_CHECK_INTERVAL

    _cfg = _load()

    d = _cfg["display"]
    WIDTH, HEIGHT, FPS = d["width"], d["height"], d["fps"]
    BG_COLOR = tuple(d["bg_color"])
    FACE_STYLE = d.get("face_style", "cat")

    c = _cfg["colors"]
    EYE_COLOR = tuple(c["eye_color"])
    PUPIL_COLOR = tuple(c["pupil_color"])
    IRIS_COLOR = tuple(c["iris_color"])
    HIGHLIGHT_COLOR = tuple(c["highlight_color"])

    i = _cfg["idle"]
    IDLE_THRESHOLD_SEC = i["threshold_sec"]
    IDLE_SCENE_CYCLE_SEC = i["scene_cycle_sec"]

    inp = _cfg["input"]
    INPUT_COOLDOWN_MS = inp["cooldown_ms"]
    CLAP_THRESHOLD = inp["clap_threshold"]
    SILENCE_THRESHOLD = inp["silence_threshold"]
    VOICE_LISTEN_DURATION = inp["voice_listen_duration"]
    AUTONOMOUS_CHECK_INTERVAL = inp["autonomous_check_interval"]
