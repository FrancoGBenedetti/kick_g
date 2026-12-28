"""Patio trasero del castillo para el modo 3D. Las medidas de lo pisable calzan con scenes/main_3d.tscn."""
import math
import masonry as ms
import nature as nt
import props as pr
from kit import Kit, vec


def gate(k):
    """Entrada de servicio: arco tapiado a medias y roto, en la base de una muralla enorme."""
    k.block(-1.9, 1.9, 0, 5, -27.5, -26.0, ms.DARK, faces="f")
    k.block(-1.9, -1.88, 0, 5, -27.5, -24.6, ms.DARK, faces="r")
    k.block(1.88, 1.9, 0, 5, -27.5, -24.6, ms.DARK, faces="l")
    ms.arch(k, 0, 2.7, 1.75, -24.9, -23.78, n=13, lost=(9,))
    for s in (-1, 1):
        for i in range(6):
            x = s * 2.02
            k.block(x - .28 - .05 * (i % 2), x + .28 + .05 * (i % 2), i * .45, i * .45 + .44, -24.9, -23.8, ms.stone_color(k, i * .4, .3, ms.WARM), jitter=.012)
    # tapiado de ladrillo chico que alguien boto a golpes
    ms.wall(k, (-1.75, 0, -24.55), (1, 0, 0), 3.5, lambda m: .5 + 1.9 * abs((m - 1.9) / 1.75) ** 1.3 + ms.noise(m * 3) * .25, depth=.4, course=.24, brick=(.38, .55), base=(142, 112, 100), moss=.1)
    pr.grate(k, .1, 2.75, 3.0, 1.75, -24.95, tilt=.13)
    pr.door_leaf(k, (-1.7, 0, -23.75), (-.35, 0, .94), 1.6, 3.3)
    pr.rubble(k, 1.0, -23.0, 1.1, 34)
    for i in range(3):
        k.block(-2.5 + i * .12, 2.5 - i * .12, -.02 + i * .07, .05 + i * .07, -23.7, -22.9 - i * .25 + .5, ms.stone_color(k, 0, .4, ms.WARM), jitter=.02)
    for x, long in ((-3.55, 3.7), (3.55, 2.2)):
        pr.banner(k, x, 7.0, -23.72, 1.1, long)


def _postern(k):
    k.group = "puerta"
    gate(k)


def _north(k):
    k.group = "muralla_n"
    top = ms.ruined(10.5, .5, 2, breaches=((9.5, 9, 5.6), (41, 6, 8.0)), merlons=True)
    door = lambda m, y: abs(m - 25) < 1.75 and (y < 2.7 or (m - 25) ** 2 + (y - 2.7) ** 2 < 1.75 ** 2)
    shot = ms.crater((35.5, 4.0, 1.5), (12.5, 2.2, 1.1))
    ms.wall(k, (-25, 0, -24.4), (1, 0, 0), 50, top, depth=.8, course=.5, brick=(.8, 1.3), hole=lambda m, y: door(m, y) or shot(m, y))
    for x, r in ((10.5, 1.5), (-12.5, 1.2)):
        pr.rubble(k, x, -23.2, r, 34)
    for x in (-5.4, 5.4, 15.5, -20.5):  # contrafuertes
        h = 7.4 if abs(x) < 6 else 5.6
        ms.wall(k, (x - .7, 0, -23.75), (1, 0, 0), 1.4, lambda m, h=h: h, depth=.6, course=.5, brick=(.6, .8))
        for s in (-1, 1):
            ms.wall(k, (x + s * .55, 0, -23.45 if s > 0 else -24.05), (0, 0, -s), .6, lambda m, h=h: h, depth=.3, course=.5, brick=(.6, .7), sides="f")
        k.block(x - .8, x + .8, h, h + .25, -24.1, -23.35, ms.WARM, faces="flrt", jitter=.03)
    for x in (-10.5, 10.5, 20):
        pr.window(k, x, 6.0, -24.0)
    k.block(-25, 25, 4.75, 4.98, -24.1, -23.86, ms.WARM, faces="fdt", jitter=.02)
    nt.ivy(k, (6.3, 0, -23.98), (1, 0, 0), 8, 7.2, 34)
    nt.ivy(k, (-19.5, 0, -23.98), (1, 0, 0), 6, 5.0, 24, top=lambda x: 5.4)
    nt.ivy(k, (-9, 4.2, -23.98), (1, 0, 0), 4.5, 6, 14, hang=True)


