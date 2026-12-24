import params as P
import shape
import geo
import front
import joint
from geo import EPS

BUTTON_CLEAR_DEG = 12.0


def speaker_rect():
    length, width, _ = P.SPEAKER
    g = P.SPEAKER_GAP
    x0 = P.SPEAKER_X - length / 2 - g
    return x0, x0 + length + 2 * g, P.SPEAKER_Y0, P.SPEAKER_Y0 + width + 2 * g


def speaker_back_d():
    return P.SPEAKER_FACE_D + P.SPEAKER[2] + 0.1


def _usb_cut():
    w, h = P.USB_PORT
    return geo.radial_box(180.0, 22.0, geo.FAR, w / 2, P.SPLIT - P.LIP_H - 0.5, P.USB_PORT_D + h / 2)


def _lip():
    lip = geo.ring(P.FRONT_WALL + P.LIP_GAP, P.COLLAR_IN, P.SPLIT - P.LIP_H, P.SPLIT + EPS) ^ front.lip_zone(0.0)
    return lip - front.keep_sectors(BUTTON_CLEAR_DEG, P.MIC_KEEP_DEG + 1.5)


def _collar():
    collar = geo.ring(P.WALL - EPS, P.COLLAR_IN, P.SPLIT, P.SPLIT + P.COLLAR_H)
    collar ^= geo.box(-geo.FAR, geo.FAR, P.COLLAR_MIN_Y, geo.FAR, 0.0, geo.FAR)
    return collar - geo.sector(180.0 - P.USB_CLEAR_DEG, 180.0 + P.USB_CLEAR_DEG)


def _pads():
    d0 = P.TRAY_D0 + P.TRAY_T + 0.05
    pads = []
    for a in P.PAD_ANGLES:
        r = geo.radius_at(a)
        pads.append(geo.radial_box(a, r - P.COLLAR_IN - P.PAD_DEPTH, r, P.PAD_HALF_W, d0, P.SPLIT + P.COLLAR_H + 1.5))
    return geo.union(pads) ^ shape.inner(P.WALL - EPS)


def _speaker_frame():
    x0, x1, y0, y1 = speaker_rect()
    t, ledge = P.SPEAKER_WALL_T, P.SPEAKER_LEDGE
    seat = speaker_back_d()
    frame = geo.box(x0 - t, x1 + t, y0 - t, y1 + t, P.SPEAKER_WALL_D, geo.FAR)
    frame -= geo.box(x0, x1, y0, y1, 0.0, seat)
    frame -= geo.box(x0 + ledge, x1 - ledge, y0 + ledge, y1 - ledge, 0.0, geo.FAR)
    mid = (y0 + y1) / 2
    frame -= geo.box(x1 - EPS, x1 + t + EPS, mid - 2.5, mid + 2.5, 0.0, seat)
    rib, half = P.SPEAKER_RIB[0], P.SPEAKER_RIB[1] / 2
    ribs = [geo.box(cx - half, cx + half, y, y + rib, P.SPEAKER_WALL_D, seat) for cx in (-8.0, 8.0) for y in (y0, y1 - rib)]
    return (frame + geo.union(ribs)) ^ shape.inner(P.WALL - EPS)


def _battery_ribs():
    y0, y1 = P.BATTERY_RIB_Y
    half = P.BATTERY_RIB_T / 2
    face = P.BATTERY_SEAT_D + P.BATTERY[2] + P.BATTERY_BACK_GAP
    ribs = [geo.box(x - half, x + half, y0, y1, face, geo.FAR) for x in P.BATTERY_RIBS_X]
    return geo.union(ribs) ^ shape.inner(P.WALL - EPS)


def _grille():
    count, width, length, pitch = P.GRILLE
    x0, x1, y0, y1 = speaker_rect()
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    slots = []
    for i in range(count):
        x = cx + (i - (count - 1) / 2) * pitch
        slots.append(geo.box(x - width / 2, x + width / 2, cy - length / 2, cy + length / 2, speaker_back_d() - 0.2, geo.FAR))
    return geo.union(slots)


def build(with_barb=True):
    body = shape.outer() ^ shape.slab(P.SPLIT, geo.FAR)
    shell = body - (shape.inner(P.WALL) ^ shape.slab(P.SPLIT - EPS, geo.FAR))
    added = [shell, _collar(), _lip(), _pads(), _speaker_frame(), _battery_ribs(), joint.latch_arm(), joint.hook_finger()]
    if with_barb:
        added.append(joint.latch_barb())
    solid = geo.union(added)
    return solid - geo.union([_usb_cut(), _grille()])
