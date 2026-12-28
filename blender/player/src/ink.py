"""Acabado de dibujo: tinta de grosor variable, sombras limpias y sombras pintadas."""
import numpy as np
from mathutils import Vector, noise


def row(p, a, b=None):
    return (*p, a, a if b is None else b)


def outline(ob, mats, width, tone="ink_warm"):
    """Casco invertido cuyo grosor varia como un trazo de pluma."""
    g = ob.vertex_groups.new(name="linea")
    for v in ob.data.vertices:
        n = noise.noise(v.co * 7.0) * .5 + .5
        g.add([v.index], .55 + .45 * min(1, max(0, n * 1.5 - .25)), "REPLACE")
    ob.data.materials.append(mats[tone])
    m = ob.modifiers.new("Contorno", "SOLIDIFY")
    m.thickness, m.offset = width * 1.25, 1
    m.vertex_group = "linea"
    m.use_flip_normals, m.use_rim = True, False
    m.material_offset = len(ob.data.materials) - 1


def clean_normals(ob, iterations=30):
    """Promedia normales para que la sombra sea una mancha simple, no ruido de malla."""
    me = ob.data
    n = np.array([v.normal[:] for v in me.vertices])
    e = np.array([ed.vertices[:] for ed in me.edges])
    for _ in range(iterations):
        acc = n.copy()
        np.add.at(acc, e[:, 0], n[e[:, 1]])
        np.add.at(acc, e[:, 1], n[e[:, 0]])
        n = acc / np.maximum(np.linalg.norm(acc, axis=1, keepdims=True), 1e-8)
    me.normals_split_custom_set_from_vertices(n.tolist())


def paint_shadow(ob, fn):
    """Sombra pintada a mano: fn(co) -> 0..1, se resta a la luz en el material."""
    at = ob.data.attributes.new("sombra", "FLOAT", "POINT")
    at.data.foreach_set("value", [float(fn(v.co)) for v in ob.data.vertices])


def ramp(x, a, b):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def V(*a):
    return Vector(a)
