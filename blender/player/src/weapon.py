"""Lanza del jugador (la de spr_player_air_down_attack), estelas de tajo y chispa del parry.

Se muestran segun propiedades animadas del rig, sin tocar visibilidad a mano:
rig["arma"] (0/1) y rig["efecto"] (0 = ninguno, N = objeto con ese id).
"""
import math
import bpy
from mathutils import Vector
import geo
import ink
import poses
import skeleton as sk
from ink import row

G = Vector(sk.BONES["weapon"][0])
DIR = Vector((0, -1, 0))   # eje del mango en reposo
EDGE = Vector((-.72, 0, -.694)).normalized()  # hacia donde corta el filo
TIP = .76                  # punta, medida desde la mano derecha
BUTT = -.40                # extremo trasero del asta


def _show_when(ob, prop, value, rig):
    for axis in range(3):
        d = ob.driver_add("scale", axis).driver
        v = d.variables.new()
        v.name, v.type = "p", "SINGLE_PROP"
        v.targets[0].id, v.targets[0].data_path = rig, f'["{prop}"]'
        d.expression = f"p == {value}"


def build(mats, rig):
    at = lambda a, e=0.0: G + DIR * a + EDGE * e
    def ring(a0, a1, r):
        return geo.tube([row(at(a0), r * .8), row(at((a0 + a1) / 2), r), row(at(a1), r * .8)], side=tuple(EDGE), seg=14)
    shaft = geo.tube([row(at(BUTT), .017), row(at(0), .018), row(at(.43), .018)], side=tuple(EDGE), seg=14)
    bronze = [ring(.405, .432, .034), ring(BUTT - .015, BUTT + .03, .026)] + [ring(a, a + .016, .0225) for a in (-.10, .085)]
    # Moharra: hoja recta con nervio central y muescas, como en el sprite.
    prof = [(.0, .012), (.10, .024), (.26, .072), (.33, .068), (.36, .048), (.50, .056), (.53, .036), (.66, .036), (1.0, .001)]
    side = DIR.cross(EDGE).normalized()
    verts, faces = [], []
    for t, w in prof:
        a, th = .455 + (TIP - .455) * t, .017 * (1 - t) + .001
        verts += [at(a, -w), at(a) + side * th, at(a, w), at(a) - side * th]
    n = len(prof) - 1
    faces = [(4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k) for i in range(n) for k in range(4)]
    faces += [(3, 2, 1, 0), tuple(4 * n + k for k in range(4))]
    head = geo.merge([(verts, faces), ring(.430, .470, .029)])
    obs = []
    for name, part, mat, tone, wd in (("lanza_asta", shaft, "shaft", "ink_warm", .005),
                                      ("lanza_bronce", geo.merge(bronze), "leather", "ink_leather", .005),
                                      ("lanza_punta", head, "steel", "ink_warm", .006)):
        ob = geo.make_obj(name, *part, [mats[mat]], smooth=name != "lanza_punta")
        _fix_normals(ob)
        sk.bind(ob, rig, rigid="weapon")
        ink.outline(ob, mats, wd, tone)
        _show_when(ob, "arma", 1, rig)
        obs.append(ob)
    return obs


def _fix_normals(ob):
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()


def _world(p, dist):
    """Punto de la hoja a cierta distancia de la empunadura, ya con el giro del root."""
    Q, pos = poses.solve(p)
    d = Q["weapon"] @ (DIR * dist)
    return Q["root"] @ (pos["weapon"] + d)


def trail(mats, rig, fn, i, span, ident):
    """Media luna entre los cuadros i-span e i, siguiendo el recorrido real de la hoja."""
    n = 28
    tip, grip = [], []
    for k in range(n + 1):
        p = fn(max(0, i - span * (1 - k / n)), 0)
        tip.append(_world(p, TIP + .015))
        grip.append(_world(p, 0))
    for pts in (tip, grip):  # redondear las esquinas de la interpolacion entre claves
        for _ in range(40):
            pts[1:-1] = [(a + b * 2 + c) / 4 for a, b, c in zip(pts, pts[1:], pts[2:])]
    length = sum((b - a).length for a, b in zip(tip, tip[1:]))
    fat = min(.17, length * .20)
    verts, faces, mat = [], [], []
    for k in range(n + 1):
        t = k / n
        w = fat * math.sin(math.pi * t ** 1.5) ** .9 + .001  # punta fina atras, panza cerca de la hoja
        inn = (grip[k] - tip[k]).normalized()
        verts += [tip[k], tip[k] + inn * w * .72, tip[k] + inn * w]
    for k in range(n):
        for q in (0, 1):
            faces.append((3 * k + q, 3 * k + q + 1, 3 * k + q + 4, 3 * k + q + 3))
            mat.append(q)
    ob = geo.make_obj(f"estela.{ident}", verts, faces, [mats["slash"], mats["slash_edge"]])
    ob.data.polygons.foreach_set("material_index", mat)
    ob.parent = rig
    _show_when(ob, "efecto", ident, rig)
    return ob


def spark(mats, rig, p, size, ident, turn):
    """Destello en estrella donde el arma desvia el golpe (de frente a camara)."""
    c = _world(p, .30) + Vector((.05, -.45, .02))
    obs = []
    for name, k, mat, y in (("borde", 1.0, "spark", 0), ("centro", .62, "slash", -.01)):
        pts = []
        for j in range(16):
            r = size * k * ((1.0 if j % 4 == 0 else .62) if j % 2 == 0 else .24)
            a = turn + math.pi * j / 8
            pts.append(c + Vector((r * math.cos(a), y, r * math.sin(a))))
        pts.append(c + Vector((0, y, 0)))
        ob = geo.make_obj(f"chispa_{name}.{ident}", pts, [(16, j, (j + 1) % 16) for j in range(16)], [mats[mat]], smooth=False)
        ob.parent = rig
        _show_when(ob, "efecto", ident, rig)
        obs.append(ob)
    return obs
