"""Construccion de las piezas del personaje."""
import math
import bpy
from mathutils import Vector
import geo
import ink
import skeleton as sk
from ink import outline, ramp, row as _row

TORSO = ["hips", "spine", "chest", "neck", "head"]
ARMS = [f"{n}.{s}" for n in ("upper_arm", "forearm", "hand") for s in "LR"]
LEGS = [f"{n}.{s}" for n in ("thigh", "shin") for s in "LR"]


def head_part():
    return geo.tube([
        (0, -.088, 1.268, .022, .020), (0, -.070, 1.290, .060, .058), (0, -.040, 1.325, .100, .096),
        (0, -.012, 1.375, .128, .126), (0, .004, 1.440, .138, .140), (0, .006, 1.510, .134, .138),
        (0, .006, 1.580, .100, .105)], seg=32)


def body(mats, rig):
    s, e, w = sk.SHOULDER, sk.ELBOW, sk.WRIST
    m = lambda a, b, t: a + (b - a) * t
    arm = geo.tube([_row(s - Vector((.03, 0, 0)), .046, .050), _row(s + sk.ARM_DIR * .03, .046, .049),
                    _row(m(s, e, .55), .039, .042), _row(e, .032, .032), _row(m(e, w, .3), .036, .034),
                    _row(w, .023, .022)], side=(0, 1, 0))
    ear = geo.tube([(.120, .005, 1.385, .030, .012), (.165, .022, 1.412, .027, .009),
                    (.215, .048, 1.448, .013, .006), (.250, .066, 1.478, .003, .003)], side=(0, 0, 1), seg=14)
    ankle = geo.tube([_row((.128, .012, .40), .036), _row((.13, .015, .20), .034)])
    torso = geo.tube([(0, 0, .88, .100, .072), (0, 0, .97, .099, .068), (0, 0, 1.05, .118, .076),
                      (0, -.004, 1.12, .142, .086), (0, 0, 1.175, .132, .072), (0, .004, 1.215, .072, .052)], seg=32)
    pec = geo.tube([(.030, -.066, 1.128, .024, .018), (.085, -.056, 1.135, .028, .020)], side=(0, 0, 1))
    neck = geo.tube([_row((0, .010, 1.18), .048), _row((0, -.002, 1.33), .046)])
    nose = geo.tube([(0, -.118, 1.368, .008, .008), (0, -.130, 1.338, .012, .012)])
    ob = geo.fuse("cuerpo", [torso, neck, head_part(), nose] + geo.both([arm, pec, ankle]),
                  [mats["skin"]], voxel=.0062, smooth=5)
    sk.bind(ob, rig, TORSO + ARMS + LEGS, side_split=True)
    ink.clean_normals(ob, 14)
    # Sombras que el dibujo original pinta: gorro sobre la frente, menton sobre el cuello, capa sobre hombros.
    ink.paint_shadow(ob, lambda c: max(
        .6 * ramp(c.z, 1.398, 1.408) * (c.z > 1.3),
        .7 * ramp(c.z, 1.185, 1.215) * ramp(1.30, c.z, c.z + .02) * (c.z < 1.285 and c.y > -.072),
        .4 * ramp(abs(c.x), .13, .16) * ramp(c.z, 1.105, 1.165)))
    ears = geo.make_obj("orejas", *geo.merge(geo.both([ear])), [mats["skin"]])
    sk.bind(ears, rig, rigid="head")
    outline(ears, mats, .006, "ink_skin")
    tree = geo.bvh(ob)
    lines(mats, rig, tree)
    face(mats, rig, tree)
    col = ob.copy()  # copia sin contorno, solo para que la capa se apoye
    col.name, col.data = "cuerpo_colision", ob.data.copy()
    bpy.context.scene.collection.objects.link(col)
    col.hide_render, col.display_type = True, "BOUNDS"
    outline(ob, mats, .008, "ink_skin")
    return ob


def lines(mats, rig, tree):
    """Trazos de musculatura, como en el sprite."""
    st = lambda p, wd=.006: geo.stroke(tree, p, wd, lift=.0015)
    half = [st([(.012, 1.103), (.045, 1.093), (.085, 1.100), (.112, 1.122)], .008),
            st([(.045, .955), (.055, .99), (.058, 1.03)]), st([(.014, 1.040), (.045, 1.044)], .005),
            st([(.014, .995), (.040, .998)], .005)]
    mid = [st([(0, 1.145), (0, 1.09), (0, .97)]), st([(-.006, .952), (0, .946), (.006, .952)], .007)]
    ob = geo.make_obj("musculos", *geo.merge(mid + geo.both(half)), [mats["skin_line"]])
    sk.bind(ob, rig, TORSO + ARMS, side_split=True)


