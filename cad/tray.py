import params as P
import shape
import geo
import back
import joint
from geo import EPS

RIM = P.COLLAR_IN + P.TRAY_GAP
BACK_D = P.TRAY_D0 + P.TRAY_T


def battery_rect():
    length, width, _ = P.BATTERY
    g = P.BATTERY_GAP
    x1 = P.BATTERY_X0 + length + P.BATTERY_LEADS + 2 * g
    return P.BATTERY_X0, x1, P.BATTERY_Y1 - width - 2 * g, P.BATTERY_Y1


def _prism():
    return shape.inner(RIM, floor=P.FLOOR + P.TRAY_GAP)


def _windows():
    g = P.HEADER_WINDOW_GAP
    y0, y1 = P.BATTERY_WIRE_Y
    cuts = [
        geo.box(-11.2, -2.0, 7.5, 20.9, 0.0, geo.FAR),
        geo.box(2.0, 11.6, 7.5, 20.9, 0.0, geo.FAR),
        geo.box(11.0, P.SPEAKER_WIRE_X, 7.5, 12.0, 0.0, geo.FAR),
        _header_box(g, 0.0, P.BATTERY_SEAT_D - P.HEADER_CAP_T),
        geo.radial_box(180.0, 23.2, geo.FAR, 7.0, 0.0, geo.FAR),
        geo.box(-geo.FAR, P.BATTERY_X0 + 2.5, y0, y1, 0.0, geo.FAR),
    ]
    for x, y in P.MICS:
        cuts.append(geo.cyl(3.0, 0.0, geo.FAR, x, y))
        cuts.append(geo.box(x - 30.0, x, y - 2.0, y + 2.0, 0.0, geo.FAR))
    cuts += [joint.hook_tray_cut(), joint.latch_tray_cut()]
    return geo.union(cuts)


def _header_box(margin, d0, d1):
    x0, x1, y0, y1 = P.HEADER_BOX
    return geo.box(x0 - margin, x1 + margin, y0 - margin, y1 + margin, d0, d1)


def _battery_bay():
    x0, x1, y0, y1 = battery_rect()
    t = P.BATTERY_WALL_T
    stop_t, stop_end = P.BATTERY_STOP
    latch_x0, latch_x1 = P.LATCH_X[0] - 1.5, P.LATCH_X[1] + P.LATCH_ROOT_W + 1.0
    seat = [geo.box(x0 + 3.0, x1 - 3.0, y, y + 1.5, BACK_D - EPS, P.BATTERY_SEAT_D) for y in (-6.5, -16.0, -26.5)]
    walls = [
        geo.box(-14.0, 12.0, y1, y1 + P.BATTERY_TOP_WALL_T, BACK_D - EPS, P.BATTERY_TOP_WALL_END_D),
        geo.box(x1, x1 + t, -24.0, -8.0, BACK_D - EPS, P.BATTERY_WALL_END_D),
        geo.box(x0 - t, x0, -26.0, -18.0, BACK_D - EPS, P.BATTERY_WALL_END_D),
        geo.box(x0, latch_x0, y0 - stop_t, y0, BACK_D - EPS, stop_end),
        geo.box(latch_x1, x1, y0 - stop_t, y0, BACK_D - EPS, stop_end),
        _header_box(P.HEADER_WINDOW_GAP + 1.0, BACK_D - EPS, P.BATTERY_SEAT_D),
    ]
    return geo.union(seat + walls)


def build():
    plate = _prism() ^ shape.slab(P.TRAY_D0, BACK_D)
    bay = _battery_bay() ^ _prism() ^ shape.inner(P.WALL + 0.3)
    return (plate + bay) - _windows()
