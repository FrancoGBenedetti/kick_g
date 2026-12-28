"""Salto, caida, aterrizaje, pared y dash (con entrada y salida)."""
import math
from combat_anims import keyed

TAU = 2 * math.pi

_AIR = dict(yaw=48, hips=(0, 0, .88), hips_rot=(8, 0, 0), spine=(10, 0, 0), chest=(12, 0, 0), head=(6, 0, -8),
            handL=(.24, .20, -.24), handR=(-.24, .24, -.22), elbowL=(.4, 1, 0), elbowR=(-.4, 1, 0),
            footL=(.10, -.18, .50, 18, 6), footR=(-.10, .34, .44, 78, -4), cape=(0, 0, 0, 0))
_FALL = dict(yaw=42, hips=(0, .02, .80), hips_rot=(16, 0, 0), spine=(24, 0, 0), chest=(30, 0, 0), head=(18, 0, -4),
             handL=(.30, .16, .04), handR=(-.30, .20, .06), elbowL=(.3, .6, 1), elbowR=(-.3, .6, 1),
             footL=(.12, -.20, .34, 8, 6), footR=(-.10, .26, .27, 54, -6))

# Empuja con la pierna de atras, sube la rodilla y recoge el talon; nunca cuelga una pierna recta.
jump = keyed(_AIR, {
    0: dict(hips=(0, -.03, .88), hips_rot=(12, 0, 0), spine=(8, 0, 0), chest=(4, 0, 0), head=(-6, 0, -8), handL=(.18, -.16, -.26), handR=(-.18, .30, -.24),
            footL=(.10, -.16, .36, 24, 6), footR=(-.10, .28, .22, 62, -4)),
    1: dict(hips=(0, -.02, .88), spine=(6, 0, 0), chest=(4, 0, 0), head=(-2, 0, -8), handL=(.20, -.12, -.20), handR=(-.20, .32, -.18),
            footL=(.10, -.24, .50, 6, 6), footR=(-.10, .36, .34, 76, -4)),
    3: dict(hips=(0, 0, .87), spine=(12, 0, 0), chest=(14, 0, 0), head=(6, 0, -8), handL=(.25, .10, -.20), handR=(-.25, .28, -.16),
            footL=(.10, -.17, .53, 22, 6), footR=(-.10, .37, .47, 88, -4)),
    5: dict(hips=(0, .01, .84), hips_rot=(13, 0, 0), spine=(18, 0, 0), chest=(22, 0, 0), head=(13, 0, -6), handL=(.29, .15, -.08), handR=(-.29, .22, -.06),
            footL=(.11, -.18, .45, 16, 6), footR=(-.10, .33, .39, 74, -5)),
})
fall_start = keyed({**_AIR, **jump(5, 6)}, {0: dict(handL=(.30, .16, -.03), handR=(-.30, .20, -.01)), 3: _FALL})


def fall(i, n):
    """Pedalea apenas en el aire, buscando el suelo con el pie de adelante."""
    s, c = math.sin(TAU * i / n), math.cos(TAU * i / n)
    return {**_AIR, **_FALL, "handL": (.30, .16, .04 + .03 * s), "handR": (-.30, .20, .06 + .03 * c),
            "footL": (.12, -.20 + .03 * c, .34 + .02 * s, 8 + 4 * s, 6), "footR": (-.10, .26 - .03 * c, .27 - .02 * s, 54, -6)}


# Salto dash: zancada larga con brazos opuestos, recoge las piernas y estira la de adelante para caer.
dash_jump = keyed({**_AIR, "yaw": 58}, {
    0: dict(hips=(0, -.02, .74), hips_rot=(36, 0, 6), spine=(42, 0, -4), chest=(46, 0, -14), head=(8, 0, -14), handL=(.14, .38, -.04), handR=(-.10, -.30, -.16),
            elbowL=(.5, .2, 1), elbowR=(-.6, .2, -1), footL=(.10, -.26, .40, 4, 4), footR=(-.10, .46, .24, 66, -4)),
    1: dict(hips=(0, -.02, .82), hips_rot=(28, 0, 8), spine=(32, 0, -4), chest=(36, 0, -16), head=(4, 0, -14), handR=(-.08, -.36, -.04), handL=(.16, .38, .02),
            footL=(.10, -.32, .50, -8, 4), footR=(-.10, .48, .40, 84, -4)),
    3: dict(hips=(0, 0, .82), hips_rot=(30, 0, 4), spine=(36, 0, 0), chest=(42, 0, -8), head=(8, 0, -14), handR=(-.14, -.26, -.14), handL=(.20, .34, .02),
            footL=(.10, -.20, .52, 16, 4), footR=(-.10, .42, .52, 98, -4)),
    5: dict(hips=(0, .01, .80), hips_rot=(26, 0, 0), spine=(34, 0, 0), chest=(40, 0, 0), handR=(-.26, .02, -.10), handL=(.27, .24, .04),
            footL=(.10, -.22, .43, 10, 5), footR=(-.10, .38, .41, 80, -5)),
    7: {**_FALL, "yaw": 50, "footL": (.11, -.28, .34, -4, 6), "footR": (-.10, .30, .30, 60, -6)},
})


