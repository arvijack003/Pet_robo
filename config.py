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

# --- Personality ---
_PERSONALITY = _cfg.get("personality", {})
PERSONALITY_TONE = _PERSONALITY.get("tone", "close_friend")
_TONES = _PERSONALITY.get("tones", {})
PERSONALITY_STYLE = _TONES.get(PERSONALITY_TONE, {}).get(
    "style", "Be helpful and friendly."
)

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

# --- RAG ---
RAG = _cfg.get("rag", {})
RAG_ENABLED = RAG.get("enabled", False)
RAG_EMBEDDING_MODEL = RAG.get("embedding_model", "snowflake-arctic-embed:33m")
RAG_PERSIST_DIR = RAG.get("persist_directory", "./chroma_db")
RAG_PERSONAL_DOCS_DIR = RAG.get("personal_docs_dir", "./personal_docs")
RAG_GENERAL_DOCS_DIR = RAG.get("general_docs_dir", "./general_docs")
RAG_CHUNK_SIZE = RAG.get("chunk_size", 500)
RAG_CHUNK_OVERLAP = RAG.get("chunk_overlap", 50)
RAG_SIMILARITY_THRESHOLD = RAG.get("similarity_threshold", 0.3)
RAG_ROUTER_MODEL = RAG.get("router_model", "qwen2.5:0.5b")

# --- Sound Effects ---
_SFX = _cfg.get("sound_effects", {})
SFX_ENABLED = _SFX.get("enabled", True)
SFX_VOLUME = _SFX.get("volume", 0.7)
SFX_DIRECTORY = _SFX.get("directory", "./sound_effects")

def reload():
    """Re-read config from disk (for live-tweaking)."""
    global _cfg
    global WIDTH, HEIGHT, FPS, BG_COLOR, FACE_STYLE
    global PERSONALITY_TONE, PERSONALITY_STYLE
    global EYE_COLOR, PUPIL_COLOR, IRIS_COLOR, HIGHLIGHT_COLOR
    global IDLE_THRESHOLD_SEC, IDLE_SCENE_CYCLE_SEC
    global INPUT_COOLDOWN_MS, CLAP_THRESHOLD, SILENCE_THRESHOLD
    global VOICE_LISTEN_DURATION, AUTONOMOUS_CHECK_INTERVAL
    global RAG_ENABLED, RAG_EMBEDDING_MODEL, RAG_PERSIST_DIR
    global RAG_PERSONAL_DOCS_DIR, RAG_GENERAL_DOCS_DIR
    global RAG_CHUNK_SIZE, RAG_CHUNK_OVERLAP, RAG_SIMILARITY_THRESHOLD
    global RAG_ROUTER_MODEL
    global SFX_ENABLED, SFX_VOLUME, SFX_DIRECTORY

    _cfg = _load()

    d = _cfg["display"]
    WIDTH, HEIGHT, FPS = d["width"], d["height"], d["fps"]
    BG_COLOR = tuple(d["bg_color"])
    FACE_STYLE = d.get("face_style", "cat")

    p = _cfg.get("personality", {})
    PERSONALITY_TONE = p.get("tone", "close_friend")
    _t = p.get("tones", {})
    PERSONALITY_STYLE = _t.get(PERSONALITY_TONE, {}).get(
        "style", "Be helpful and friendly."
    )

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

    r = _cfg.get("rag", {})
    RAG_ENABLED = r.get("enabled", False)
    RAG_EMBEDDING_MODEL = r.get("embedding_model", "snowflake-arctic-embed:33m")
    RAG_PERSIST_DIR = r.get("persist_directory", "./chroma_db")
    RAG_PERSONAL_DOCS_DIR = r.get("personal_docs_dir", "./personal_docs")
    RAG_GENERAL_DOCS_DIR = r.get("general_docs_dir", "./general_docs")
    RAG_CHUNK_SIZE = r.get("chunk_size", 500)
    RAG_CHUNK_OVERLAP = r.get("chunk_overlap", 50)
    RAG_SIMILARITY_THRESHOLD = r.get("similarity_threshold", 0.3)
    RAG_ROUTER_MODEL = r.get("router_model", "qwen2.5:0.5b")

    sx = _cfg.get("sound_effects", {})
    SFX_ENABLED = sx.get("enabled", True)
    SFX_VOLUME = sx.get("volume", 0.7)
    SFX_DIRECTORY = sx.get("directory", "./sound_effects")
