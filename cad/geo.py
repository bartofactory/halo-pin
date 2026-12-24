import numpy as np
import manifold3d as m3

import params as P
import shape

EPS = 0.02
FAR = 80.0


def box(x0, x1, y0, y1, d0, d1):
    return m3.Manifold.cube((x1 - x0, y1 - y0, d1 - d0)).translate((x0, y0, -d1))


def cyl(r, d0, d1, x=0.0, y=0.0, segments=160):
    return m3.Manifold.cylinder(d1 - d0, r, r, segments).translate((x, y, -d1))


def radial_box(angle, r0, r1, half_w, d0, d1):
    return box(r0, r1, -half_w, half_w, d0, d1).rotate((0.0, 0.0, angle))


def sector(a0, a1):
    steps = max(2, int((a1 - a0) / 3) + 1)
    pts = [(0.0, 0.0)] + [
        (FAR * np.cos(a * P.D), FAR * np.sin(a * P.D)) for a in np.linspace(a0, a1, steps)
    ]
    return m3.CrossSection([pts]).extrude(2 * FAR).translate((0, 0, -FAR))


def ring(outer_inset, inner_inset, d0, d1, floor=P.FLOOR):
    band = shape.inner(outer_inset, floor=floor) - shape.inner(inner_inset, floor=floor)
    return band ^ shape.slab(d0, d1)


def floor_box(x0, x1, d0, d1, lift0, lift1):
    solid = box(x0, x1, -FAR, FAR, d0, d1)
    solid = solid.trim_by_plane(tuple(shape.DOWN), shape.BASE_LEVEL - lift1)
    return solid.trim_by_plane(tuple(-shape.DOWN), -(shape.BASE_LEVEL - lift0))


def profile_x(points_yd, x0, x1):
    outline = np.array([(y, -d) for y, d in points_yd])
    turn = np.sum(outline[:, 0] * np.roll(outline[:, 1], -1) - np.roll(outline[:, 0], -1) * outline[:, 1])
    section = m3.CrossSection([outline if turn > 0 else outline[::-1]])
    return section.extrude(x1 - x0).transform(np.array([[0.0, 0.0, 1.0, x0], [1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0]]))


def frustum(r0, d0, depth):
    return m3.Manifold.cylinder(depth, r0 + depth, r0, 160).translate((0, 0, -(d0 + depth)))


def union(parts):
    return m3.Manifold.batch_boolean(list(parts), m3.OpType.Add)


def radius_at(angle):
    return P.outline(angle)
