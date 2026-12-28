"""Roll, bloqueo, parry y los tres golpes del combo.

Un cuadro de sprite = 2 steps del juego (igual que attack_1: 10 cuadros = 20 steps).
La hitbox nace en el primer step, por eso el tajo ocurre en los primeros cuadros.
"""
import math

TAU = 2 * math.pi


def _mix(a, b, t):
    if isinstance(a, (tuple, list)):
        return tuple(_mix(x, y, t) for x, y in zip(a, b))
    return a + (b - a) * t if isinstance(a, (int, float)) else a


def keyed(base, keys):
    """Pose continua a partir de claves {cuadro: cambios}; cada clave hereda la anterior."""
    full, cur = [], dict(base)
    for t in sorted(keys):
        cur = {**cur, **keys[t]}
        full.append((t, cur))

    def fn(i, n):
        if i <= full[0][0]:
            return dict(full[0][1])
        for (t0, a), (t1, b) in zip(full, full[1:]):
            if i <= t1:
                k = (i - t0) / (t1 - t0)
                return {q: _mix(a[q], b[q], k) for q in b}
        return dict(full[-1][1])
    return fn


# weapon = (elevacion en grados, desvio lateral, sentido del filo): 0 al frente, 90 arriba, >90 atras.
BASE = dict(yaw=52, hips=(0, 0, .74), hips_rot=(6, 0, 0), spine=(10, 0, 0), chest=(14, 0, 0), head=(8, 0, -8),
            handL=(.17, .10, -.28), handR=(.04, -.22, -.20), elbowL=(.7, .7, -.2), elbowR=(-.8, .4, -.6),
            footL=(.15, -.27, .13, 0, 10), footR=(-.15, .28, .14, 8, -30),
            cape=(14, 24, 32, 34), wave=5, phase=0, fan=3, tilt=0, edge=0, weapon=(10, -.15, 1), haft=0.0)

# Barrido horizontal desde atras, por delante del cuerpo (como el sprite original); termina donde arranca attack_2.
attack_1 = keyed(BASE, {
    0: dict(hips=(0, .06, .73), hips_rot=(2, 0, -22), spine=(4, 0, -38), chest=(4, 0, -54), head=(6, 0, -14), handR=(-.27, .10, .06),
            weapon=(-206, -.75, 1), handL=(.02, -.26, -.10), cape=(12, 20, 26, 28)),
    1: dict(hips=(0, .01, .71), hips_rot=(5, 0, -8), spine=(10, 0, -14), chest=(12, 0, -20), handR=(-.33, -.12, -.12), weapon=(-125, -2.2, 1),
            handL=(.10, -.20, -.16), cape=(20, 32, 38, 34)),
    2: dict(hips=(0, -.06, .69), hips_rot=(8, 0, 10), spine=(16, 0, 18), chest=(20, 0, 24), handR=(-.14, -.37, -.13), weapon=(-34, -.75, 1),
            handL=(.22, .16, -.20), footR=(-.15, .30, .18, 26, -26), cape=(40, 62, 68, 56), phase=1),
    3: dict(hips=(0, -.08, .69), chest=(22, 0, 36), handR=(.05, -.39, -.12), weapon=(-9, .02, 1), cape=(46, 74, 86, 80), phase=2),
    5: dict(chest=(22, 0, 40), handR=(.08, -.37, -.14), weapon=(-10, .14, 1), cape=(32, 50, 64, 68), phase=3),
    9: dict(hips=(0, -.01, .72), hips_rot=(8, 0, 8), spine=(14, 0, 12), chest=(20, 0, 16), handR=(.05, -.29, -.25), weapon=(-26, -.08, 1),
            handL=(.17, .10, -.28), footR=(-.15, .28, .14, 8, -30), cape=(16, 26, 34, 36), phase=4),
})

