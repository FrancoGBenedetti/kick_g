"""La misma entrada, de perfil, para el modo 2D. Un grupo por capa: lejos, medio, fondo, juego y frente.

x = px / 100 e y = (900 - px) / 100, asi lo pisable calza con scenes/main.tscn. z solo da profundidad: el horneado
es oblicuo (lo de atras se ve mas arriba) y la linea de los pies esta en z = 0.
"""
import math
import masonry as ms
import nature as nt
import props as pr
from kit import Kit, vec
from yard_3d import gate

BACK = -1.4          # donde nace la muralla del fondo
GATE = 46.6
# Fuegos: tambien estan en scenes/main.tscn y en tools/bake_castle_2d.gd
TORCHES = ((6.4, 2.7), (19.35, 1.6), (43.85, 2.7), (49.35, 2.7))
BRAZIERS = (15.2, 24.6, 36.9)


def _far(k):
    k.group = "lejos"
    for x, y, z in ((9.2, 9.4, .95), (14.3, 8.2, .1), (25.8, 7.6, .85), (6.2, 4.4, .5), (18.6, 4.9, .7)):
        _lit(k, x, y, z)
    big = dict(course=.8, moss=0, base=(136, 132, 148))
    ms.wall(k, (-1, 0, 0), (1, 0, 0), 32, ms.ruined(6.5, .5, 4, breaches=((8, 5, 4.0), (24, 4, 3.2)), merlons=True), brick=(1.3, 2.0), sides="f", **big)
    for x, r, h, broken in ((3.2, 1.7, 11.0, 1), (9.5, 2.4, 14.0, 0), (14.2, 1.5, 10.5, 0), (19.0, 2.1, 12.2, 1), (25.5, 2.3, 13.4, 0)):
        top = (lambda a, h=h: h - 1.6 + 1.9 * math.sin(a * 1.4 + 3.4) + .5 * math.sin(a * 9)) if broken else (lambda a, h=h: h + .7 * ((a * 2.6) % 1 < .55))
        ms.tower(k, (x, 0, -1.5), r, top, brick=1.2, arc=(math.pi, 2 * math.pi), hole=lambda a, y, h=h: abs(a - 4.6) < .11 and any(q < y < q + 1.6 for q in (h * .58, h * .8)), **big)
        if not broken:
            for j in range(4):
                for i in range(9):
                    if k.rng.random() < .15:
                        continue
                    q0, q1 = (r + .3) * (1 - j / 4), (r + .3) * (1 - (j + 1) / 4)
                    a0, a1 = math.pi * (1 + i / 9), math.pi * (1 + (i + 1) / 9)
                    y0, y1 = h + .3 + j * .95, h + 1.25 + j * .95
                    p = lambda a, y, q: vec(x + math.cos(a) * q, y, -1.5 - math.sin(a) * q)
                    k.face([p(a0, y0, q0), p(a1, y0, q0), p(a1, y1, q1), p(a0, y1, q1)], k.tone((86, 80, 104), 6), (.9, .95))


def _lit(k, x, y, z, wide=.22, high=.55):
    k.block(x - wide / 2, x + wide / 2, y, y + high, z, z + .05, (255, 150, 62), faces="f", mat="luz")


def _middle(k):
    k.group = "medio"
    ms.wall(k, (-1.5, 0, 0), (1, 0, 0), 43, ms.ruined(4.6, .8, 9, breaches=((7, 7, .8), (19, 5, 2.2), (31, 9, 1.0)), merlons=True), course=.5, brick=(.8, 1.3), sides="f")
    for x, r, h in ((12.5, 1.6, 7.4), (25.0, 1.9, 6.2), (37.0, 1.5, 8.2)):
        ms.tower(k, (x, 0, -.8), r, lambda a, h=h: h - .8 + 1.5 * math.sin(a * 1.7 + x) + .5 * math.sin(a * 8), arc=(math.pi, 2 * math.pi), brick=.9)
    for x, h in ((4.6, 7), (8.4, 6), (19.5, 7.5), (29.6, 7), (33, 6.2)):
        nt.tree(k, (x, 0, .8), h, (k.rng.uniform(-.25, .25), 0, 0), (92, 82, 88), 4)
    for x in (6, 8.5, 18.5, 30, 32.5):
        pr.rubble(k, x, .9, 1.6, 36)
    k.block(-2, 42, -4, .02, .5, 1.6, (92, 96, 78), faces="ft", mat="tierra")


