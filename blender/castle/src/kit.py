"""Malla del castillo: caras sueltas con color propio y medidas para dibujar la tinta.

Se trabaja en el espacio de Godot (x derecha, y arriba, z hacia la camara; metros) y se convierte al crear el objeto.
uv = lugar dentro de la cara en metros; uv2 = tamano de la cara. El shader castle.gdshader dibuja con eso los bordes.
"""
import functools
import random
import bpy
import numpy as np

UP = np.array((0.0, 1.0, 0.0))


def vec(*a):
    return np.array(a, float)


def unit(a):
    return a / (np.linalg.norm(a) or 1)


def _lin(c):
    c = np.clip(np.array(c, float) / 255, 0, 1)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def made_of(mat):
    """Decorador: todo lo que cree la funcion es de ese material."""
    def wrap(f):
        @functools.wraps(f)
        def run(k, *a, **b):
            before, k.skin = k.skin, mat
            try:
                return f(k, *a, **b)
            finally:
                k.skin = before
        return run
    return wrap


class Kit:
    """Junta caras en grupos (un objeto por grupo) y materiales: piedra, tierra, madera, metal u hoja."""

    def __init__(self, seed=1):
        self.rng = random.Random(seed)
        self.groups = {}
        self.group = "base"
        self.skin = "piedra"
        self.offset = np.zeros(3)   # corre todo lo que se cree despues

    def tone(self, color, spread=8):
        k = self.rng.uniform(-spread, spread)
        return tuple(c + k + self.rng.uniform(-2, 2) for c in color)

    def face(self, pts, color, size=None, mat=None):
        mat = mat or self.skin
        g = self.groups.setdefault((self.group, mat), ([], [], [], [], []))
        base = len(g[0])
        g[0].extend(np.asarray(p) + self.offset for p in pts)
        g[1].append(tuple(range(base, base + len(pts))))
        a, b = size or (0, 0)
        uv = [(0, 0), (a, 0), (a, b), (0, b)][:len(pts)]
        g[2].extend(uv)
        g[3].extend([(a, b)] * len(pts))
        g[4].extend([(*_lin(color), 1.0)] * len(pts))

    def box(self, c, u, v, w, color, faces="fblrtd", jitter=0.0, mat=None):
        """Caja con medios ejes u, v, w (u x v = w). faces: frente(+w) b(-w) l(-u) r(+u) t(+v) d(-v)."""
        def corner(i, j, k):
            return c + i * u + j * v + k * w
        P = {(i, j, k): corner(i, j, k) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)}
        if jitter:
            for q in P:
                P[q] = P[q] + vec(*(self.rng.uniform(-jitter, jitter) for _ in range(3)))
        lu, lv, lw = (2 * np.linalg.norm(a) for a in (u, v, w))
        F = {"f": ([(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], (lu, lv)), "b": ([(1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)], (lu, lv)),
             "r": ([(1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)], (lw, lv)), "l": ([(-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)], (lw, lv)),
             "t": ([(-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)], (lu, lw)), "d": ([(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)], (lu, lw))}
        for f in faces:
            q, size = F[f]
            self.face([P[i] for i in q], color, size, mat)

    def block(self, x0, x1, y0, y1, z0, z1, color, **k):
        self.box(vec((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), vec((x1 - x0) / 2, 0, 0), vec(0, (y1 - y0) / 2, 0), vec(0, 0, (z1 - z0) / 2), color, **k)

    def beam(self, a, b, thick, color, wide=None, mat=None, **k):
        """Viga de a hasta b."""
        a, b = np.array(a, float), np.array(b, float)
        v = (b - a) / 2
        side = unit(np.cross(v, (0, 0, 1)) if abs(unit(v)[2]) < .9 else np.cross(v, (1, 0, 0)))
        w = np.cross(side, unit(v))
        self.box((a + b) / 2, side * (wide or thick) / 2, v, w * thick / 2, color, mat=mat, **k)

    def objects(self):
        mats, made = {}, []
        for (group, mat), (verts, faces, uv, size, col) in self.groups.items():
            me = bpy.data.meshes.new(f"{group}-{mat}")
            me.from_pydata([(x, -z, y) for x, y, z in verts], [], faces)
            loops = [i for f in faces for i in f]
            for name, data in (("lugar", uv), ("medida", size)):
                me.uv_layers.new(name=name).data.foreach_set("uv", [n for i in loops for n in data[i]])
            at = me.color_attributes.new("Color", "FLOAT_COLOR", "CORNER")
            at.data.foreach_set("color", [n for i in loops for n in col[i]])
            me.color_attributes.active_color = at
            if mat not in mats:
                mats[mat] = bpy.data.materials.new(mat)
            me.materials.append(mats[mat])
            ob = bpy.data.objects.new(me.name, me)
            bpy.context.scene.collection.objects.link(ob)
            made.append(ob)
        return made
