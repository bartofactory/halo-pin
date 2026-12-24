import params as P
import shape
import geo


def seat_r(angle):
    return geo.radius_at(angle) - P.BUTTON_SEAT_INSET


def flange_span():
    half = P.BUTTON_FLANGE[1] / 2
    centre = P.BUTTON_AXIS_D + P.BUTTON_FLANGE_SHIFT
    return centre - half, centre + half


def build(angle):
    w, h = P.BUTTON_CAP
    axis = P.BUTTON_AXIS_D
    inner = P.BUTTON_TIP_R + P.BUTTON_REST_GAP
    nose_length, nose_d = P.BUTTON_NOSE
    stem = geo.radial_box(angle, inner, geo.FAR, w / 2, axis - h / 2, axis + h / 2)
    stem -= geo.radial_box(angle, 0.0, inner + nose_length, w, 0.0, nose_d)
    stem ^= shape.loft(-P.BUTTON_PROUD)
    fw, _, ft = P.BUTTON_FLANGE
    seat = seat_r(angle)
    d0, d1 = flange_span()
    flange = geo.radial_box(angle, seat - ft, seat, fw / 2, d0, d1)
    return stem + flange