def _back(k):
    """Muralla de la entrada: lo que esta justo detras del jugador."""
    k.group = "fondo"
    at = GATE + 1.5
    door = lambda m, y: abs(m - at) < 1.75 and (y < 2.7 or (m - at) ** 2 + (y - 2.7) ** 2 < 1.75 ** 2)
    shot = ms.crater((5.6, 3.2, .9), (13.4, 4.6, .8), (28.2, 4.6, 1.0), (21.0, 6.2, .8))
    top = ms.ruined(7.6, .6, 6, breaches=((10.2, 4.4, 1.6), (25.6, 3.6, 4.6), (36, 9, 1.3)), merlons=True)
    ms.wall(k, (-1.5, 0, BACK - .4), (1, 0, 0), 55, lambda m: top(m) + (1.8 if m > 41 else 0) + (1.6 if 18 < m < 23.5 else 0), course=.45, brick=(.7, 1.15),
            hole=lambda m, y: door(m, y) or shot(m, y), moss=.45)
    k.offset = vec(GATE, 0, 24.0 + BACK)
    gate(k)
    k.offset = vec(0, 0, 0)
    for x in (2.2, 16.9, 24.6, 30.8, 41.6, 51.4):  # contrafuertes
        h = 5.2 if x < 40 else 7.6
        ms.solid(k, x - .6, x + .6, 0, h, BACK - .1, BACK + .55, course=.45, brick=(.6, .8))
    for x, y in ((4.0, 4.6), (19.7, 4.4), (22.8, 3.6), (32.0, 3.0)):
        pr.window(k, x, y, BACK, .62, 1.4)
    for x, w, h in ((.2, 1.8, 4.6), (6.6, 2.4, 4.2), (12.4, 2.2, 2.8), (24.9, 2.6, 4.2), (30.0, 2.6, 3.8), (39.2, 2.2, 4.6), (49.4, 2.8, 5.4)):
        nt.ivy(k, (x, 0, BACK + .02), (1, 0, 0), w, h, int(w * 7), top=lambda q, x=x: top(q + x + 1.5) - .2)
    nt.tree(k, (34.8, 0, BACK - .9), 6.4, (-.2, 0, 0))
    for x, r, n in ((9.0, 1.3, 44), (34.0, 1.6, 60), (36.2, 1.1, 34), (25.8, .7, 18), (13.6, .7, 16), (51.2, .9, 26), (42.0, .7, 16)):
        pr.rubble(k, x, BACK + .55, r, n, flat=.3)
    pr.cart(k, 38.2, BACK + .1)
    for x, lying in ((3.4, 0), (4.15, 0), (31.9, 0), (40.6, 1.45)):
        pr.barrel(k, x, BACK + .55, lying=lying)
    pr.planks(k, 15.6, BACK + .7, 5)
    for x, y in TORCHES:
        pr.torch(k, x, y, BACK + .02)
    for x in BRAZIERS:
        pr.brazier(k, x, BACK + .6)
    for x, y, long in ((8.6, 4.6, 1.6), (33.2, 3.6, 1.2)):
        pr.chain(k, x, y, BACK + .15, long)
    for x, h, fallen in ((10.9, 3.4, None), (32.9, 2.3, (1, .1))):
        pr.column(k, x, BACK + .5, h, r=.36, fallen=fallen)
    nt.meadow(k, -1, 53, BACK + .1, BACK + .3, 150, size=.42)
    # pilares que cargan el desague derrumbado
    for x in (25.9, 29.1):
        ms.solid(k, x - .3, x + .3, 0, 1.2, BACK + .2, -.7, course=.4, cap=False)