attack_2 = keyed(BASE, {
    0: dict(hips=(0, .02, .68), hips_rot=(10, 0, 14), spine=(20, 0, 24), chest=(28, 0, 34), handR=(.06, -.20, -.34),
            weapon=(-58, -.10, 1), haft=1.0, cape=(20, 34, 40, 36)),
    1: dict(hips=(0, -.02, .70), chest=(20, 0, 26), handR=(.02, -.36, -.20), weapon=(-24, -.15, 1), cape=(28, 44, 50, 44)),
    2: dict(hips=(0, -.05, .76), hips_rot=(4, 0, 4), spine=(6, 0, 8), chest=(6, 0, 8), handR=(-.02, -.40, .10),
            weapon=(38, -.20, 1), handL=(.20, .16, -.24), cape=(34, 56, 62, 54), phase=1),
    3: dict(hips=(0, -.05, .81), hips_rot=(0, 0, -4), spine=(-2, 0, -8), chest=(-6, 0, -12), handR=(-.06, -.26, .32),
            weapon=(96, -.22, 1), haft=0.0, head=(4, 0, -2), footR=(-.15, .26, .18, 26, -26), cape=(26, 48, 62, 62), phase=2),
    5: dict(chest=(-8, 0, -16), handR=(-.08, -.16, .37), weapon=(122, -.22, 1), cape=(12, 26, 42, 52), phase=3),
    7: dict(hips=(0, -.03, .79), chest=(-4, 0, -14), weapon=(118, -.20, 1), cape=(10, 18, 28, 36), phase=4),
    10: dict(hips=(0, 0, .77), chest=(4, 0, -10), handR=(-.06, -.20, .24), weapon=(100, -.16, 1),
             footR=(-.15, .28, .14, 8, -30), handL=(.17, .10, -.28), cape=(12, 20, 26, 30), phase=5),
})

attack_3 = keyed(BASE, {
    0: dict(hips=(0, .05, .85), hips_rot=(-6, 0, 0), spine=(-10, 0, 0), chest=(-14, 0, -4), head=(4, 0, -6), handR=(.10, -.12, .37),
            weapon=(138, -.04, -1), haft=1.0, footL=(.13, -.16, .24, -8, 8), footR=(-.13, .22, .14, 8, -26),
            elbowR=(-1, -.1, -.2), elbowL=(1, -.1, -.2), cape=(8, 14, 18, 18)),
    1: dict(hips=(0, 0, .82), spine=(-2, 0, 0), chest=(-2, 0, 0), handR=(.10, -.22, .34), weapon=(104, -.04, -1),
            footL=(.13, -.28, .20, -8, 8), cape=(24, 34, 34, 28)),
    2: dict(hips=(0, -.06, .74), hips_rot=(8, 0, 0), spine=(16, 0, 0), chest=(20, 0, 0), handR=(.11, -.36, .12), weapon=(36, -.04, -1),
            footL=(.13, -.38, .14, 0, 8), cape=(50, 72, 78, 66), phase=1),
    3: dict(hips=(0, -.10, .64), hips_rot=(16, 0, 0), spine=(30, 0, 0), chest=(36, 0, 0), handR=(.12, -.36, -.16), weapon=(-22, -.04, -1),
            footR=(-.14, .30, .20, 34, -22), cape=(74, 104, 112, 100), phase=2),
    4: dict(hips=(0, -.11, .585), spine=(36, 0, 0), chest=(44, 0, 0), head=(16, 0, -6), handR=(.12, -.30, -.27), weapon=(-40, -.04, -1),
            footR=(-.14, .33, .20, 38, -22), cape=(78, 118, 134, 130), phase=3),
    6: dict(hips=(0, -.11, .575), handR=(.12, -.29, -.28), weapon=(-43, -.04, -1), cape=(56, 78, 92, 98), phase=4),
    9: dict(hips=(0, -.10, .59), chest=(40, 0, 0), weapon=(-40, -.04, -1), cape=(40, 46, 48, 46), phase=5),
    13: dict(hips=(0, -.02, .72), hips_rot=(8, 0, 0), spine=(14, 0, 0), chest=(18, 0, 0), head=(8, 0, -8), handR=(.07, -.26, -.18),
             weapon=(2, -.10, -1), footL=(.15, -.30, .13, 0, 10), footR=(-.15, .28, .14, 10, -28), cape=(16, 26, 34, 34), phase=6),
})

