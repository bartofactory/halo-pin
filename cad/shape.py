import numpy as np
import manifold3d as m3

import params as P

N_ANGLE = 240
N_BACK = 40
N_FILLET = 14
ANGLES = np.arange(N_ANGLE) * 360.0 / N_ANGLE
RADII = np.array([P.outline(a) for a in ANGLES])
TOP_Y = float(np.max(RADII * np.sin(ANGLES * P.D)))


def thickness(y):
    return P.TOP_T + P.WEDGE * (TOP_Y - y)


def _ring_profile(radius, inset, back_inset, full_front):
    r = radius - inset
    t = np.linspace(0.0, np.pi / 2, N_BACK + 1)[1:]
    s = r * np.sin(t) ** P.BACK_EXP
    k = np.cos(t) ** P.BACK_EXP
    pts = [(si, ("back", ki)) for si, ki in zip(s, k)]
    if full_front:
        pts.append((r, ("depth", P.FRONT_FILLET)))
        for i in range(1, N_FILLET + 1):
            u = i / N_FILLET * np.pi / 2
            rho = P.FRONT_FLAT_R + (r - P.FRONT_FLAT_R) * np.cos(u)
            pts.append((rho, ("depth", P.FRONT_FILLET * (1 - np.sin(u)))))
    else:
        pts.append((r, ("depth", 0.0)))
    return pts


def loft(inset=0.0, back_inset=0.0, full_front=True):
    verts = []
    rings = []
    for a, radius in zip(ANGLES, RADII):
        ca, sa = np.cos(a * P.D), np.sin(a * P.D)
        ring = []
        for s, (kind, v) in _ring_profile(radius, inset, back_inset, full_front):
            x, y = s * ca, s * sa
            if kind == "back":
                depth = P.BAND_END + (thickness(y) - back_inset - P.BAND_END) * v
            else:
                depth = v
            ring.append(len(verts))
            verts.append((x, y, -depth))
        rings.append(ring)
    back_pole = len(verts)
    verts.append((0.0, 0.0, -(thickness(0.0) - back_inset)))
    front_pole = len(verts)
    verts.append((0.0, 0.0, 0.0))
    tris = []
    n = len(rings[0])
    for j in range(N_ANGLE):
        a, b = rings[j], rings[(j + 1) % N_ANGLE]
        tris.append((back_pole, b[0], a[0]))
        for i in range(n - 1):
            tris.append((a[i], b[i], b[i + 1]))
            tris.append((a[i], b[i + 1], a[i + 1]))
        tris.append((front_pole, a[n - 1], b[n - 1]))
    mesh = m3.Mesh(np.array(verts, dtype=np.float32), np.array(tris, dtype=np.uint32))
    solid = m3.Manifold(mesh)
    if solid.volume() < 0:
        mesh = m3.Mesh(np.array(verts, dtype=np.float32), np.array(tris, dtype=np.uint32)[:, ::-1])
        solid = m3.Manifold(mesh)
    return solid


LEAN = P.LEAN_DEG * P.D
DOWN = np.array([0.0, -np.cos(LEAN), -np.sin(LEAN)])
FORWARD = np.array([0.0, -np.sin(LEAN), np.cos(LEAN)])


def _lowest(solid):
    v = np.asarray(solid.to_mesh().vert_properties)[:, :3]
    return float(np.max(v @ DOWN))


BASE_LEVEL = _lowest(loft()) - P.BASE_CUT


def based(solid, lift=0.0):
    return solid.trim_by_plane(tuple(-DOWN), -(BASE_LEVEL - lift))


def outer():
    return based(loft())


def inner(inset, back_inset=None, floor=P.FLOOR):
    back = inset if back_inset is None else back_inset
    return based(loft(inset, back, full_front=False), floor)


def slab(d0, d1, size=200.0):
    return m3.Manifold.cube((size, size, d1 - d0), True).translate((0, 0, -(d0 + d1) / 2))


def base_y(x, depth):
    return -(BASE_LEVEL + np.sin(LEAN) * (-depth)) / np.cos(LEAN)
