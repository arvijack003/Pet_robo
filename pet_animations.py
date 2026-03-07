"""
Pet Animations — Time-based face animation sequencer.

Maps pet actions to multi-step animation sequences using the existing
face system (states, idle anims, thought bubbles).

Usage in main loop:
    animator = PetAnimator()
    animator.play("FEED")           # start animation
    ...
    animator.tick(cat, delta_ms)    # call every frame
"""

import time


# =============================================================================
# ANIMATION SEQUENCES
# =============================================================================
# Each sequence = list of steps: (delay_ms, face_state, idle_anim, thought)
# - delay_ms:   Time offset from animation start
# - face_state: Face state to set (or None to keep current)
# - idle_anim:  Idle animation ('DROOL', 'ZZZ', 'TEAR', 'SPARKLE', 'WANDER', None)
# - thought:    Thought bubble ('STORM', 'SUN', 'MOON', 'FISH', 'MUSIC', None)

SEQUENCES = {
    # --- Actions ---
    "FEED": [
        (0,    "SURPRISED", "DROOL",   "FISH"),
        (600,  "HAPPY",     "DROOL",   None),
        (1500, "HAPPY",     "SPARKLE", None),
        (2500, None,        None,      None),   # reset
    ],

    "PET": [
        (0,    "HAPPY",   "SPARKLE", None),
        (500,  "PLAYFUL", "SPARKLE", None),
        (1500, "HAPPY",   "SPARKLE", None),
        (2500, None,      None,      None),
    ],

    "PLAY": [
        (0,    "PLAYFUL",  "SPARKLE", "MUSIC"),
        (800,  "HAPPY",    "SPARKLE", None),
        (1600, "PLAYFUL",  None,      None),
        (2500, None,       None,      None),
    ],

    "WAKE": [
        (0,    "SLEEPY",    "ZZZ",  None),
        (500,  "SURPRISED", None,   "SUN"),
        (1200, "CURIOUS",   None,   None),
        (2200, None,        None,   None),
    ],

    "SLEEP": [
        (0,    "SLEEPY",  None,  "MOON"),
        (800,  "SLEEPY",  "ZZZ", None),
        (2500, None,      "ZZZ", None),   # keep ZZZ running
    ],

    # --- Query reactions ---
    "WELCOME": [
        (0,    "SURPRISED", None,      "SUN"),
        (600,  "HAPPY",     "SPARKLE", None),
        (2000, None,        None,      None),
    ],

    "COMPLIMENT": [
        (0,    "HAPPY",   "SPARKLE", None),
        (800,  "PLAYFUL", "SPARKLE", None),
        (1800, None,      None,      None),
    ],

    "THINKING": [
        (0,    "CURIOUS",  "WANDER", None),
        (1500, "CURIOUS",  None,     None),
        (2500, None,       None,     None),
    ],

    "CONFUSED": [
        (0,    "CONFUSED", "WANDER", "STORM"),
        (1000, "CONFUSED", None,     None),
        (2000, None,       None,     None),
    ],

    "ANGRY": [
        (0,    "ANGRY",  None, "STORM"),
        (1000, "ANGRY",  None, None),
        (2000, None,     None, None),
    ],

    "SAD": [
        (0,    "SLEEPY", "TEAR", None),
        (1200, "SLEEPY", "TEAR", "MOON"),
        (2500, None,     None,  None),
    ],

    "PEACE": [
        (0,    "HAPPY",   "SPARKLE", "MUSIC"),
        (800,  "PLAYFUL", "SPARKLE", None),
        (2000, None,      None,      None),
    ],

    "ALERT": [
        (0,    "SURPRISED", None, None),
        (400,  "CURIOUS",   None, None),
        (1500, None,        None, None),
    ],
}

# Map from router subtypes / gesture types to animation names
ACTION_ANIM_MAP = {
    # Gestures
    "TREAT":     "FEED",
    "PET":       "PET",
    "PLAY":      "PLAY",
    "PEACE":     "PEACE",
    # Router subtypes
    "FEED":          "FEED",
    "COMMAND":       "ALERT",
    "WELCOME":       "WELCOME",
    "COMPLIMENT":    "COMPLIMENT",
    "PERSONAL_PET":  "THINKING",
    "PERSONAL_USER": "THINKING",
    "GENERAL_QUERY": "THINKING",
    "COMPLEX_QUERY": "THINKING",
    # Special
    "WAKE":     "WAKE",
    "SLEEP":    "SLEEP",
    "CONFUSED": "CONFUSED",
}


