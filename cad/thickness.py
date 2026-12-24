import numpy as np
import trimesh

import build

SAMPLES = 6000
OFFSET = 0.01


def wall_thickness(solid, seed=7):
    mesh = build.to_trimesh(solid)
    points, faces = trimesh.sample.sample_surface(mesh, SAMPLES, seed=seed)
    inward = -mesh.face_normals[faces]
    origins = points + inward * OFFSET
    hits, rays, _ = mesh.ray.intersects_location(origins, inward, multiple_hits=False)
    depth = np.full(len(points), np.inf)
    depth[rays] = np.linalg.norm(hits - origins[rays], axis=1) + OFFSET
    return points, depth


def thin_share(solid, limit):
    points, depth = wall_thickness(solid)
    thin = depth < limit
    return float(thin.mean()), float(np.percentile(depth, 1)), points[thin]
