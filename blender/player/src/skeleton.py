"""Definicion del esqueleto (posicion de reposo) y pesos por distancia."""
import math
import bpy
from mathutils import Vector

ARM_DIR = Vector((0.72, 0.0, -0.694)).normalized()
SHOULDER = Vector((0.150, 0.01, 1.165))
ELBOW = SHOULDER + ARM_DIR * 0.225
WRIST = ELBOW + ARM_DIR * 0.205
HIP = Vector((0.075, 0.0, 0.84))
KNEE = Vector((0.110, -0.015, 0.50))
ANKLE = Vector((0.130, 0.015, 0.13))
TOE = Vector((0.142, -0.13, 0.03))

CAPE_COLS = (-1.0, -0.5, 0.0, 0.5, 1.0)
CAPE_SEGMENTS = 6
CAPE_ROWS = tuple(0.20 + 0.80 * i / CAPE_SEGMENTS for i in range(CAPE_SEGMENTS + 1))

_CAPE = [  # v, rx, ry, y, z, phi_max (grados desde la espalda)
    (0.00, 0.082, 0.078, 0.000, 1.245, 158),
    (0.08, 0.172, 0.108, 0.004, 1.228, 150),
    (0.16, 0.226, 0.120, 0.012, 1.175, 128),
    (0.22, 0.236, 0.122, 0.022, 1.120, 104),  # el borde pasa por detras del brazo
    (0.30, 0.226, 0.122, 0.040, 1.035, 72),
    (0.40, 0.226, 0.125, 0.054, 0.930, 74),
    (0.60, 0.245, 0.140, 0.070, 0.700, 84),
    (0.80, 0.275, 0.158, 0.085, 0.470, 90),
    (1.00, 0.310, 0.175, 0.095, 0.270, 90),
]


def cape_point(s, v, folds=True):
    """Superficie de la capa: s de -1 a 1 (borde a borde), v de 0 (cuello) a 1."""
    for a, b in zip(_CAPE, _CAPE[1:]):
        if v <= b[0] + 1e-9:
            t = (v - a[0]) / (b[0] - a[0])
            _, rx, ry, y, z, pm = [p + (q - p) * t for p, q in zip(a, b)]
            break
    phi = math.radians(pm) * s
    add = 0.0
    if folds:  # pliegues verticales que crecen hacia el ruedo
        add = (0.026 * math.cos(s * 17.0) + 0.009 * math.cos(s * 31 + 1)) * max(0, min((v - .08) * 1.6, 1))
        z -= 0.05 * v ** 3 * abs(s) ** 2
    return Vector((math.sin(phi) * (rx + add), y + math.cos(phi) * (ry + add), z))


def bones():
    """nombre -> (cabeza, cola, padre)"""
    b = {
        "root": ((0, 0, 0), (0, 0, 0.2), None),
        "hips": ((0, 0, 0.86), (0, 0, 0.96), "root"),
        "spine": ((0, 0, 0.96), (0, 0, 1.08), "hips"),
        "chest": ((0, 0, 1.08), (0, 0, 1.20), "spine"),
        "neck": ((0, 0.005, 1.20), (0, 0, 1.28), "chest"),
        "head": ((0, 0, 1.28), (0, 0, 1.75), "neck"),
    }
    for sd, k in (("L", 1), ("R", -1)):
        def f(v):
            return (v[0] * k, v[1], v[2])
        b["upper_arm." + sd] = (f(SHOULDER), f(ELBOW), "chest")
        b["forearm." + sd] = (f(ELBOW), f(WRIST), "upper_arm." + sd)
        b["hand." + sd] = (f(WRIST), f(WRIST + ARM_DIR * 0.1), "forearm." + sd)
        b["thigh." + sd] = (f(HIP), f(KNEE), "hips")
        b["shin." + sd] = (f(KNEE), f(ANKLE), "thigh." + sd)
        b["foot." + sd] = (f(ANKLE), f(TOE), "shin." + sd)
    grip = WRIST + ARM_DIR * .082 + Vector((-.694, 0, -.72)) * .022
    grip = Vector((-grip.x, grip.y, grip.z))
    b["weapon"] = (tuple(grip), tuple(grip + Vector((0, -.2, 0))), "hand.R")
    for c, s in enumerate(CAPE_COLS):
        for r in range(CAPE_SEGMENTS):
            b[f"cape.{c}.{r}"] = (tuple(cape_point(s, CAPE_ROWS[r], False)),
                                  tuple(cape_point(s, CAPE_ROWS[r + 1], False)),
                                  "chest" if r == 0 else f"cape.{c}.{r-1}")
    return b


