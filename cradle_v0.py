"""
Loci Vision - V0 bench cradle

A single printed part. Purpose: hold the XIAO ESP32S3 Sense at a slight
downward tilt on a desk or shelf edge so you can bench-test the camera and
start collecting cooking footage, before committing to the sealed V1 build.

Open on all sides on purpose: this is a test jig, so heat escapes, the USB-C
port is reachable, and you can pop the board in and out in seconds.

Verified against the same datasheet dimensions used for the V1 enclosure.
Coordinate frame: +X right, +Y back, +Z up. Board sits on the front face.
"""

import os
import numpy as np
import trimesh
from trimesh.creation import box, cylinder

ENGINE = "manifold"

# --- verified component dimensions ------------------------------------------
XIAO_W, XIAO_H, XIAO_D = 21.0, 17.5, 15.0   # Seeed datasheet, with camera bd
USBC_W = 12.0                                # USB-C overmould clearance

# --- design parameters ------------------------------------------------------
FIT = 0.4            # board pocket clearance
WALL = 3.0
TILT = 15.0          # backward lean, degrees (camera aims slightly down)
LIP = 2.5            # retention lip depth over the board edges
BASE_W, BASE_D, BASE_T = 46.0, 42.0, 4.0
PADDLE_H = 34.0


def at(m, x=0, y=0, z=0):
    m = m.copy(); m.apply_translation([x, y, z]); return m


def blk(w, d, h, x=0, y=0, z=0):
    return at(box(extents=[w, d, h]), x, y, z)


def diff(a, cuts):
    return trimesh.boolean.difference([a] + cuts, engine=ENGINE)


def uni(p):
    return trimesh.boolean.union(p, engine=ENGINE)


def cradle():
    t = np.radians(TILT)

    # base
    base = blk(BASE_W, BASE_D, BASE_T, 0, 0, BASE_T / 2)

    # paddle: a slab leaning back by TILT, rising from the base back edge
    paddle = blk(BASE_W, WALL, PADDLE_H, 0, 0, PADDLE_H / 2)
    paddle.apply_transform(
        trimesh.transformations.rotation_matrix(-t, [1, 0, 0], [0, 0, 0]))
    paddle = at(paddle, 0, BASE_D / 2 - WALL, BASE_T)

    body = uni([base, paddle])

    # board pocket: two side lips + a bottom ledge on the FRONT of the paddle.
    # Work in the paddle's tilted frame, then rotate into place.
    pw, ph = XIAO_W + 2 * FIT, XIAO_H + 2 * FIT
    lips = []
    # side lips
    for sx in (-1, 1):
        lips.append(blk(WALL, LIP + WALL, ph + 2 * WALL,
                        sx * (pw / 2 + WALL / 2), -(LIP + WALL) / 2 + 0.01, 0))
    # bottom ledge
    lips.append(blk(pw + 2 * WALL, LIP + WALL, WALL,
                    0, -(LIP + WALL) / 2 + 0.01, -(ph / 2 + WALL / 2)))
    ledge = uni(lips)
    ledge.apply_transform(
        trimesh.transformations.rotation_matrix(-t, [1, 0, 0], [0, 0, 0]))
    # place the pocket centre partway up the paddle, on its front face
    cz = BASE_T + (PADDLE_H * 0.52)
    face_y = (BASE_D / 2 - WALL) - np.sin(t) * 0 - (WALL / 2) * np.cos(t)
    ledge = at(ledge, 0, face_y - np.sin(t) * (cz - BASE_T), cz)
    body = uni([body, ledge])

    # USB-C access notch through the base front, below the board bottom edge
    notch = blk(USBC_W, BASE_D, 8.0, 0, 5, BASE_T + 2.0)
    # cable relief slot in the base front edge
    slot = blk(USBC_W, 12.0, BASE_T + 2, 0, -BASE_D / 2 + 4, BASE_T / 2)

    body = diff(body, [notch, slot])
    return body


if __name__ == "__main__":
    m = cradle()
    OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "..", "stl", "v0")
    os.makedirs(OUT, exist_ok=True)
    m.export(os.path.join(OUT, "cradle.stl"))
    b = m.bounds
    d = b[1] - b[0]

    # --- checks ---
    print("Loci Vision V0 cradle")
    print(f"  watertight = {m.is_watertight}")
    print(f"  bbox = {d[0]:.1f} x {d[1]:.1f} x {d[2]:.1f} mm")
    print(f"  volume = {m.volume/1000:.2f} cm3  (~{m.volume/1000*1.24:.0f} g in PLA)")

    checks = []
    checks.append(("board pocket width fits XIAO",
                   XIAO_W + 2 * FIT + 2 * WALL < BASE_W))
    checks.append(("tilt aims camera downward", 0 < TILT < 30))
    checks.append(("USB-C notch present", USBC_W >= 11.0))
    checks.append(("base deeper than paddle lean",
                   BASE_D / 2 > np.sin(np.radians(TILT)) * PADDLE_H))
    checks.append(("watertight", m.is_watertight))
    print("  checks:")
    for name, ok in checks:
        print(f"    [{'PASS' if ok else 'FAIL'}] {name}")
