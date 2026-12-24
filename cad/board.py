import params as P
import geo
import back
import tray


def glass():
    return geo.cyl(P.GLASS_R, 0.0, P.GLASS_LIP)


def body():
    return geo.cyl(P.PCB_R, P.GLASS_LIP, P.PCB_BACK)


def components():
    parts = [geo.cyl(22.3, P.PCB_BACK, P.PCB_BACK + 2.1)]
    parts += [geo.cyl(P.STANDOFF_R, P.PCB_BACK, P.STANDOFF_END, x, y) for x, y in P.STANDOFFS]
    parts.append(geo.radial_box(180.0, 15.5, P.USB_TIP_R, P.USB_HALF_W, P.PCB_BACK, P.PCB_BACK + P.USB_H))
    for x0, x1, y0, y1 in P.JST_BOXES:
        parts.append(geo.box(x0, x1, y0, y1, P.PCB_BACK, P.JST_END))
        parts.append(geo.box(x0, x1, 8.0, y0, P.PCB_BACK, P.JST_END))
    x0, x1, y0, y1 = P.HEADER_BOX
    parts.append(geo.box(x0, x1, y0, y1, P.PCB_BACK, P.HEADER_END))
    for angle in P.BUTTON_ANGLES.values():
        parts.append(geo.radial_box(angle, 19.0, P.BUTTON_TIP_R, 2.2, P.PCB_BACK, P.PCB_BACK + 1.8))
    return geo.union(parts)


def usb_plug():
    return geo.radial_box(180.0, P.USB_TIP_R + 0.5, 45.0, 6.2, P.USB_PORT_D - 3.25, P.USB_PORT_D + 3.25)


def battery():
    x0, x1, y0, y1 = tray.battery_rect()
    g = P.BATTERY_GAP
    return geo.box(x0 + g, x1 - g, y0 + g, y1 - g, P.BATTERY_SEAT_D, P.BATTERY_SEAT_D + P.BATTERY[2])


def speaker():
    x0, x1, y0, y1 = back.speaker_rect()
    g = P.SPEAKER_GAP
    return geo.box(x0 + g, x1 - g, y0 + g, y1 - g, P.SPEAKER_FACE_D, P.SPEAKER_FACE_D + P.SPEAKER[2])
