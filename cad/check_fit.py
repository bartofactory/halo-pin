import itertools

import numpy as np

import params as P
import shape
import build
import board
import back
import joint

LIFT_OFF_DEG = 36.0
PULL_STEPS = [0.25, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0, 9.0, 14.0, 25.0]
OPEN_ANGLES = [0.5, 1, 2, 3, 4, 6, 8, 10, 13, 16, 20, 25, 30, 36, 42]


def components():
    return {
        "glass": board.glass(),
        "board": board.body(),
        "components": board.components(),
        "battery": board.battery(),
        "speaker": board.speaker(),
        "usb_plug": board.usb_plug(),
    }


def interferences(solids):
    found = []
    for a, b in itertools.combinations(solids, 2):
        common = solids[a] ^ solids[b]
        if common.volume() > 0.05:
            found.append((a, b, common.volume(), common.bounding_box()))
    return found


def pivot():
    return np.array([0.0, joint.AXIS_Y, -joint.AXIS_D])


def swing(solid, degrees):
    p = pivot()
    return solid.translate(tuple(-p)).rotate((degrees, 0.0, 0.0)).translate(tuple(p))


def closing_sweep(parts):
    moving = back.build(with_barb=False) + board.speaker()
    fixed = parts["frontale"] + parts["baia"] + board.battery() + board.components() + board.body()
    for name in parts:
        if name.startswith("tasto"):
            fixed += parts[name]
    return [(a, (swing(moving, a) ^ fixed).volume(), (swing(moving, a) ^ fixed).bounding_box()) for a in OPEN_ANGLES]


def pull_away(parts, degrees=LIFT_OFF_DEG):
    moving = swing(back.build() + board.speaker(), degrees)
    fixed = parts["frontale"] + parts["baia"] + board.battery() + board.components() + board.body()
    return [(t, (moving.translate((0.0, 0.0, -t)) ^ fixed).volume()) for t in PULL_STEPS]
