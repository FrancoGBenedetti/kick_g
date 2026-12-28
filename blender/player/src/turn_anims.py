"""Inercia al correr: cambio de sentido y frenada de alguien fuerte, que clava los pies y aguanta.

El peso lo absorben las piernas; el tronco casi no cede y los punos quedan cerrados junto al cuerpo.
run_turn dura lo mismo que el giro del juego (TURN_STEPS = 10 steps, 5 cuadros a 30 fps). Se dibuja ya mirando
al lado nuevo: por eso el yaw parte en el lado contrario. El pie derecho queda clavado y el cuerpo pivotea
sobre el; en 3D el yaw lo pone el juego (TURN_YAW).
"""
from combat_anims import keyed
from move_anims import _STAND

_BASE = dict(yaw=-62, hips=(0, .06, .71), hips_rot=(4, 0, 4), spine=(4, 0, 2), chest=(5, 0, 0), head=(9, 0, 6),
             handL=(.13, -.10, -.25), handR=(-.12, -.17, -.19), elbowL=(.6, 1, -.1), elbowR=(-.6, 1, -.1),
             footL=(.12, .20, .15, 14, 10), footR=(-.11, -.36, .13, -5, -8), cape=(0, 0, 0, 0))

run_turn = keyed(_BASE, {
    0: {},
    # aguanta: la rodilla de adelante cede y el tronco apenas se va hacia atras
    1: dict(yaw=-56, hips=(0, .09, .65), hips_rot=(0, 0, 10), spine=(-3, 0, 10), chest=(-5, 0, 14), head=(8, 0, 26),
            footL=(.14, .19, .14, 6, 14), footR=(-.13, -.37, .13, 0, -14)),
    2: dict(yaw=-5, hips=(-.02, .02, .63), hips_rot=(12, 0, 10), spine=(14, 0, 14), chest=(16, 0, 18), head=(9, 0, 22), handL=(.14, -.02, -.25), handR=(-.10, -.20, -.15),
            footL=(.16, -.04, .18, 6, 12), footR=(-.30, .02, .13, 0, -40)),
    3: dict(yaw=48, hips=(0, -.03, .68), hips_rot=(20, 0, 0), spine=(26, 0, 6), chest=(30, 0, 16), head=(11, 0, -4), handL=(.13, .16, -.20), handR=(.02, -.24, -.02),
            footL=(.09, -.30, .24, -2, 5), footR=(-.16, .38, .17, 32, -16)),
    4: dict(yaw=62, hips=(0, -.01, .74), hips_rot=(18, 0, -6), spine=(24, 0, 4), chest=(28, 0, 18), head=(10, 0, -12), handL=(.13, .20, -.17), handR=(.05, -.24, .06),
            footL=(.075, -.35, .16, -10, 4), footR=(-.08, .52, .30, 70, -4)),
})

run_stop = keyed({**_BASE, "yaw": 62}, {
    # planta los dos pies y absorbe con las rodillas; el tronco se frena derecho, sin mecerse
    0: dict(hips=(0, .03, .74), hips_rot=(8, 0, 0), spine=(8, 0, 0), chest=(9, 0, 4), head=(9, 0, -8), handL=(.13, .02, -.27), handR=(-.12, -.16, -.20),
            footL=(.13, -.32, .14, -8, 8), footR=(-.12, .22, .17, 24, -10)),
    1: dict(yaw=56, hips=(0, .04, .70), hips_rot=(2, 0, 0), spine=(1, 0, 0), chest=(1, 0, 0), head=(8, 0, -6), handL=(.15, -.04, -.27), handR=(-.14, -.10, -.25),
            footL=(.15, -.30, .13, 0, 14), footR=(-.14, .19, .14, 8, -14)),
    3: dict(yaw=42, hips=(0, .01, .75), hips_rot=(4, 0, 0), spine=(4, 0, 0), chest=(5, 0, 0), head=(6, 0, 0), handL=(.13, 0, -.34), handR=(-.13, 0, -.34),
            footL=(.16, -.18, .13, 0, 24), footR=(-.15, .11, .13, 0, -18)),
    6: _STAND,
})

ANIMS = {"run_turn": (run_turn, 5, 30, False, False), "run_stop": (run_stop, 7, 30, False, False)}