_STAND = dict(yaw=17, hips=(0, 0, .845), hips_rot=(0, 0, 0), spine=(0, 0, 0), chest=(-1, 0, 0), head=(3, 0, 10),
              handL=(.095, -.01, -.41), handR=(-.095, -.01, -.41), footL=(.180, -.02, .13, 0, 40), footR=(-.165, .02, .13, 0, -22))
land = keyed({**_AIR, **_STAND}, {
    0: dict(yaw=38, hips=(0, .05, .66), hips_rot=(24, 0, 0), spine=(28, 0, 0), chest=(30, 0, 0), head=(20, 0, 0), handL=(.27, .10, -.20), handR=(-.27, .14, -.18),
            footL=(.16, -.10, .13, 0, 16), footR=(-.15, .10, .14, 6, -14)),
    1: dict(hips=(0, .06, .60), chest=(34, 0, 0), handL=(.24, .04, -.28), handR=(-.24, .08, -.27)),
    3: dict(yaw=28, hips=(0, .03, .74), hips_rot=(12, 0, 0), spine=(14, 0, 0), chest=(14, 0, 0), head=(10, 0, 5), handL=(.16, .02, -.36), handR=(-.16, .04, -.36),
            footL=(.17, -.06, .13, 0, 28), footR=(-.16, .06, .13, 0, -18)),
    5: _STAND,
})

_DASH = dict(yaw=62, hips=(0, .02, .47), hips_rot=(46, 0, 0), spine=(58, 0, 0), chest=(66, 0, 0), head=(12, 0, -16),
             handL=(.12, .37, .02), handR=(-.12, .37, 0), elbowL=(.5, .2, 1), elbowR=(-.5, .2, 1),
             footL=(.10, -.10, .16, 12, 6), footR=(-.10, .56, .18, 58, -4), cape=(0, 0, 0, 0))
_GATHER = {**_DASH, "hips": (0, .04, .54), "hips_rot": (36, 0, 0), "spine": (46, 0, 0), "chest": (54, 0, 0), "head": (14, 0, -14),
           "handL": (.17, .28, -.16), "handR": (-.17, .30, -.16), "footL": (.10, -.08, .15, 6, 6), "footR": (-.10, .24, .17, 34, -4)}
dash_start = keyed(_GATHER, {0: {}, 2: _DASH})
dash_end = keyed(_DASH, {-1: {}, 1: _GATHER})


def dash(i, n):
    s = math.sin(TAU * i / n)
    return {**_DASH, "hips": (0, .02, .47 + .006 * s), "chest": (66 + s, 0, 0), "handL": (.12, .37, .02 + .012 * s)}


def wallslide(i, n):
    """De cara al muro (derecha): mano y pie apoyados, capa hacia arriba."""
    s = math.sin(TAU * i / n)
    return dict(yaw=62, hips=(0, .06, .90 + .004 * s), hips_rot=(-4, 0, 0), spine=(-2, 0, 0), chest=(2, 0, 0), head=(4, 0, -40),
                handL=(.05, -.30, .22), handR=(-.12, -.18, -.28), elbowL=(.7, .3, -1), footL=(.10, -.20, .58, -40, 4),
                footR=(-.09, -.10, .24, 10, -4))


# nombre: (funcion, cuadros, fps en el juego, usa guantes, usa arma)
ANIMS = {
    "jump": (jump, 6, 20, False, False), "fall_start": (fall_start, 6, 20, False, False), "fall": (fall, 6, 12, False, False),
    "land": (land, 10, 30, False, False), "wallslide": (wallslide, 6, 12, False, False),
    "dash_jump": (dash_jump, 8, 12, False, False),
    "dash_start": (dash_start, 2, 30, False, False), "dash_loop": (dash, 5, 12, False, False), "dash_end": (dash_end, 2, 30, False, False),
}
