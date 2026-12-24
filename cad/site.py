import base64
import json
import pathlib
import zipfile

import numpy as np

import params as P
import shape
import joint
import tray
import back
import preview

SITE = pathlib.Path(__file__).parent.parent
OUT = SITE / "case-model.json"
STL = pathlib.Path(__file__).parent / "out" / "stl"
BUNDLE = SITE / "download" / "seme-panciuto-stl.zip"
STEP = 0.005
CUTS = {"full": None, "half": 0.0, "latch": preview.LATCH_CUT_X}
BUTTON_NODES = {"pwr": "tasto_pwr", "boot": "tasto_boot"}


def packed(array, kind):
    return base64.b64encode(np.ascontiguousarray(array, dtype=kind).tobytes()).decode()


def record(cut, name, solid):
    mesh = solid.to_mesh()
    verts = np.rint(np.asarray(mesh.vert_properties)[:, :3] / STEP)
    return {"set": cut, "name": name, "color": preview.COLORS[name], "v": packed(verts, "<i2"), "i": packed(mesh.tri_verts, "<u4")}


def vertices(solid):
    return np.asarray(solid.to_mesh().vert_properties)[:, :3]


def rim_point(solid, angle, depth):
    ring = np.vstack(solid.slice(-depth).to_polygons())
    turn = (np.degrees(np.arctan2(ring[:, 1], ring[:, 0])) - angle + 180.0) % 360.0 - 180.0
    near = ring[np.abs(turn) < 4.0]
    r = float(np.max(np.hypot(near[:, 0], near[:, 1])))
    a = angle * P.D
    return [r * np.cos(a), r * np.sin(a), -depth], [np.cos(a), np.sin(a), 0.0]


def centre(solid, x):
    lo, hi = np.array(solid.bounding_box()).reshape(2, 3)
    mid = (lo + hi) / 2
    return [x, mid[1], mid[2]]


def anchor(name, node, point, normal):
    return {"id": name, "node": node, "p": [round(float(c), 2) for c in point], "n": [round(float(c), 3) for c in normal]}


def outside(solids):
    found = [anchor("screen", "glass", [0, 0, 0], [0, 0, 1])]
    skin = shape.outer()
    found.append(anchor("usb", "frontale", *rim_point(skin, 180.0, P.USB_PORT_D)))
    for key, node in BUTTON_NODES.items():
        found.append(anchor(key, node, *rim_point(solids[node], P.BUTTON_ANGLES[key], P.BUTTON_AXIS_D)))
    for name, angle in zip(("mic_top", "mic_bottom"), P.MIC_HOLE_ANGLES):
        found.append(anchor(name, "frontale", *rim_point(skin, angle, P.MIC_HOLE_D)))
    x0, x1, y0, y1 = back.speaker_rect()
    deepest = float(np.min(vertices(solids["dorso"])[:, 2]))
    found.append(anchor("grille", "dorso", [0, (y0 + y1) / 2, deepest], [0, 0, -1]))
    barb_x = P.LATCH_X[0] + P.LATCH_BARB_W / 2
    barb_d = sum(P.LATCH_BARB_D) / 2
    found.append(anchor("window", "frontale", [barb_x, shape.base_y(barb_x, barb_d), -barb_d], shape.DOWN))
    return found


def inside(solids):
    side = [1, 0, 0]
    plate_d = tray.BACK_D - P.TRAY_T / 2
    return [
        anchor("hook", "dorso", centre(joint.hook_finger(), 0.0), side),
        anchor("latch", "dorso", centre(joint.latch_barb(), preview.LATCH_CUT_X), side),
        anchor("battery", "battery", centre(solids["battery"], 0.0), side),
        anchor("speaker", "speaker", centre(solids["speaker"], 0.0), side),
        anchor("board", "board", [0, 8.0, -(P.GLASS_LIP + P.PCB_BACK) / 2], side),
        anchor("tray", "baia", [0, -12.0, -plate_d], side),
    ]


def bundle():
    BUNDLE.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(BUNDLE, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(STL.glob("*.stl")):
            archive.write(path, path.name)
    print(BUNDLE.name, BUNDLE.stat().st_size // 1024, "kB")


def main():
    solids = preview.scene()
    records = []
    for cut, x in CUTS.items():
        shown = solids if x is None else preview.halved(solids, x)
        records += [record(cut, name, solid) for name, solid in shown.items() if solid.volume() > 0.01]
    head = {
        "step": STEP,
        "lean": P.LEAN_DEG,
        "base": round(float(shape.BASE_LEVEL), 3),
        "pivot": [0.0, round(float(joint.AXIS_Y), 3), -P.SPLIT],
        "liftOff": 36.0,
        "anchors": outside(solids) + inside(solids),
    }
    lines = ",\n".join(json.dumps(r, separators=(",", ":")) for r in records)
    OUT.write_text(json.dumps(head, separators=(",", ":"))[:-1] + ',"parts":[\n' + lines + "\n]}\n")
    print(OUT.name, OUT.stat().st_size // 1024, "kB", len(records), "meshes")
    bundle()


if __name__ == "__main__":
    main()
