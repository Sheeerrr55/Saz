"""KIZIL ARENA 3D - first-person survival shooter."""
import sys

from ursina import (
    Ursina, Entity, Text, color, Vec3, camera, window, mouse,
    held_keys, time, raycast, destroy, Sky, application
)
from ursina.prefabs.first_person_controller import FirstPersonController


if "--test" in sys.argv:
    # Build smoke test: verify the 3D engine and game module can load.
    print("Kizil Arena 3D import OK")
    raise SystemExit(0)


app = Ursina()
window.title = "KIZIL ARENA 3D"
window.color = color.rgb(12, 13, 20)
window.exit_button.visible = False
window.fps_counter.enabled = True

Sky(color=color.rgb(35, 40, 58))

ground = Entity(
    model="plane", scale=100, texture="white_cube",
    texture_scale=(50, 50), color=color.rgb(48, 54, 61),
    collider="box"
)

# Arena walls and cover blocks
for pos, scale in [
    ((0, 2, 24), (50, 4, 1)), ((0, 2, -24), (50, 4, 1)),
    ((24, 2, 0), (1, 4, 50)), ((-24, 2, 0), (1, 4, 50)),
]:
    Entity(model="cube", position=pos, scale=scale,
           color=color.rgb(105, 43, 48), collider="box")

for x, z, sx, sz in [
    (-12, -9, 4, 3), (11, -12, 3, 5), (-9, 12, 5, 3),
    (13, 10, 4, 4), (0, 4, 3, 3), (0, -15, 6, 2),
]:
    Entity(model="cube", position=(x, 1, z), scale=(sx, 2, sz),
           color=color.rgb(75, 79, 88), collider="box")

player = FirstPersonController(position=(0, 2, 0), speed=7, jump_height=1.7)
player.cursor.visible = False
player.gravity = 0.8
camera.fov = 95

# Simple visible weapon model
gun = Entity(parent=camera, model="cube", position=(0.48, -0.38, 0.8),
             rotation=(0, 0, 0), scale=(0.18, 0.18, 0.75),
             color=color.rgb(45, 48, 55))
barrel = Entity(parent=gun, model="cube", position=(0, 0.05, 0.52),
                scale=(0.55, 0.55, 0.5), color=color.rgb(150, 60, 48))

hud = Text(text="", position=(-0.86, 0.46), scale=1.3, color=color.white)
message = Text(text="KIZIL ARENA  |  WASD hareket  •  SPACE zıpla  •  SOL TIK ateş",
               origin=(0, 0), position=(0, 0.45), scale=1.0, color=color.rgb(255, 210, 175))
crosshair = Text(text="+", origin=(0, 0), scale=1.6, color=color.rgb(255, 225, 190))
health = 100
score = 0
wave = 1
spawned = 0
next_spawn = 1.0
fire_wait = 0.0
hurt_wait = 0.0
game_over = False
enemies = []


class Enemy(Entity):
    def __init__(self, position):
        super().__init__(
            model="cube", position=position, scale=(1.0, 1.7, 1.0),
            color=color.rgb(170, 48, 52), collider="box"
        )
        self.hp = 2 + wave // 3
        self.speed = 2.0 + min(wave * 0.12, 2.0)
        self.attack_wait = 0.0
        self.head = Entity(parent=self, model="sphere", y=0.68,
                           scale=0.58, color=color.rgb(215, 110, 88))

    def update(self):
        global health, hurt_wait
        if game_over:
            return
        self.attack_wait -= time.dt
        direction = Vec3(player.x - self.x, 0, player.z - self.z)
        distance = direction.length()
        if distance > 1.5:
            self.position += direction.normalized() * self.speed * time.dt
            self.look_at(Vec3(player.x, self.y, player.z))
        elif self.attack_wait <= 0 and hurt_wait <= 0:
            health -= 8
            hurt_wait = 0.65
            self.attack_wait = 1.0


def spawn_enemy():
    # Spawn around the arena edge, away from the player.
    import random
    angle = random.random() * 6.283
    radius = random.uniform(16, 21)
    x = max(-21, min(21, player.x + __import__("math").cos(angle) * radius))
    z = max(-21, min(21, player.z + __import__("math").sin(angle) * radius))
    enemies.append(Enemy(position=(x, 0.9, z)))


def shoot():
    global score
    hit = raycast(camera.world_position, camera.forward, distance=55,
                  ignore=[player, gun, barrel])
    if hit.hit and hit.entity in enemies:
        target = hit.entity
        target.hp -= 1
        target.color = color.rgb(255, 175, 90)
        if target.hp <= 0:
            enemies.remove(target)
            destroy(target)
            score += 100
        else:
            target.color = color.rgb(170, 48, 52)


def update():
    global health, wave, spawned, next_spawn, fire_wait, hurt_wait, game_over
    if game_over:
        if held_keys["r"]:
            application.restart()
        return

    fire_wait -= time.dt
    hurt_wait -= time.dt
    next_spawn -= time.dt

    if mouse.left and fire_wait <= 0:
        shoot()
        fire_wait = 0.22

    if spawned < wave * 5 and next_spawn <= 0:
        spawn_enemy()
        spawned += 1
        next_spawn = max(0.45, 1.5 - wave * 0.04)

    if spawned >= wave * 5 and not enemies:
        wave += 1
        spawned = 0
        next_spawn = 2.0

    hud.text = f"CAN: {max(0, health)}   PUAN: {score}   DALGA: {wave}   DÜŞMAN: {len(enemies)}"
    if health <= 0:
        game_over = True
        message.text = f"OYUN BİTTİ!  PUAN: {score}   |   Yeniden başlat: R"
        message.scale = 1.5
        mouse.locked = False


app.run()
