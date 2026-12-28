"""Helpers de geometria: tubos, union por voxeles, calcos sobre superficie."""
import math
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def make_obj(name, verts, faces, mats=(), smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons))
    return ob


def _catmull(rows, sub):
    out = []
    n = len(rows)
    for i in range(n - 1):
        p0, p1, p2, p3 = rows[max(i - 1, 0)], rows[i], rows[i + 1], rows[min(i + 2, n - 1)]
        for k in range(sub):
            t = k / sub
            out.append([0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                               + (3 * b - a - 3 * c + d) * t ** 3)
                        for a, b, c, d in zip(p0, p1, p2, p3)])
    return out + [list(rows[-1])]


def tube(rows, side=(1, 0, 0), seg=20, sub=4, round_caps=True):
    """rows: (x, y, z, radio_lado, radio_otro). Devuelve (verts, faces) cerrado."""
    rows = _catmull(rows, sub) if len(rows) > 2 else [list(r) for r in rows]
    pts = [Vector(r[:3]) for r in rows]
    rad = [(max(r[3], 1e-4), max(r[4], 1e-4)) for r in rows]
    side = Vector(side)
    rings = []
    n = len(pts)
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        a = (side - d * side.dot(d)).normalized()
        rings.append((p, a, d.cross(a), d, *rad[i]))
    if round_caps:
        def cap(r, sgn):
            p, a, b, d, ra, rb = r
            h = min(ra, rb)
            return [(p + d * sgn * h * math.sin(t), a, b, d, ra * math.cos(t), rb * math.cos(t))
                    for t in (0.5, 1.0, 1.35)]
        rings = cap(rings[0], -1)[::-1] + rings + cap(rings[-1], 1)
    verts, faces = [], []
    for p, a, b, d, ra, rb in rings:
        for k in range(seg):
            t = 2 * math.pi * k / seg
            verts.append(p + a * ra * math.cos(t) + b * rb * math.sin(t))
    m = len(rings)
    for i in range(m - 1):
        for k in range(seg):
            k2 = (k + 1) % seg
            faces.append((i * seg + k, i * seg + k2, (i + 1) * seg + k2, (i + 1) * seg + k))
    faces.append(tuple(range(seg))[::-1])
    faces.append(tuple((m - 1) * seg + k for k in range(seg)))
    return verts, faces


def mirror(part):
    v, f = part
    return [Vector((-p[0], p[1], p[2])) for p in v], [tuple(reversed(q)) for q in f]


def both(parts):
    return parts + [mirror(p) for p in parts]


def merge(parts):
    verts, faces = [], []
    for v, f in parts:
        o = len(verts)
        verts += list(v)
        faces += [tuple(i + o for i in q) for q in f]
    return verts, faces


def fuse(name, parts, mats, voxel=0.008, smooth=6):
    """Une primitivas en una sola malla organica."""
    tmp = make_obj(name + "_tmp", *merge(parts))
    r = tmp.modifiers.new("r", "REMESH")
    r.mode, r.voxel_size = "VOXEL", voxel
    s = tmp.modifiers.new("s", "SMOOTH")
    s.factor, s.iterations = 0.5, smooth
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    ob = bpy.data.objects.new(name, me)
    me.name = name
    bpy.context.scene.collection.objects.link(ob)
    me.materials.clear()
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return ob


def bvh(ob):
    return BVHTree.FromPolygons([v.co.copy() for v in ob.data.vertices],
                                [tuple(p.vertices) for p in ob.data.polygons])


def decal(tree, outline, axes=((1, 0, 0), (0, 0, 1)), look=(0, 1, 0), center=(0, 0, 0), lift=0.002, rings=5):
    """Proyecta un poligono 2D (convexo o estrellado) sobre una malla."""
    ax, ay = map(Vector, axes)
    look, center = Vector(look), Vector(center)
    cx = sum(p[0] for p in outline) / len(outline)
    cy = sum(p[1] for p in outline) / len(outline)
    dense = []
    for i, p in enumerate(outline):
        q = outline[(i + 1) % len(outline)]
        for k in range(3):
            dense.append((p[0] + (q[0] - p[0]) * k / 3, p[1] + (q[1] - p[1]) * k / 3))
    n = len(dense)
    flat = [(cx, cy)] + [(cx + (x - cx) * r / rings, cy + (y - cy) * r / rings)
                         for r in range(1, rings + 1) for x, y in dense]
    verts, last = [], 0.0
    for x, y in flat:
        o = center + ax * x + ay * y - look * 2
        hit, nor, _, dist = tree.ray_cast(o, look)
        if hit is None:
            verts.append(o + look * last)
            continue
        last = dist
        verts.append(hit - look * lift)
    faces = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    for r in range(rings - 1):
        for k in range(n):
            a, b = 1 + r * n + k, 1 + r * n + (k + 1) % n
            faces.append((a, a + n, b + n, b))
    # Orientar hacia el espectador para que sombreado y backfaces sean correctos.
    v0, v1, v2 = (verts[i] for i in faces[0])
    if (v1 - v0).cross(v2 - v0).dot(look) > 0:
        faces = [tuple(reversed(f)) for f in faces]
    return verts, faces


def stroke_outline(points, width):
    """Contorno de trazo fino con puntas afiladas."""
    pts = [Vector((*p, 0)) for p in points]
    left, right = [], []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        w = width * (0.25 + 0.75 * math.sin(math.pi * i / (len(pts) - 1)))
        nrm = Vector((-d.y, d.x, 0)) * w / 2
        left.append(p + nrm)
        right.append(p - nrm)
    return left, right


def stroke(tree, points, width, **kw):
    """Trazo proyectado: tira de cuadrilateros (sirve para lineas curvas)."""
    dense = []
    for a, b in zip(points, points[1:]):
        dense += [(a[0] + (b[0] - a[0]) * k / 4, a[1] + (b[1] - a[1]) * k / 4) for k in range(4)]
    dense.append(points[-1])
    left, right = stroke_outline(dense, width)
    parts = []
    for i in range(len(dense) - 1):
        q = [(v.x, v.y) for v in (left[i], left[i + 1], right[i + 1], right[i])]
        parts.append(decal(tree, q, rings=1, **kw))
    return merge(parts)


def ellipse(cx, cy, rx, ry, n=20):
    return [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]
