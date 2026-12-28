"""Exporta el personaje como modelo 3D animado para Godot (modo 3D).

Uso: blender -b player.blend -P src/export_3d.py -- <carpeta>
Escribe player.glb y palette.json. No guarda cambios en player.blend.

Diferencias con los sprites: el cuerpo mira siempre al frente (sin el giro hacia la
camara), las mallas pesadas se alivianan y los bucles llevan un cuadro extra que cierra.
"""
import json
import os
import sys
import bpy
import numpy as np
from mathutils import Matrix, noise
from mathutils.kdtree import KDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import air_anims  # noqa: E402
import combat_anims  # noqa: E402
import materials  # noqa: E402
import math  # noqa: E402

OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
FPS = 30  # un cuadro de pose = 1/30 s en el archivo; el juego decide la velocidad
MAX_VERTS = 5500
LOOPS = {"idle", "run_loop", "dash_loop", "fall", "air_down", "wallslide", "block_loop", "boxidle"}
GROUPS = {"Personaje": "cuerpo_base", "Normal": "manos_botas", "Boxeador": "guantes_zapatillas"}
SKIP = {"cuerpo_colision"}


def curves(act):
    return act.layers[0].strips[0].channelbags[0].fcurves


def prepare_actions(rig):
    for act in bpy.data.actions:
        fcs = curves(act)
        for fc in [f for f in fcs if '"root"' in f.data_path or not f.data_path.startswith("pose")]:
            fcs.remove(fc)
        if act.name in LOOPS:
            n = int(act.frame_end)
            for fc in fcs:
                fc.keyframe_points.insert(n + 1, fc.evaluate(1))
            act.frame_end = n + 1
        for fc in fcs:
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
    rig.pose.bones["root"].rotation_quaternion = (1, 0, 0, 0)


def lighten(ob):
    """Menos vertices, conservando las normales limpias que dan la sombra de dibujo."""
    me = ob.data
    if len(me.vertices) <= MAX_VERTS:
        return
    tree = KDTree(len(me.vertices))
    normals = [v.normal.copy() for v in me.vertices]
    custom = [None] * len(normals)
    for lp, cn in zip(me.loops, me.corner_normals):
        custom[lp.vertex_index] = cn.vector.copy()
    for v in me.vertices:
        tree.insert(v.co, v.index)
    tree.balance()
    dec = ob.modifiers.new("Alivianar", "DECIMATE")
    dec.ratio = MAX_VERTS / len(me.vertices)
    while ob.modifiers.find(dec.name) > 0:
        ob.modifiers.move(ob.modifiers.find(dec.name), 0)
    with bpy.context.temp_override(object=ob, active_object=ob):
        bpy.ops.object.modifier_apply(modifier=dec.name)
    me = ob.data
    me.normals_split_custom_set_from_vertices(
        [tuple(custom[tree.find(v.co)[1]] or normals[tree.find(v.co)[1]]) for v in me.vertices])


def tint(me):
    """Sombra pintada + ondulacion del borde en el color de vertice: 0.5 es neutro."""
    n = len(me.vertices)
    shade = np.zeros(n)
    if "sombra" in me.attributes and len(me.attributes["sombra"].data) == n:
        me.attributes["sombra"].data.foreach_get("value", shade)
    wave = np.array([noise.noise(v.co * 6.0) * .5 + .5 for v in me.vertices]) * .12
    val = np.clip(.5 + .5 * (wave - shade), 0, 1)
    for a in list(me.color_attributes):
        me.color_attributes.remove(a)
    at = me.color_attributes.new("tinta", "FLOAT_COLOR", "POINT")
    at.data.foreach_set("color", np.stack([val, val, val, np.ones(n)], 1).ravel())
    me.color_attributes.active_color = at


def baked(ob):
    """Copia con contorno y grosor aplicados, sin el esqueleto."""
    lighten(ob)
    for m in ob.modifiers:
        m.show_viewport = m.type != "ARMATURE"
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    tint(me)
    new = bpy.data.objects.new(ob.name + "_3d", me)
    if not new.vertex_groups:
        for g in ob.vertex_groups:
            new.vertex_groups.new(name=g.name)
    line = new.vertex_groups.get("linea")
    if line:
        new.vertex_groups.remove(line)
    bpy.context.scene.collection.objects.link(new)
    return new


