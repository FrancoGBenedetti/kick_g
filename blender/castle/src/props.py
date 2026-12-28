"""Restos: escombros, maderas, rejas, barriles, carreta y estandartes rotos."""
import math
import numpy as np
from kit import UP, made_of, unit, vec
from masonry import DARK, WARM, stone_color

WOOD = (112, 84, 64)
OLD_WOOD = (92, 76, 68)
IRON = (74, 66, 72)
RUST = (120, 78, 58)
CLOTH = (120, 52, 60)


def _spin(k, amount=1.0):
    """Tres ejes ortogonales al azar."""
    a = unit(vec(k.rng.gauss(0, 1), k.rng.gauss(0, 1) + (1 - amount) * 6, k.rng.gauss(0, 1)))
    b = unit(np.cross(a, vec(k.rng.gauss(0, 1), k.rng.gauss(0, 1), k.rng.gauss(0, 1))))
    return b, a, np.cross(b, a)


def rubble(k, x, z, radius=1.2, n=26, y=0.0, size=(.14, .42), flat=1.0):
    """Monton de piedras: mas alto y grueso al centro. flat achata el monton en z."""
    for _ in range(n):
        r, a = radius * k.rng.random() ** .7, k.rng.uniform(0, 2 * math.pi)
        s = k.rng.uniform(*size) * (1.15 - .5 * r / radius)
        h = max(0, (1 - r / radius)) * radius * .42 * k.rng.uniform(.3, 1)
        u, v, w = _spin(k, .6)
        k.box(vec(x + r * math.cos(a), y + h + s * .25, z + r * math.sin(a) * flat), u * s * .75, v * s * .42, w * s * .5, stone_color(k, 1, .2), jitter=s * .08)


@made_of("madera")
def plank(k, a, b, wide=.24, thick=.05, color=WOOD):
    a, b = np.array(a, float), np.array(b, float)
    k.beam(a, b, thick, k.tone(color, 10), wide=wide, jitter=.012)


@made_of("madera")
def planks(k, x, z, n=5, length=1.8, y=0.0):
    """Tablas tiradas en el piso."""
    for i in range(n):
        a = k.rng.uniform(-.7, .7)
        c = vec(x + k.rng.uniform(-.4, .4), y + .04 + i * .05, z + k.rng.uniform(-.4, .4))
        d = vec(math.cos(a), 0, math.sin(a)) * length * k.rng.uniform(.3, .55)
        w = unit(np.cross(d, UP))
        k.box(c, d, UP * .025, w * .11, k.tone(OLD_WOOD, 10), jitter=.012)


def ring(k, c, axis_a, axis_b, radius, width, thick, n, color, span=2 * math.pi, mat=None):
    """Aro de tramos rectos en el plano (axis_a, axis_b)."""
    out = np.cross(axis_a, axis_b)
    for i in range(n):
        a = span * (i + .5) / n
        w = axis_a * math.cos(a) + axis_b * math.sin(a)
        u = np.cross(out, w)
        k.box(c + w * radius, u * radius * math.tan(span / n / 2) * 1.02, out * width / 2, np.cross(u, out) * thick / 2, k.tone(color, 5), mat=mat)


@made_of("madera")
def barrel(k, x, z, y=0.0, r=.36, h=.95, lying=0.0):
    up = unit(UP * math.cos(lying) + vec(1, 0, .25) * math.sin(lying))
    a = unit(np.cross(up, vec(.2, .1, 1)))
    b = np.cross(up, a)
    c = vec(x, y + (h / 2 if not lying else r), z)
    n = 11
    for i in range(n):
        t = 2 * math.pi * i / n
        w = a * math.cos(t) + b * math.sin(t)
        u = np.cross(up, w)
        tone = k.tone(WOOD, 9)
        for s in (-1, 1):  # panza: dos mitades inclinadas
            v = unit(up * s - w * .16)
            k.box(c + up * s * h * .25 + w * (r - .035), u * r * math.tan(math.pi / n) * s, v * h * .25, np.cross(u * s, v) * .03, tone)
    k.box(c + up * h * .43, a * r * .72, up * .01, np.cross(a, up) * r * .72, (50, 38, 34), faces="t")
    for s in (-.3, .3):
        ring(k, c + up * h * s, a, b, r + .0, .07, .05, n, IRON, mat="metal")


@made_of("madera")
def wheel(k, c, axis=vec(0, 0, 1), r=.55, n=12, spokes=8, color=OLD_WOOD):
    a = unit(np.cross(axis, UP + vec(.3, 0, .1)))
    b = np.cross(axis, a)
    ring(k, c, a, b, r, .09, .1, n, color)
    for i in range(spokes):
        t = 2 * math.pi * i / spokes
        if i != 2:
            k.beam(c, c + (a * math.cos(t) + b * math.sin(t)) * r, .055, k.tone(color, 8))
    k.box(c, a * .1, b * .1, axis * .1, IRON, mat="metal")


