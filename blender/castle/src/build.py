"""Genera el castillo y lo exporta para Godot.

fachada.glb queda aqui: godot/tools/bake_castle_2d.gd la convierte en los fondos del modo 2D.

Uso: blender -b --factory-startup -P src/build.py -- <godot>/assets/castle [patio|fachada]
"""
import importlib
import os
import sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
args = sys.argv[sys.argv.index("--") + 1:]
out, only = os.path.abspath(args[0]), args[1:]
os.makedirs(out, exist_ok=True)
for name, module in (("patio", "yard_3d"), ("fachada", "front_2d")):
    if only and name not in only:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    made = importlib.import_module(module).build().objects()
    print("CASTILLO", name, "caras:", sum(len(o.data.polygons) for o in made))
    bpy.ops.export_scene.gltf(filepath=os.path.join(out if name == "patio" else os.path.dirname(HERE), name + ".glb"), export_format="GLB", export_normals=True, export_texcoords=True,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_materials="EXPORT", export_animations=False, export_yup=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(HERE), name + ".blend"), compress=True)