class PetAnimator:
    """Plays timed animation sequences on a face object."""

    def __init__(self):
        self._sequence = None       # Current sequence (list of steps)
        self._step_idx = 0          # Current step index
        self._start_time = 0        # When animation started (ms)
        self._active = False
        self._restore_state = None  # Face state before animation

    @property
    def is_playing(self):
        return self._active

    def play(self, action_name, face=None):
        """
        Start playing an animation for the given action.

        Args:
            action_name: Key from SEQUENCES or ACTION_ANIM_MAP
            face: Face object — if provided, saves current state for restore
        """
        # Resolve alias
        anim_key = ACTION_ANIM_MAP.get(action_name, action_name)
        seq = SEQUENCES.get(anim_key)
        if not seq:
            return

        # Save current state for restore
        if face:
            self._restore_state = getattr(face, 'state', 'NEUTRAL')

        self._sequence = seq
        self._step_idx = 0
        self._start_time = _now_ms()
        self._active = True

        # Apply first step immediately
        self._applied_steps = set()

    def stop(self, face=None):
        """Stop current animation and optionally restore face state."""
        self._active = False
        self._sequence = None
        if face and self._restore_state:
            face.set_state(self._restore_state)
            face.set_idle_anim(None)

    def tick(self, face):
        """
        Call every frame. Applies the current animation step to the face.

        Args:
            face: Face object with set_state(), set_idle_anim(), set_thought()
        """
        if not self._active or not self._sequence:
            return

        elapsed = _now_ms() - self._start_time

        # Apply all steps whose delay has passed
        for i, step in enumerate(self._sequence):
            if i in self._applied_steps:
                continue
            delay_ms, state, idle_anim, thought = step
            if elapsed >= delay_ms:
                self._applied_steps.add(i)
                if state is not None:
                    face.set_state(state)
                if idle_anim is not None:
                    face.set_idle_anim(idle_anim)
                elif i > 0:  # Don't clear on first step unless explicit
                    face.set_idle_anim(None)
                if thought is not None:
                    face.set_thought(thought, duration_ms=2000)

        # Check if animation is complete
        last_delay = self._sequence[-1][0]
        if elapsed >= last_delay:
            self._active = False
            # Apply final step cleanup
            last_step = self._sequence[-1]
            _, final_state, final_idle, _ = last_step
            if final_state is None and self._restore_state:
                face.set_state(self._restore_state)
            if final_idle is None:
                face.set_idle_anim(None)


def _now_ms():
    """Current time in milliseconds."""
    return int(time.time() * 1000)


# =============================================================================
# SELF TEST
# =============================================================================
if __name__ == "__main__":
    print("=== PET ANIMATIONS SELF TEST ===\n")

    print(f"Defined {len(SEQUENCES)} animation sequences:")
    for name, seq in SEQUENCES.items():
        total_ms = seq[-1][0]
        steps = len(seq)
        print(f"  {name:15s} → {steps} steps, {total_ms}ms duration")

    print(f"\n{len(ACTION_ANIM_MAP)} action mappings:")
    for action, anim in ACTION_ANIM_MAP.items():
        print(f"  {action:18s} → {anim}")

    # Test sequencer timing
    print("\n--- Timing test (FEED animation) ---")

    class FakeFace:
        state = "NEUTRAL"
        idle_anim = None
        def set_state(self, s):
            print(f"  [face] state → {s}")
            self.state = s
        def set_idle_anim(self, a):
            print(f"  [face] idle  → {a}")
            self.idle_anim = a
        def set_thought(self, t, duration_ms=2000):
            print(f"  [face] thought → {t} ({duration_ms}ms)")

    face = FakeFace()
    animator = PetAnimator()
    animator.play("FEED", face)

    # Simulate frames
    import time as _time
    while animator.is_playing:
        animator.tick(face)
        _time.sleep(0.1)

    print("\n✅ Animation complete!")
    print(f"   Face state: {face.state}")
    print(f"   Idle anim:  {face.idle_anim}")
