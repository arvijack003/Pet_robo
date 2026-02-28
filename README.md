# 🤖 Pet Robot — AI Companion with Expressive Faces

![Pet Robot Banner](assets/hero_banner.png)

> *Building an AI companion that feels alive — one expression at a time.*

---

## 🧠 The Vision

What if your AI assistant had a face? Not just text on a screen, but a living, breathing digital companion that reacts to your voice, responds to your gestures, and expresses genuine emotion through its eyes?

**Pet Robot** is an exploration of that idea — a real-time AI companion built from the ground up with:

- **Expressive facial animation** that conveys 11 distinct emotional states
- **Voice and gesture recognition** for natural, hands-free interaction
- **Autonomous personality** powered by LLM-driven decision making
- **Dynamic environments** that set the mood with animated backgrounds

This project demonstrates what's possible when AI moves beyond text and into the realm of **embodied interaction** — where machines don't just think, they *feel*.

---

## ✨ Five Distinct Face Styles

All five faces rendered in their neutral state:

![All Faces — Neutral](assets/all_faces_neutral.png)
*Left to right: Cat · Samurai · Anime · Cyberpunk · Mech*

| Style | Aesthetic | Personality |
|---|---|---|
| **Cat** | Organic, rounded eyes with slit pupils | Warm, approachable, gentle |
| **Samurai** | Sharp katana-blade eyes with neon multicolor glow | Fierce, focused, cyberpunk-warrior |
| **Anime** | Large sparkly kawaii eyes with blush marks | Playful, adorable, expressive |
| **Cyberpunk** | Hexagonal neon frames with holographic iris | Futuristic, analytical, electric |
| **Mech** | Diamond-cut eyes with aperture iris and targeting reticle | Tactical, precise, military-grade |

Each face is built as an independent module that shares the same animation engine, meaning all 11 emotional states, idle animations, and thought bubbles work seamlessly across every style.

---

## 🎭 Emotional Expression

### Samurai Face — Emotions

![Samurai Emotions](assets/robo_emotions.png)
*Neutral · Happy · Angry · Surprised · Playful · Sleepy · Scared*

### Cat Face — Emotions

![Cat Emotions](assets/cat_emotions.png)
*Neutral · Happy · Angry · Surprised · Playful · Sleepy · Scared*

### Anime Face — Emotions

![Anime Emotions](assets/anime_emotions.png)
*Neutral · Happy · Angry · Surprised · Playful · Sleepy · Scared*

### Cyberpunk Face — Emotions

![Cyberpunk Emotions](assets/cyber_emotions.png)
*Neutral · Happy · Angry · Surprised · Playful · Sleepy · Scared*

### Mech Face — Emotions

![Mech Emotions](assets/mech_emotions.png)
*Neutral · Happy · Angry · Surprised · Playful · Sleepy · Scared*

The companion doesn't just sit there — it *reacts*. Every input triggers a contextually appropriate emotion:

| State | Trigger | Visual Response |
|---|---|---|
| 😐 Neutral | Default resting state | Calm eyes, gentle breathing animation |
| 😊 Happy | Positive interaction, compliments | Eye sparkles, neon burst effects, warm glow |
| 😠 Angry | Frustration, repeated interruptions | Narrow slit eyes, ink slash marks, steep tilt |
| 😲 Surprised | Unexpected input, loud clap | Wide oval eyes, open mouth |
| 😴 Sleepy | Extended idle time | Drooping narrow slits, ZZZ particles |
| 🤔 Curious | Questions, new topics | Head tilt, floating question mark |
| 😵 Dizzy | Overwhelmed, rapid inputs | Spiral eyes, wobbling motion |
| 😨 Scared | Error states, unusual events | Shaking wide eyes, sweat drops |
| 😜 Playful | Games, fun interactions | Bouncing energy orbs, tail-flick trails |
| 🤯 Confused | Ambiguous commands | Asymmetric eye tilt, spiral pupils |
| ⚠️ System Fail | Critical errors | Glitch artifacts, broken visuals, "ERR" text |

---

## 🎨 Face Close-ups

### Samurai — Happy vs Angry

| Happy | Angry |
|---|---|
| ![](assets/robo_happy.png) | ![](assets/robo_angry.png) |

### Cat — Happy vs Surprised

| Happy | Surprised |
|---|---|
| ![](assets/cat_happy.png) | ![](assets/cat_surprised.png) |

### Anime — Playful vs Scared

| Playful | Scared |
|---|---|
| ![](assets/anime_playful.png) | ![](assets/anime_scared.png) |

