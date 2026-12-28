"""Carrera: zancada con apoyo, talon atras y rodilla arriba; brazos opuestos a las piernas.

Un ciclo son dos pasos. Cada pierna y cada brazo recorre la misma curva, con medio ciclo de diferencia.
"""
import math

TAU = 2 * math.pi

# fase: (y, z, punta) del pie; y negativo = adelante. El apoyo va de 0 a .34 y viaja parejo con el suelo.
_FOOT = [(.00, (-.34, .14, -10)), (.10, (-.10, .13, 0)), (.22, (.18, .14, 10)), (.34, (.50, .25, 56)),
         (.47, (.58, .47, 98)), (.60, (.32, .54, 92)), (.72, (-.02, .48, 56)), (.84, (-.32, .42, 16)), (.93, (-.42, .26, -8))]
# fase 0 = mano adelante, .5 = mano atras: (hacia afuera, y, z) desde el hombro, siempre con el codo doblado.
_HAND = [(.00, (-.07, -.25, .10)), (.25, (.06, -.09, -.25)), (.50, (.13, .20, -.17)), (.75, (.07, -.03, -.26))]


def _loop(keys, t):
    """Curva suave y cerrada (Hermite) que pasa por todas las claves."""
    t %= 1
    n = len(keys)
    i = max(k for k in range(n) if keys[k][0] <= t)

    def key(j):
        turn, j = divmod(j, n)
        return keys[j][0] + turn, keys[j][1]
    (t0, a), (t1, b), (t2, c), (t3, d) = (key(i + k) for k in (-1, 0, 1, 2))
    h = t2 - t1
    u = (t - t1) / h
    out = []
    for p, q, r, s in zip(a, b, c, d):
        m1, m2 = (r - p) / (t2 - t0) * h, (s - q) / (t3 - t1) * h
        out.append((2 * u**3 - 3 * u**2 + 1) * q + (u**3 - 2 * u**2 + u) * m1 + (3 * u**2 - 2 * u**3) * r + (u**3 - u**2) * m2)
    return out


def run(i, n):
    t = i / n
    swing = math.cos(TAU * (t + .04))          # +1: pierna izquierda y brazo derecho adelante
    bounce = -math.cos(2 * TAU * (t - .13))    # baja al recibir el peso y sube en el vuelo
    p = dict(yaw=62, hips=(0, .0, .768 + .028 * bounce), hips_rot=(16, 3 * math.sin(TAU * t), -9 * swing),
             spine=(21, 0, 4 * swing), chest=(26 - bounce, 0, 22 * swing), head=(10 + bounce, 0, -12),
             cape=(60, 74, 80, 76), wave=16, phase=TAU * t, fan=4, tilt=5)
    for sd, k, leg in (("L", 1, 0), ("R", -1, .5)):
        y, z, pitch = _loop(_FOOT, t + leg)
        p["foot" + sd] = (.075 * k, y, z, pitch, 4 * k)
        x, y, z = _loop(_HAND, t + leg + .54)  # el brazo va con la pierna contraria
        p["hand" + sd] = (x * k, y, z)
        back = -math.cos(TAU * (t + leg + .54))
        p["elbow" + sd] = (.40 * k, 1, -.1 + .45 * back)  # codo alto al ir atras
    return p
