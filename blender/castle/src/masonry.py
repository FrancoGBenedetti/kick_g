"""Muros, torres, arcos y losas de ladrillo, piedra por piedra, con partes caidas."""
import math
import numpy as np
from kit import UP, unit, vec

STONE = (158, 150, 154)
WARM = (170, 156, 146)
COLD = (140, 136, 148)
MOSS = (118, 128, 88)
GAP = (44, 38, 48)        # mortero en sombra que se ve donde falta una piedra
DARK = (20, 16, 24)


def noise(x, seed=0.0):
    """Ondulacion suave y repetible entre -1 y 1."""
    return (math.sin(x * .9 + seed) + math.sin(x * 2.3 + seed * 2.1) * .6 + math.sin(x * 5.1 + seed * 3.7) * .35) / 1.95


def ruined(height, amount=1.0, seed=0.0, breaches=(), merlons=False):
    """Perfil superior de un muro roto. breaches: (centro, ancho, altura que queda)."""
    def top(m):
        h = height + noise(m, seed) * amount
        if merlons and (m + seed) % 1.7 < .95 and noise(m * .7, seed + 5) > -.35:
            h += .85
        for at, wide, left in breaches:
            k = abs(m - at) / (wide / 2)
            if k < 1:
                h = min(h, left + (height - left) * k ** 1.6 + noise(m * 2, seed) * .35)
        return h
    return top


def crater(*holes):
    """Boquetes que atraviesan el muro: (lugar, altura, radio)."""
    def hole(m, y):
        return any(math.hypot(m - a, (y - b) * 1.15) < r * (1 + .28 * noise(math.atan2(y - b, m - a) * 3, a)) for a, b, r in holes)
    return hole


def stone_color(k, y, moss=.25, base=STONE):
    r = k.rng.random()
    near = lambda a: tuple(x * .5 + z * .5 for x, z in zip(a, base))
    c = base if r < .6 else near(WARM if r < .8 else COLD)
    if k.rng.random() < moss * max(0, 1 - y / 1.8):
        c = tuple(a * .55 + b * .45 for a, b in zip(c, MOSS))
    return k.tone(c, 8)


def wall(k, start, along, length, top, depth=.8, course=.45, brick=(.7, 1.15), hole=None, missing=.035, moss=.3, base=STONE,
         sides="fb", y0=0.0, relief=.05):
    """Muro desde start hacia along. Solo se crean las caras que se pueden ver."""
    u = unit(np.array(along, float))
    w = np.cross(u, UP)
    start = np.array(start, float)
    rows = {}

    def kept(m, y):
        return y > y0 and y < top(m) and not (hole and hole(m, y)) and 0 < m < length
    below = [(0, length)]  # lo que quedo en la hilada anterior: nada flota
    y, row = y0, 0
    peak = max(top(length * i / 200) for i in range(201)) + 1
    while y < peak:
        a = -k.rng.uniform(0, brick[1]) if row % 2 else -k.rng.uniform(0, .3)
        here = []
        while a < length:
            b = a + k.rng.uniform(*brick)
            if length - b < .25:
                b = length
            p, q, mid = max(a, 0), min(b, length), y + course / 2
            m = (p + q) / 2
            a = b
            if q - p < .08 or not kept(m, mid + k.rng.uniform(-.12, .12)):
                continue
            if not any(e - s > 0 and min(e, q) - max(s, p) > .2 * (q - p) for s, e in below) and not (hole and hole(m, mid - course)):
                continue
            here.append((p, q))
            c = start + u * m + UP * mid
            hu, hv = u * (q - p) / 2, UP * course / 2
            open_ = [f for f, (dm, dy) in {"l": (-(q - p) / 2 - .3, 0), "r": ((q - p) / 2 + .3, 0), "t": (0, course), "d": (0, -course)}.items()
                     if not kept(m + dm, mid + dy) and not (f == "d" and y <= y0)]
            edge = "t" in open_ or "l" in open_ or "r" in open_
            k.box(c, hu, hv, w * (depth / 2 - .06), GAP, faces=sides + "".join(open_))
            if k.rng.random() < (missing * 2 if edge else missing):
                continue
            damp = moss * max(0, noise(m * .7, start[0] + start[2]) + .35) * 1.6
            loose = 2.2 if k.rng.random() < .05 else 1  # alguna se salio de su lugar
            out = {s: k.rng.uniform(0, relief) * loose for s in "fb"}
            color = stone_color(k, y - y0, damp, base)
            k.box(c + w * (out["f"] - out["b"]) / 2, hu, hv, w * (depth / 2 + (out["f"] + out["b"]) / 2), color,
                  faces=sides + "".join(set(open_) | set("lrtd" if edge else "")), jitter=.03 if edge else .01)
        y += course
        row += 1
        below = here


