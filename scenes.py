import random

from physics import Body, World

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 600
WALL = 60
FLOOR_TOP = SCREEN_HEIGHT - WALL
SEED = 7

PROJECTILE_SIZE = 8
PROJECTILE_SPEED = 2000.0

THIN_WALL_X = 600
THIN_WALL_Y = 200
THIN_WALL_WIDTH = 10
TUNNEL_START_X = 80
TUNNEL_START_Y = 380

BOX_SIZE = 16
PILLAR_SIZE = 2 * BOX_SIZE
COLUMNS = 4
COLUMN_HEIGHT = 8
COLUMN_START_X = 420
COLUMN_GAP = 3 * BOX_SIZE
FALLING_BOXES = 16
PROJECTILES = 5


def add_borders(world):
    world.static.append(Body(0, FLOOR_TOP, SCREEN_WIDTH, WALL, static=True))
    world.static.append(Body(0, 0, WALL, FLOOR_TOP, static=True))
    world.static.append(Body(SCREEN_WIDTH - WALL, 0, WALL, FLOOR_TOP, static=True))


def tunnel_scene():
    world = World()
    add_borders(world)
    world.static.append(Body(THIN_WALL_X, THIN_WALL_Y, THIN_WALL_WIDTH, FLOOR_TOP - THIN_WALL_Y, static=True))
    world.fast.append(Body(TUNNEL_START_X, TUNNEL_START_Y, PROJECTILE_SIZE, PROJECTILE_SIZE,
                           vx=PROJECTILE_SPEED))
    return world


def crowd_scene():
    world = World()
    rng = random.Random(SEED)
    add_borders(world)
    world.static.append(Body(200, 330, PILLAR_SIZE, PILLAR_SIZE, static=True))
    world.static.append(Body(780, 330, PILLAR_SIZE, PILLAR_SIZE, static=True))

    world.static.append(Body(680, 280, PILLAR_SIZE, PILLAR_SIZE, static=True))

    for column in range(COLUMNS):
        x = COLUMN_START_X + column * COLUMN_GAP
        for row in range(COLUMN_HEIGHT):
            world.slow.append(Body(x, FLOOR_TOP - (row + 1) * BOX_SIZE, BOX_SIZE, BOX_SIZE))

    for _ in range(FALLING_BOXES):
        world.slow.append(Body(rng.uniform(100, 850), rng.uniform(80, 250), BOX_SIZE, BOX_SIZE))

    for i in range(PROJECTILES):
        y = FLOOR_TOP - (2 * i + 2) * BOX_SIZE
        world.fast.append(Body(WALL + 20, y, PROJECTILE_SIZE, PROJECTILE_SIZE,
                               vx=PROJECTILE_SPEED))
    return world
