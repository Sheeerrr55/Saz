"""Dayanışma Sazı - sosyalist temalı, sesli saz ritim oyunu."""
import array
import math
import random
import sys
import pygame

RATE = 44100
W, H = 960, 640
HIT_Y = 520
SPEED = 310
BEAT = 0.52
LANES = [
    (pygame.K_a, "A", 330, (238, 75, 65)),
    (pygame.K_s, "S", 480, (242, 190, 75)),
    (pygame.K_d, "D", 630, (90, 180, 125)),
]
FRETS = [
    [196.0, 220.0, 246.9, 261.6],
    [293.7, 329.6, 349.2, 392.0],
    [392.0, 440.0, 493.9, 523.3],
]


def pluck(freq, duration=0.75):
    """Karplus-Strong ile kısa, sazı andıran telli çalgı sesi üret."""
    size = max(2, int(RATE / freq))
    ring = [random.uniform(-1, 1) for _ in range(size)]
    samples = array.array("h")
    for i in range(int(RATE * duration)):
        j = i % size
        envelope = math.exp(-i / (RATE * 0.48))
        samples.append(int(max(-1, min(1, ring[j] * envelope)) * 10500))
        ring[j] = 0.497 * (ring[j] + ring[(j + 1) % size])
    return pygame.mixer.Sound(buffer=samples.tobytes())


def drum(kind="low", duration=0.16):
    samples = array.array("h")
    total = int(RATE * duration)
    for i in range(total):
        t = i / RATE
        env = math.exp(-t * (23 if kind == "low" else 38))
        if kind == "low":
            v = math.sin(2 * math.pi * (90 - 48 * t / duration) * t) * env
        else:
            v = random.uniform(-1, 1) * env * 0.55
        samples.append(int(v * 5500))
    return pygame.mixer.Sound(buffer=samples.tobytes())


def make_song(count=56):
    notes, t, lane = [], 2.8, 1
    for _ in range(count):
        lane = max(0, min(2, lane + random.choice([-1, 0, 1])))
        notes.append({"t": t, "lane": lane, "fret": random.randrange(4)})
        t += BEAT * random.choice([1, 1, 1, 2])
    return notes