---

## 🏗️ Architecture

The system is built with a clean modular architecture:

```
Pet_robo/
├── facial_features/             # Face rendering engine
│   ├── base_face.py             # CatEyes — base class for all faces
│   ├── robo_face.py             # Samurai blade neon face
│   ├── anime_face.py            # Kawaii anime face
│   ├── cyberpunk_face.py        # Neon hexagonal face
│   └── mech_face.py             # Military HUD face
├── scenes/                      # Ambient background animations
│   ├── rain_scene.py            # Rainy city night
│   ├── cherry_blossom_scene.py  # Sakura petal drift
│   ├── beach_scene.py           # Sunny ocean waves
│   └── scene_manager.py         # Auto-cycling scene controller
├── main_pet.py                  # Main application loop
├── robot_face.py                # Face + scene re-exports & demo
├── pet_brain.py                 # LLM-powered personality engine
├── gesture_detector.py          # Hand gesture recognition
├── config.py                    # Centralized configuration
└── pet_config.yaml              # User-editable settings
```

### Key Design Principles

- **Modularity** — Each face style and background scene is a self-contained module. Adding a new face is as simple as creating one Python file.
- **Shared API** — All face styles inherit from a common base class, ensuring consistent behavior across emotion states, idle animations, and thought bubbles.
- **Config-driven** — Switch face styles, colors, and behavior without touching code. Just edit `pet_config.yaml`.
- **Real-time rendering** — 60 FPS animation loop with smooth parameter interpolation for organic-feeling transitions between states.

---

## 🎯 What This Project Demonstrates

### The Power of AI in Companion Robotics

AI isn't just about answering questions — it's about creating **presence**. This project explores several frontiers:

1. **Emotional Intelligence** — An AI that understands context and responds with appropriate facial expressions creates a fundamentally different interaction model than text alone.

2. **Multimodal Input** — Combining voice recognition, gesture detection, and environmental awareness to create natural, intuitive interactions without a keyboard.

3. **Autonomous Behavior** — The LLM-powered brain doesn't just react — it initiates conversation, suggests activities, and develops preferences over time.

4. **Embodied AI** — By giving AI a visible, animated face, we bridge the gap between abstract intelligence and tangible companionship.

### Why It Matters

The future of AI isn't just smarter models — it's **better interfaces**. A companion that can look happy when you come home, concerned when you seem stressed, and playful when you need a break creates an emotional connection that pure text never can.

This project is a step toward that future — demonstrating that with modern AI capabilities, we can build companions that don't just understand language, but understand *us*.

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- pygame 2.x

### Installation

```bash
# Clone the repository
git clone https://github.com/your-username/Pet_robo.git
cd Pet_robo

# Install dependencies
pip install -r req.txt
```

### Run the Demo

```bash
python robot_face.py
```

| Key | Action |
|---|---|
| **F** | Cycle face styles (Cat → Samurai → Anime → Cyber → Mech) |
| **SPACE** | Cycle through emotion states |
| **Mouse** | Eye tracking — eyes follow your cursor |
| **T** | Trigger random thought bubble |
| **N** | Switch background scene |
| **B** | Toggle background on/off |
| **D/Z/R/K/W** | Idle animations (drool/zzz/tear/sparkle/wander) |

### Configuration

Edit `pet_config.yaml` to customize:

```yaml
display:
  face_style: "robo"   # Options: "cat", "robo", "anime", "cyber", "mech"
  width: 960
  height: 480

colors:
  eye_color: [0, 255, 200]     # Neon teal
  iris_color: [80, 0, 120]     # Deep purple
```

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Rendering | Pygame — hardware-accelerated 2D graphics |
| AI Brain | LLM API integration for autonomous personality |
| Voice | SoundDevice + speech-to-text pipeline |
| Gestures | MediaPipe hand tracking via OpenCV |
| Config | YAML-based with hot-reload support |

---

## 🔮 Future Roadmap

- [ ] **Face tracking** — eye contact with the user via webcam
- [ ] **Memory system** — remember past conversations and preferences
- [ ] **Hardware deployment** — Raspberry Pi with a small display for physical embodiment
- [ ] **Voice synthesis** — text-to-speech for spoken responses
- [ ] **Emotion learning** — adapt emotional responses based on user interaction patterns

---

## 📄 License

MIT License — See [LICENSE](LICENSE) for details.

---

<p align="center">
<em>Built with passion for AI companionship.</em>
</p>
