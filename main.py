"""3D SAZ SAHNE - a small 3D saz rhythm game."""
import math
import os
import struct
import sys
import tempfile
import wave

from ursina import (
    Ursina, Entity, Text, Button, color, Vec3, camera, window,
    time, Sky, Audio, application
)

if "--test" in sys.argv:
    print("3D Saz module OK")
    raise SystemExit(0)

app = Ursina()
window.title = "3D SAZ SAHNE"
window.color = color.rgb(13, 15, 25)
window.fps_counter.enabled = True
Sky(color=color.rgb(32, 38, 58))
camera.position = (0, 5.2, -10)
camera.rotation = (18, 0, 0)
camera.fov = 58
window.fullscreen = True

# Stage
Entity(model="plane", scale=(22, 1, 18), position=(0, -1.3, 1),
       color=color.rgb(37, 40, 48))
Entity(model="cube", scale=(22, 5, 0.35), position=(0, 1.2, 9),
       color=color.rgb(78, 28, 38))
for x in (-8, 8):
    Entity(model="cube", position=(x, 2.4, 7.8), scale=(0.35, 7, 0.35),
           color=color.rgb(190, 135, 70))
for x in range(-7, 8, 2):
    Entity(model="cube", position=(x, 4.8, 8), scale=(0.9, 0.12, 0.12),
           color=color.rgb(220, 165, 90))

# Oversized 3D saz: bowl, neck, head and six strings
Entity(model="sphere", position=(0, 0.05, 0.2), scale=(2.4, 0.72, 1.65),
       color=color.rgb(145, 72, 34))
Entity(model="sphere", position=(0, 0.42, 0.2), scale=(1.65, 0.12, 1.1),
       color=color.rgb(194, 125, 65))
Entity(model="cube", position=(0, 0.48, 2.55), scale=(0.48, 0.22, 4.9),
       color=color.rgb(112, 62, 35))
Entity(model="cube", position=(0, 0.53, 5.2), scale=(0.9, 0.28, 0.75),
       color=color.rgb(83, 43, 28))
for i in range(6):
    x = -0.18 + i * 0.072
    Entity(model="cube", position=(x, 0.62, 2.45), scale=(0.025, 0.018, 5.25),
           color=color.rgb(235, 211, 165))
for z in (0.9, 1.35, 1.8, 2.25, 2.7, 3.15, 3.6, 4.05, 4.5):
    Entity(model="cube", position=(0, 0.61, z), scale=(0.51, 0.035, 0.035),
           color=color.rgb(210, 180, 130))

# Generate short plucked-string WAVs locally; no external audio files needed.
sound_dir = os.path.join(tempfile.gettempdir(), "3d_saz_sounds")
os.makedirs(sound_dir, exist_ok=True)
notes = [196.00, 220.00, 246.94, 261.63, 293.66, 329.63, 349.23]
sounds = []
sample_rate = 22050
for idx, freq in enumerate(notes):
    path = os.path.join(sound_dir, f"saz_{idx}.wav")
    count = int(sample_rate * 0.75)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = []
        for n in range(count):
            t = n / sample_rate
            envelope = math.exp(-5.2 * t) * min(1.0, t * 180)
            value = (math.sin(2 * math.pi * freq * t)
                     + 0.42 * math.sin(2 * math.pi * freq * 2 * t)
                     + 0.18 * math.sin(2 * math.pi * freq * 3 * t))
            frames.append(struct.pack("<h", int(10500 * envelope * value)))
        wf.writeframes(b"".join(frames))
    sounds.append(Audio(path, autoplay=False, loop=False))

keys = ["a", "s", "d", "f", "g", "h", "j"]
key_names = ["LA", "SI", "DO", "RE", "MI", "FA", "SOL"]
score = 0
combo = 0
played = 0
last_note = "-"
flash = 0.0
hud = Text("", position=(-0.86, 0.45), scale=1.25, color=color.white)
help_text = Text("AKILLI TAHTA: Aşağıdaki büyük nota düğmelerine dokun!",
                 position=(0, -0.47), origin=(0, 0), scale=1.1,
                 color=color.rgb(255, 215, 160))
title = Text("3D SAZ SAHNE", position=(0, 0.43), origin=(0, 0),
             scale=1.7, color=color.rgb(255, 195, 105))
note_label = Text("Hazır mısın?", position=(0, 0.25), origin=(0, 0),
                  scale=1.4, color=color.white)

# Floating note markers travel along the saz neck as notes are played.
markers = []
for i in range(7):
    marker = Entity(model="sphere", position=(-3 + i, 1.25, 5.9),
                    scale=0.16, color=color.rgb(220, 90 + i * 15, 70))
    markers.append(marker)

def play_note(idx):
    global score, combo, played, last_note, flash
    sounds[idx].stop()
    sounds[idx].play()
    score += 10
    combo += 1
    played += 1
    last_note = key_names[idx]
    flash = 0.18
    markers[idx].scale = 0.34
    markers[idx].y = 1.6

# Large touch-friendly buttons across the bottom of the screen.
button_colors = [
    color.rgb(155, 55, 55), color.rgb(165, 80, 48),
    color.rgb(170, 112, 45), color.rgb(145, 125, 48),
    color.rgb(75, 130, 75), color.rgb(55, 115, 135),
    color.rgb(95, 85, 150)
]
for i, label in enumerate(key_names):
    x = -0.78 + i * 0.26
    b = Button(
        parent=camera.ui, text=label + "\\n" + keys[i].upper(),
        position=(x, -0.34), scale=(0.22, 0.22),
        color=button_colors[i], highlight_color=color.rgb(235, 190, 105),
        pressed_color=color.rgb(245, 220, 160), text_color=color.white,
        on_click=lambda n=i: play_note(n)
    )
    b.text_entity.scale = 1.2

def input(key):
    if key in keys:
        play_note(keys.index(key))
    elif key == "escape":
        application.quit()