def face(mats, rig, tree):
    d = lambda o, l: geo.decal(tree, o, lift=l)
    white = [(.026, 1.372), (.034, 1.352), (.062, 1.344), (.088, 1.356), (.096, 1.392), (.060, 1.386)]
    iris = geo.ellipse(.052, 1.369, .0125, .0165)
    pupil = geo.ellipse(.051, 1.367, .005, .008, 12)
    st = lambda p, wd, l=.006: geo.stroke(tree, p, wd, lift=l)
    lash = st([(.018, 1.371), (.045, 1.383), (.075, 1.394), (.104, 1.401)], .014)
    under = st([(.034, 1.350), (.062, 1.341), (.088, 1.354)], .004)
    mouth = st([(-.026, 1.300), (0, 1.304), (.026, 1.300)], .007)
    ear_in = geo.tube([(.150, .004, 1.402, .010, .002), (.185, .020, 1.424, .010, .002),
                       (.222, .042, 1.452, .003, .001)], side=(0, 0, 1), seg=8)
    for name, parts, mat in (("ojos_blanco", geo.both([d(white, .003)]), "eye_white"),
                             ("ojos_iris", geo.both([d(iris, .0045)]), "red_eye"),
                             ("ojos_tinta", geo.both([d(pupil, .0055), lash, under]) + [mouth], "ink"),
                             ("orejas_int", geo.both([ear_in]), "skin_line")):
        sk.bind(geo.make_obj(name, *geo.merge(parts), [mats[mat]]), rig, rigid="head")


def hat(mats, rig):
    base = geo.tube([(0, .008, 1.440, .160, .162), (0, .008, 1.500, .170, .172), (0, .010, 1.555, .176, .175),
                     (0, .012, 1.590, .150, .150)], seg=40)

    def spike(x, y, tx, ty, top, w, t):
        ax = Vector((x, y, 0))
        side = Vector((1, 0, 0)) if abs(x) < .02 else Vector((x, y, 0)).normalized()
        def at(k, bulge=0):  # punto entre la base (z 1.55) y la punta
            return (x + (tx - x) * k + x * bulge, y + (ty - y) * k + y * bulge, 1.55 + (top - 1.55) * k)
        return geo.tube([(*at(0), w, t), (*at(.28, .08), w * .97, t * .88), (*at(.58, .12), w * .72, t * .62),
                         (*at(.84, .07), w * .36, t * .32), (*at(1.02), .004, .004)], side=side, seg=20)
    spikes = [spike(0, -.03, .004, .0, 1.855, .094, .085)]
    spikes += geo.both([spike(.122, -.02, .180, -.025, 1.775, .064, .088),
                        spike(.085, .10, .115, .165, 1.70, .055, .055)])
    spikes += [spike(0, .118, 0, .200, 1.72, .062, .055)]
    ob = geo.fuse("gorro", [base] + spikes, [mats["hat"]], voxel=.0058, smooth=5)
    # Ala: la base queda recta y mas baja en la nuca.
    for v in ob.data.vertices:
        floor = 1.418 - .05 * max(0, min(1, (v.co.y + .08) / .2))
        if v.co.z < 1.47:
            v.co.z = max(floor, v.co.z - .02)
    ob.data.update()
    ink.clean_normals(ob, 8)
    sk.bind(ob, rig, rigid="head")
    tree = geo.bvh(ob)
    almond = [(-.066 + .132 * t, 1.500 + .038 * math.sin(math.pi * t) ** .8) for t in [i / 10 for i in range(11)]]
    almond += [(.066 - .132 * t, 1.500 - .038 * math.sin(math.pi * t) ** .8) for t in [i / 10 for i in range(1, 10)]]
    lashes = [geo.stroke(tree, p, .013, lift=.004) for p in
              ([(-.050, 1.553), (-.060, 1.576)], [(0, 1.557), (0, 1.590)], [(.050, 1.553), (.060, 1.576)])]
    white = [geo.decal(tree, almond, lift=.004)] + lashes
    shine = geo.decal(tree, geo.ellipse(.009, 1.512, .006, .006, 10), lift=.0085)
    for n, parts, mat in (("gorro_ojo", white + [shine], "eye_white"),
                          ("gorro_pupila", [geo.decal(tree, geo.ellipse(0, 1.500, .024, .026), lift=.0065)], "ink")):
        sk.bind(geo.make_obj(n, *geo.merge(parts), [mats[mat]]), rig, rigid="head")
    crease = geo.both([geo.stroke(tree, [(.083, 1.655), (.076, 1.610), (.082, 1.575)], .009, lift=.003),
                       geo.stroke(tree, [(.128, 1.470), (.134, 1.505), (.132, 1.550)], .007, lift=.003)])
    crease += [geo.stroke(tree, [(-.030, 1.755), (-.036, 1.700), (-.030, 1.655)], .007, lift=.003)]
    sk.bind(geo.make_obj("gorro_trazos", *geo.merge(crease), [mats["hat_line"]]), rig, rigid="head")
    tufts = [geo.tube([(x, y, 1.42, .020, .016), (x * 1.02, y * 1.05, 1.36, .015, .010), (x * tx, y * 1.2, z, .002, .002)],
                      seg=10) for x, y, tx, z in ((.112, .075, 1.15, 1.315), (.075, .112, 1.1, 1.29), (.125, -.045, 1.0, 1.345))]
    tufts = geo.both(tufts) + [geo.tube([(0, .125, 1.42, .03, .016), (0, .135, 1.35, .02, .01), (0, .15, 1.28, .002, .002)], seg=10)]
    hair = geo.make_obj("pelo", *geo.merge(tufts), [mats["hat"]])
    sk.bind(hair, rig, rigid="head")
    outline(ob, mats, .007)
    return ob


