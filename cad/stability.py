import numpy as np
from scipy.spatial import ConvexHull

import params as P
import shape
import board

CONTACT_TOLERANCE = 0.01


def centroid(solid):
    mesh = solid.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3].astype(float)
    t = np.asarray(mesh.tri_verts)
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    signed = np.einsum("ij,ij->i", a, np.cross(b, c)) / 6.0
    return ((a + b + c) / 4.0 * signed[:, None]).sum(axis=0) / signed.sum()


def masses(parts, scale=None):
    scale = scale or {}
    items = [(name, solid.volume() / 1000.0 * P.PLA_DENSITY * scale.get(name, 1.0), centroid(solid)) for name, solid in parts.items()]
    board_solid = board.body() + board.components() + board.glass()
    items.append(("board", P.BOARD_MASS, centroid(board_solid)))
    items.append(("battery", P.BATTERY_MASS, centroid(board.battery())))
    items.append(("speaker", P.SPEAKER_MASS, centroid(board.speaker())))
    return items


def center_of_mass(items):
    total = sum(m for _, m, _ in items)
    return total, sum(m * c for _, m, c in items) / total


def contact_polygon(parts):
    points = []
    for solid in parts.values():
        v = np.asarray(solid.to_mesh().vert_properties)[:, :3].astype(float)
        on_base = np.abs(v @ shape.DOWN - shape.BASE_LEVEL) < CONTACT_TOLERANCE
        points.append(np.column_stack([v[on_base, 0], v[on_base] @ shape.FORWARD]))
    points = np.vstack(points)
    return points[ConvexHull(points).vertices]


def tip_angles_scaled(parts, name, factor):
    return tip_angles(parts, {name: factor})


def tip_angles(parts, scale=None):
    items = masses(parts, scale)
    total, com = center_of_mass(items)
    height = shape.BASE_LEVEL - com @ shape.DOWN
    foot = np.array([com[0], com @ shape.FORWARD])
    polygon = contact_polygon(parts)
    angles = {"forward": 90.0, "backward": 90.0, "sideways": 90.0}
    for p, q in zip(polygon, np.roll(polygon, -1, axis=0)):
        edge = q - p
        normal = np.array([edge[1], -edge[0]]) / np.linalg.norm(edge)
        distance = (p - foot) @ normal
        angle = np.degrees(np.arctan2(distance, height))
        if abs(normal[1]) < abs(normal[0]):
            key = "sideways"
        else:
            key = "forward" if normal[1] > 0 else "backward"
        angles[key] = min(angles[key], angle)
    return total, com, height, polygon, angles
