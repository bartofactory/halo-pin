import numpy as np

import params as P
import shape
import geo
from geo import EPS

AXIS_Y = shape.TOP_Y
AXIS_D = P.SPLIT


def _arc(r0, r1, a0, a1):
    angles = np.linspace(a0, a1, 24) * P.D
    outer = [(AXIS_Y - r1 * np.cos(a), AXIS_D - r1 * np.sin(a)) for a in angles]
    inner = [(AXIS_Y - r0 * np.cos(a), AXIS_D - r0 * np.sin(a)) for a in angles[::-1]]
    return outer + inner


def hook_finger():
    r0, r1 = P.HOOK_R
    w = P.HOOK_HALF_W
    finger = geo.profile_x(_arc(r0, r1, -8.0, P.HOOK_TIP_DEG), -w, w)
    root = geo.box(-w, w, AXIS_Y - r1, AXIS_Y, P.SPLIT, P.SPLIT + P.HOOK_ROOT_D)
    return finger + (root ^ shape.outer())


def hook_bead():
    w = P.HOOK_HALF_W + P.HOOK_CHEEK
    bead = geo.profile_x(_arc(0.0, P.HOOK_R[0] - P.HOOK_GAP, 0.0, 100.0), -w, w)
    return bead ^ shape.outer() ^ shape.slab(0.0, P.SPLIT)


def hook_channel():
    r0, r1 = P.HOOK_R
    w = P.HOOK_HALF_W + P.HOOK_SIDE_GAP
    return geo.profile_x(_arc(r0 - P.HOOK_GAP, r1 + P.HOOK_GAP, -1.0, P.HOOK_TIP_DEG + 4.0), -w, w)


def hook_tray_cut():
    w = P.HOOK_HALF_W + 1.0
    return geo.box(-w, w, AXIS_Y - P.HOOK_R[1] - 0.6, geo.FAR, 0.0, geo.FAR)


def latch_arm():
    x0, x1 = P.LATCH_X
    lo, hi = P.LATCH_LIFT
    d0, d1 = P.LATCH_D
    arm = geo.floor_box(x0, x1 + EPS, d0, d1, lo, hi)
    root = geo.floor_box(x1, x1 + P.LATCH_ROOT_W, d0, d1, lo, hi)
    foot = geo.floor_box(x1, x1 + P.LATCH_ROOT_W, P.SPLIT, d1, P.FLOOR - 0.1, lo + EPS)
    return arm + root + foot


def latch_barb():
    x0 = P.LATCH_X[0]
    x1 = x0 + P.LATCH_BARB_W
    lo = P.LATCH_LIFT[0]
    b0, b1 = P.LATCH_BARB_D
    top = P.LATCH_STRIP_TOP + 0.1
    block = geo.floor_box(x0, x1, b0, b1, top, lo + 0.1)
    catch = geo.floor_box(x0, x1, b1 - 0.3, b1, P.LATCH_BARB_BOTTOM, top + EPS)
    nose = geo.floor_box(x0, x1, b0, b0 + 0.1, top - 0.05, top + EPS)
    return block + (catch + nose).hull()


def latch_pocket():
    x0, x1 = P.LATCH_X
    hi = P.LATCH_LIFT[1]
    pocket = geo.floor_box(x0 - 0.6, x1 + P.LATCH_ROOT_W + 0.4, P.LATCH_D[0] - 0.3, P.SPLIT + EPS, P.FLOOR - P.LATCH_RELIEF, hi + P.LATCH_TRAVEL)
    b0, b1 = P.LATCH_BARB_D
    wa, wb = x0 - 0.7, x0 + P.LATCH_BARB_W + 0.7
    edge = b1 + P.LATCH_CATCH_GAP
    window = geo.floor_box(wa, wb, b0 - 0.3, edge, -1.0, P.FLOOR + EPS)
    strip = geo.floor_box(wa, wb, edge - EPS, P.SPLIT + EPS, P.LATCH_STRIP_TOP, P.FLOOR + EPS)
    reach, depth = P.LATCH_SCOOP
    scoop = geo.floor_box(wa, wb, b0 - 0.3 - reach, b0 - 0.3 + EPS, -1.0, depth)
    return pocket + window + strip + scoop


def latch_tray_cut():
    x0, x1 = P.LATCH_X
    return geo.floor_box(x0 - 0.8, x1 + P.LATCH_ROOT_W + 0.8, 0.0, geo.FAR, -1.0, P.LATCH_LIFT[1] + 0.8)