def _sides(k):
    k.group = "muralla_e"
    ms.wall(k, (24.4, 0, 24), (0, 0, -1), 48, ms.ruined(5.6, .8, 7, breaches=((14, 8, 2.2), (33, 5, 3.4)), merlons=True), depth=.8, course=.5, brick=(.8, 1.3), sides="fb")
    nt.ivy(k, (23.98, 0, -2), (0, 0, -1), 6, 5, 22)
    k.group = "muralla_o"
    ms.wall(k, (-24.4, 0, -24), (0, 0, 1), 48, ms.ruined(6.2, .9, 3, breaches=((18, 9, 2.6), (38, 6, 3.0)), merlons=True), depth=.8, course=.5, brick=(.8, 1.3))
    nt.ivy(k, (-23.98, 0, -16), (0, 0, 1), 7, 5.0, 26)
    nt.ivy(k, (-23.98, 0, 6), (0, 0, 1), 5, 4.0, 18)
    k.group = "muralla_s"
    ms.wall(k, (25, 0, 24.4), (-1, 0, 0), 50, ms.ruined(4.8, .8, 11, breaches=((25, 13, .4), (43, 6, 2.2))), depth=.8, course=.5, brick=(.8, 1.3))
    for x, r, n in ((-4.6, 2.2, 60), (4.2, 2.0, 50), (0, 1.6, 26)):
        pr.rubble(k, x, 24.4, r, n)


def _towers(k):
    k.group = "torre_no"
    cut = lambda a: 15.5 + .8 * math.sin(a * 5) + (.9 if (a * 3.2) % 1 < .55 else 0)
    slit = lambda a, y: abs(a - 5.5) < .13 and (4 < y < 5.8 or 9.5 < y < 11.3)
    ms.tower(k, (-24.2, 0, -24.2), 3.6, cut, hole=slit)
    k.group = "torre_ne"  # partida en diagonal
    ms.tower(k, (24.2, 0, -24.2), 3.6, lambda a: 7.5 + 4.2 * math.sin(a - .6) + .7 * math.sin(a * 7))
    pr.rubble(k, 20.2, -20.4, 1.8, 46)
    pr.rubble(k, 21.6, -18.6, 1.2, 20)


def _keep(k):
    """El castillo de verdad, enorme, detras de la muralla. Piedras grandes: solo se ve de lejos."""
    k.group = "castillo"
    far = dict(course=1.0, brick=(1.8, 2.8), moss=0, sides="f", relief=.08, base=(136, 132, 148))
    ms.wall(k, (-21, 0, -40), (1, 0, 0), 42, ms.ruined(21, 1.2, 4, breaches=((31, 9, 13),), merlons=False), depth=1.2, **far)
    for x, z, r, h, broken in ((-20, -41, 4.6, 32, 0), (-6, -45, 5.4, 40, 0), (10, -42, 4.2, 27, 1), (21, -40, 4.8, 30, 1)):
        top = (lambda a, h=h: h + 1.1 * ((a * 2.3) % 1 < .55)) if not broken else (lambda a, h=h: h - 4.5 + 5 * math.sin(a * 1.0 + 4) + math.sin(a * 6))
        ms.tower(k, (x, 0, z), r, top, course=1.0, brick=2.2, moss=0, base=far["base"], hole=lambda a, y, h=h: abs(a - 4.55) < .12 and any(q < y < q + 3 for q in (h * .55, h * .78)))
        if not broken:  # techo conico con hoyos
            n = 14
            for i in range(n):
                a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                p = lambda a, y, q: vec(x + math.cos(a) * q, y, z - math.sin(a) * q)
                for j in range(5):
                    if k.rng.random() < .14:
                        continue
                    q0, q1 = (r + .5) * (1 - j / 5), (r + .5) * (1 - (j + 1) / 5)
                    y0, y1 = h + .4 + j * 1.9, h + .4 + (j + 1) * 1.9
                    k.face([p(a0, y0, q0), p(a1, y0, q0), p(a1, y1, q1), p(a0, y1, q1)], k.tone((74, 70, 92), 6), (1.8, 2))
    for x in (-14, -1, 5):
        pr.window(k, x, 14, -39.3, 1.5, 3.4)
    for x, y in ((-14, 14), (5, 14), (-9.5, 17.5), (1.5, 9.5)):  # alguien vive ahi
        k.block(x - .62, x + .62, y + .1, y + 3.2, -39.3, -39.2, (255, 150, 62), faces="f", mat="luz")


