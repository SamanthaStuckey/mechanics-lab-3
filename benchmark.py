import time

from physics import MODES
from scenes import THIN_WALL_X, crowd_scene, tunnel_scene

TICKS = 600


def run(make_scene, mode):
    world = make_scene()
    fast_steps = 0
    start = time.perf_counter()
    for _ in range(TICKS):
        fast_steps += world.tick(mode)
    ms_per_tick = (time.perf_counter() - start) * 1000 / TICKS
    state = [(body.x, body.y, body.vx, body.vy) for body in world.slow + world.fast]
    return world, ms_per_tick, fast_steps / TICKS, state


for make_scene in (tunnel_scene, crowd_scene):
    for mode in MODES:
        world, ms, steps, first = run(make_scene, mode)
        second = run(make_scene, mode)[3]
        line = f"{make_scene.__name__:13} {mode:22} {ms:7.3f} ms/tick   240 Hz steps/tick: {steps:.0f}"
        line += f"   same result: {first == second}"
        if make_scene is tunnel_scene:
            line += f"   behind wall: {world.fast[0].x > THIN_WALL_X}"
        print(line)