# Guardia: arma cruzada al frente, la izquierda refuerza el mango.
_GUARD = dict(hips=(0, .04, .72), hips_rot=(8, 0, -8), spine=(14, 0, -6), chest=(18, 0, -4), head=(12, 0, -8), handR=(.07, -.31, -.16),
              weapon=(56, -.42, 1), haft=-1.0, elbowR=(-.8, .2, -1), elbowL=(.8, .2, -1), footL=(.16, -.24, .13, 0, 12), footR=(-.17, .28, .13, 0, -36),
              cape=(10, 18, 26, 32))
block_start = keyed(BASE, {0: {**_GUARD, "hips": (0, .02, .78), "handR": (.05, -.22, -.24), "weapon": (24, -.24, 1), "cape": (20, 30, 34, 30)},
                           1: {**_GUARD, "hips": (0, .05, .70)}})


def block_loop(i, n):
    b = math.sin(TAU * i / n)
    return {**BASE, **_GUARD, "hips": (0, .04, .715 + .006 * b), "phase": TAU * i / n}


parry = keyed({**BASE, **_GUARD}, {
    0: dict(hips=(0, .08, .70), chest=(8, 0, -10), handR=(.09, -.24, -.08), weapon=(88, -.22, 1), cape=(16, 30, 42, 48)),
    1: dict(hips=(0, -.02, .73), chest=(20, 0, 10), handR=(.06, -.38, .04), weapon=(62, -.55, 1), haft=0.0, cape=(34, 54, 60, 54), phase=1),
    2: dict(hips=(0, -.05, .75), chest=(12, 0, -6), handR=(-.14, -.34, .16), weapon=(84, -1.0, 1), handL=(.18, .06, -.26), cape=(36, 60, 70, 66), phase=2),
    3: dict(chest=(8, 0, -16), handR=(-.22, -.24, .20), weapon=(104, -1.0, 1), cape=(26, 46, 60, 62), phase=3),
    5: dict(hips=(0, .0, .73), chest=(12, 0, -20), handR=(-.20, -.14, -.02), weapon=(112, -.7, 1), cape=(16, 28, 36, 40), phase=4),
})

_CROUCH = dict(yaw=62, hips=(0, .04, .50), hips_rot=(34, 0, 0), spine=(54, 0, 0), chest=(70, 0, 0), head=(58, 0, 0),
               handL=(.08, -.26, -.24), handR=(-.08, -.26, -.24), elbowL=(1, .2, 0), elbowR=(-1, .2, 0),
               footL=(.10, -.12, .14, 8, 4), footR=(-.10, .14, .18, 34, -4), cape=(74, 62, 48, 34), wave=0, phase=0, fan=-3,
               tumble=0, ground=1.0)
_TUCK = dict(hips=(0, .10, .42), hips_rot=(38, 0, 0), spine=(74, 0, 0), chest=(108, 0, 0), head=(142, 0, 0),
             handL=(.05, .02, -.36), handR=(-.05, .02, -.36), footL=(.09, -.02, .13, 24, 2), footR=(-.09, .0, .13, 24, -2),
             cape=(102, 58, -6, -66))
roll = keyed(_CROUCH, {0: dict(tumble=6), 1: dict(_TUCK, tumble=55), 7: dict(tumble=325),
                       8: dict({k: _CROUCH[k] for k in _TUCK}, tumble=360)})

# nombre: (funcion, cuadros, cuadros por segundo a 60 steps, boxeador, usa arma)
ANIMS = {
    "roll": (roll, 9, 30, False, False), "block_start": (block_start, 2, 30, False, True),
    "block_loop": (block_loop, 4, 10, False, True), "parry": (parry, 6, 20, False, True),
    "attack_1": (attack_1, 10, 30, False, True),
    "attack_2": (attack_2, 11, 30, False, True), "attack_3": (attack_3, 14, 30, False, True),
}
# (animacion, cuadro) -> largo de la estela en cuadros
TRAILS = {("attack_1", 1): 1.0, ("attack_1", 2): 2.0, ("attack_1", 3): 2.0,
          ("attack_2", 1): 1.0, ("attack_2", 2): 1.8, ("attack_2", 3): 2.0, ("attack_2", 4): 1.2,
          ("attack_3", 1): 1.0, ("attack_3", 2): 1.6, ("attack_3", 3): 2.2, ("attack_3", 4): 2.0}
SPARKS = {("parry", 0): (.20, .2), ("parry", 1): (.27, .5), ("parry", 2): (.13, .9)}
