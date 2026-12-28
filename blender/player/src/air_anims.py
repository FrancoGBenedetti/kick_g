"""Ataques en el aire: el combo de lanza saltando y la estocada hacia abajo con rebote.

El combo aereo usa el mismo recorrido de brazos y lanza que el de suelo (y los mismos cuadros),
asi en el juego se puede aterrizar o despegar a mitad de un golpe sin que la lanza salte.
"""
import math
from combat_anims import BASE, TAU, TRAILS as GROUND_TRAILS, attack_1, attack_2, attack_3, keyed


def _airborne(attack, legs):
    """Conserva torso, brazos y lanza de un golpe de suelo y cambia cadera y piernas."""
    fly = keyed({}, legs)
    return lambda i, n: {**attack(i, n), **fly(i, n)}


_LEGS = dict(hips=(0, 0, .86), footL=(.11, -.20, .48, 14, 6), footR=(-.11, .35, .43, 78, -6))

air_attack_1 = _airborne(attack_1, {
    0: dict(hips=(0, .04, .86), footL=(.11, -.18, .53, 20, 6), footR=(-.11, .33, .40, 72, -6)),
    2: dict(hips=(0, -.03, .85), footL=(.12, -.12, .44, 26, 8), footR=(-.12, .42, .48, 88, -8)),
    5: dict(hips=(0, -.03, .85), footL=(.12, -.14, .43, 24, 8), footR=(-.12, .42, .50, 90, -8)),
    9: _LEGS,
})
air_attack_2 = _airborne(attack_2, {
    0: dict(hips=(0, .02, .82), footL=(.11, -.22, .54, 12, 6), footR=(-.11, .26, .46, 74, -6)),
    3: dict(hips=(0, -.02, .86), footL=(.11, -.12, .37, 32, 6), footR=(-.11, .36, .34, 72, -6)),
    6: dict(hips=(0, -.02, .86), footL=(.11, -.13, .39, 30, 6), footR=(-.11, .37, .37, 76, -6)),
    10: _LEGS,
})
air_attack_3 = _airborne(attack_3, {
    0: dict(hips=(0, .03, .86), footL=(.11, .04, .38, 56, 6), footR=(-.11, .38, .46, 88, -6)),
    1: dict(hips=(0, .01, .86), footL=(.11, -.08, .42, 40, 6), footR=(-.11, .38, .46, 86, -6)),
    3: dict(hips=(0, -.06, .84), footL=(.12, -.30, .52, 2, 8), footR=(-.12, .24, .44, 70, -8)),
    6: dict(hips=(0, -.06, .83), footL=(.12, -.29, .50, 4, 8), footR=(-.12, .27, .44, 72, -8)),
    13: _LEGS,
})

# Estocada hacia abajo: dos manos en el asta, lanza vertical bajo el cuerpo y piernas abiertas (spr_player_air_down_attack).
_DIVE = {**BASE, **dict(yaw=32, hips=(0, .03, .95), hips_rot=(12, 0, 0), spine=(22, 0, 0), chest=(32, 0, 0), head=(30, 0, 4),
                        handR=(.06, -.18, -.42), elbowR=(-1, .1, -.3), elbowL=(1, .1, -.3), weapon=(-90, 0, 1), haft=1.0,
                        footL=(.40, -.16, .44, -4, 40), footR=(-.40, .20, .42, 34, -40), kneeL=(1, -1, .4), kneeR=(-1, -1, .4))}
air_down_start = keyed(_DIVE, {
    0: dict(hips=(0, .02, .90), spine=(6, 0, 0), chest=(4, 0, 0), head=(14, 0, 0), handR=(.08, -.32, .02), weapon=(-52, 0, 1),
            footL=(.18, -.20, .52, 16, 14), footR=(-.18, .24, .50, 66, -14)),
    1: dict(spine=(10, 0, 0), chest=(10, 0, 0), handR=(.07, -.28, .06), weapon=(-82, 0, 1), footL=(.26, -.20, .54, 10, 26), footR=(-.26, .22, .52, 54, -26)),
    2: _DIVE,
})
# Rebote: la lanza se clava, el cuerpo se comprime, sube con las piernas recogidas y vuelve a apuntar.
air_down_bounce = keyed(_DIVE, {
    0: dict(hips=(0, .03, .88), spine=(30, 0, 0), chest=(42, 0, 0), handR=(.06, -.24, -.30), footL=(.36, -.18, .50, 4, 36), footR=(-.36, .20, .50, 44, -36)),
    2: dict(hips=(0, .02, .92), hips_rot=(4, 0, 0), spine=(8, 0, 0), chest=(8, 0, 0), head=(20, 0, 0), handR=(.07, -.24, -.30), weapon=(-84, 0, 1),
            footL=(.18, -.18, .56, 18, 16), footR=(-.18, .24, .54, 70, -16)),
    5: dict(hips=(0, .02, .92), spine=(8, 0, 0), chest=(6, 0, 0), handR=(.07, -.29, -.02), weapon=(-86, 0, 1), footL=(.22, -.18, .56, 16, 20), footR=(-.22, .22, .55, 66, -20)),
    8: _DIVE,
})


def air_down(i, n):
    s, c = math.sin(TAU * i / n), math.cos(TAU * i / n)
    return {**_DIVE, "hips": (0, .03, .95 + .006 * s), "footL": (.40, -.16 + .015 * c, .44 + .02 * s, -4 + 4 * s, 40),
            "footR": (-.40, .20, .42 + .02 * c, 34 + 4 * c, -40)}


# nombre: (funcion, cuadros, cuadros por segundo a 60 steps, boxeador, usa arma)
ANIMS = {
    "air_attack_1": (air_attack_1, 10, 30, False, True), "air_attack_2": (air_attack_2, 11, 30, False, True),
    "air_attack_3": (air_attack_3, 14, 30, False, True), "air_down_start": (air_down_start, 7, 30, False, True),
    "air_down": (air_down, 6, 15, False, True), "air_down_bounce": (air_down_bounce, 14, 30, False, True),
}
TRAILS = {(f"air_{name}", i): span for (name, i), span in GROUND_TRAILS.items()}
