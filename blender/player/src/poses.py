"""Cinematica: convierte una pose legible en rotaciones FK para el rig.

Espacio del personaje: mira a -Y, su izquierda es +X, Z arriba.
Pitch positivo = inclinarse hacia adelante.
"""
import math
from mathutils import Matrix, Quaternion, Vector
from skeleton import BONES, CAPE_SEGMENTS

I = Quaternion()


def rot(pitch=0, roll=0, yaw=0):
    r = math.radians
    return (Quaternion((0, 0, 1), r(yaw)) @ Quaternion((0, 1, 0), r(roll)) @ Quaternion((1, 0, 0), r(pitch)))


def _h(n):
    return Vector(BONES[n][0])


def _frame(d, pole):
    d = d.normalized()
    n = d.cross(pole).normalized()
    return Matrix((d, n, d.cross(n))).transposed()


def _limb(start, target, pole, up, low, rest_pole):
    """IK analitica de dos huesos -> rotaciones globales (superior, inferior)."""
    a, b, c = _h(up), _h(low), Vector(BONES[low][1])
    l1, l2 = (b - a).length, (c - b).length
    v = target - start
    dist = max(abs(l1 - l2) + .01, min(v.length, (l1 + l2) * .999))
    d = v.normalized()
    pole = Vector(pole)
    perp = (pole - d * pole.dot(d)).normalized()
    ca = (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)
    mid = start + d * l1 * ca + perp * l1 * math.sqrt(max(0, 1 - ca * ca))
    end = start + d * dist
    # El polo de referencia comun evita giros cuando el miembro esta casi recto.
    n = d.cross(perp)
    rp = Vector(rest_pole)

    def q(p0, p1, r0, r1):
        f = Matrix(((p1 - p0).normalized(), n, (p1 - p0).normalized().cross(n))).transposed()
        rd = (r1 - r0).normalized()
        rn = rd.cross(rp).normalized()
        g = Matrix((rd, rn, rd.cross(rn))).transposed()
        return (f @ g.transposed()).to_quaternion()
    return q(start, mid, a, b), q(mid, end, b, c)


def weapon_axes(elev, side, sense):
    """Direccion del mango y del filo segun la elevacion en el plano de corte."""
    e = math.radians(elev)
    d = Vector((side, -math.cos(e), math.sin(e))).normalized()
    return d, Vector((0, math.sin(e), math.cos(e))) * sense


def align(a0, b0, a1, b1):
    """Rotacion que lleva el eje a0 a a1 y b0 lo mas cerca posible de b1."""
    def f(a, b):
        a = Vector(a).normalized()
        n = a.cross(Vector(b)).normalized()
        return Matrix((a, n, a.cross(n))).transposed()
    return (f(a1, b1) @ f(a0, b0).transposed()).to_quaternion()


def placer(Q, pos):
    """Funcion que da la posicion de la cabeza de cualquier hueso en una pose resuelta."""
    at = {"hips": pos["hips"]}

    def place(n):
        if n not in at:
            par = BONES[n][2]
            at[n] = place(par) + Q[par] @ (_h(n) - _h(par))
        return at[n]
    return place


# (hueso, punto en reposo, radio) que pueden tocar el suelo al rodar.
_CONTACT = [("hips", (0, .02, .87), .115), ("chest", (0, .0, 1.12), .11), ("head", (0, 0, 1.84), .01), ("head", (0, .01, 1.52), .17),
            ("head", (.17, -.02, 1.77), .01), ("head", (-.17, -.02, 1.77), .01), ("head", (0, .20, 1.72), .01),
            ("head", (.115, .165, 1.70), .01), ("head", (-.115, .165, 1.70), .01)]
_CONTACT += [(f"{b}.{s}", (x * k, y, z), r) for s, k in (("L", 1), ("R", -1)) for b, (x, y, z), r in
             (("shin", (.11, -.015, .50), .09), ("foot", (.14, -.18, .02), .02), ("foot", (.13, .07, .02), .02))]


def _tumble(p, Q, pos):
    """Voltereta: gira todo el cuerpo y lo apoya en el suelo por su punto mas bajo."""
    if "tumble" not in p:
        return
    T = rot(p["tumble"])
    for n in Q:
        if n != "root":
            Q[n] = T @ Q[n]
    pivot = Vector((0, -.06, .40))
    pos["hips"] = T @ (pos["hips"] - pivot) + pivot
    place = placer(Q, pos)
    pts = [(place(n) + Q[n] @ (Vector(c) - _h(n)), r) for n, c, r in _CONTACT]
    pts += [(place(n) + Q[n] @ (Vector(BONES[n][1]) - _h(n)), .035)
            for n in (f"cape.{c}.{r}" for c in (0, 2, 4) for r in range(CAPE_SEGMENTS))]
    low = min(c.z - r for c, r in pts)
    ys = [c.y for c, r in pts[:len(_CONTACT)]]
    pos["hips"] -= Vector((0, (min(ys) + max(ys)) / 2, low))


