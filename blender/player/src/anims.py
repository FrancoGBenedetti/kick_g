"""Animaciones: mismos nombres y cantidad de cuadros que los sprites del juego."""
import math
import bpy
import cape_sim
import air_anims
import combat_anims
import move_anims
import poses
import run_anim
import turn_anims
import weapon
import winds

TAU = 2 * math.pi


def idle(i, n):
    b = math.sin(TAU * i / n)
    return dict(yaw=17, hips=(0, 0, .845 + .002 * b), chest=(-1 - b, 0, 0), head=(3, 0, 10),
                handL=(.095, -.01, -.41 + .004 * b), handR=(-.095, -.01, -.41 + .004 * b),
                footL=(.180, -.02, .13, 0, 40), footR=(-.165, .02, .13, 0, -22),
                cape=(0, 0, 1, 2), wave=2.5, phase=TAU * i / n, fan=2)


GUARD = dict(yaw=44, hips=(0, .02, .71), hips_rot=(8, 0, -14), spine=(12, 0, -16), chest=(15, 0, -18), head=(10, 0, -4),
             handL=(-.02, -.26, .03), handR=(.05, -.19, -.05), elbowL=(.7, .2, -1), elbowR=(-.8, .3, -1),
             footL=(.17, -.31, .13, 0, 10), footR=(-.20, .26, .13, 0, -38), cape=(12, 20, 28, 34), wave=6, phase=0, fan=2)


def guard(**k):
    return {**GUARD, **k}


def boxidle(i, n):
    b = math.sin(TAU * i / n)
    return guard(hips=(0, .02, .71 + .012 * b), handL=(-.02, -.26, .03 + .012 * b), handR=(.05, -.19, -.05 - .008 * b),
                 phase=TAU * i / n)


def jab(i, n):
    ext = (.55, 1.0, .6, .1)[i]
    return guard(chest=(15, 0, -18 - 14 * ext), hips=(0, .02 - .05 * ext, .71),
                 handL=(-.02 + .02 * ext, -.26 - .175 * ext, .03 + .01 * ext), cape=(20, 34, 46, 50), phase=i)


def straight(i, n):
    ext = (-.25, .25, 1.0, .5, .1)[i]
    e = max(0, ext)
    return guard(hips=(0, .02 - .09 * e, .71 - .02 * e), hips_rot=(10, 0, -14 + 34 * ext), spine=(14, 0, -16 + 44 * ext),
                 chest=(17, 0, -18 + 60 * ext), handR=(.05 - .02 * e, -.19 - .245 * e, -.05 + .10 * e),
                 handL=(-.02 - .02 * e, -.26 + .08 * e, .03), footR=(-.20, .26 - .04 * e, .13 + .03 * e, 22 * e, -28 + 14 * e),
                 cape=(24, 40, 52, 56), phase=i)


def hook(i, n):
    """Gancho: carga abajo, sube girando y termina con el puno en alto."""
    K = [
        dict(hips=(0, .02, .72)),
        dict(hips=(0, 0, .60), chest=(26, 0, -34), handR=(-.02, -.12, -.24), handL=(-.02, -.22, .05), head=(14, 0, -2)),
        dict(hips=(0, -.03, .78), hips_rot=(4, 0, 10), spine=(4, 0, 34), chest=(2, 0, 48), handR=(-.02, -.40, .02),
             handL=(.18, .22, -.22), footR=(-.12, .20, .24, 45, -8), cape=(40, 65, 80, 84)),
        dict(hips=(0, -.05, .90), hips_rot=(0, 0, 45), spine=(-2, 0, 74), chest=(-4, 0, 98), handR=(.02, -.36, .20),
             handL=(.14, .20, -.26), footL=(.12, -.10, .36, 30, 10), footR=(-.10, .10, .22, 55, -6), cape=(44, 72, 88, 90), head=(0, 0, 50)),
        dict(hips=(0, -.04, .84), hips_rot=(0, 0, 50), spine=(-4, 0, 82), chest=(-6, 0, 108), handR=(.02, -.22, .36),
             handL=(.10, .10, -.32), footL=(.14, -.24, .16, 8, 10), footR=(-.12, .22, .17, 28, -8), cape=(30, 50, 62, 64), head=(-6, 0, 62)),
        dict(hips=(0, -.02, .80), hips_rot=(0, 0, 48), spine=(-4, 0, 80), chest=(-6, 0, 106), handR=(.01, -.12, .41),
             handL=(.08, -.02, -.32), footL=(.15, -.27, .13, 0, 14), footR=(-.14, .24, .14, 10, -16), cape=(22, 36, 46, 48), head=(-8, 0, 60)),
    ]
    return guard(**K[i], phase=i)


# nombre: (funcion, cuadros, fps en el juego, usa guantes)
ANIMS = {
    "idle": (idle, 9, 10, False), "run_loop": (run_anim.run, 12, 24, False),
    "boxidle": (boxidle, 6, 12, True), "jab": (jab, 4, 15, True), "recto": (straight, 5, 15, True),
    "gancho": (hook, 6, 20, True),
}


def effects(mats, rig):
    """Crea estelas y chispas; devuelve {(animacion, cuadro): id} y los objetos."""
    ids, obs = {}, []
    for (name, i), span in (combat_anims.TRAILS | air_anims.TRAILS).items():
        ids[name, i] = len(ids) + 1
        obs.append(weapon.trail(mats, rig, (combat_anims.ANIMS | air_anims.ANIMS)[name][0], i, span, ids[name, i]))
    for (name, i), (size, turn) in combat_anims.SPARKS.items():
        ids[name, i] = len(ids) + 1
        obs += weapon.spark(mats, rig, combat_anims.ANIMS[name][0](i, 0), size, ids[name, i], turn)
    return ids, obs


def build(rig, effect_ids):
    if not rig.animation_data:
        rig.animation_data_create()
    every = {k: (*v, False) for k, v in ANIMS.items()} | move_anims.ANIMS | turn_anims.ANIMS | combat_anims.ANIMS | air_anims.ANIMS
    for name, (fn, n, fps, box, armed) in every.items():
        solved = [poses.solve(fn(i, n)) for i in range(n)]
        if name in winds.LOOPS:
            cape_sim.run(solved, fps, *winds.LOOPS[name], loop=True, calm=winds.CALM.get(name, 0))
        elif name in winds.ONCE:  # el roll conserva su capa enrollada a mano
            wind, flutter, lead_wind, lead = winds.ONCE[name]
            before = [poses.solve(every[k][0](i, every[k][1])) for k, a, b in lead for i in range(a, b)]
            cape_sim.run(solved, fps, wind, flutter, False, before, lead_wind)
        act = bpy.data.actions.new(name)
        act.use_fake_user = True
        rig.animation_data.action = act
        for i in range(n):
            poses.apply(rig, solved[i], i + 1)
            rig["arma"], rig["efecto"] = int(armed), effect_ids.get((name, i), 0)
            for prop in ("arma", "efecto"):
                rig.keyframe_insert(f'["{prop}"]', frame=i + 1)
        act.use_frame_range = True
        act.frame_start, act.frame_end = 1, n
        act["fps_juego"], act["boxeador"] = fps, box
