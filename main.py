"""SAZ ARENA - cartoonish, non-graphic touch-friendly 3D game."""
import sys
from ursina import Ursina, Entity, Text, Button, color, camera, window, time, Sky, application

if "--test" in sys.argv:
    print("Saz Arena module OK")
    raise SystemExit(0)

app = Ursina()
window.title = "SAZ ARENA"
window.color = color.rgb(18, 20, 34)
window.fullscreen = True
window.fps_counter.enabled = True
Sky(color=color.rgb(30, 38, 58))
camera.position = (0, 6.8, -15)
camera.rotation = (18, 0, 0)
camera.fov = 58

Entity(model="plane", scale=(24, 1, 20), position=(0, -1.25, 1), color=color.rgb(54, 59, 69))
Entity(model="cube", scale=(24, 5, .4), position=(0, 1.1, 9), color=color.rgb(85, 28, 42))
for x in (-9, 9):
    Entity(model="cube", position=(x, 2, 7), scale=(.35, 6, .35), color=color.rgb(225, 170, 75))
for x in range(-8, 9, 2):
    Entity(model="cube", position=(x, 4.8, 8), scale=(.8, .12, .12), color=color.rgb(245, 190, 95))

Text("SAZ ARENA", position=(0, .44), origin=(0, 0), scale=2, color=color.rgb(255, 205, 110))
Text("SAZINI KAP, HEDEFLERE DOKUN!", position=(0, .34), origin=(0, 0), scale=1.05, color=color.white)
hud = Text("", position=(-.84, .45), scale=1.15, color=color.white)
message = Text("Bir hedef seç, sonra SAZLA VUR düğmesine bas.", position=(0, .22), origin=(0, 0), scale=1.1, color=color.rgb(255, 230, 170))

saz = Entity(position=(-3.1, 0, -1.5), rotation=(0, 0, -18))
Entity(parent=saz, model="sphere", position=(0, 0, 0), scale=(1.45, .48, 1.05), color=color.rgb(153, 78, 37))
Entity(parent=saz, model="cube", position=(0, .1, 1.5), scale=(.28, .18, 3.2), color=color.rgb(110, 59, 34))
Entity(parent=saz, model="cube", position=(0, .12, 3.15), scale=(.5, .22, .48), color=color.rgb(78, 42, 27))
for i in range(5):
    Entity(parent=saz, model="cube", position=(-.12+i*.06, .2, 1.5), scale=(.012, .012, 3.2), color=color.rgb(245, 220, 165))

targets = []
target_health = [3, 3, 3]
target_names = ["KIRMIZI", "MAVİ", "YEŞİL"]
target_colors = [color.rgb(190, 70, 65), color.rgb(65, 125, 195), color.rgb(65, 155, 95)]
for i, x in enumerate((-4, 0, 4)):
    person = Entity(position=(x, -1.15, 3.1))
    Entity(parent=person, model="sphere", position=(0, 1.95, 0), scale=(.72, .72, .72), color=color.rgb(225, 177, 135))
    Entity(parent=person, model="cube", position=(0, .85, 0), scale=(1.05, 1.35, .55), color=target_colors[i])
    Entity(parent=person, model="cube", position=(-.62, .85, 0), scale=(.22, 1.05, .25), rotation=(0, 0, -18), color=color.rgb(225, 177, 135))
    Entity(parent=person, model="cube", position=(.62, .85, 0), scale=(.22, 1.05, .25), rotation=(0, 0, 18), color=color.rgb(225, 177, 135))
    Entity(parent=person, model="cube", position=(-.28, -.1, 0), scale=(.3, .9, .32), color=color.rgb(45, 48, 60))
    Entity(parent=person, model="cube", position=(.28, -.1, 0), scale=(.3, .9, .32), color=color.rgb(45, 48, 60))
    for ex in (-.19, .19):
        Entity(parent=person, model="sphere", position=(ex, 2.02, -.32), scale=(.08, .08, .05), color=color.black)
    targets.append(person)

selected, score, hits, swing_timer = 0, 0, 0, 0
selection_text = Text("", position=(0, -.03), origin=(0, 0), scale=1.2, color=color.white)
health_text = Text("", position=(0, -.10), origin=(0, 0), scale=1.0, color=color.rgb(255, 215, 150))

def update_labels():
    alive = sum(1 for hp in target_health if hp > 0)
    hud.text = f"PUAN: {score}     VURUŞ: {hits}     KALAN HEDEF: {alive}"
    selection_text.text = f"SEÇİLİ: {target_names[selected]}"
    health_text.text = f"CAN: {max(0, target_health[selected])} / 3"

def choose_target(index):
    global selected
    selected = index
    message.text = (target_names[index] + " hedefi seçildi." if target_health[index] > 0 else "Bu hedef oyun dışı. Başka birini seç!")
    update_labels()

def hit_target():
    global score, hits, swing_timer
    if target_health[selected] <= 0:
        message.text = "Bu hedef artık oyunda değil!"
        return
    target_health[selected] -= 1
    score += 10
    hits += 1
    swing_timer = .32
    targets[selected].rotation_y += 12
    targets[selected].x += .16 if hits % 2 else -.16
    if target_health[selected] <= 0:
        targets[selected].enabled = False
        message.text = target_names[selected] + " hedefi oyun dışı! Güzel vuruş!"
    else:
        message.text = "ŞAAK! Komik çizgi film efekti! Bir vuruş daha."
    update_labels()

def reset_game():
    global score, hits, selected, swing_timer
    score, hits, selected, swing_timer = 0, 0, 0, 0
    for i, person in enumerate(targets):
        target_health[i] = 3
        person.enabled = True
        person.x = (-4, 0, 4)[i]
        person.rotation_y = 0
    message.text = "Yeni tur başladı. Hedef seç!"
    update_labels()

for i, label in enumerate(target_names):
    Button(parent=camera.ui, text=label + "\\nHEDEF", position=(-.52 + i*.52, -.25), scale=(.28, .19),
           color=target_colors[i], highlight_color=color.white, on_click=lambda n=i: choose_target(n))
Button(parent=camera.ui, text="SAZLA VUR!", position=(0, -.43), scale=(.38, .19),
       color=color.rgb(190, 75, 45), highlight_color=color.rgb(255, 190, 90),
       pressed_color=color.rgb(255, 220, 140), on_click=hit_target)
Button(parent=camera.ui, text="YENİDEN BAŞLA", position=(.72, -.43), scale=(.25, .13),
       color=color.rgb(65, 105, 145), on_click=reset_game)

def input(key):
    if key in ("1", "2", "3"):
        choose_target(int(key) - 1)
    elif key in ("space", "enter"):
        hit_target()
    elif key == "escape":
        application.quit()

def update():
    global swing_timer
    if swing_timer > 0:
        swing_timer = max(0, swing_timer - time.dt)
        saz.rotation_z = -18 + 95 * (swing_timer / .32)
    else:
        saz.rotation_z += (-18 - saz.rotation_z) * min(1, time.dt * 9)

update_labels()
app.run()