def _ruins(k):
    """Lo que se usa para probar: escalones, torre partida, desague y pretil."""
    k.group = "trozos"
    for x, z, h in ((8, 4, 1.4), (12, 2, 2.8), (16, 4, 4.2)):
        ms.solid(k, x - 1.5, x + 1.5, 0, h, z - 1.5, z + 1.5)
        pr.rubble(k, x - 1.2, z + 1.75, .7, 14, size=(.12, .3))
        nt.ivy(k, (x - 1.4, 0, z + 1.52), (1, 0, 0), 2.6, h * .95, 7)
        nt.meadow(k, x - 1.6, x + 1.6, z + 1.55, z + 1.9, 6)
    k.group = "torre_partida"
    ms.solid(k, 8.1, 8.9, 0, 6, -9.5, -6.5, course=.45)
    ms.solid(k, 11.7, 12.5, 0, 6, -9.5, -6.5, course=.45)
    ms.wall(k, (8.1, 0, -9.9), (1, 0, 0), 4.4, ms.ruined(8.4, .7, 1), depth=.8, course=.45)
    ms.solid(k, 12.5, 16.5, 5.4, 6, -9.5, -6.5, course=.3)
    ms.solid(k, 15.6, 16.3, 0, 5.4, -8.35, -7.65, course=.45, cap=False)
    for s in (-1, 1):
        k.beam((15.6, 4.3, -8 + s * .2), (14.4, 5.4, -8 + s * .2), .16, pr.WOOD)
    pr.window(k, 10.3, 3.2, -9.52, .6, 1.5, .1)
    pr.rubble(k, 7.3, -7.2, .9, 24)
    pr.rubble(k, 13.6, -9.0, .9, 20)
    nt.ivy(k, (8.1, 0, -6.48), (1, 0, 0), .8, 5.4, 6)
    nt.ivy(k, (12.7, .5, -6.48), (1, 0, 0), 3.6, 5.0, 9, hang=True, off=.03)
    k.group = "desague"
    ms.solid(k, -12, -8, .95, 2.55, -2.5, 2.5, course=.4)
    for x0, x1 in ((-12.6, -12), (-8, -7.4)):
        ms.solid(k, x0, x1, 0, 2.55, -2.5, 2.5, course=.42)
    k.block(-12, -8, .94, .96, -2.5, 2.5, (52, 46, 58), faces="d")
    for z in (2.53, -2.53):
        for i in range(5):
            x = -12 + .8 * i
            k.block(x + .01, x + .79, .93, 1.38, min(z, z * .97), max(z, z * .97), ms.stone_color(k, .2, .5, ms.WARM), jitter=.02)
    k.block(-11.6, -8.4, .004, .012, -3.6, 3.8, (74, 82, 74), faces="t", mat="tierra")
    nt.ivy(k, (-12.5, 1.0, 2.56), (1, 0, 0), 5, 1.7, 14, hang=True, off=.03)
    nt.meadow(k, -13.2, -12.7, -2.5, 3, 10)
    nt.meadow(k, -7.3, -6.9, -2.5, 3, 10)
    k.group = "pretil"
    ms.solid(k, -6.5, -3.5, 0, 1.3, -14.4, -13.6, course=.43, cap=True)
    pr.rubble(k, -3.2, -13.8, .6, 16)


def _ground(k):
    path = lambda x, z: abs(x - 2.2 * math.sin(z * .13)) < 3.4
    edge = lambda x, z: max(abs(x), abs(z)) / 24
    for i in range(3):
        for j in range(3):
            k.group = f"piso_{i}{j}"
            ms.slabs(k, -24 + 16 * i, -8 + 16 * i, -24 + 16 * j, -8 + 16 * j, lost=lambda x, z: .03 if path(x, z) else .09 + .6 * edge(x, z) ** 4 + (.45 if ms.noise(x * .33, 1) + ms.noise(z * .37, 4) > .75 else 0), size=(.9, 1.7), row=(1.0, 1.0))
            for _ in range(110):
                x, z = k.rng.uniform(-24 + 16 * i, -8 + 16 * i), k.rng.uniform(-24 + 16 * j, -8 + 16 * j)
                if not path(x, z) and k.rng.random() < .15 + edge(x, z) ** 2 + (.6 if ms.noise(x * .33, 1) + ms.noise(z * .37, 4) > .6 else 0):
                    nt.grass(k, x, z, -.03, n=9, size=.34)
    k.group = "afuera"
    k.block(-60, 60, -.6, -.5, -60, 70, (104, 104, 82), faces="t", mat="tierra")


