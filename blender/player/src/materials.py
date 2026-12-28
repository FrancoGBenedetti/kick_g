"""Materiales toon (2 tonos + contorno) con la paleta de los sprites."""
import bpy

PALETTE = {  # nombre: (luz, sombra)
    "skin": ((186, 178, 178), (134, 126, 130)),
    "hat": ((44, 42, 43), (24, 23, 25)),
    "white": ((255, 253, 250), (204, 192, 194)),
    "eye_white": ((255, 255, 255), (232, 226, 228)),
    "red_eye": ((190, 28, 28), (150, 18, 22)),
    "cape": ((116, 64, 130), (74, 38, 88)),
    "cape_in": ((68, 36, 82), (48, 25, 60)),
    "leather": ((146, 86, 42), (102, 56, 28)),
    "leather_dark": ((92, 50, 26), (66, 36, 20)),
    "ink": ((20, 16, 20), (12, 10, 12)),
    "skin_line": ((98, 86, 98), (98, 86, 98)),
    "cloth_line": ((158, 142, 150), (158, 142, 150)),
    "cape_line": ((56, 26, 70), (56, 26, 70)),
    "cape_in_line": ((34, 16, 44), (34, 16, 44)),
    "leather_line": ((78, 40, 22), (78, 40, 22)),
    "hat_line": ((14, 12, 15), (14, 12, 15)),
    "red_line": ((112, 12, 18), (112, 12, 18)),
    "red": ((226, 38, 26), (160, 20, 20)),
    "shaft": ((78, 76, 76), (40, 40, 40)),
    "steel": ((226, 226, 214), (160, 164, 160)),
    "slash": ((255, 255, 250), (255, 255, 250)),
    "slash_edge": ((206, 206, 214), (206, 206, 214)),
    "spark": ((255, 214, 72), (255, 214, 72)),
    "shine": ((250, 120, 96), (226, 38, 26)),
}

FLAT = {"eye_white", "red_eye", "ink", "shine", "slash", "slash_edge", "spark"} | {k for k in PALETTE if k.endswith("_line")}
INKS = {"ink_warm": (20, 14, 22), "ink_skin": (46, 36, 50), "ink_cape": (34, 14, 46), "ink_cloth": (74, 58, 68),
        "ink_leather": (50, 26, 18), "ink_red": (72, 8, 16)}


def lin(c):
    def f(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return tuple(f(v) for v in c) + (1.0,)


def toon(name, light, shade, flat=False):
    """Luz -> 3 tonos planos (sin brillos difuminados) con borde apenas ondulado, como pincel sobre papel."""
    m = bpy.data.materials.new("toon_" + name)
    m.use_nodes = True
    m.diffuse_color = lin(light)
    nt = m.node_tree
    nt.nodes.clear()
    new, link = nt.nodes.new, nt.links.new
    emi, out = new("ShaderNodeEmission"), new("ShaderNodeOutputMaterial")
    link(emi.outputs[0], out.inputs[0])
    if flat:
        emi.inputs[0].default_value = lin(light)
        return m
    dif, s2r = new("ShaderNodeBsdfDiffuse"), new("ShaderNodeShaderToRGB")
    dif.inputs["Color"].default_value = (1, 1, 1, 1)
    link(dif.outputs[0], s2r.inputs[0])
    # Sombra pintada por vertice (ver ink.paint_shadow).
    att, sub = new("ShaderNodeAttribute"), new("ShaderNodeMath")
    att.attribute_name, sub.operation = "sombra", "SUBTRACT"
    link(s2r.outputs[0], sub.inputs[0])
    link(att.outputs["Fac"], sub.inputs[1])
    # Ondulacion del borde: usa coordenadas de reposo, asi no "nada" al animar.
    tc, noi, off = new("ShaderNodeTexCoord"), new("ShaderNodeTexNoise"), new("ShaderNodeMath")
    noi.inputs["Scale"].default_value, noi.inputs["Detail"].default_value = 5.0, 1.0
    link(tc.outputs["Generated"], noi.inputs["Vector"])
    off.operation = "MULTIPLY_ADD"
    off.inputs[1].default_value = .12
    link(noi.outputs[0], off.inputs[0])
    link(sub.outputs[0], off.inputs[2])
    ramp = new("ShaderNodeValToRGB")
    deep = tuple(c * .84 for c in shade)
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = .10, lin(deep)
    el[1].position, el[1].color = .115, lin(shade)
    for pos, col in ((.40, shade), (.415, light)):
        el.new(pos).color = lin(col)
    link(off.outputs[0], ramp.inputs[0])
    link(ramp.outputs[0], emi.inputs[0])
    for i, n in enumerate((dif, s2r, sub, off, ramp, emi, out)):
        n.location = (i * 220, 0)
    return m


def ink_mat(name, color):
    """Tinta del contorno: oscura pero tenida por el color de la zona."""
    m = toon(name, color, color, flat=True)
    m.use_backface_culling = True
    m.use_backface_culling_shadow = True
    return m


def build():
    mats = {k: toon(k, *v, flat=k in FLAT) for k, v in PALETTE.items()}
    mats.update({k: ink_mat(k, v) for k, v in INKS.items()})
    return mats
