import math

GRAVITY = 980.0
RESTITUTION = 0.5
REST_SPEED = 60.0
SOLVER_ITERATIONS = 12
MAX_CCD_HITS = 32

DT_SLOW = 1 / 60
FAST_SUBSTEPS = 4
DT_FAST = DT_SLOW / FAST_SUBSTEPS

DISCRETE = "discrete 60 Hz"
CCD = "CCD 60 Hz"
MULTIRATE = "multi-rate 60/240 Hz"
MODES = [DISCRETE, CCD, MULTIRATE]


class Body:
    def __init__(self, x, y, w, h, vx=0.0, vy=0.0, static=False):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.vx = vx
        self.vy = vy
        self.inv_mass = 0.0 if static else 1.0 / (w * h)

    @property
    def right(self):
        return self.x + self.w

    @property
    def bottom(self):
        return self.y + self.h

    @property
    def center_x(self):
        return self.x + self.w / 2

    @property
    def center_y(self):
        return self.y + self.h / 2


def sign(value):
    return 1 if value > 0 else -1


def axis_times(pos, size, speed, other_pos, other_size):
    if speed > 0:
        return (other_pos - (pos + size)) / speed, (other_pos + other_size - pos) / speed
    if speed < 0:
        return (other_pos + other_size - pos) / speed, (other_pos - (pos + size)) / speed
    if pos + size > other_pos and pos < other_pos + other_size:
        return -math.inf, math.inf
    return math.inf, -math.inf


def sweep(a, b, time_left):
    vx = a.vx - b.vx
    vy = a.vy - b.vy
    tx_entry, tx_exit = axis_times(a.x, a.w, vx, b.x, b.w)
    ty_entry, ty_exit = axis_times(a.y, a.h, vy, b.y, b.h)
    entry = max(tx_entry, ty_entry)
    exit_time = min(tx_exit, ty_exit)
    if entry >= exit_time or entry < 0 or entry > time_left:
        return None
    if tx_entry > ty_entry:
        return entry, -sign(vx), 0
    return entry, 0, -sign(vy)


class World:
    def __init__(self):
        self.static = []
        self.slow = []
        self.fast = []

    def contact_pairs(self, bodies, obstacles):
        pairs = []
        for i, body in enumerate(bodies):
            pairs.extend((body, other) for other in obstacles)
            pairs.extend((body, other) for other in bodies[i + 1:])
        return pairs

    def tick(self, mode):
        moving = self.slow + self.fast
        slow_pairs = self.contact_pairs(self.slow, self.static)
        fast_pairs = self.contact_pairs(self.fast, self.static + self.slow)

        for body in self.slow:
            body.vy += GRAVITY * DT_SLOW

        if mode == MULTIRATE:
            for substep in range(FAST_SUBSTEPS):
                for body in self.fast:
                    body.vy += GRAVITY * DT_FAST
                self.advance(moving, DT_FAST)
                pairs = slow_pairs + fast_pairs if substep == FAST_SUBSTEPS - 1 else fast_pairs
                self.solve_contacts(pairs)
            return FAST_SUBSTEPS

        for body in self.fast:
            body.vy += GRAVITY * DT_SLOW
        if mode == CCD:
            self.move_with_ccd(moving, fast_pairs, slow_pairs + fast_pairs, DT_SLOW)
        else:
            self.advance(moving, DT_SLOW)
        self.solve_contacts(slow_pairs + fast_pairs)
        return 0

    def advance(self, bodies, dt):
        for body in bodies:
            body.x += body.vx * dt
            body.y += body.vy * dt

    def solve_contacts(self, pairs):
        for _ in range(SOLVER_ITERATIONS):
            corrected = False
            for a, b in pairs:
                if self.resolve(a, b):
                    corrected = True
            if not corrected:
                break

    def move_with_ccd(self, bodies, pairs, all_pairs, time_left):
        for _ in range(MAX_CCD_HITS):
            hit = self.first_hit(pairs, time_left)
            if hit is None:
                self.advance(bodies, time_left)
                return
            hit_time, nx, ny, a, b = hit
            self.advance(bodies, hit_time)
            self.bounce(a, b, nx, ny)
            time_left -= hit_time

        if time_left > 0:
            dt = time_left / FAST_SUBSTEPS
            for _ in range(FAST_SUBSTEPS):
                self.advance(bodies, dt)
                self.solve_contacts(all_pairs)

    def first_hit(self, pairs, time_left):
        best = None
        for a, b in pairs:
            hit = sweep(a, b, time_left)
            if hit is not None and (best is None or hit[0] < best[0]):
                best = (*hit, a, b)
        return best

    def resolve(self, a, b):
        a_right = a.right
        b_right = b.right
        if a_right <= b.x or b_right <= a.x:
            return False
        a_bottom = a.bottom
        b_bottom = b.bottom
        if a_bottom <= b.y or b_bottom <= a.y:
            return False
        overlap_x = min(a_right, b_right) - max(a.x, b.x)
        overlap_y = min(a_bottom, b_bottom) - max(a.y, b.y)
        if overlap_x <= 1e-9 or overlap_y <= 1e-9:
            return False
        if overlap_x < overlap_y:
            nx = 1 if a.center_x > b.center_x else -1
            ny = 0
            depth = overlap_x
        else:
            nx = 0
            ny = 1 if a.center_y > b.center_y else -1
            depth = overlap_y
        total_inv_mass = a.inv_mass + b.inv_mass
        a.x += nx * depth * a.inv_mass / total_inv_mass
        a.y += ny * depth * a.inv_mass / total_inv_mass
        b.x -= nx * depth * b.inv_mass / total_inv_mass
        b.y -= ny * depth * b.inv_mass / total_inv_mass
        self.bounce(a, b, nx, ny)
        return True

    def bounce(self, a, b, nx, ny):
        normal_speed = (a.vx - b.vx) * nx + (a.vy - b.vy) * ny
        if normal_speed >= 0:
            return
        restitution = RESTITUTION if -normal_speed > REST_SPEED else 0.0
        impulse = -(1 + restitution) * normal_speed / (a.inv_mass + b.inv_mass)
        a.vx += impulse * nx * a.inv_mass
        a.vy += impulse * ny * a.inv_mass
        b.vx -= impulse * nx * b.inv_mass
        b.vy -= impulse * ny * b.inv_mass