def join(obs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    obs[0].name = obs[0].data.name = name
    return obs[0]


def attach(ob, rig):
    ob.parent = rig
    ob.modifiers.new("Armature", "ARMATURE").object = rig


def silhouette(base, extra):
    """Malla liviana de una pieza para la estela del dash."""
    copies = []
    for o in (base, extra):
        c = o.copy()
        c.data = o.data.copy()
        c.modifiers.clear()
        bpy.context.scene.collection.objects.link(c)
        # Sin contorno: solo las caras con color.
        ink = {i for i, m in enumerate(c.data.materials) if m.name.startswith("toon_ink_")}
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(c.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in ink], context="FACES")
        bm.to_mesh(c.data)
        bm.free()
        copies.append(c)
    ob = join(copies, "silueta")
    ob.data.materials.clear()
    ob.data.materials.append(bpy.data.materials.new("silueta"))
    dec = ob.modifiers.new("Alivianar", "DECIMATE")
    dec.ratio = min(1, 7000 / len(ob.data.vertices))
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=dec.name)
    return ob


def trails():
    """Estelas de tajo, giradas para que el golpe salga al frente."""
    turn = Matrix.Rotation(-math.radians(combat_anims.BASE["yaw"]), 4, "Z")
    obs = []
    for k, (name, i) in enumerate(combat_anims.TRAILS | air_anims.TRAILS):
        src = bpy.data.objects[f"estela.{k + 1}"]
        me = src.data.copy()
        me.transform(turn)
        ob = bpy.data.objects.new(f"estela-{name}-{i}", me)
        bpy.context.scene.collection.objects.link(ob)
        obs.append(ob)
    return obs


def write_palette():
    out = {}
    for k, (light, shade) in materials.PALETTE.items():
        out["toon_" + k] = {"light": light, "shade": light if k in materials.FLAT else shade, "ink": False}
    for k, c in materials.INKS.items():
        out["toon_" + k] = {"light": c, "shade": c, "ink": True}
    with open(os.path.join(OUT, "palette.json"), "w") as f:
        json.dump(out, f, indent=1)


def main():
    os.makedirs(OUT, exist_ok=True)
    bpy.context.scene.render.fps = FPS
    rig = bpy.data.objects["rig_player"]
    rig.animation_data.action = None
    for c in bpy.data.collections:
        c.hide_viewport = c.hide_render = False
    for o in bpy.data.objects:  # el arma se ve segun un driver: aqui siempre esta
        if o.animation_data:
            for d in list(o.animation_data.drivers):
                o.animation_data.drivers.remove(d)
        if o.type == "MESH":
            o.scale = (1, 1, 1)
    prepare_actions(rig)
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix()
    parts = {}
    for coll, name in GROUPS.items():
        parts[name] = join([baked(o) for o in list(bpy.data.collections[coll].objects) if o.type == "MESH" and o.name not in SKIP], name)
    parts["lanza"] = join([baked(o) for o in list(bpy.data.collections["Arma y efectos"].objects) if o.name.startswith("lanza_")], "lanza")
    parts["silueta"] = silhouette(parts["cuerpo_base"], parts["manos_botas"])
    for ob in parts.values():
        attach(ob, rig)
        print("MALLA", ob.name, len(ob.data.vertices), len(ob.data.materials))
    keep = list(parts.values()) + trails() + [rig]
    bpy.ops.object.select_all(action="DESELECT")
    for o in keep:
        o.select_set(True)
    rig.animation_data.action = bpy.data.actions["idle"]
    write_palette()
    bpy.ops.export_scene.gltf(
        filepath=os.path.join(OUT, "player.glb"), export_format="GLB", use_selection=True, export_apply=False,
        export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True, export_frame_range=False,
        export_optimize_animation_size=False, export_def_bones=False,
        export_vertex_color="ACTIVE", export_texcoords=False, export_morph=False, export_skins=True)


main()
