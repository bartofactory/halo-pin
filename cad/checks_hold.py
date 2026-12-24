import numpy as np

import params as P
import shape
import board
import joint
import check_fit


def locking(parts):
    shell = parts["dorso"]
    front = parts["frontale"]
    moves = {
        "swing open 2 deg": check_fit.swing(shell, 2.0),
        "pull back 1 mm": shell.translate((0.0, 0.0, -1.0)),
        "slide down 1 mm": shell.translate((0.0, -1.0, 0.0)),
        "slide up 1 mm": shell.translate((0.0, 1.0, 0.0)),
        "slide sideways 1 mm": shell.translate((1.0, 0.0, 0.0)),
    }
    rows = [(f"closed shell resists: {name}", (moved ^ front).volume() > 0.3, f"{(moved ^ front).volume():.2f} mm3 blocked") for name, moved in moves.items()]
    finger = joint.hook_finger() ^ shape.slab(0.0, P.SPLIT)
    held = (finger.translate((0.0, 0.0, -1.0)) ^ front).volume()
    rows.append(("top hook alone holds against a 1 mm pull", held > 3.0, f"{held:.2f} mm3 blocked, finger {finger.volume():.0f} mm3"))
    barb = (joint.latch_barb().translate((0.0, 0.0, -1.0)) ^ front).volume()
    rows.append(("base latch alone holds against a 1 mm pull", barb > 1.0, f"{barb:.2f} mm3 blocked"))
    return rows


def latch():
    x0, x1 = P.LATCH_X
    lo, hi = P.LATCH_LIFT
    thick, width = hi - lo, P.LATCH_D[1] - P.LATCH_D[0]
    engagement = P.LATCH_STRIP_TOP - P.LATCH_BARB_BOTTOM
    length = x1 - x0
    near = x1 - (x0 + P.LATCH_BARB_W)
    tip = (engagement + 0.1) * 2 * length**3 / (3 * near**2 * length - near**3)
    strain = 1.5 * thick * tip / length**2
    lever = x1 - (x0 + P.LATCH_BARB_W / 2)
    arm_stress = lever * (width / 2) / (thick * width**3 / 12)
    foot = P.LATCH_D[1] - P.SPLIT
    foot_stress = (lever + P.LATCH_ROOT_W / 2) * (P.LATCH_ROOT_W / 2) / (foot * P.LATCH_ROOT_W**3 / 12)
    hold = P.SAFE_STRESS / max(arm_stress, foot_stress)
    hook = P.HOOK_R[0] * (1 - np.cos(P.HOOK_TIP_DEG * P.D)) - P.HOOK_GAP
    return [
        ("latch engagement at least 0.8 mm", engagement >= 0.8, f"{engagement:.2f} mm"),
        ("latch tip travel fits the pocket", tip + 0.2 <= P.LATCH_TRAVEL, f"{tip:.2f} of {P.LATCH_TRAVEL} mm"),
        ("latch strain below 1.2 percent", strain < 0.012, f"{strain * 100:.2f} %"),
        ("latch holds at least 15 N before 40 MPa", hold >= 15.0, f"{hold:.0f} N, arm {arm_stress:.1f} and foot {foot_stress:.1f} MPa per N"),
        ("hook engagement at least 1.2 mm", hook >= 1.2, f"{hook:.2f} mm"),
    ]


def battery_held(parts):
    cell = board.battery()
    moves = {"down": (0.0, -0.9, 0.0), "up": (0.0, 1.0, 0.0), "left": (-0.9, 0.0, 0.0), "right": (0.9, 0.0, 0.0), "back": (0.0, 0.0, -0.9), "front": (0.0, 0.0, 0.5)}
    stops = parts["baia"] + parts["dorso"]
    return [(f"battery cannot move {name}", (cell.translate(step) ^ stops).volume() > 0.2, f"{(cell.translate(step) ^ stops).volume():.1f} mm3 blocked") for name, step in moves.items()]
