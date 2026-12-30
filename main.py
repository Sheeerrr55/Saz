"""Saz Ritim: notalar çizgiye gelince A, S, D tuşlarına bas."""
import array
import random
import sys

import pygame

RATE = 44100
W, H, HIT_Y = 600, 700, 600
SPEED = 300      # piksel/saniye
BEAT = 0.5       # saniye
LANES = [(pygame.K_a, "A", 180, (230, 90, 70)),
         (pygame.K_s, "S", 300, (240, 190, 60)),
         (pygame.K_d, "D", 420, (80, 180, 140))]
# Her tel için perdeler (Hz)
FRETS = [[220.0, 246.9, 261.6], [293.7, 329.6, 349.2], [392.0, 440.0, 493.9]]


def pluck(freq, dur=0.9):
    """Karplus-Strong yöntemiyle tel sesi üretir."""
    ring = [random.uniform(-1, 1) for _ in range(int(RATE / freq))]
    out = array.array("h")
    for i in range(int(RATE * dur)):
        j = i % len(ring)
        out.append(int(ring[j] * 9000))
        ring[j] = 0.498 * (ring[j] + ring[(j + 1) % len(ring)])
    return pygame.mixer.Sound(buffer=out.tobytes())


def make_song(count=64):
    notes, t, lane = [], 3.0, 1
    for _ in range(count):
        lane = max(0, min(2, lane + random.choice([-1, 0, 1])))
        notes.append({"t": t, "lane": lane, "fret": random.randrange(3)})
        t += BEAT * random.choice([1, 1, 1, 2])
    return notes


def main():
    pygame.mixer.pre_init(RATE, -16, 1, 512, allowedchanges=0)
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Saz Ritim")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("segoeui", 28)
    sounds = [[pluck(f) for f in lane] for lane in FRETS]
    if "--test" in sys.argv:  # derleme sonrası açılış testi
        make_song()
        pygame.quit()
        return

    def text(msg, y, color=(245, 230, 200)):
        img = font.render(msg, True, color)
        screen.blit(img, img.get_rect(center=(W // 2, y)))

    notes, start, score, combo = [], None, 0, 0
    while True:
        now = (pygame.time.get_ticks() - start) / 1000 if start is not None else 0
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit()
                sys.exit()
            if e.type != pygame.KEYDOWN:
                continue
            if e.key == pygame.K_SPACE and not notes:
                notes, start, score, combo = make_song(), pygame.time.get_ticks(), 0, 0
                continue
            for i, (key, *_) in enumerate(LANES):
                if e.key != key or not notes:
                    continue
                hit = next((n for n in notes if n["lane"] == i and abs(n["t"] - now) < 0.18), None)
                if hit:
                    notes.remove(hit)
                    combo += 1
                    score += 100 + combo * 5
                    sounds[i][hit["fret"]].play()
                else:
                    combo = 0

        missed = [n for n in notes if now - n["t"] >= 0.18]
        if missed:
            combo = 0
            notes = [n for n in notes if n not in missed]

        screen.fill((45, 28, 18))
        pygame.draw.rect(screen, (150, 95, 50), (120, 0, 360, H))  # saz sapı
        for y in range(80, H, 110):                                # perdeler
            pygame.draw.line(screen, (210, 180, 130), (120, y), (480, y), 3)
        for key, label, x, color in LANES:
            pygame.draw.line(screen, (230, 230, 230), (x, 0), (x, H), 2)
            pressed = pygame.key.get_pressed()[key]
            pygame.draw.circle(screen, color, (x, HIT_Y), 30, 0 if pressed else 4)
            screen.blit(font.render(label, True, (255, 255, 255)), (x - 9, HIT_Y + 35))
        for n in notes:
            y = HIT_Y - (n["t"] - now) * SPEED
            if y > -30:
                pygame.draw.circle(screen, LANES[n["lane"]][3], (LANES[n["lane"]][2], int(y)), 24)

        text(f"Puan: {score}   Seri: {combo}", 30)
        if not notes:
            text("Başlamak için BOŞLUK", 300)
            text("Tuşlar: A S D  |  Çıkış: ESC", 345)
        pygame.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()
