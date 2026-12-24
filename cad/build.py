import pathlib

import numpy as np
import trimesh

import params as P
import front
import back
import tray
import button
import seat_test

OUT = pathlib.Path(__file__).parent / "out"


def parts():
    solids = {"frontale": front.build(), "dorso": back.build(), "baia": tray.build()}
    for name, angle in P.BUTTON_ANGLES.items():
        solids[f"tasto_{name}"] = button.build(angle)
    return solids


def extras():
    return {"prova_sede": seat_test.build()}


def print_pose(name, solid):
    if name in ("dorso", "baia"):
        solid = solid.rotate((0.0, 180.0, 0.0))
    low = solid.bounding_box()
    return solid.translate((-(low[0] + low[3]) / 2, -(low[1] + low[4]) / 2, -low[2]))


def to_trimesh(solid):
    mesh = solid.to_mesh()
    verts = np.asarray(mesh.vert_properties)[:, :3]
    return trimesh.Trimesh(verts, np.asarray(mesh.tri_verts), process=False)


def main():
    stl = OUT / "stl"
    stl.mkdir(parents=True, exist_ok=True)
    for name, solid in {**parts(), **extras()}.items():
        to_trimesh(print_pose(name, solid)).export(stl / f"{name}.stl")
        print(f"{name}: {solid.volume() / 1000:.2f} cm3")


if __name__ == "__main__":
    main()
