import json
import pathlib

import numpy as np

import params as P
import shape
import build
import board
import check_fit

OPEN_DEG = 30.0
LATCH_CUT_X = P.LATCH_X[0] + P.LATCH_BARB_W / 2
OUT = pathlib.Path(__file__).parent / "out" / "preview"
COLORS = {
    "frontale": "#e9e4da",
    "dorso": "#d9d2c5",
    "baia": "#8fb3c9",
    "tasto_pwr": "#d0703c",
    "tasto_boot": "#d0703c",
    "glass": "#15171a",
    "board": "#2f6b3a",
    "components": "#3d3d3d",
    "battery": "#b9bcc2",
    "speaker": "#55585e",
}


def record(name, solid):
    mesh = solid.to_mesh()
    verts = np.asarray(mesh.vert_properties)[:, :3].round(3)
    return {"name": name, "color": COLORS[name], "v": verts.ravel().tolist(), "i": np.asarray(mesh.tri_verts).ravel().tolist()}


def scene():
    solids = {**build.parts(), **check_fit.components()}
    solids.pop("usb_plug")
    return solids


def halved(solids, x=0.0):
    return {name: solid.trim_by_plane((-1.0, 0.0, 0.0), -x) for name, solid in solids.items()}


def opened(solids, degrees):
    moved = dict(solids)
    for name in ("dorso", "speaker"):
        moved[name] = check_fit.swing(solids[name], degrees)
    return moved


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    solids = scene()
    data = {
        "lean": P.LEAN_DEG,
        "base": shape.BASE_LEVEL,
        "full": [record(n, s) for n, s in solids.items()],
        "half": [record(n, s) for n, s in halved(solids).items() if s.volume() > 0.01],
        "halfLatch": [record(n, s) for n, s in halved(solids, LATCH_CUT_X).items() if s.volume() > 0.01],
        "open": [record(n, s) for n, s in opened(solids, OPEN_DEG).items()],
        "half_open": [record(n, s) for n, s in halved(opened(solids, OPEN_DEG)).items() if s.volume() > 0.01],
    }
    (OUT / "scene.json").write_text(json.dumps(data))
    print("scene.json", (OUT / "scene.json").stat().st_size // 1024, "kB")


if __name__ == "__main__":
    main()