BONES = bones()

# Radio de influencia aproximado de cada hueso.
_RADIUS = {"hips": .11, "spine": .10, "chest": .115, "neck": .045, "head": .15, "upper_arm": .045,
           "forearm": .037, "hand": .035, "thigh": .09, "shin": .09, "foot": .05}


def build_armature():
    arm = bpy.data.armatures.new("rig_player")
    ob = bpy.data.objects.new("rig_player", arm)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    for n, (h, t, p) in BONES.items():
        e = arm.edit_bones.new(n)
        e.head, e.tail = h, t
        if p:
            e.parent = arm.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in ob.pose.bones:
        pb.rotation_mode = "QUATERNION"
    arm.display_type = "STICK"
    ob.show_in_front = True
    return ob


def _dist(p, a, b):
    a, b = Vector(a), Vector(b)
    ab = b - a
    t = max(0, min(1, (p - a).dot(ab) / ab.length_squared))
    return (p - a - ab * t).length


def bind(ob, rig, names=None, rigid=None, side_split=False, power=5):
    """Pesos por distancia a segmentos (names) o rigidos a un hueso."""
    me = ob.data
    acc = {}
    for v in me.vertices:
        if rigid:
            w = {rigid: 1.0}
        else:
            w = {}
            for n in names:
                if side_split and n[-2:] in (".L", ".R") and (v.co.x > 0) != n.endswith("L"):
                    continue
                h, t, _ = BONES[n]
                w[n] = (_RADIUS[n.split(".")[0]] / max(_dist(v.co, h, t), 1e-4)) ** power
        tot = sum(w.values())
        for n, x in w.items():
            if x / tot > 0.01:
                acc.setdefault(n, []).append((v.index, x / tot))
    _write(ob, rig, acc)


def bind_cape(ob, rig, sv):
    """La capa usa sus coordenadas (s, v): interpolacion suave por columnas y filas."""
    acc = {}
    for i, (s, v) in enumerate(sv):
        c = (s + 1) * 2
        c0 = min(int(c), 3)
        fc = c - c0
        r = (v - CAPE_ROWS[0]) * CAPE_SEGMENTS / 0.8 - 0.5  # centro de cada segmento
        rows = {}
        if r <= -0.5:
            free = max(0.0, min(1.0, (v - 0.10) / 0.10)) * 0.5
            rows = {-1: 1 - free, 0: free}
        elif r < 0:
            rows = {-1: -r, 0: 1 + r}
        else:
            last = CAPE_SEGMENTS - 1
            r0 = min(int(r), last)
            fr = r - r0 if r0 < last else 0
            rows = {r0: 1 - fr, min(r0 + 1, last): fr} if fr else {r0: 1.0}
        for k, wr in rows.items():
            if k == -1:
                acc.setdefault("chest", []).append((i, wr))
                continue
            for cc, wc in ((c0, 1 - fc), (c0 + 1, fc)):
                if wr * wc > 0.001:
                    acc.setdefault(f"cape.{cc}.{k}", []).append((i, wr * wc))
    # El manto sobre el hombro acompana al brazo para que no lo atraviese.
    arm = {}
    for i, (s, v) in enumerate(sv):
        side = min(1.0, abs(cape_point(s, v, False).x) / 0.20) ** 3
        bump = max(0.0, min(1.0, (v - .05) / .08)) * max(0.0, min(1.0, (.34 - v) / .12))
        arm[i] = 0.6 * side * bump
    acc = {n: [(i, w * (1 - arm[i])) for i, w in items] for n, items in acc.items()}
    for i, (s, v) in enumerate(sv):
        if arm[i] > .01:
            acc.setdefault("upper_arm.L" if s > 0 else "upper_arm.R", []).append((i, arm[i]))
    _write(ob, rig, acc)


def _write(ob, rig, acc):
    for n, items in acc.items():
        g = ob.vertex_groups.new(name=n)
        for i, w in items:
            g.add([i], w, "ADD")
    ob.parent = rig
    m = ob.modifiers.new("Armature", "ARMATURE")
    m.object = rig