@made_of("madera")
def cart(k, x, z, y=0.0):
    """Carreta volcada sobre un costado, sin una rueda."""
    for i in range(6):
        plank(k, (x - 1.1, y + .12 + i * .21, z + i * .10), (x + k.rng.uniform(.7, 1.15), y + .12 + i * .21, z + i * .10), .2, .06, OLD_WOOD)
    for dx in (-.9, 0, .8):
        k.beam((x + dx, y, z + .02 + .06), (x + dx, y + 1.35, z + .66), .09, k.tone(WOOD, 6))
    k.beam((x + .9, y + .1, z + .1), (x + 2.3, y + .05, z + .5), .09, k.tone(WOOD, 6))
    wheel(k, vec(x - .7, y + .72, z + .85), unit(vec(0, -.4, 1)))
    wheel(k, vec(x + 1.9, y + .07, z + 1.1), unit(vec(.05, 1, .05)))


@made_of("metal")
def grate(k, x, y0, wide, high, z, bars=7, tilt=0.0, lost=(2,), color=IRON):
    """Rastrillo de hierro, con barras faltantes; tilt lo descuelga de un lado."""
    def at(m, h):
        return vec(x + m, y0 + h + m * tilt, z)
    for i in range(bars):
        m = -wide / 2 + wide * (i + .5) / bars
        low = k.rng.uniform(.5, 1.3) if i in lost else 0
        k.beam(at(m, low), at(m, high), .085, k.tone(color if i % 3 else RUST, 6))
        if not low:
            k.beam(at(m, -.22), at(m, 0), .05, k.tone(color, 6))
    for j in range(4):
        h = high * (j + .5) / 4
        k.beam(at(-wide / 2, h), at(wide / 2, h), .07, k.tone(color, 6))


@made_of("madera")
def door_leaf(k, hinge, along, wide, high, rot=True):
    """Hoja de puerta podrida: tablas de distinto largo y dos herrajes."""
    u = unit(np.array(along, float))
    hinge = np.array(hinge, float)
    n = max(3, round(wide / .27))
    for i in range(n):
        low = k.rng.uniform(.2, 1.1) if rot and k.rng.random() < .45 else .04
        up = high - (k.rng.uniform(.1, .9) if rot and k.rng.random() < .35 else 0)
        p = hinge + u * wide * (i + .5) / n
        w = np.cross(u, UP)
        k.box(p + UP * (low + up) / 2, u * wide / n / 2 * .96, UP * (up - low) / 2, w * .05, k.tone(WOOD, 12), jitter=.012)
    for h in (.22, .72):
        k.box(hinge + u * wide * .42 + UP * high * h, u * wide * .42, UP * .05, np.cross(u, UP) * .075, k.tone(RUST, 5), mat="metal")


def banner(k, x, y, z, wide=.95, long=3.2, color=CLOTH):
    """Estandarte deshilachado que cuelga de una barra."""
    k.beam((x - wide * .65, y, z + .05), (x + wide * .65, y, z + .05), .07, IRON, mat="metal")
    n = 6
    for i in range(n):
        length = long * k.rng.uniform(.55, 1)
        a, b = x - wide / 2 + wide * i / n, x - wide / 2 + wide * (i + 1) / n
        steps = 6
        c = k.tone(color if i not in (0, n - 1) else (150, 124, 84), 4)
        for j in range(steps):
            t0, t1 = y - length * j / steps, y - length * (j + 1) / steps
            zz = [z + .08 + .05 * math.sin(i * .9 + q * 1.1) for q in (j, j + 1)]
            tone = tuple(v * (1 - .05 * j) for v in c)
            end = .5 if j == steps - 1 else 0
            k.face([vec(a, t1, zz[1]), vec(b - (b - a) * end, t1 - (b - a) * end, zz[1]), vec(b, t0, zz[0]), vec(a, t0, zz[0])], tone, mat="hoja")