def tower(k, center, radius, top, course=.5, brick=1.0, hole=None, moss=.3, base=STONE, arc=(0, 2 * math.pi), thick=.7, missing=.04):
    """Torre redonda. top y hole reciben el angulo (0 = +x, crece hacia -z)."""
    n = max(8, round(2 * math.pi * radius / brick))
    center = np.array(center, float)
    step = 2 * math.pi / n
    below = None
    y, row = 0.0, 0
    peak = max(top(step * i) for i in range(n)) + 1
    while y < peak:
        here = []
        for i in range(n):
            a = step * (i + .5 * (row % 2))
            if not arc[0] <= a % (2 * math.pi) <= arc[1]:
                continue
            mid = y + course / 2

            def kept(ang, h):
                return h < top(ang % (2 * math.pi)) and not (hole and hole(ang % (2 * math.pi), h))
            if not kept(a, mid):
                continue
            if below is not None and not (hole and hole(a, mid - course)) and not any(abs((a - q + math.pi) % (2 * math.pi) - math.pi) < step * .7 for q in below):
                continue
            here.append(a)
            w = vec(math.cos(a), 0, -math.sin(a))
            u = np.cross(UP, w)
            open_ = "".join(f for f, (da, dy) in {"r": (step, 0), "l": (-step, 0), "t": (0, course), "d": (0, -course)}.items() if (f != "d" or y > 0) and not kept(a + da, mid + dy))
            hu = u * radius * math.tan(step / 2)
            c = center + w * (radius - thick / 2) + UP * mid
            back = "b" if open_ or min(top(step * j) for j in range(n)) < y + 3 else ""
            k.box(c - w * .06, hu, UP * course / 2, w * thick / 2, GAP, faces="f" + back + open_)
            if k.rng.random() < (missing * 3 if open_ else missing):
                continue
            k.box(c + w * k.rng.uniform(0, .05), hu, UP * course / 2, w * thick / 2, stone_color(k, y, moss, base), faces="f" + back + open_, jitter=.02 if open_ else .005)
        y += course
        row += 1
        below = here


def arch(k, x, spring, radius, z0, z1, n=11, thick=.55, lost=(), base=WARM):
    """Dovelas de un arco de medio punto, a lo largo de x."""
    for i in range(n):
        if i in lost:
            continue
        a = math.pi * (i + .5) / n
        w = vec(0, 0, 1)
        v = vec(math.cos(a), math.sin(a), 0)
        u = np.cross(v, w)
        r = radius + thick / 2 + (.06 if i == n // 2 else 0)
        k.box(vec(x, spring, (z0 + z1) / 2) + v * r, u * math.pi * r / n / 2 * .99, v * thick / 2, w * (z1 - z0) / 2, stone_color(k, 3, 0, base), jitter=.012)


def slabs(k, x0, x1, z0, z1, y=0.0, size=(.8, 1.5), row=(.8, 1.2), lost=lambda x, z: .03, dirt=(92, 82, 74), thick=.12, base=STONE, rim=False, relief=.012):
    """Losas de piso con huecos por donde asoma la tierra."""
    k.block(x0, x1, y - thick - .02, y - .05, z0, z1, dirt, faces="t", mat="tierra")
    z = z0
    while z < z1 - .05:
        d = min(k.rng.uniform(*row), z1 - z)
        if z1 - z - d < .35:
            d = z1 - z
        x = x0 - k.rng.uniform(0, .5)
        while x < x1:
            b = x + k.rng.uniform(*size)
            if x1 - b < .35:
                b = x1
            p, q = max(x, x0), min(b, x1)
            x = b
            if q - p < .1 or k.rng.random() < lost((p + q) / 2, z + d / 2):
                continue
            h = k.rng.uniform(-relief, relief * .4)
            c = stone_color(k, 0, max(0, noise(p * .35, 2) + noise(z * .4, 5)) * .6, base)
            k.block(p + .012, q - .012, y - thick, y + h, z + .012, z + d - .012, tuple(v * 1.04 for v in c), faces="tfblr" if rim else "tf", jitter=.012)
        z += d


def solid(k, x0, x1, y0, y1, z0, z1, course=.4, brick=(.5, .9), moss=.35, cap=True, base=STONE, lost=.02):
    """Bloque macizo de ladrillo por sus cuatro lados, con losas arriba (para pisar)."""
    h = y1 - y0 - (.1 if cap else 0)  # las losas de arriba tapan la ultima hilada
    n = max(1, round(h / course))
    d = .3
    args = dict(depth=d, course=h / n, brick=brick, moss=moss, base=base, y0=0.0, sides="f", missing=lost, relief=.02)
    flat = lambda m: h + .01
    k_top = lambda s, a, l: wall(k, (s[0], y0, s[1]), a, l, flat, **args)
    k_top((x0, z1 - d / 2), (1, 0, 0), x1 - x0)
    k_top((x1, z0 + d / 2), (-1, 0, 0), x1 - x0)
    k_top((x1 - d / 2, z1), (0, 0, -1), z1 - z0)
    k_top((x0 + d / 2, z0), (0, 0, 1), z1 - z0)
    if y0 > .1:
        k.block(x0, x1, y0, y1, z0, z1, GAP, faces="d")
    if cap:
        slabs(k, x0 - .05, x1 + .05, z0 - .05, z1 + .05, y1, size=(.6, 1.1), row=(.55, .9), rim=True, lost=lambda x, z: 0, base=WARM)