def _fires(k):
    """Alguien sigue usando esta entrada: antorchas y braseros. Las llamas estan en main_3d.tscn, en los mismos puntos."""
    k.group = "fuegos"
    for x, y, z in ((-2.75, 2.9, -23.76), (2.75, 2.9, -23.76), (10.3, 2.2, -9.5)):
        pr.torch(k, x, y, z)
    for x, z in ((-6.9, 4.6), (19.6, 7.4), (-15.5, -21.0), (6.8, 21.6), (-7.2, 21.6)):
        pr.brazier(k, x, z)
    for x, y, z, long in ((13.4, 5.38, -7.0, 2.4), (14.9, 5.38, -7.2, 1.5), (-1.0, 4.2, -24.3, 1.1), (1.2, 4.0, -24.3, 1.6)):
        pr.chain(k, x, y, z, long)


def _columns(k):
    """Lo que queda de una galeria a los costados del patio."""
    k.group = "columnas"
    for x, z, h, fallen in ((-19.5, -11, 5.2, None), (-19.5, -1, 2.2, (.5, 1)), (-19.5, 9, 3.9, None), (20.6, -4, 4.6, None), (20.6, 1.5, 1.6, (-.2, -1))):
        pr.column(k, x, z, h, fallen=fallen)
        pr.rubble(k, x, z + .9, .8, 14, size=(.1, .26))
        nt.meadow(k, x - .8, x + .8, z - .8, z + .8, 8, size=.4)


def _corbels(k):
    """Mensulas bajo las almenas de la muralla grande."""
    k.group = "mensulas"
    for i in range(33):
        x = -20 + i * 1.25
        if x > 13.5 or k.rng.random() < .15 or -18.5 < x < -8.5:
            continue
        for j in range(3):
            k.block(x - .17, x + .17, 9.0 - .3 * (j + 1), 9.0 - .3 * j, -24.05, -23.35 - .22 * j, ms.stone_color(k, 3, 0, ms.WARM), faces="flrd", jitter=.02)


def _gravel(k):
    """Piedritas sueltas, sobre todo donde faltan losas."""
    k.group = "ripio"
    for _ in range(1500):
        x, z = k.rng.uniform(-23.5, 23.5), k.rng.uniform(-23.5, 23.5)
        if abs(x) < 4 and k.rng.random() < .7:
            continue
        s = k.rng.uniform(.03, .10)
        u, v, w = pr._spin(k, .5)
        k.box(vec(x, s * .1, z), u * s * .8, v * s * .5, w * s * .6, ms.stone_color(k, 1, .1), jitter=s * .15)


def _clutter(k):
    k.group = "restos"
    pr.cart(k, 17.5, -14.5)
    for x, z, lying in ((-20.8, -21.2, 0), (-20.0, -21.9, 0), (-19.2, -20.6, 1.45), (21.8, 12.5, 0), (22.3, 13.4, 0)):
        pr.barrel(k, x, z, lying=lying)
    pr.planks(k, -18.6, -22.4, 6)
    pr.planks(k, 21.4, 15.2, 5)
    for x, z, r, n in ((-22.8, -6, 1.5, 40), (-22.9, 14, 1.7, 46), (22.7, 10, 1.6, 40), (22.9, -9, 1.3, 30), (-10, -22.9, 1.2, 28), (11.5, -22.9, 1.5, 36)):
        pr.rubble(k, x, z, r, n)
    for z0, z1, x0, x1 in ((-23.7, -23, -24, -6), (-23.7, -23, 6, 24), (22.8, 23.8, -24, -7), (22.8, 23.8, 7, 24)):
        nt.meadow(k, x0, x1, z0, z1, 34, size=.45)
    for x0, x1 in ((-23.8, -23), (23, 23.8)):
        nt.meadow(k, x0, x1, -22, 22, 60, size=.45)
    k.group = "arboles"
    nt.tree(k, (-20.5, 0, 19.5), 8.5, (.25, 0, -.1))
    nt.tree(k, (20.6, 0, 19.8), 7.0, (-.3, 0, -.15))
    for x, z, h in ((-7, 33, 9), (6, 36, 10), (-18, 34, 8), (17, 32, 8.5), (-36, 6, 10), (36, -4, 10), (34, 18, 8)):
        nt.tree(k, (x, -.5, z), h, (k.rng.uniform(-.2, .2), 0, 0), (96, 88, 92), 4)


def build():
    k = Kit(7)
    for part in (_ground, _north, _postern, _sides, _towers, _keep, _ruins, _clutter, _fires, _columns, _corbels, _gravel):
        part(k)
    return k