def main():
    pygame.mixer.pre_init(RATE, -16, 1, 512, allowedchanges=0)
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Dayanışma Sazı")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("segoeui", 27, bold=True)
    small = pygame.font.SysFont("segoeui", 19)
    title_font = pygame.font.SysFont("segoeui", 54, bold=True)
    sounds = [[pluck(f) for f in lane] for lane in FRETS]
    bass, tap = drum("low"), drum("tap")
    if "--test" in sys.argv:
        sounds[0][0].play()
        pygame.time.delay(120)
        pygame.quit()
        return

    notes = []
    active = False
    start_ms = 0
    score = combo = best_combo = hits = 0
    last_beat = -1
    feedback = "Birlikte çal, ritmi yakala!"
    feedback_until = 0
    finished = False

    def draw_text(msg, fnt, color, pos, center=True):
        img = fnt.render(msg, True, color)
        rect = img.get_rect(center=pos) if center else img.get_rect(topleft=pos)
        screen.blit(img, rect)

    def start_game():
        nonlocal notes, active, start_ms, score, combo, best_combo, hits, last_beat, finished, feedback
        notes = make_song()
        active = True
        finished = False
        start_ms = pygame.time.get_ticks()
        score = combo = best_combo = hits = 0
        last_beat = -1
        feedback = "Haydi!"
    
    running = True
    while running:
        now_ms = pygame.time.get_ticks()
        now = (now_ms - start_ms) / 1000 if active else 0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE and not active:
                    start_game()
                elif active:
                    for lane_i, (key, _, _, _) in enumerate(LANES):
                        if event.key == key:
                            target = next((n for n in notes if n["lane"] == lane_i and abs(n["t"] - now) <= 0.20), None)
                            if target:
                                notes.remove(target)
                                sounds[lane_i][target["fret"]].play()
                                combo += 1
                                hits += 1
                                best_combo = max(best_combo, combo)
                                score += 100 + combo * 5
                                feedback = "Harika! +puan"
                            else:
                                combo = 0
                                feedback = "Ritmi yakala!"
                            feedback_until = now_ms + 650

        if active:
            beat_no = int(now / BEAT)
            if beat_no != last_beat:
                if beat_no >= 0:
                    (bass if beat_no % 2 == 0 else tap).play()
                last_beat = beat_no
            missed = [n for n in notes if now - n["t"] > 0.20]
            if missed:
                combo = 0
                notes = [n for n in notes if n not in missed]
            if not notes:
                active = False
                finished = True

        # Koyu gece, kızıl ufuk ve dayanışma afişi
        screen.fill((22, 22, 27))
        pygame.draw.circle(screen, (135, 42, 39), (480, 220), 185)
        pygame.draw.rect(screen, (105, 29, 32), (0, 0, W, 92))
        pygame.draw.rect(screen, (170, 43, 42), (0, 88, W, 5))
        draw_text("DAYANIŞMA SAZI", title_font, (255, 232, 205), (W // 2, 43))
        draw_text("EMEK  •  EZGİ  •  DAYANIŞMA", small, (255, 205, 165), (W // 2, 118))

        # Uzak fabrika silüeti
        for x, height in [(35, 85), (130, 115), (790, 100), (875, 135)]:
            pygame.draw.rect(screen, (37, 35, 39), (x, 400 - height, 75, height))
            for wx in range(x + 12, x + 65, 22):
                for wy in range(415 - height, 395, 25):
                    pygame.draw.rect(screen, (188, 113, 65), (wx, wy, 8, 10))

        # Saz sapı / üç tel
        pygame.draw.rect(screen, (102, 65, 42), (270, 150, 420, 430), border_radius=24)
        pygame.draw.rect(screen, (151, 99, 57), (285, 160, 390, 405), border_radius=18)
        for y in range(205, 510, 62):
            pygame.draw.line(screen, (220, 184, 133), (285, y), (675, y), 3)
        for key, label, x, color in LANES:
            pygame.draw.line(screen, (245, 220, 190), (x, 160), (x, 570), 2)
            pressed = pygame.key.get_pressed()[key]
            pygame.draw.circle(screen, color, (x, HIT_Y), 34, 0 if pressed else 4)
            draw_text(label, font, (255, 255, 255), (x, HIT_Y + 57))

        if active:
            for note in notes:
                y = HIT_Y - (note["t"] - now) * SPEED
                if 125 < y < 585:
                    x = LANES[note["lane"]][2]
                    color = LANES[note["lane"]][3]
                    pygame.draw.circle(screen, (255, 235, 210), (x, int(y)), 25, 3)
                    pygame.draw.circle(screen, color, (x, int(y)), 17)
            draw_text(f"PUAN {score}     SERİ {combo}", font, (255, 240, 215), (W // 2, 155))
            if now_ms < feedback_until:
                draw_text(feedback, small, (255, 220, 130), (W // 2, 595))
        else:
            shade = pygame.Surface((W, H), pygame.SRCALPHA)
            shade.fill((10, 8, 12, 155))
            screen.blit(shade, (0, 0))
            if finished:
                draw_text("EZGİ TAMAMLANDI!", title_font, (255, 218, 180), (W // 2, 260))
                draw_text(f"Puan: {score}     En uzun seri: {best_combo}", font, (255, 245, 225), (W // 2, 325))
                draw_text("Yeniden çalmak için BOŞLUK", font, (255, 210, 150), (W // 2, 390))
            else:
                draw_text("Sazın telinde dayanışma!", title_font, (255, 225, 200), (W // 2, 250))
                draw_text("Notalar alt çizgiye gelince A, S veya D'ye bas.", font, (255, 240, 220), (W // 2, 325))
                draw_text("Başlamak için BOŞLUK", font, (255, 200, 130), (W // 2, 385))
                draw_text("ESC: Çıkış     A / S / D: Saz telleri", small, (220, 210, 200), (W // 2, 435))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
