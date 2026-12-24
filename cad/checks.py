import numpy as np
import manifold3d as m3

import params as P
import shape
import geo
import back
import front
import board
import joint
import check_fit
import stability
import thickness

SWEEP = np.arange(0.5, 44.5, 1.0)


def parts_valid(parts):
    rows = []
    for name, solid in parts.items():
        ok = solid.status() == m3.Error.NoError and len(solid.decompose()) == 1 and solid.volume() > 0
        rows.append((f"{name} is one valid solid", ok, f"{solid.volume() / 1000:.2f} cm3"))
    return rows


def closed_fit(parts):
    solids = {**parts, **check_fit.components()}
    found = check_fit.interferences(solids)
    rib_depth = back.speaker_back_d() - P.SPEAKER_WALL_D
    allowance = 4 * P.SPEAKER_RIB[1] * (P.SPEAKER_RIB[0] - P.SPEAKER_GAP) * rib_depth * 1.2
    crush = [f for f in found if {f[0], f[1]} == {"dorso", "speaker"} and f[2] < allowance]
    other = [f for f in found if f not in crush]
    detail = ", ".join(f"{a}/{b} {v:.2f}" for a, b, v, _ in other) or "none"
    return [
        ("no interference when closed", not other, detail),
        ("speaker crush ribs bite", len(crush) == 1, f"{crush[0][2]:.2f} mm3" if crush else "missing"),
    ]


def clearances(parts):
    gaps = [
        ("board edge to bore", parts["frontale"].min_gap(board.body(), 3.0), 0.3),
        ("components to tray", parts["baia"].min_gap(board.components(), 3.0), 0.05),
        ("components to back shell", parts["dorso"].min_gap(board.components(), 3.0), 0.5),
        ("battery to back shell ribs", parts["dorso"].min_gap(board.battery(), 3.0), 0.25),
        ("speaker to battery", board.speaker().min_gap(board.battery(), 5.0), 1.0),
        ("usb plug to front shell", parts["frontale"].min_gap(board.usb_plug(), 3.0), 0.2),
        ("usb plug to back shell", parts["dorso"].min_gap(board.usb_plug(), 3.0), 0.2),
    ]
    return [(name, gap >= limit, f"{gap:.2f} mm, min {limit}") for name, gap, limit in gaps]


def opening(parts):
    moving = back.build(with_barb=False) + board.speaker()
    fixed = m3.Manifold.batch_boolean(
        [parts[n] for n in parts if n != "dorso"] + [board.battery(), board.components(), board.body()], m3.OpType.Add
    )
    worst = max((check_fit.swing(moving, a) ^ fixed).volume() for a in SWEEP)
    away = max(v for _, v in check_fit.pull_away(parts))
    return [
        ("back shell swings 0 to 44 deg freely", worst < 0.02, f"worst overlap {worst:.3f} mm3"),
        (f"back shell pulls straight off at {check_fit.LIFT_OFF_DEG:.0f} deg", away < 0.02, f"worst overlap {away:.3f} mm3"),
    ]


def buttons(parts):
    rows = []
    others = parts["frontale"] + parts["dorso"] + parts["baia"] + board.body() + board.glass()
    for name, angle in P.BUTTON_ANGLES.items():
        radial = np.array([np.cos(angle * P.D), np.sin(angle * P.D), 0.0])
        cap = parts[f"tasto_{name}"]
        pressed = max((cap.translate(tuple(-radial * step)) ^ others).volume() for step in (0.2, 0.4, 0.55, 0.7))
        pulled = (cap.translate(tuple(radial * 0.6)) ^ parts["frontale"]).volume()
        rows.append((f"{name} cap travels 0.7 mm freely", pressed < 0.02, f"{pressed:.3f} mm3"))
        rows.append((f"{name} cap cannot fall out", pulled > 0.3, f"{pulled:.2f} mm3 blocked"))
    return rows


def sound(parts):
    count, width, length, pitch = P.GRILLE
    x0, x1, y0, y1 = back.speaker_rect()
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    blocked = 0.0
    for i in range(count):
        x = cx + (i - (count - 1) / 2) * pitch
        probe = geo.box(x - width / 2 + 0.1, x + width / 2 - 0.1, cy - length / 2 + 0.1, cy + length / 2 - 0.1, back.speaker_back_d() + 0.1, geo.FAR)
        blocked += (probe ^ parts["dorso"]).volume()
    rows = [("speaker slots open to the outside", blocked < 0.01, f"{count * width * length:.0f} mm2 open")]
    everything = m3.Manifold.batch_boolean(list(parts.values()), m3.OpType.Add)
    for angle in P.MIC_HOLE_ANGLES:
        blocked = sum((front.mic_hole(angle, side) ^ everything).volume() for side in (-1.0, 1.0))
        probe = sum((_mic_probe(angle, side) ^ everything).volume() for side in (-1.0, 1.0))
        rows.append((f"mic holes at {angle:.0f} deg are open from the board to the outside", blocked + probe < 0.01, f"{blocked + probe:.3f} mm3 in the way"))
    return rows


def _mic_probe(angle, side):
    probe = m3.Manifold.cylinder(40.0 - P.MIC_HOLE_START_R, P.MIC_HOLE_R - 0.15, P.MIC_HOLE_R - 0.15, 16).rotate((0.0, 90.0, 0.0))
    return probe.translate((P.MIC_HOLE_START_R, side * P.MIC_HOLE_PITCH / 2, -P.MIC_HOLE_D)).rotate((0.0, 0.0, angle))


def walls(parts):
    rows = []
    for name in ("frontale", "dorso", "baia"):
        share, low, _ = thickness.thin_share(parts[name], 0.8)
        rows.append((f"{name} surface thinner than 0.8 mm under 3 percent", share < 0.03, f"{share * 100:.1f} %, 1st percentile {low:.2f} mm"))
    return rows


def standing(parts):
    rows = []
    for label, factor in (("solid print", 1.0), ("light front, 55 percent", 0.55)):
        scaled = dict(parts)
        total, com, height, _, angles = stability.tip_angles(scaled) if factor == 1.0 else stability.tip_angles_scaled(parts, "frontale", factor)
        worst = min(angles.values())
        detail = ", ".join(f"{k} {v:.0f}" for k, v in angles.items())
        rows.append((f"stands with at least 15 deg margin ({label})", worst >= 15.0, f"{detail} deg, {total:.0f} g"))
    return rows
