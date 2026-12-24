import params as P
import geo
from geo import EPS


def build():
    outer_r, height = P.SEAT_RING
    ring = geo.cyl(outer_r, 0.0, height)
    pocket = geo.cyl(P.GLASS_R + P.POCKET_GAP, -1.0, P.GLASS_LIP)
    bore = geo.cyl(P.BORE_R, P.GLASS_LIP - EPS, height + 1.0)
    notch = geo.radial_box(180.0, 20.0, P.USB_NOTCH_R, P.USB_NOTCH_HALF_W, P.GLASS_LIP - EPS, height + 1.0)
    return ring - (pocket + bore + notch)
