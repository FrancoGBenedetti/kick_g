"""Vistas del personaje quieto para las hojas 3 y 4, y prueba de un dibujo puesto sobre el modelo.

blender -b ../player/player.blend -P src/vistas.py -- <carpeta>                          # dibuja las vistas
blender -b ../player/player.blend -P src/vistas.py -- <carpeta> <piezas> [accion cuadro ...]  # con el dibujo puesto
No guarda player.blend.
"""
import json
import math
import os
import sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
SHEETS = json.load(open(os.path.join(HERE, "..", "medidas.json")))["hojas"]
CAPE = ("capa", "capa_cuello")
CAPE_LINES = ("capa_pliegues", "capa_pliegues_int")
BODY_LINES = ("musculos", "pantalon_pliegues", "botas_pliegues", "gorro_trazos", "orejas_int")  # las reemplaza el dibujo
BODY = ("cuerpo", "orejas", "mano.L", "mano.R", "pantalon", "gorro", "pelo", "cinturon", "botas", "botas_vuelta", "botas_suela")
args = sys.argv[sys.argv.index("--") + 1:]
out = os.path.abspath(args[0])
sc, obj = bpy.context.scene, bpy.data.objects
rig = obj["rig_player"]


def show(only=None, hide=()):
    for o in bpy.data.collections["Personaje"].objects[:] + bpy.data.collections["Normal"].objects[:]:
        if o.type == "MESH" and o.name != "cuerpo_colision":
            o.hide_render = o.name in hide or bool(only and o.name not in only)


def shot(sheet, piece, back):
    s = SHEETS[sheet]
    _, _, w, h = s["piezas"][piece][0]
    ppm, cam = s["px_por_metro"], sc.camera
    cam.data.type, cam.data.shift_x, cam.data.shift_y = "ORTHO", 0, 0
    cam.data.ortho_scale = max(w, h) / ppm
    cam.location = (0, 8 if back else -8, s["abajo"] + h / ppm / 2)
    cam.rotation_euler = (math.pi / 2, 0, math.pi if back else 0)
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = os.path.join(out, piece + ".png")
    bpy.ops.render.render(write_still=True)


def project(name, sheet, front, back):
    """Calca el dibujo desde el frente y la espalda: cada cara toma el lado hacia el que mira en reposo."""
    o, s = obj[name], SHEETS[sheet]
    me, ppm = o.data, s["px_por_metro"]
    uv = me.uv_layers.new(name="mano")
    w, h = s["piezas"][front][0][2:]
    for p in me.polygons:
        facing = (o.matrix_world.to_3x3() @ p.normal).y < 0
        for li in p.loop_indices:
            v = o.matrix_world @ me.vertices[me.loops[li].vertex_index].co
            u = .5 + (v.x if facing else -v.x) * ppm / w
            uv.data[li].uv = ((u + (0 if facing else 1)) / 2, (v.z - s["abajo"]) * ppm / h)


def paint(material, picture):
    """El dibujo reemplaza el color; la sombra plana del modelo lo oscurece encima."""
    m = material.copy()
    nt = m.node_tree
    ramp = next(n for n in nt.nodes if n.type == "VALTORGB")
    tones = [1.0 if e.position > .41 else .72 if e.position > .11 else .6 for e in ramp.color_ramp.elements]
    for e, t in zip(ramp.color_ramp.elements, tones):
        e.color = (t, t, t, 1)
    tex, mix = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeMixRGB")
    tex.image = bpy.data.images.load(picture, check_existing=True)
    coords = nt.nodes.new("ShaderNodeUVMap")
    coords.uv_map = "mano"
    nt.links.new(coords.outputs[0], tex.inputs[0])
    mix.blend_type, mix.inputs[0].default_value = "MULTIPLY", 1
    nt.links.new(tex.outputs[0], mix.inputs[1])
    nt.links.new(ramp.outputs[0], mix.inputs[2])
    emission = next(n for n in nt.nodes if n.type == "EMISSION")
    nt.links.new(mix.outputs[0], emission.inputs[0])
    return m


if len(args) == 1:
    rig.data.pose_position = "REST"
    show(hide=CAPE + CAPE_LINES + ("broche",))
    shot("3_personaje", "frente", False)
    shot("3_personaje", "espalda", True)
    show(only=CAPE + CAPE_LINES)
    shot("4_capa", "fuera", True)
    shot("4_capa", "dentro", False)
else:
    pieces = os.path.abspath(args[1])
    for names, sheet, picture, sides in ((BODY, "3_personaje", "personaje.png", ("frente", "espalda")),
                                         (CAPE, "4_capa", "capa.png", ("dentro", "fuera"))):
        for name in names:
            project(name, sheet, *sides)
            for slot in obj[name].material_slots:
                if slot.material and "ink" not in slot.material.name:
                    slot.material = paint(slot.material, os.path.join(pieces, picture))
    show(hide=BODY_LINES + CAPE_LINES)
    for action, frame in zip(args[2::2], args[3::2]):
        rig.animation_data.action = bpy.data.actions[action]
        sc.frame_set(int(frame))
        sc.render.resolution_x = sc.render.resolution_y = 512
        sc.render.filepath = os.path.join(out, f"{action}_{frame}.png")
        bpy.ops.render.render(write_still=True)