def cape(mats, rig):
    nu, nv = 84, 44
    sv = [(-1 + 2 * i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
    faces = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i)
             for j in range(nv) for i in range(nu)]
    verts = [sk.cape_point(s, v) for s, v in sv]
    ob = geo.make_obj("capa", verts, faces, [mats["cape"], mats["cape_in"]])
    # Normales hacia afuera (la espalda mira a +Y).
    p = ob.data.polygons[nu * 30 + nu // 2]
    if p.normal.y < 0:
        ob.data.flip_normals()
    sk.bind_cape(ob, rig, sv)
    ink.paint_shadow(ob, lambda c: .35 * ramp(1.27 - c.z, .0, .03) * ramp(c.z, 1.19, 1.225) * (c.y > .02))
    drape(ob, sv, .020)
    th = ob.modifiers.new("Grosor", "SOLIDIFY")
    th.thickness, th.offset, th.material_offset, th.material_offset_rim = .008, -1, 1, 0
    outline(ob, mats, .007, "ink_cape")
    cape_lines(mats, rig)
    # Cuello enrollado de tela y broche negro dentado.
    roll = [geo.tube([(*(sk.cape_point(-1 + i / 10, .0, False) * 1.0), .017, .015) for i in range(21)],
                     side=(0, 0, 1), seg=12, sub=2)]
    collar = geo.make_obj("capa_cuello", *geo.merge(roll), [mats["cape"]])
    sk.bind(collar, rig, rigid="chest")
    outline(collar, mats, .006, "ink_cape")
    bat = [(-.062, 1.228), (-.03, 1.215), (0, 1.222), (.03, 1.215), (.062, 1.228), (.066, 1.185), (.044, 1.158),
           (.030, 1.176), (.012, 1.146), (0, 1.166), (-.012, 1.146), (-.030, 1.176), (-.044, 1.158), (-.066, 1.185)]
    f = [(x, -.098 + abs(x) * .45, z) for x, z in bat]
    n = len(bat)
    front, back = f, [(x, y + .035, z) for x, y, z in f]
    c0, c1 = (0, -.104, 1.195), (0, -.06, 1.195)
    vs = front + back + [c0, c1]
    fs = [(2 * n, (i + 1) % n, i) for i in range(n)] + [(2 * n + 1, n + i, n + (i + 1) % n) for i in range(n)]
    fs += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    sk.bind(geo.make_obj("broche", vs, fs, [mats["ink"]], smooth=False), rig, rigid="chest")
    return ob


def drape(ob, sv, gap):
    """El manto se apoya sobre hombro y brazo en vez de dejarse atravesar."""
    g = ob.vertex_groups.new(name="manto")
    for i, (s, v) in enumerate(sv):
        w = ramp(v, .02, .07) * (1 - ramp(v, .24, .34))
        if w > .01:
            g.add([i], w, "REPLACE")
    m = ob.modifiers.new("Apoyo", "SHRINKWRAP")
    m.target = bpy.data.objects["cuerpo_colision"]
    m.wrap_method, m.wrap_mode = "NEAREST_SURFACEPOINT", "OUTSIDE"
    m.offset, m.vertex_group = gap, "manto"
    if gap < .021:  # relajar la tela despues de empujarla
        r = ob.modifiers.new("Relajar", "SMOOTH")
        r.factor, r.iterations, r.vertex_group = .5, 4, "manto"


def cape_lines(mats, rig):
    """Pliegues entintados: siguen la tela porque comparten coordenadas (s, v)."""
    folds = [(-.93, .03, .17), (-.80, .02, .15), (-.62, .03, .13), (.62, .03, .13), (.80, .02, .15), (.93, .03, .17),
             (-.72, .42, .97), (-.46, .30, .80), (-.17, .45, 1.0), (.13, .28, .72), (.40, .50, 1.0), (.66, .36, .90)]
    for name, side, mat in (("capa_pliegues", 1, "cape_line"), ("capa_pliegues_int", -1, "cape_in_line")):
        verts, faces, sv = [], [], []
        for s, v0, v1 in folds:
            n = 16
            for i in range(n + 1):
                t = i / n
                v = v0 + (v1 - v0) * t
                w = (.004 + .016 * v) * (t ** .6) * (1 - t ** 6) + .001
                c = s + .02 * math.sin(t * 3)
                for q in (c - w, c + w):
                    p, e = sk.cape_point(q, v), .004
                    nrm = (sk.cape_point(q + e, v) - sk.cape_point(q - e, v)).cross(
                        sk.cape_point(q, min(v + e, 1)) - sk.cape_point(q, max(v - e, 0))).normalized()
                    if nrm.dot(Vector((p.x, p.y - .02, .3 if v < .2 else 0))) < 0:
                        nrm = -nrm
                    verts.append(p + nrm * (.003 if side > 0 else -.0115))
                    sv.append((q, v))
            b = len(verts) - 2 * (n + 1)
            faces += [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for i in range(n)]
        ob = geo.make_obj(name, verts, faces, [mats[mat]])
        sk.bind_cape(ob, rig, sv)
        if side > 0:
            drape(ob, sv, .026)


def pants(mats, rig):
    leg = geo.tube([(.066, 0, .83, .078, .096), (.088, -.004, .68, .080, .092), (.108, -.010, .52, .088, .096),
                    (.122, -.004, .41, .100, .108), (.130, .008, .335, .090, .098), (.130, .014, .290, .050, .052)], seg=28)
    hip = geo.tube([(0, 0, .925, .104, .078), (0, 0, .87, .124, .096), (0, 0, .79, .130, .100)], seg=32)
    ob = geo.fuse("pantalon", [hip] + geo.both([leg]), [mats["white"]], voxel=.0085, smooth=14)
    # Pliegues recogidos sobre el tobillo.
    for v in ob.data.vertices:
        x, y, z = v.co
        k = max(0, 1 - abs(z - .36) / .13)
        cx = math.copysign(.126, x)
        a = math.atan2(y, x - cx)
        off = .007 * k * math.sin(z * 95 + 2.2 * math.sin(a * 2))
        d = Vector((x - cx, y, 0))
        if d.length > .02:
            v.co += d.normalized() * off
    ob.data.update()
    ink.clean_normals(ob, 24)
    ink.paint_shadow(ob, lambda c: max(.6 * ramp(c.z, .885, .897),
                                       .35 * ramp(.045 - abs(c.x), 0, .03) * ramp(.74 - c.z, 0, .08)))
    sk.bind(ob, rig, ["hips"] + LEGS, side_split=True, power=4)
    tree = geo.bvh(ob)
    st = lambda p, w=.007: geo.stroke(tree, p, w, lift=.002)
    folds = geo.both([st([(.055, .87), (.050, .80), (.058, .74)]), st([(.085, .60), (.118, .55), (.150, .53)]),
                      st([(.060, .405), (.105, .375), (.165, .392)]), st([(.075, .345), (.120, .328), (.170, .350)])])
    folds += geo.both([st([(.020, .690), (.050, .715), (.085, .722)], .008), st([(.022, .665), (.052, .672)], .006),
                       st([(.150, .47), (.130, .445), (.095, .440)], .008), st([(.075, .885), (.078, .855)]),
                       st([(.100, .880), (.108, .845)]), st([(.070, .325), (.078, .300)], .006),
                       st([(.120, .315), (.122, .295)], .006), st([(.160, .330), (.155, .303)], .006)])
    ob2 = geo.make_obj("pantalon_pliegues", *geo.merge(folds), [mats["cloth_line"]])
    sk.bind(ob2, rig, ["hips"] + LEGS, side_split=True, power=4)
    outline(ob, mats, .008, "ink_cloth")
    return ob


def belt(mats, rig):
    ring = geo.tube([(0, 0, .902, .114, .086), (0, 0, .915, .120, .091), (0, 0, .945, .119, .090), (0, 0, .958, .110, .082)],
                    seg=40, round_caps=False)
    ob = geo.make_obj("cinturon", *ring, [mats["leather"]])
    sk.bind(ob, rig, ["hips", "spine"])
    tree = geo.bvh(ob)
    knot = [geo.stroke(tree, p, .007, lift=.003) for p in
            ([(-.045, .955), (-.02, .93), (0, .906)], [(.045, .955), (.02, .93), (0, .906)], [(-.03, .945), (.03, .945)])]
    sk.bind(geo.make_obj("cinturon_nudo", *geo.merge(knot), [mats["leather_dark"]]), rig, ["hips", "spine"])
    outline(ob, mats, .007, "ink_leather")
