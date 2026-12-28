"""Simulacion de la capa: 5 cadenas unidas entre si, con peso, viento, inercia y choque.

Todo ocurre en el espacio del personaje (atras = +Y). El avance del juego se
representa como viento: correr hacia adelante = aire que empuja hacia atras.
"""
import math
from mathutils import Vector
import poses
import skeleton as sk

COLS, ROWS = len(sk.CAPE_COLS), sk.CAPE_SEGMENTS
GRAVITY = 15.0
DRAG = 6.5        # cuanto arrastra el aire a la tela
RATE = 120        # pasos por segundo, iguales para toda animacion
TOP_SPEED = 5.0   # evita latigazos cuando el cuerpo gira de golpe
ITERATIONS = 6
CYCLES = 5        # vueltas previas para que un bucle llegue a su ritmo
# (desde, hasta, radio) en reposo, con el hueso que los mueve.
_BODY = [("hips", (0, .01, .84), (0, .01, .98), .125), ("chest", (0, .01, 1.02), (0, .02, 1.20), .125),
         ("head", (0, .01, 1.42), (0, .02, 1.62), .185)]
_BODY += [(f"{b}.{s}", (x0 * k, y0, z0), (x1 * k, y1, z1), r) for s, k in (("L", 1), ("R", -1)) for b, (x0, y0, z0), (x1, y1, z1), r in
          (("thigh", (.075, 0, .84), (.110, -.015, .50), .105), ("shin", (.110, -.015, .50), (.130, .015, .13), .085))]


def _seg(c, r):
    h, t, _ = sk.BONES[f"cape.{c}.{r}"]
    return Vector(h), Vector(t)


LENGTH = [[(_seg(c, r)[1] - _seg(c, r)[0]).length for r in range(ROWS)] for c in range(COLS)]
WIDTH = [[(_seg(c + 1, r)[1] - _seg(c, r)[1]).length for r in range(ROWS)] for c in range(COLS - 1)]


def _snapshot(pose):
    """Anclas de la capa y capsulas del cuerpo para una pose resuelta."""
    Q, pos = pose
    place = poses.placer(Q, pos)
    at = lambda b, p: place(b) + Q[b] @ (Vector(p) - Vector(sk.BONES[b][0]))
    anchors = [place(f"cape.{c}.0") for c in range(COLS)]
    # Direccion de salida: la tela nace apoyada en la espalda.
    out = [Q["chest"] @ (_seg(c, 0)[1] - _seg(c, 0)[0]).normalized() for c in range(COLS)]
    return anchors, out, [(at(b, p), at(b, q), r) for b, p, q, r in _BODY]


def _lerp_snap(a, b, t):
    return ([x.lerp(y, t) for x, y in zip(a[0], b[0])], [x.lerp(y, t).normalized() for x, y in zip(a[1], b[1])],
            [(p.lerp(u, t), q.lerp(v, t), r) for (p, q, r), (u, v, _) in zip(a[2], b[2])])


def _push_out(p, capsules):
    for a, b, r in capsules:
        ab = b - a
        t = max(0, min(1, (p - a).dot(ab) / ab.length_squared))
        d = p - (a + ab * t)
        if d.length < r:
            p = a + ab * t + (d.normalized() if d.length > 1e-5 else Vector((0, 1, 0))) * r
    if p.z < .03:
        p.z = .03
    return p


class Cloth:
    def __init__(self, snap):
        anchors, out, _ = snap
        self.p = [[anchors[c].copy()] for c in range(COLS)]
        for c in range(COLS):
            for r in range(ROWS):
                self.p[c].append(self.p[c][-1] + Vector((0, .02, -1)).normalized() * LENGTH[c][r])
        self.v = [[Vector() for _ in range(ROWS + 1)] for _ in range(COLS)]

    def step(self, snap, wind, flutter, phase, dt):
        anchors, out, capsules = snap
        old = [[p.copy() for p in col] for col in self.p]
        speed = wind.length
        flow = wind.normalized() if speed > .01 else Vector((0, 0, -1))
        normal = Vector((1, 0, 0)).cross(flow).normalized()  # perpendicular al viento, visto de lado
        gather = max(0, min(.45, (speed - 2.5) * .08))  # con viento fuerte la tela se junta y se afina
        for c in range(COLS):
            self.p[c][0] = anchors[c].copy()
            for r in range(1, ROWS + 1):
                u = r / ROWS
                gust = math.sin(phase - u * 3.6 + (c - 2) * .35) * flutter * (.25 + .75 * u)
                sway = math.sin(phase + 1.3 - u * 2.5 + c * .5) * flutter * .20 * u
                # El borde lejano vuela mas alto: asi la camara ve la cara exterior.
                bank = (c - 2) * speed * .13 * u
                air = wind + normal * gust + Vector((sway, 0, bank))
                v = self.v[c][r]
                v += (Vector((0, 0, -GRAVITY)) + (air - v) * DRAG) * dt
                self.p[c][r] = self.p[c][r] + v * dt
        for _ in range(ITERATIONS):
            for r in range(1, ROWS + 1):
                for c in range(COLS - 1):  # ancho: no se estira y tiende a recuperar su forma
                    a, b = self.p[c][r], self.p[c + 1][r]
                    d = b - a
                    top = WIDTH[c][r - 1] * (1 - gather * r / ROWS)
                    n = d.length or 1e-5
                    fix = (n - top) * (.25 if n > top else .10)
                    self.p[c][r] = a + d / n * fix
                    self.p[c + 1][r] = b - d / n * fix
            for c in range(COLS):
                col = self.p[c]
                first = col[0] + out[c] * LENGTH[c][0]
                col[1] = col[1].lerp(first, .003)
                for r in range(2, ROWS + 1):  # rigidez leve: curvas suaves, sin quiebres
                    ahead = col[r - 1] + (col[r - 1] - col[r - 2])
                    col[r] = col[r].lerp(ahead, .014)
                for r in range(1, ROWS + 1):
                    p = _push_out(col[r], capsules)
                    d = p - col[r - 1]
                    col[r] = col[r - 1] + d.normalized() * LENGTH[c][r - 1]
        for c in range(COLS):
            for r in range(1, ROWS + 1):
                v = (self.p[c][r] - old[c][r]) / dt
                self.v[c][r] = v * min(1, TOP_SPEED / max(v.length, 1e-5)) * .97


