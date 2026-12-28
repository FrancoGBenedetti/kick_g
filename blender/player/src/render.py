"""Renderiza cada accion como cuadros PNG de 256x256.

Uso: blender -b player.blend -P src/render.py -- <carpeta> [accion ...]
"""
import os
import sys
import bpy

args = sys.argv[sys.argv.index("--") + 1:]
out, only = os.path.abspath(args[0]), args[1:]
sc = bpy.context.scene
rig = bpy.data.objects["rig_player"]
for act in bpy.data.actions:
    if only and act.name not in only:
        continue
    rig.animation_data.action = act
    box = bool(act["boxeador"])
    for name, hide in (("Boxeador", not box), ("Normal", box)):
        bpy.data.collections[name].hide_render = hide
        bpy.data.collections[name].hide_viewport = hide
    for f in range(int(act.frame_start), int(act.frame_end) + 1):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(out, act.name, f"{f - 1:02d}.png")
        bpy.ops.render.render(write_still=True)