def window(k, x, y, z, wide=.8, high=1.9, depth=.5):
    """Saetera oscura con marco gastado, pegada a un muro que mira a +z."""
    k.block(x - wide / 2, x + wide / 2, y, y + high, z - depth, z + .05, DARK, faces="f")
    for i in range(int(high / .4)):
        for s in (-1, 1):
            if k.rng.random() < .85:
                q = x + s * (wide / 2 + .13)
                k.block(q - .15, q + .15, y + i * .4, y + i * .4 + .39, z - .1, z + .13, stone_color(k, 4, 0, (150, 140, 136)), jitter=.015)
    for i in range(5):
        a = math.pi * (i + .5) / 5
        v = vec(math.cos(a), math.sin(a), 0)
        k.box(vec(x, y + high, z) + v * wide * .62, np.cross(v, vec(0, 0, 1)) * wide * .2, v * .15, vec(0, 0, .13), stone_color(k, 4, 0, (150, 140, 136)), jitter=.012)
    k.box(vec(x, y + high + wide * .18, z), vec(wide * .42, 0, 0), UP * wide * .3, vec(0, 0, .06), DARK, faces="f")


@made_of("metal")
def torch(k, x, y, z, out=.42):
    """Antorcha en un muro que mira a +z. La llama va en (x, y + .42, z + out)."""
    k.block(x - .09, x + .09, y - .32, y + .12, z, z + .05, IRON)
    k.beam((x, y - .22, z + .03), (x, y + .06, z + out), .05, IRON)
    ring(k, vec(x, y + .1, z + out), vec(1, 0, 0), vec(0, 0, 1), .10, .05, .03, 8, RUST)
    k.beam((x, y - .22, z + out - .04), (x, y + .3, z + out), .10, (70, 50, 40), mat="madera")


@made_of("metal")
def brazier(k, x, z, y=0.0):
    """Brasero de tres patas. La llama va en y + 1.0."""
    for i in range(3):
        a = 2 * math.pi * i / 3 + .4
        d = vec(math.cos(a), 0, math.sin(a))
        k.beam(vec(x, y, z) + d * .42, vec(x, y + .78, z) + d * .16, .06, IRON)
    for h, r in ((.70, .20), (.80, .29), (.90, .35)):
        ring(k, vec(x, y + h, z), vec(1, 0, 0), vec(0, 0, 1), r, .11, .05, 10, IRON if h < .9 else RUST)
    for _ in range(12):
        u, v, w = _spin(k)
        k.box(vec(x + k.rng.uniform(-.2, .2), y + .88, z + k.rng.uniform(-.2, .2)), u * .08, v * .05, w * .06, (52, 40, 38), mat="piedra")


@made_of("metal")
def chain(k, x, y, z, long=2.0):
    """Cadena que cuelga, con un gancho abajo."""
    n = int(long / .13)
    for i in range(n):
        side = vec(1, 0, 0) if i % 2 else vec(0, 0, 1)
        ring(k, vec(x, y - i * .13, z), side, UP, .075, .025, .025, 6, IRON if i % 5 else RUST)


def column(k, x, z, high, y=0.0, r=.42, fallen=None):
    """Columna de tambores, quebrada arriba. fallen: (dx, dz) hacia donde quedo tirado el resto."""
    n = 12
    k.block(x - .62, x + .62, y, y + .28, z - .62, z + .62, stone_color(k, 0, .5, WARM), faces="flrbt", jitter=.02)
    def drum(c, up, tall, r, broken=False):
        a = unit(np.cross(up, vec(.3, .2, 1)))
        b = np.cross(a, up)
        color = stone_color(k, c[1], .3, WARM)
        rim = [k.rng.uniform(-.28, .05) if broken else 0 for _ in range(n)]
        P = lambda i, s: c + (a * math.cos(2 * math.pi * i / n) + b * math.sin(2 * math.pi * i / n)) * r + up * (s * tall / 2 + (rim[i % n] if s > 0 else 0))
        for i in range(n):
            k.face([P(i, -1), P(i + 1, -1), P(i + 1, 1), P(i, 1)], k.tone(color, 4), (2 * math.pi * r / n * 3, tall))
        for s in (-1, 1):
            for i in range(n):
                q = [c + up * s * tall / 2 * (.8 if broken and s > 0 else 1), P(i, s), P(i + 1, s)]
                k.face(q if s < 0 else q[::-1], k.tone(color, 4), (.6, .6))
    h = .28
    while h < high:
        t = k.rng.uniform(.6, .85)
        drum(vec(x + k.rng.uniform(-.02, .02), y + h + t / 2, z + k.rng.uniform(-.02, .02)), UP, t - .02, r * (1 - .02 * h), h + t >= high)
        h += t
    if fallen:
        d = unit(vec(fallen[0], 0, fallen[1]))
        for i in range(3):
            c = vec(x, y + r * .95, z) + d * (1.5 + i * .95 + k.rng.uniform(0, .2)) + np.cross(d, UP) * k.rng.uniform(-.2, .2)
            drum(c, unit(d + np.cross(d, UP) * k.rng.uniform(-.25, .25)), .78, r * .95, i == 2)