def _rotations(p):
    """Posiciones -> rotacion global de cada hueso, orientada con sus columnas vecinas."""
    Q = {}
    for c in range(COLS):
        for r in range(ROWS):
            a, b = max(c - 1, 0), min(c + 1, COLS - 1)
            h, t = _seg(c, r)
            rest_side = sum((Vector(e) for e in _seg(b, r)), Vector()) - sum((Vector(e) for e in _seg(a, r)), Vector())
            side = p[b][r] + p[b][r + 1] - p[a][r] - p[a][r + 1]
            Q[f"cape.{c}.{r}"] = poses.align(t - h, rest_side, p[c][r + 1] - p[c][r], side)
    return Q


def _smooth(path):
    """Promedia cada cuadro con sus vecinos: la inercia se lee sin temblores."""
    last = len(path) - 1
    return [[[a * .25 + b * .5 + c * .25 for a, b, c in zip(*cols)] for cols in zip(path[max(i - 1, 0)], path[i], path[min(i + 1, last)])]
            for i in range(len(path))]


def _wind_at(wind, i):
    if not isinstance(wind, dict):
        return Vector(wind)
    keys = sorted(wind)
    if i <= keys[0]:
        return Vector(wind[keys[0]])
    for a, b in zip(keys, keys[1:]):
        if i <= b:
            return Vector(wind[a]).lerp(Vector(wind[b]), (i - a) / (b - a))
    return Vector(wind[keys[-1]])


def run(solved, fps, wind, flutter, loop, lead=(), lead_wind=(0, 0, 0), calm=0.0):
    """Simula y reemplaza las rotaciones de la capa en cada pose resuelta.

    calm (0 a 1, solo bucles): acerca cada cuadro a la forma promedio, para que un ciclo rapido no de latigazos.
    """
    n = len(solved)
    main = [_snapshot(s) for s in solved]
    before = [_snapshot(s) for s in lead] or [main[0]]
    substeps = max(1, round(RATE / fps))
    cloth, dt, rate = Cloth(before[0]), 1 / RATE, 2 * math.pi * 1.6 / fps
    prev = before[0]

    def advance(to, w0, w1, ph0, ph1):
        nonlocal prev
        for k in range(1, substeps + 1):
            t = k / substeps
            cloth.step(_lerp_snap(prev, to, t), w0.lerp(w1, t), flutter, ph0 + (ph1 - ph0) * t, dt)
        prev = to
        return [[p.copy() for p in col] for col in cloth.p]

    first = Vector(lead_wind)
    for k in range(int(fps * .8)):  # reposo inicial
        advance(before[0], first, first, k * rate, (k + 1) * rate)
    if loop:
        turn = 2 * math.pi / n
        out = [advance(main[i % n], _wind_at(wind, i % n), _wind_at(wind, i % n), (i - 1) * turn, i * turn) for i in range(CYCLES * n)]
        a, b = out[-n:], out[-2 * n:-n]  # cierra el bucle mezclando con la vuelta anterior
        path = [[[x.lerp(y, i / n) for x, y in zip(ca, cb)] for ca, cb in zip(a[i], b[i])] for i in range(n)]
        mean = [[sum(pts, Vector()) / n for pts in zip(*cols)] for cols in zip(*path)]
        path = [[[p.lerp(m, calm) for p, m in zip(cp, cm)] for cp, cm in zip(shape, mean)] for shape in path]
    else:
        for s in before[1:]:
            advance(s, first, first, 0, 0)
        path, w = [], first
        for i in range(n):
            nxt = _wind_at(wind, i)
            path.append(advance(main[i], w, nxt, i * rate, (i + 1) * rate))
            w = nxt
        path = _smooth(path)
    for (Q, _), p in zip(solved, path):
        Q.update(_rotations(p))
