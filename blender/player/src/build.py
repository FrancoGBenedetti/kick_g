"""Genera player.blend.  Uso: blender -b --factory-startup -P src/build.py"""
import math
import os
import sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import anims, hands, materials, model, shoes, skeleton, weapon  # noqa: E402


def collection(name, obs):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    for o in obs:
        for u in list(o.users_collection):
            u.objects.unlink(o)
        c.objects.link(o)
    return c


def setup_scene():
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x = sc.render.resolution_y = 256
    sc.render.fps = 12
    # 100 px = 1 unidad; origen del sprite en (128, 236), igual que en GameMaker.
    cam = bpy.data.cameras.new("cam_sprite")
    cam.type, cam.ortho_scale = "ORTHO", 2.56
    co = bpy.data.objects.new("cam_sprite", cam)
    co.location, co.rotation_euler = (0, -6, 1.08), (math.pi / 2, 0, 0)
    sun = bpy.data.lights.new("sol", "SUN")
    sun.energy, sun.use_shadow = 3.2, False
    so = bpy.data.objects.new("sol", sun)
    so.rotation_euler = (math.radians(48), 0, math.radians(38))
    sc.world = sc.world or bpy.data.worlds.new("mundo")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0
    for o in (co, so):
        sc.collection.objects.link(o)
    sc.camera = co
    return [co, so]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = materials.build()
    rig = skeleton.build_armature()
    before = set(bpy.data.objects)
    model.body(mats, rig)
    model.hat(mats, rig)
    model.cape(mats, rig)
    model.pants(mats, rig)
    model.belt(mats, rig)
    base = [o for o in bpy.data.objects if o not in before] + [rig]
    normal = shoes.boots(mats, rig) + hands.hands(mats, rig)
    box = shoes.sneakers(mats, rig) + hands.gloves(mats, rig)
    rig["arma"], rig["efecto"] = 0, 0
    arm = weapon.build(mats, rig)
    ids, fx = anims.effects(mats, rig)
    collection("Arma y efectos", arm + fx)
    collection("Personaje", base)
    collection("Normal", normal)
    collection("Boxeador", box).hide_render = True
    bpy.data.collections["Boxeador"].hide_viewport = True
    collection("Camara y luz", setup_scene())
    anims.build(rig, ids)
    rig.animation_data.action = bpy.data.actions["idle"]
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 9
    bpy.context.scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(HERE), "player.blend"), compress=True)


main()
