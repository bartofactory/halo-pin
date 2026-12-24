import sys

import numpy as np

import params as P
import build
import checks
import checks_hold


def groups(parts):
    return [
        ("parts", checks.parts_valid(parts)),
        ("closed fit", checks.closed_fit(parts)),
        ("clearances", checks.clearances(parts)),
        ("opening", checks.opening(parts)),
        ("locking", checks_hold.locking(parts)),
        ("snap joints", checks_hold.latch()),
        ("battery", checks_hold.battery_held(parts)),
        ("buttons", checks.buttons(parts)),
        ("sound", checks.sound(parts)),
        ("walls", checks.walls(parts)),
        ("standing", checks.standing(parts)),
    ]


def size(parts):
    boxes = np.array([solid.bounding_box() for solid in parts.values()])
    low, high = boxes[:, :3].min(axis=0), boxes[:, 3:].max(axis=0)
    plastic = sum(solid.volume() for solid in parts.values()) / 1000.0 * P.PLA_DENSITY
    return high - low, plastic


def main():
    parts = build.parts()
    failed = 0
    for title, rows in groups(parts):
        print(f"\n{title}")
        for name, ok, detail in rows:
            failed += not ok
            print(f"  {'ok  ' if ok else 'FAIL'} {name}: {detail}")
    extent, plastic = size(parts)
    print(f"\nsize {extent[0]:.1f} x {extent[1]:.1f} x {extent[2]:.1f} mm, plastic {plastic:.1f} g solid")
    print(f"{failed} failed" if failed else "all checks passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
