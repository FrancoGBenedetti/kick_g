"""Manos (dedos separados, con tinta entre ellos) y guantes de boxeo."""
from mathutils import Vector
import geo
import ink
import skeleton as sk
from ink import row

D, W = sk.ARM_DIR, sk.WRIST
INN, FWD = Vector((-0.694, 0, -0.72)), Vector((0, -1, 0))


def hands(mats, rig):
    parts = [geo.tube([row(W - D * .014, .024, .022), row(W + D * .030, .037, .025), row(W + D * .070, .041, .023)],
                      side=(0, 1, 0))]
    for i, ln in enumerate((.95, 1.04, 1.0, .88)):
        o = W + FWD * (.0345 - .0230 * i)
        parts.append(geo.tube([row(o + D * .062, .0112), row(o + D * .100 * ln + INN * .006, .0116),
                               row(o + D * .103 * ln + INN * .034, .0112), row(o + D * .070 + INN * .045, .0100)],
                              side=(0, 1, 0), seg=14))
    parts.append(geo.tube([row(W + D * .016 + FWD * .026 + INN * .006, .0145), row(W + D * .050 + FWD * .047 + INN * .024, .0138),
                           row(W + D * .086 + FWD * .036 + INN * .050, .0112)], side=(0, 0, 1), seg=14))
    obs = []
    for sd, f in (("L", lambda p: p), ("R", geo.mirror)):
        ob = geo.make_obj("mano." + sd, *geo.merge([f(p) for p in parts]), [mats["skin"]])
        sk.bind(ob, rig, rigid="hand." + sd)
        ink.outline(ob, mats, .0065, "ink_skin")
        obs.append(ob)
    return obs


def gloves(mats, rig):
    fist = geo.tube([row(W + D * .012, .054, .052), row(W + D * .060 + INN * .004, .086, .080),
                     row(W + D * .120 + INN * .010, .094, .088), row(W + D * .165 + INN * .016, .072, .068)],
                    side=(0, 1, 0), seg=28)
    thumb = geo.tube([row(W + D * .030 + FWD * .055 + INN * .03, .028), row(W + D * .082 + FWD * .080 + INN * .050, .032),
                      row(W + D * .125 + FWD * .062 + INN * .066, .026)], side=(0, 0, 1))
    cuff = geo.tube([row(W - D * .052, .046), row(W - D * .046, .053), row(W + D * .006, .054), row(W + D * .016, .048)],
                    side=(0, 1, 0), seg=28, round_caps=False)
    obs = []
    for sd, f in (("L", lambda p: p), ("R", geo.mirror)):
        k = 1 if sd == "L" else -1
        ob = geo.fuse("guante." + sd, [f(fist)], [mats["red"]], voxel=.007, smooth=8)
        th = geo.make_obj("guante_pulgar." + sd, *f(thumb), [mats["red"]])
        c = geo.make_obj("guante_puno." + sd, *f(cuff), [mats["red"]])
        ink.clean_normals(ob, 12)
        out, along = Vector((.694 * k, 0, .72)), Vector((D.x * k, 0, D.z))
        wr = Vector((W.x * k, W.y, W.z))
        kw = dict(axes=((0, 1, 0), tuple(along)), look=tuple(-out))
        tc, tg = geo.bvh(c), geo.bvh(ob)
        cc, gc = dict(kw, center=tuple(wr - along * .020)), dict(kw, center=tuple(wr))
        marks = [
            ("guante_parche.", [geo.decal(tc, geo.ellipse(0, 0, .034, .022), lift=.003, **cc)], "eye_white"),
            ("guante_ojo.", [geo.decal(tc, geo.ellipse(0, 0, .011, .014), lift=.005, **cc)], "ink"),
            ("guante_brillo.", [geo.decal(tg, [(-.052, .128), (-.036, .150), (-.008, .158), (-.020, .140), (-.036, .118),
                                               (-.046, .100)], lift=.003, **gc)], "shine"),
            ("guante_costura.", [geo.stroke(tg, p, .008, lift=.003, **gc) for p in
                                 ([(.030, .040), (.040, .075), (.036, .110)], [(-.040, .030), (-.052, .055)])], "red_line"),
        ]
        group = [ob, th, c] + [geo.make_obj(n + sd, *geo.merge(p), [mats[m]]) for n, p, m in marks]
        for o in group:
            sk.bind(o, rig, rigid="hand." + sd)
        for o, wd in ((ob, .008), (th, .007), (c, .007)):
            ink.outline(o, mats, wd, "ink_red")
        obs += group
    return obs
