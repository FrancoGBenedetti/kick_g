"""Lo que crecio con el abandono: hiedra, pasto y arboles secos."""
import math
import numpy as np
from kit import UP, made_of, unit, vec

LEAF = ((78, 98, 58), (96, 112, 62), (62, 82, 56), (122, 116, 62))
BARK = (84, 70, 68)


def _leaf(k, c, u, v, size, color):
    k.face([c - v * size * .6, c + u * size * .42, c + v * size * .7, c - u * size * .42], color, mat="hoja")


def ivy(k, start, along, width, height, strands=14, hang=False, off=.06, top=None):
    """Guias que trepan un muro (o cuelgan desde arriba)."""
    u = unit(np.array(along, float))
    w = np.cross(u, UP)
    start = np.array(start, float)
    for _ in range(strands):
        x, y = k.rng.uniform(0, width), height if hang else 0.0
        reach = height * k.rng.uniform(.3, 1)
        drift, done = k.rng.uniform(-.3, .3), 0.0
        while done < reach:
            done += .085
            y += -.085 if hang else .085
            drift += k.rng.uniform(-.16, .16)
            drift *= .93
            x += drift * .12
            if top and y > top(x):
                break
            thin = 1 - .55 * done / reach
            for _ in range(2):
                c = start + u * (x + k.rng.uniform(-.13, .13) * thin) + UP * y + w * (off + k.rng.uniform(0, .07))
                a = k.rng.uniform(-.9, .9)
                tilt = w * k.rng.uniform(-.5, .5)
                _leaf(k, c, unit(u * math.cos(a) + UP * math.sin(a) + tilt), unit(UP * -math.cos(a) + u * math.sin(a) + w * .3), k.rng.uniform(.13, .23) * thin, k.tone(k.rng.choice(LEAF), 8))


def grass(k, x, z, y=0.0, n=9, size=.32, spread=.22):
    for _ in range(n):
        a = k.rng.uniform(0, 2 * math.pi)
        p = vec(x + k.rng.uniform(-spread, spread), y, z + k.rng.uniform(-spread, spread))
        side = vec(math.cos(a), 0, math.sin(a)) * .022
        h = size * k.rng.uniform(.5, 1.15)
        tip = p + UP * h + vec(k.rng.uniform(-.4, .4), 0, k.rng.uniform(-.4, .4)) * h
        color = k.tone(k.rng.choice(LEAF[:2] + LEAF[3:]), 10)
        k.face([p - side, p + side, tip], color, mat="hoja")


def meadow(k, x0, x1, z0, z1, count, y=0.0, **a):
    for _ in range(count):
        grass(k, k.rng.uniform(x0, x1), k.rng.uniform(z0, z1), y, **a)


@made_of("madera")
def tree(k, base, height=6.0, lean=(.12, 0, 0), color=BARK, depth=5):
    """Arbol seco: ramas que se parten y se afinan."""
    def grow(p, d, length, thick, left):
        bend = unit(d + vec(k.rng.uniform(-.18, .18), k.rng.uniform(-.02, .16), k.rng.uniform(-.18, .18)))
        q = p + d * length * .5
        e = q + bend * length * .5
        c = k.tone(color, 6)
        k.beam(p, q + d * thick * .3, thick, c, faces="fblr")
        k.beam(q, e + bend * thick * .2, thick * .82, c, faces="fblrt")
        if left == 0:
            return
        for i in range(2 if left < depth else 3):
            a = k.rng.uniform(0, 2 * math.pi)
            out = unit(np.cross(bend, vec(math.cos(a), .2, math.sin(a))))
            grow(e, unit(bend + out * k.rng.uniform(.45, .95) + UP * .12), length * k.rng.uniform(.6, .82), thick * .62, left - 1)
    grow(np.array(base, float), unit(UP + np.array(lean, float)), height * .3, height * .06, depth)