def solve(p):
    """Devuelve {hueso: (rotacion_global, desplazamiento_o_None)}."""
    Q = {"root": rot(yaw=p.get("yaw", 0))}
    pos = {}
    Q["hips"] = rot(*p.get("hips_rot", (0, 0, 0)))
    pos["hips"] = Vector(p.get("hips", (0, 0, .86)))
    Q["spine"] = rot(*p.get("spine", (0, 0, 0)))
    Q["chest"] = rot(*p.get("chest", (0, 0, 0)))
    Q["head"] = rot(*p.get("head", (0, 0, 0)))
    Q["neck"] = Q["chest"].slerp(Q["head"], .5)

    def follow(child, parent):
        pos[child] = pos[parent] + Q[parent] @ (_h(child) - _h(parent))
    follow("spine", "hips")
    follow("chest", "spine")
    for sd, k in (("R", -1), ("L", 1)):  # la derecha primero: la izquierda puede tomar el mango
        ua, fa, ha, th, sh, ft = (f"{n}.{sd}" for n in ("upper_arm", "forearm", "hand", "thigh", "shin", "foot"))
        follow(ua, "chest")
        off = Vector(p["hand" + sd])
        haft = abs(p.get("haft", 0)) if sd == "L" else 0
        if haft:  # +1: mano detras de la derecha; -1: mano adelante, sobre el mango
            pt = pos["weapon"] + wdir * (-.20 if p["haft"] > 0 else .20)
            to = pt - pos[ua]
            off = off.lerp(to - to.normalized() * .075, haft)
        Q[ua], Q[fa] = _limb(pos[ua], pos[ua] + off, p.get("elbow" + sd, (.4 * k, 1, 0)), ua, fa, (0, 1, 0))
        Q[ha] = Q[fa] @ rot(*p.get("wrist" + sd, (0, 0, 0)))
        if "weapon" in p:
            fore = Q[fa] @ (Vector(BONES[fa][1]) - _h(fa))
            if sd == "R":
                wdir, edge = weapon_axes(*p["weapon"])
                Q["weapon"] = align((0, -1, 0), (-.72, 0, -.694), wdir, edge)
            if sd == "R" or haft > .5:
                Q[ha] = align((0, -1, 0), (.72 * k, 0, -.694), wdir, fore)
        elif sd == "R":
            Q["weapon"] = Q[ha]
        if sd == "R":
            follow(fa, ua)
            follow(ha, fa)
            follow("weapon", ha)
        follow(th, "hips")
        x, y, z, pitch = p["foot" + sd][:4]
        fy = p["foot" + sd][4] if len(p["foot" + sd]) > 4 else 8 * k
        Q[th], Q[sh] = _limb(pos[th], Vector((x, y, z)), p.get("knee" + sd, (.25 * k, -1, .1)), th, sh, (0, -1, 0))
        Q[ft] = rot(pitch, 0, fy)
    lift = p.get("cape", (0, 0, 0, 0))
    wave, phase, fan = p.get("wave", 0), p.get("phase", 0), p.get("fan", 0)
    for c in range(5):
        for s in range(CAPE_SEGMENTS):
            r = max(0, min(3, (s + .5) * 4 / CAPE_SEGMENTS - .5))
            r0 = min(int(r), 2)
            a = lift[r0] + (lift[r0 + 1] - lift[r0]) * (r - r0) + p.get("tilt", 0) * (c - 2) + p.get("edge", 0) * (abs(c - 2) - 1) * (r + 1) / 4
            a += wave * (r + 1) / 4 * math.sin(phase - r * 1.1 + c * .5)
            # A mas elevacion, abrir columnas lateralmente en abanico.
            Q[f"cape.{c}.{s}"] = rot(a, (2 - c) * fan * math.cos(math.radians(a)), (2 - c) * fan * math.sin(math.radians(a)))
    _tumble(p, Q, pos)
    return Q, pos


def apply(rig, solved, frame):
    Q, pos = solved
    for n, (h, t, parent) in BONES.items():
        pb = rig.pose.bones[n]
        rest = rig.data.bones[n].matrix_local.to_quaternion()
        pq = I if parent in (None, "root") else Q[parent]
        pb.rotation_quaternion = rest.inverted() @ (pq.inverted() @ Q[n]) @ rest
        pb.keyframe_insert("rotation_quaternion", frame=frame)
        if n == "hips":
            pb.location = rest.inverted() @ (pos["hips"] - _h("hips"))
            pb.keyframe_insert("location", frame=frame)
