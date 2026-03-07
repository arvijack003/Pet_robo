"""
Sound Effects — Pet behavior sound player.

Plays short audio clips for pet actions (purrs, meows, etc.)
from the sound_effects/ directory. Uses pygame.mixer or afplay.

Sound mapping is exposed as a callable dict so pet_brain handlers
can trigger sounds via function-calling style: play("PURR").
"""

import os
import threading
import subprocess
import platform

# Sound effect directory
_SFX_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "sound_effects"
)

# Map pet actions to sound filenames (without extension)
# Users can add .wav or .mp3 files to sound_effects/ matching these names
SOUND_MAP = {
    "PURR":       "purr",
    "MEOW":       "meow",
    "HAPPY_MEOW": "happy_meow",
    "HISS":       "hiss",
    "YAWN":       "yawn",
    "MUNCH":      "munch",        # eating treats
    "PLAYFUL":    "playful",      # bouncy sound
    "SAD":        "sad_meow",
    "CONFUSED":   "confused",
    "WAKE":       "wake_up",
    "SLEEP":      "sleep",
    "NUZZLE":     "nuzzle",       # being petted
    "ALERT":      "alert",        # camera trigger / attention
}

# Supported extensions (checked in order)
_EXTENSIONS = [".wav", ".mp3", ".ogg"]


class SoundEffects:
    """Plays pet sound effects from the sound_effects/ directory."""

    def __init__(self, enabled=True, volume=0.7, sfx_dir=None):
        self.enabled = enabled
        self.volume = volume
        self.sfx_dir = sfx_dir or _SFX_DIR
        self._is_mac = platform.system() == "Darwin"
        self._mixer_available = False

        # Try pygame.mixer (best option if pygame is already loaded)
        try:
            import pygame.mixer
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self._mixer_available = True
            print(f"[SFX] Initialized (pygame.mixer, volume={volume})")
        except Exception:
            print(f"[SFX] pygame.mixer unavailable, falling back to system player")

        # Scan available sound files
        self._cache = {}
        self._scan_sounds()

    def _scan_sounds(self):
        """Find which sound files exist on disk."""
        if not os.path.isdir(self.sfx_dir):
            os.makedirs(self.sfx_dir, exist_ok=True)
            print(f"[SFX] Created directory: {self.sfx_dir}")
            print(f"[SFX] Add .wav/.mp3 files named: {', '.join(SOUND_MAP.values())}")
            return

        found = 0
        for action, basename in SOUND_MAP.items():
            for ext in _EXTENSIONS:
                path = os.path.join(self.sfx_dir, basename + ext)
                if os.path.exists(path):
                    self._cache[action] = path
                    found += 1
                    break

        print(f"[SFX] Found {found}/{len(SOUND_MAP)} sound files in {self.sfx_dir}")

    def play(self, action: str):
        """
        Play a sound effect for the given action.

        Args:
            action: Key from SOUND_MAP (e.g. "PURR", "MEOW", "MUNCH")
        """
        if not self.enabled:
            return

        path = self._cache.get(action)
        if not path:
            return  # No sound file for this action — silently skip

        # Play on background thread to avoid blocking
        threading.Thread(
            target=self._play_file, args=(path,), daemon=True
        ).start()

    def _play_file(self, path):
        """Actually play the audio file."""
        try:
            if self._mixer_available:
                import pygame.mixer
                sound = pygame.mixer.Sound(path)
                sound.set_volume(self.volume)
                sound.play()
            elif self._is_mac:
                # macOS: use afplay with volume
                vol = str(self.volume)
                subprocess.run(
                    ["afplay", "-v", vol, path],
                    check=False, capture_output=True
                )
            else:
                # Linux: use aplay
                subprocess.run(
                    ["aplay", "-q", path],
                    check=False, capture_output=True
                )
        except Exception as e:
            print(f"[SFX] Playback error: {e}")

    def set_enabled(self, enabled: bool):
        """Toggle sound effects on/off."""
        self.enabled = enabled
        print(f"[SFX] {'Enabled' if enabled else 'Disabled'}")

    def set_volume(self, volume: float):
        """Set volume (0.0 to 1.0)."""
        self.volume = max(0.0, min(1.0, volume))

    def list_available(self):
        """Return dict of action → file path for available sounds."""
        return dict(self._cache)

    def list_missing(self):
        """Return list of actions that don't have sound files."""
        return [a for a in SOUND_MAP if a not in self._cache]


# --- Action-to-sound mapping for pet_brain handlers ---
# Maps from brain subtypes/actions to SFX actions
SUBTYPE_SOUND_MAP = {
    "FEED":          "MUNCH",
    "PET":           "PURR",
    "PLAY":          "PLAYFUL",
    "WELCOME":       "HAPPY_MEOW",
    "COMPLIMENT":    "PURR",
    "COMMAND":       "MEOW",
    "PERSONAL_PET":  "MEOW",
    "GENERAL_QUERY": "MEOW",
    "COMPLEX_QUERY": "MEOW",
}

# Maps from mood to ambient/reaction SFX
MOOD_SOUND_MAP = {
    "HAPPY":   "HAPPY_MEOW",
    "ANGRY":   "HISS",
    "SLEEPY":  "YAWN",
    "SAD":     "SAD",
    "PLAYFUL": "PLAYFUL",
}


# --- SELF TEST ---
if __name__ == "__main__":
    print("=== SOUND EFFECTS SELF TEST ===\n")

    sfx = SoundEffects(enabled=True)

    print(f"\nAvailable: {sfx.list_available()}")
    print(f"Missing:   {sfx.list_missing()}")

    print("\nExpected sound files in sound_effects/:")
    for action, basename in SOUND_MAP.items():
        status = "✅" if action in sfx._cache else "❌"
        print(f"  {status} {action:15s} → {basename}.wav")

    # Try playing if any exist
    available = sfx.list_available()
    if available:
        first = list(available.keys())[0]
        print(f"\nPlaying: {first}")
        sfx.play(first)
        import time
        time.sleep(2)
    else:
        print("\nNo sound files found. Add .wav files to sound_effects/ to test.")
