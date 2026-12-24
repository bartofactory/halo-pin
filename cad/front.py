import manifold3d as m3

import params as P
import shape
import geo
import joint
import button
from geo import EPS


def _cavity():
    hollow = shape.inner(P.FRONT_WALL) ^ shape.slab(P.CAVITY_ROOF, P.SPLIT + EPS)
    return hollow ^ geo.frustum(P.BORE_R, P.CAVITY_ROOF, 40.0)


def lip_zone(margin):
    y0, y1 = P.LIP_Y
    return geo.box(-geo.FAR, geo.FAR, y0 - margin, y1 + margin, 0.0, geo.FAR)


def keep_sectors(button_deg, mic_deg):
    spans = [(a, button_deg) for a in P.BUTTON_ANGLES.values()] + [(a, mic_deg) for a in P.MIC_HOLE_ANGLES]
    return geo.union([geo.sector(a - half, a + half) for a, half in spans])


def _rabbet():
    roof = P.SPLIT - P.LIP_H - P.GROOVE_ROOF_GAP
    inset = P.COLLAR_IN + P.LIP_GAP
    steps = [geo.ring(P.FRONT_WALL, inset + k * P.GROOVE_STEP, roof + k * P.GROOVE_STEP, P.SPLIT + EPS) for k in range(P.GROOVE_STEPS + 1)]
    return (geo.union(steps) ^ lip_zone(0.6)) - keep_sectors(P.BUTTON_KEEP_DEG, P.MIC_KEEP_DEG)


def _usb():
    notch = geo.radial_box(180.0, 20.0, P.USB_NOTCH_R, P.USB_NOTCH_HALF_W, P.GLASS_LIP - EPS, P.SPLIT + EPS)
    w, h = P.USB_PORT
    port = geo.radial_box(180.0, 22.0, geo.FAR, w / 2, P.USB_PORT_D - h / 2, P.SPLIT + EPS)
    return notch + port


def _button(angle):
    w, h = P.BUTTON_CAP
    g = P.BUTTON_HOLE_GAP
    axis = P.BUTTON_AXIS_D
    hole = geo.radial_box(angle, P.BUTTON_TIP_R - 0.2, geo.FAR, w / 2 + g, axis - h / 2 - g, axis + h / 2 + g)
    fg = P.BUTTON_FLANGE_GAP
    d0, d1 = button.flange_span()
    pocket = geo.radial_box(angle, P.BORE_R - 0.5, button.seat_r(angle), P.BUTTON_FLANGE[0] / 2 + fg, d0 - fg, d1 + fg)
    notch_r, notch_w = P.SWITCH_NOTCH
    notch = geo.radial_box(angle, 20.0, notch_r, notch_w, P.GLASS_LIP - EPS, d0)
    return hole + pocket + notch


def mic_hole(angle, side):
    hole = m3.Manifold.cylinder(30.0, P.MIC_HOLE_R, P.MIC_HOLE_R, 24).rotate((0.0, 90.0, 0.0))
    return hole.translate((P.MIC_HOLE_START_R, side * P.MIC_HOLE_PITCH / 2, -P.MIC_HOLE_D)).rotate((0.0, 0.0, angle))


def _mic_holes():
    return geo.union([mic_hole(a, side) for a in P.MIC_HOLE_ANGLES for side in (-1.0, 1.0)])


def build():
    body = shape.outer() ^ shape.slab(0.0, P.SPLIT)
    cuts = [
        geo.cyl(P.GLASS_R + P.POCKET_GAP, -1.0, P.GLASS_LIP),
        geo.cyl(P.BORE_R, P.GLASS_LIP - EPS, P.SPLIT + EPS),
        _cavity(),
        _rabbet(),
        _usb(),
        joint.latch_pocket(),
        _mic_holes(),
    ]
    cuts += [_button(a) for a in P.BUTTON_ANGLES.values()]
    return (body - geo.union(cuts) + joint.hook_bead()) - joint.hook_channel()
