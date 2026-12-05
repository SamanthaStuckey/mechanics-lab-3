import time

import pygame

from physics import DT_SLOW, MODES
from scenes import SCREEN_HEIGHT, SCREEN_WIDTH, crowd_scene, tunnel_scene

PANEL_HEIGHT = 80
SCENES = [tunnel_scene, crowd_scene]
SCENE_KEYS = [pygame.K_F1, pygame.K_F2]
MODE_KEYS = [pygame.K_1, pygame.K_2, pygame.K_3]
SCENE_NAMES = ["Тонкая стена", "Коробки"]
MODE_NAMES = ["Обычный 60 Гц", "CCD 60 Гц", "Multi-rate 60/240 Гц"]
NUMPAD_KEYS = [pygame.K_KP1, pygame.K_KP2, pygame.K_KP3]


def draw_scene(screen, world):
    for bodies, color in [(world.static, (110, 118, 130)),
                          (world.slow, (120, 160, 200)),
                          (world.fast, (230, 120, 90))]:
        for body in bodies:
            rect = pygame.Rect(round(body.x), round(body.y) + PANEL_HEIGHT,
                               round(body.w), round(body.h))
            pygame.draw.rect(screen, color, rect)


def draw_panel(screen, font, scene, mode, paused, info):
    pygame.draw.rect(screen, (18, 24, 34), (0, 0, SCREEN_WIDTH, PANEL_HEIGHT))
    status = f"Сцена: {SCENE_NAMES[scene]}     Режим: {MODE_NAMES[mode]}"
    if paused:
        status += "     ПАУЗА"
    help_text = ("F1: стена    F2: коробки    1: обычный    2: CCD    3: Multi-rate    "
                 "Пробел: пауза    N: шаг на паузе    R: сначала")
    screen.blit(font.render(status, True, (138, 220, 207)), (15, 7))
    screen.blit(font.render(help_text, True, (230, 235, 244)), (15, 30))
    screen.blit(font.render(info, True, (177, 190, 207)), (15, 53))


def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT + PANEL_HEIGHT))
    pygame.display.set_caption("Механика: CCD и Multi-rate")
    font = pygame.font.SysFont(("segoeui", "dejavusans", "arial"), 16)
    clock = pygame.time.Clock()

    scene = 0
    mode = 0
    world = SCENES[scene]()
    paused = False
    remaining_time = 0.0
    running = True

    while running:
        frame_time = min(clock.tick(60) / 1000, 0.25)
        restart = False
        steps_on_pause = 0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break
            if event.type != pygame.KEYDOWN:
                continue
            key = event.key
            if key == pygame.K_ESCAPE:
                running = False
                break
            if key in NUMPAD_KEYS:
                key = MODE_KEYS[NUMPAD_KEYS.index(key)]
            if key in SCENE_KEYS:
                new_scene = SCENE_KEYS.index(key)
                if new_scene != scene:
                    scene = new_scene
                    restart = True
                    steps_on_pause = 0
            elif key in MODE_KEYS:
                new_mode = MODE_KEYS.index(key)
                if new_mode != mode:
                    mode = new_mode
                    restart = True
                    steps_on_pause = 0
            elif key == pygame.K_m:
                mode = (mode + 1) % len(MODES)
                restart = True
                steps_on_pause = 0
            elif key == pygame.K_r:
                restart = True
                steps_on_pause = 0
            elif key == pygame.K_SPACE:
                paused = not paused
                frame_time = 0
                steps_on_pause = 0
            elif key == pygame.K_n and paused:
                steps_on_pause += 1

        if not running:
            break

        if restart:
            world = SCENES[scene]()
            remaining_time = 0
            frame_time = 0

        steps = 0
        fast_steps = 0
        start = time.perf_counter()
        if paused:
            for _ in range(steps_on_pause):
                fast_steps += world.tick(MODES[mode])
                steps += 1
        else:
            remaining_time += frame_time
            while remaining_time >= DT_SLOW:
                fast_steps += world.tick(MODES[mode])
                remaining_time -= DT_SLOW
                steps += 1

        ms_per_frame = 0.0
        ms_per_step = 0.0
        if steps > 0:
            ms_per_frame = (time.perf_counter() - start) * 1000
            ms_per_step = ms_per_frame / steps

        screen.fill((28, 32, 40))
        draw_scene(screen, world)
        info = (f"Физика: {ms_per_frame:.3f} мс/кадр     "
                f"{ms_per_step:.3f} мс/шаг     Коротких шагов за кадр: {fast_steps}")
        draw_panel(screen, font, scene, mode, paused, info)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