def _corbel(k, x, y, deep=.9):
    """Mensula de piedra que sujeta una cornisa contra la muralla."""
    for i in range(3):
        k.block(x - .16, x + .16, y - .26 * (i + 1), y - .26 * i, BACK, BACK + deep * (1 - i * .3), ms.stone_color(k, 2, 0, ms.WARM), faces="flrd", jitter=.015)


def _play(k):
    """Lo que se pisa, con las medidas exactas de la colision."""
    k.group = "juego"
    ms.slabs(k, -1.5, 53.5, BACK, .45, 0, size=(.8, 1.5), row=(.62, .62), lost=lambda x, z: .05 if z > -.4 else .16, relief=.008)
    ms.wall(k, (-1.5, -2.6, .3), (1, 0, 0), 55, lambda m: 2.5, depth=.3, course=.42, brick=(.7, 1.2), sides="f", missing=.06, moss=.2, base=(122, 114, 122))
    x = -1.5
    while x < 53.5:  # canto del piso: losas gastadas
        b = x + k.rng.uniform(.8, 1.6)
        k.block(x + .01, min(b, 53.5) - .01, -.17, -.004, .25, .5, ms.stone_color(k, .3, .25, ms.WARM), faces="ftlr", jitter=.014)
        x = b
    ms.solid(k, 11.8, 14.36, 1.28, 1.6, -.5, .45, course=.2)
    for x in (12.3, 13.9):
        _corbel(k, x, 1.28)
    for i in range(4):  # balcon de madera roto
        pr.plank(k, (14.8 + k.rng.uniform(0, .08), 3.06, -.4 + i * .26), (16.72 - k.rng.uniform(0, .10), 3.06, -.4 + i * .26), .25, .09, (158, 134, 112))
    k.beam((14.82, 2.94, .4), (16.7, 2.94, .4), .13, (136, 114, 96), mat="madera")
    for x in (15.1, 16.4):
        k.beam((x, 2.98, .3), (x, 2.1, BACK), .13, k.tone((128, 106, 90), 6), mat="madera")
    for x0 in (18.0, 20.7):  # torre partida: quedaron dos paredes colgando
        ms.solid(k, x0, x0 + .64, 1.8, 6.8, -.5, .45, course=.42, brick=(.42, .7))
        for i in range(4):
            pr.rubble(k, x0 + .1 + i * .15, 0, .12, 2, y=1.74, size=(.16, .28), flat=.6)
    ms.solid(k, 21.34, 23.94, 6.48, 6.8, -.5, .45, course=.2)
    for x in (22.2, 23.5):
        _corbel(k, x, 6.48)
    ms.solid(k, 25.6, 29.44, .96, 3.4, -.5, .45, course=.4)
    for i in range(5):  # dintel de piedras grandes sobre el paso bajo
        x = 25.6 + i * .768
        k.block(x + .01, x + .76, .96, 1.42, .3, .5, ms.stone_color(k, .2, .5, ms.WARM), faces="flrtd", jitter=.014)
    ms.solid(k, -1.5, 0, 0, 14.5, -.5, .45, course=.45)
    ms.solid(k, 52.0, 53.5, 0, 14.5, -.5, .45, course=.45)
    nt.ivy(k, (25.7, .98, .47), (1, 0, 0), 3.6, 2.3, 15, hang=True, off=.02)
    nt.ivy(k, (21.4, 4.9, .47), (1, 0, 0), 2.4, 1.6, 9, hang=True, off=.02)
    nt.ivy(k, (18.02, 1.9, .47), (1, 0, 0), .6, 4.6, 5, off=.02)
    nt.ivy(k, (11.9, .5, .47), (1, 0, 0), 2.2, .8, 6, hang=True, off=.02)


def _front(k):
    k.group = "frente"
    for _ in range(105):
        nt.grass(k, k.rng.uniform(0, 52), .42, -.05, n=8, size=.26, spread=.16)
    for x in (.4, 7.8, 17.2, 24.8, 30.3, 33.4, 41.0, 51.6):
        pr.rubble(k, x, .42, .38, 9, y=-.05, size=(.08, .2), flat=.2)


def build():
    k = Kit(11)
    for part in (_far, _middle, _back, _play, _front):
        part(k)
    return k
