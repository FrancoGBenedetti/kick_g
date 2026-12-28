"""Botas de cuero y zapatillas de cana alta."""
import math
import geo
import ink
import skeleton as sk

A = sk.ANKLE
BONES = [f"{n}.{s}" for n in ("shin", "foot") for s in "LR"]
TOP = dict(axes=((1, 0, 0), (0, 1, 0)), look=(0, 0, -1))


def _bind(ob, rig, feet_only=False):
    names = [n for n in BONES if n.startswith("foot")] if feet_only else BONES
    sk.bind(ob, rig, names, side_split=True, power=6)


def _sole(z0, z1, grow=0.0):
    """Suela: losa con forma de huella (talon angosto, punta ancha)."""
    n = 36
    rings = []
    for z, g in ((z0, -.004), (z0 + .005, 0), (z1 - .004, .001), (z1, -.003)):
        for k in range(n):
            t = 2 * math.pi * k / n
            c, s = math.cos(t), math.sin(t)
            y = -.052 - .134 * c
            w = .052 + .006 * c + grow + g
            rings.append((A.x + .004 + .006 * c + w * math.copysign(abs(s) ** .8, s), y - (grow + g) * c, z))
    faces = [(r * n + k, r * n + (k + 1) % n, (r + 1) * n + (k + 1) % n, (r + 1) * n + k) for r in range(3) for k in range(n)]
    return rings, faces + [tuple(range(n))[::-1], tuple(3 * n + k for k in range(n))]


def _upper(shaft_top, r_top, r_ankle):
    shaft = geo.tube([(A.x, A.y, shaft_top, r_top, r_top), (A.x, A.y, .19, (r_top + r_ankle) / 2, r_ankle * 1.06),
                      (A.x, A.y, .125, r_ankle, r_ankle * 1.08), (A.x, A.y + .004, .06, r_ankle, r_ankle * 1.05)], seg=24)
    foot = geo.tube([(A.x, A.y + .018, .062, .046, .044), (A.x + .003, -.035, .068, .047, .052),
                     (A.x + .008, -.100, .054, .052, .046), (A.x + .010, -.138, .046, .047, .037)], seg=24)
    return [shaft, foot]


def _fused(name, parts, mats, mat):
    ob = geo.fuse(name, geo.both(parts), [mats[mat]], voxel=.0065, smooth=6)
    for v in ob.data.vertices:
        v.co.z = max(v.co.z, .012)
    ob.data.update()
    ink.clean_normals(ob, 14)
    return ob


def _piece(name, parts, mats, mat, rig, feet_only=False):
    ob = geo.make_obj(name, *geo.merge(geo.both(parts)), [mats[mat]])
    _bind(ob, rig, feet_only)
    return ob


def boots(mats, rig):
    ob = _fused("botas", _upper(.27, .054, .049), mats, "leather")
    _bind(ob, rig)
    tree = geo.bvh(ob)
    cuff = geo.tube([(A.x, A.y, .222, .056, .058), (A.x, A.y, .230, .066, .068), (A.x, A.y, .286, .070, .072),
                     (A.x, A.y, .296, .061, .063)], seg=28, round_caps=False)
    c = _piece("botas_vuelta", [cuff], mats, "leather", rig)
    sole = _piece("botas_suela", [_sole(.0, .022)], mats, "leather_dark", rig, True)
    x = A.x
    front = [[(x - .036, .150), (x, .138), (x + .034, .146)], [(x - .030, .118), (x + .004, .110), (x + .036, .122)],
             [(x - .034, .190), (x - .008, .182)]]
    side = [[(-.030, .128), (.000, .112), (.030, .118)], [(-.020, .168), (.018, .156)], [(-.090, .070), (-.075, .092)]]
    lines = [geo.stroke(tree, p, .007, lift=.002) for p in front]
    lines += [geo.stroke(tree, p, .007, lift=.002, axes=((0, 1, 0), (0, 0, 1)), look=(-1, 0, 0)) for p in side]
    ln = _piece("botas_pliegues", lines, mats, "leather_line", rig)
    for o, wd in ((ob, .007), (c, .007), (sole, .006)):
        ink.outline(o, mats, wd, "ink_leather")
    return [ob, c, sole, ln]


def sneakers(mats, rig):
    ob = _fused("zapatillas", _upper(.245, .053, .045), mats, "red")
    _bind(ob, rig)
    tree = geo.bvh(ob)
    x = A.x
    collar = geo.tube([(x, A.y, .236, .053, .055), (x, A.y, .242, .059, .061), (x, A.y, .262, .061, .063),
                       (x, A.y, .270, .054, .056)], seg=28, round_caps=False)
    collar = _piece("zapatillas_cuello", [collar], mats, "white", rig)
    sole = _piece("zapatillas_suela", [_sole(.0, .034, .003)], mats, "white", rig, True)
    # Puntera blanca y cordones, dibujados sobre la malla.
    cap = [(x + .010 + .041 * math.cos(t), -.128 - .042 * math.sin(t)) for t in [math.pi * i / 10 for i in range(11)]]
    cap += [(x + .010, -.118)]
    white = [geo.decal(tree, cap, lift=.003, **TOP)]
    for i in range(4):
        z = .118 + i * .031
        for a in (-1, 1):
            white.append(geo.stroke(tree, [(x + a * .023, z), (x - a * .023, z + .028)], .013, lift=.004))
    white += [geo.stroke(tree, [(x - .022, y), (x + .030, y)], .012, lift=.004, **TOP) for y in (-.064, -.088)]
    tri, dot = [], []
    for lx in (-1, 1):  # parche en cara externa e interna
        kw = dict(axes=((0, 1, 0), (0, 0, 1)), look=(lx, 0, 0))
        if lx > 0:
            kw["center"] = (2.02, 0, 0)  # el rayo parte entre ambos pies
        tri.append(geo.decal(tree, [(-.026, .118), (.040, .118), (.007, .182)], lift=.003, **kw))
        dot.append(geo.decal(tree, geo.ellipse(.007, .139, .0095, .013, 12), lift=.005, **kw))
    w = _piece("zapatillas_blanco", white + tri, mats, "eye_white", rig)
    k = _piece("zapatillas_ojo", dot, mats, "ink", rig)
    edge = [geo.stroke(tree, [(x - .034, -.121), (x + .010, -.114), (x + .054, -.121)], .008, lift=.005, **TOP)]
    ln = _piece("zapatillas_costura", edge, mats, "red_line", rig)
    for o, wd in ((ob, .007), (collar, .006), (sole, .0065)):
        ink.outline(o, mats, wd, "ink_red")
    return [ob, collar, sole, w, k, ln]
