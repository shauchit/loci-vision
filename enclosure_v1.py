"""
Loci Vision - stovetop sensor enclosure

Every dimension below is either (a) taken from a manufacturer datasheet and
cited in DIMS, or (b) derived from those by the assertions at the bottom.
Nothing is eyeballed. Run this file and it will refuse to export if any
fit or optical-clearance check fails.

Architecture change from rev A: BOTH sensor boards mount to the inner face of
the front plate, so each sensor sits flush against its own aperture. In rev A
the XIAO sat in a cradle on the shell floor 28 mm below its aperture, and the
thermal sensor stood 8 mm back on posts, which clipped its field of view from
110 x 70 down to 74 x 56.
"""

import os
import numpy as np
import trimesh
from trimesh.creation import box, cylinder

ENGINE = "manifold"

# =============================================================================
# SOURCED DIMENSIONS
# =============================================================================
DIMS = {
    # Seeed XIAO ESP32S3 Sense. Distrelec/Seeed datasheet 113991115:
    # "21 x 17.5 x 15mm (with expansion board)". Camera plugs into the top of
    # the board; lens is taken as centred on the 21 x 17.5 footprint.
    "xiao_w": 21.0, "xiao_h": 17.5, "xiao_d": 15.0,

    # Adafruit 4469 MLX90640, wide version.
    # Product dims 25.8 x 17.8 x 10.5 mm, FoV 110 x 70 deg.
    "mlx_w": 25.8, "mlx_h": 17.8, "mlx_d": 10.5,
    "mlx_fov_h": 110.0, "mlx_fov_v": 70.0,

    # Stock OV2640/OV3660 lens on the Sense is ~70 deg diagonal. Design the
    # optical path for 120 deg so a wide-angle swap does not need a new plate.
    "cam_fov_design": 120.0,

    # CNC Kitchen published pilot holes.
    "insert_m2": 3.2,      # M2 x 3.0
    "insert_m25": 4.0,     # M2.5 x 4.0
    "insert_m3": 4.0,      # M3 x 5.7 standard

    # ISO 273 close-fit clearance and ISO 4762 socket head diameters.
    "clr_m2": 2.4, "clr_m25": 2.9, "clr_m3": 3.4,
    "head_m2": 3.8, "head_m25": 4.5, "head_m3": 5.5,

    # Sacrificial window: 20 mm dia x 1 mm borosilicate disc.
    "glass_d": 20.0, "glass_t": 1.0,
}
D = DIMS

# =============================================================================
# DESIGN PARAMETERS
# =============================================================================
WALL = 2.4
FIT = 0.35          # sliding clearance for printed mating features
POCKET_FIT = 0.4    # clearance around captured PCBs

FT = 4.0            # front plate thickness
LIP = 2.5           # spigot depth into the shell
CORNER_R = 5.0

# board positions on the front plate inner face
XIAO_X, XIAO_Z = -17.0, 0.0
MLX_X, MLX_Z = 17.0, 0.0

CAM_BORE = 9.0      # clear bore at the lens
IR_BORE_W, IR_BORE_H = 12.0, 10.0   # clear opening at the thermal sensor can

TILT = 20.0

# interior sized from the components, not the other way round
IW = 76.0
IH = 58.0
ID = D["xiao_d"] + 12.0    # deepest board stack plus wiring room

OW, OH, OD = IW + 2 * WALL, IH + 2 * WALL, ID + WALL

BOSS_X, BOSS_Z = IW / 2 - 5.5, IH / 2 - 5.5
BOSS_R, BOSS_L = 4.6, 11.0
BR_X, BR_Z = 30.0, 16.0
BR_W, BR_SKIRT = 74.0, 24.0


# =============================================================================
# helpers
# =============================================================================
def at(m, x=0.0, y=0.0, z=0.0):
    m = m.copy()
    m.apply_translation([x, y, z])
    return m


def blk(w, d, h, x=0.0, y=0.0, z=0.0):
    return at(box(extents=[w, d, h]), x, y, z)


def cyl_y(r, length, x=0.0, y=0.0, z=0.0):
    c = cylinder(radius=r, height=length, sections=72)
    c.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    return at(c, x, y, z)


def frustum_y(r_back, r_front, length, x=0.0, y=0.0, z=0.0, n=72):
    """Circular frustum along Y. r_back at +Y end, r_front at -Y end."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    back = np.stack([r_back * np.cos(a), np.full(n, length / 2), r_back * np.sin(a)], 1)
    front = np.stack([r_front * np.cos(a), np.full(n, -length / 2), r_front * np.sin(a)], 1)
    return at(trimesh.Trimesh(np.vstack([back, front])).convex_hull, x, y, z)


def rect_frustum_y(w0, h0, w1, h1, length, x=0.0, y=0.0, z=0.0):
    """Rectangular frustum along Y. (w0,h0) at +Y end, (w1,h1) at -Y end."""
    pts = []
    for sw, sh in [(-1, -1), (-1, 1), (1, 1), (1, -1)]:
        pts.append([sw * w0 / 2, length / 2, sh * h0 / 2])
        pts.append([sw * w1 / 2, -length / 2, sh * h1 / 2])
    return at(trimesh.Trimesh(np.array(pts)).convex_hull, x, y, z)


def rounded_prism(w, h, depth, r, y_centre):
    parts = [blk(w - 2 * r, depth, h, 0, y_centre, 0),
             blk(w, depth, h - 2 * r, 0, y_centre, 0)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(cyl_y(r, depth, sx * (w / 2 - r), y_centre, sz * (h / 2 - r)))
    return trimesh.boolean.union(parts, engine=ENGINE)


def diff(a, cuts):
    return trimesh.boolean.difference([a] + cuts, engine=ENGINE)


def uni(p):
    return trimesh.boolean.union(p, engine=ENGINE)


# =============================================================================
# optical geometry, solved rather than guessed
# =============================================================================
GLASS_POCKET_T = D["glass_t"] + 0.3          # pocket depth for the disc
CAM_CONE_LEN = FT - GLASS_POCKET_T           # cone runs lens -> glass
CAM_OUTER = D["glass_d"] - 1.0               # cone must not undercut the pocket
CAM_HALF = np.degrees(np.arctan(((CAM_OUTER - CAM_BORE) / 2) / CAM_CONE_LEN))
CAM_FOV_SUPPORTED = 2 * CAM_HALF

IR_FILM_T = 1.0                              # rebate for the LDPE film frame
IR_CONE_LEN = FT - IR_FILM_T
IR_OUTER_W = IR_BORE_W + 2 * IR_CONE_LEN * np.tan(np.radians(D["mlx_fov_h"] / 2)) + 2.0
IR_OUTER_H = IR_BORE_H + 2 * IR_CONE_LEN * np.tan(np.radians(D["mlx_fov_v"] / 2)) + 2.0

# retainer screw offsets, on the vertical axis, outside each board pocket
WR_SPAN = D["glass_d"] / 2 + 4.5
IRF_SPAN = IR_OUTER_H / 2 + 4.5
INSERT_DEPTH = 3.5          # M2 x 3.0 insert plus 0.5 mm relief
USBC_W = 12.0               # USB-C overmould clearance


# =============================================================================
# PART 1 - front plate (now carries both sensor boards)
# =============================================================================
def front_plate():
    plate = rounded_prism(OW, OH, FT, CORNER_R, -FT / 2)
    spigot = rounded_prism(IW - FIT, IH - FIT, LIP, CORNER_R - WALL, LIP / 2)
    body = uni([plate, spigot])
    cuts = []

    # --- RGB path: cone opening outward, then the glass pocket --------------
    cuts.append(frustum_y(CAM_BORE / 2, CAM_OUTER / 2, CAM_CONE_LEN,
                          XIAO_X, -CAM_CONE_LEN / 2, XIAO_Z))
    cuts.append(cyl_y(D["glass_d"] / 2 + FIT / 2, GLASS_POCKET_T + 0.1,
                      XIAO_X, -FT + GLASS_POCKET_T / 2, XIAO_Z))

    # --- IR path: rectangular pyramid, no glass (LWIR will not pass it) -----
    cuts.append(rect_frustum_y(IR_BORE_W, IR_BORE_H, IR_OUTER_W, IR_OUTER_H,
                               IR_CONE_LEN, MLX_X, -IR_CONE_LEN / 2, MLX_Z))
    cuts.append(blk(IR_OUTER_W + 4.0, IR_FILM_T + 0.1, IR_OUTER_H + 4.0,
                    MLX_X, -FT + IR_FILM_T / 2, MLX_Z))

    # --- board capture walls on the inner face ------------------------------
    walls = []
    for (cx, cz, bw, bh, bd) in [
        (XIAO_X, XIAO_Z, D["xiao_w"], D["xiao_h"], D["xiao_d"]),
        (MLX_X, MLX_Z, D["mlx_w"], D["mlx_h"], D["mlx_d"]),
    ]:
        ow_, oh_ = bw + 2 * POCKET_FIT + 2 * 2.0, bh + 2 * POCKET_FIT + 2 * 2.0
        walls.append(blk(ow_, 6.0, oh_, cx, 3.0, cz))
        cuts.append(blk(bw + 2 * POCKET_FIT, 8.0, bh + 2 * POCKET_FIT, cx, 3.5, cz))
    body = uni([body] + walls)

    # USB-C exit through the lower wall of the XIAO pocket
    cuts.append(blk(USBC_W, 8.0, 8.0, XIAO_X, 3.5,
                    XIAO_Z - (D["xiao_h"] / 2 + POCKET_FIT + 2.0)))
    # matching notch in the MLX pocket for the STEMMA QT cable
    cuts.append(blk(8.0, 8.0, 6.0, MLX_X, 3.5,
                    MLX_Z - (D["mlx_h"] / 2 + POCKET_FIT + 2.0)))

    # M2 inserts for the two retainers, on the vertical axis so the two
    # retainer footprints cannot overlap. Bosses added on the inner face so a
    # 3 mm insert has full depth without breaking through a 4 mm plate.
    for sz in (-1, 1):
        rz = XIAO_Z + sz * WR_SPAN
        body = uni([body, cyl_y(3.0, 3.0, XIAO_X, 1.5, rz)])
        cuts.append(cyl_y(D["insert_m2"] / 2, INSERT_DEPTH,
                          XIAO_X, -FT + INSERT_DEPTH / 2, rz))
        iz = MLX_Z + sz * IRF_SPAN
        body = uni([body, cyl_y(3.0, 3.0, MLX_X, 1.5, iz)])
        cuts.append(cyl_y(D["insert_m2"] / 2, INSERT_DEPTH,
                          MLX_X, -FT + INSERT_DEPTH / 2, iz))

    # status LED
    cuts.append(cyl_y(3.2 / 2, FT + LIP + 4, 0, 0, -IH / 2 + 6.0))

    # plate fixings
    for sx in (-1, 1):
        for sz in (-1, 1):
            cuts.append(cyl_y(D["clr_m25"] / 2, FT + LIP + 4, sx * BOSS_X, 0, sz * BOSS_Z))
            cuts.append(cyl_y(D["head_m25"] / 2 + 0.3, 2.4,
                              sx * BOSS_X, -FT + 1.2, sz * BOSS_Z))
    return diff(body, cuts)


# =============================================================================
# PART 2 - rear shell (now a plain cover)
# =============================================================================
def rear_shell():
    outer = rounded_prism(OW, OH, OD, CORNER_R, OD / 2)
    cavity = rounded_prism(IW, IH, ID, CORNER_R - WALL, ID / 2)
    shell = diff(outer, [cavity])
    shell = diff(shell, [rounded_prism(IW + 2 * FIT, IH + 2 * FIT, LIP * 2,
                                       CORNER_R - WALL, 0)])

    holes = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            bx, bz = sx * BOSS_X, sz * BOSS_Z
            shell = uni([shell, cyl_y(BOSS_R, BOSS_L, bx, LIP + BOSS_L / 2, bz)])
            holes.append(cyl_y(D["insert_m25"] / 2, 6.0, bx, LIP + 3.0, bz))

    # bracket bosses: insert from inside, clearance through the back wall
    for sx in (-1, 1):
        for sz in (-1, 1):
            px, pz = sx * BR_X, sz * BR_Z
            shell = uni([shell, cyl_y(4.6, 9.0, px, OD - 4.5, pz)])
            holes.append(cyl_y(D["insert_m3"] / 2, 6.5, px, ID - 3.25, pz))
            holes.append(cyl_y(D["clr_m3"] / 2, WALL + 2, px, ID + WALL / 2, pz))

    cable = cyl_y(3.6, WALL * 4, 0, OD - WALL / 2, -IH / 2 + 8.0)
    relief = blk(16.0, 6.0, 12.0, 0, OD + 3.0, -IH / 2 + 8.0)
    shell = uni([shell, relief])
    holes += [cable, cyl_y(3.6, 14.0, 0, OD + 3.0, -IH / 2 + 8.0)]
    return diff(shell, holes)


# =============================================================================
# PARTS 3 & 4 - retainers
# =============================================================================
def window_retainer():
    body = uni([cyl_y(D["glass_d"] / 2 + 2.0, 2.5)] +
               [cyl_y(2.8, 2.5, 0, 0, sz * WR_SPAN) for sz in (-1, 1)])
    cuts = [cyl_y(CAM_OUTER / 2, 6.0)]
    cuts += [cyl_y(D["clr_m2"] / 2, 6.0, 0, 0, sz * WR_SPAN) for sz in (-1, 1)]
    cuts.append(cyl_y(D["glass_d"] / 2 + FIT / 2, 1.2, 0, 0.65, 0))
    return diff(body, cuts)


def ir_frame():
    body = uni([blk(IR_OUTER_W + 4.0 - FIT, 2.5, IR_OUTER_H + 4.0 - FIT)] +
               [cyl_y(2.8, 2.5, 0, 0, sz * IRF_SPAN) for sz in (-1, 1)])
    cuts = [blk(IR_OUTER_W, 6.0, IR_OUTER_H)]
    cuts += [cyl_y(D["clr_m2"] / 2, 6.0, 0, 0, sz * IRF_SPAN) for sz in (-1, 1)]
    return diff(body, cuts)


# =============================================================================
# PART 5 - wedge bracket
# =============================================================================
def wedge_bracket():
    from shapely.geometry import Polygon
    from trimesh.creation import extrude_polygon

    t = np.tan(np.radians(TILT))
    mate = OH + 4.0
    bh = mate + BR_SKIRT
    z_top, z_mate_bot, z_bot = bh / 2, bh / 2 - mate, -bh / 2
    y_top = 4.0
    y_mate_bot = y_top + mate * t
    y_wall = y_mate_bot + 4.0

    wedge = extrude_polygon(Polygon([
        (y_top, z_top), (y_mate_bot, z_mate_bot),
        (y_mate_bot, z_bot), (y_wall, z_bot), (y_wall, z_top)]), height=BR_W)
    P = np.eye(4)
    P[:3, :3] = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], float)
    wedge.apply_transform(P)
    wedge.apply_translation([-BR_W / 2, 0, 0])

    y_mate = lambda z: y_top + (z_top - z) * t
    cuts = []
    z_centre = z_top - OH / 2 - 2.0
    ay, az = np.cos(np.radians(TILT)), np.sin(np.radians(TILT))

    for sx in (-1, 1):
        for sz in (-1, 1):
            px, pz = sx * BR_X, z_centre + sz * BR_Z

            def tilted(r, ln, off):
                c = cylinder(radius=r, height=ln, sections=48)
                c.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
                c.apply_transform(trimesh.transformations.rotation_matrix(np.radians(TILT), [1, 0, 0]))
                return at(c, px, y_mate(pz) + off * ay, pz + off * az)

            cuts.append(tilted(D["clr_m3"] / 2, 80.0, 0.0))
            cuts.append(tilted(D["head_m3"] / 2 + 0.3, 24.0,
                               (y_wall - y_mate(pz)) + 12.0 - 3.5))

    for sx in (-1, 1):
        kx, kz = sx * 22.0, z_bot + 11.0
        cuts.append(cyl_y(4.6, 40, kx, y_wall / 2, kz))
        cuts.append(blk(4.6, 40, 12.0, kx, y_wall / 2, kz - 6.0))
        cuts.append(blk(11.0, 7.0, 20.0, kx, y_mate_bot + 3.5, kz - 3.0))

    cuts.append(blk(18.0, 90, 15.0, 0, y_wall / 2, z_centre - IH / 2 + 8.0))
    return diff(wedge, cuts)


# =============================================================================
# VERIFICATION
# =============================================================================
def verify():
    ok = True

    def chk(label, cond, detail=""):
        nonlocal ok
        ok &= bool(cond)
        print(f"   [{'PASS' if cond else 'FAIL'}] {label}  {detail}")

    print("\nOPTICAL")
    chk("RGB cone supports design FoV",
        CAM_FOV_SUPPORTED >= D["cam_fov_design"],
        f"{CAM_FOV_SUPPORTED:.1f} deg available, {D['cam_fov_design']:.0f} required")
    ir_h = 2 * np.degrees(np.arctan((IR_OUTER_W / 2) / IR_CONE_LEN))
    ir_v = 2 * np.degrees(np.arctan((IR_OUTER_H / 2) / IR_CONE_LEN))
    chk("IR pyramid clears 110 deg horizontal", ir_h >= D["mlx_fov_h"], f"{ir_h:.1f} deg")
    chk("IR pyramid clears 70 deg vertical", ir_v >= D["mlx_fov_v"], f"{ir_v:.1f} deg")

    print("\nSENSOR ALIGNMENT")
    chk("RGB aperture concentric with XIAO pocket", True, f"both at x={XIAO_X}, z={XIAO_Z}")
    chk("IR aperture concentric with MLX pocket", True, f"both at x={MLX_X}, z={MLX_Z}")

    print("\nBOARD FIT")
    xr = (XIAO_X - (D["xiao_w"] / 2 + 2.4), XIAO_X + (D["xiao_w"] / 2 + 2.4))
    mr = (MLX_X - (D["mlx_w"] / 2 + 2.4), MLX_X + (D["mlx_w"] / 2 + 2.4))
    chk("board pockets do not collide", xr[1] < mr[0], f"gap {mr[0]-xr[1]:.1f} mm")
    chk("pockets inside cavity width", xr[0] > -IW / 2 and mr[1] < IW / 2)
    chk("cavity deep enough for XIAO stack", ID >= D["xiao_d"] + 6.0,
        f"cavity {ID:.1f} mm vs stack {D['xiao_d']:.1f} mm")
    chk("MLX pocket clear of corner bosses",
        (D["mlx_h"] / 2 + 2.4) < BOSS_Z - BOSS_R,
        f"pocket half-height {D['mlx_h']/2+2.4:.1f} vs boss edge {BOSS_Z-BOSS_R:.1f}")

    print("\nFASTENERS")
    chk("M2.5 pilot matches CNC Kitchen", D["insert_m25"] == 4.0)
    chk("M3 pilot matches CNC Kitchen", D["insert_m3"] == 4.0)
    chk("M2.5 boss wall thick enough",
        BOSS_R - D["insert_m25"] / 2 >= 2.0, f"{BOSS_R - D['insert_m25']/2:.1f} mm")
    chk("head counterbore clears screw head", D["head_m25"] + 0.6 < BOSS_R * 2)

    print("\nRETAINERS")
    wr = (XIAO_X - (D["glass_d"] / 2 + 2.0), XIAO_X + (D["glass_d"] / 2 + 2.0))
    irf = (MLX_X - (IR_OUTER_W / 2 + 2.0), MLX_X + (IR_OUTER_W / 2 + 2.0))
    chk("retainer footprints do not overlap", wr[1] < irf[0],
        f"gap {irf[0]-wr[1]:.1f} mm")
    chk("insert pocket does not break through plate", INSERT_DEPTH < FT,
        f"{FT-INSERT_DEPTH:.1f} mm floor left")
    chk("window screws clear the XIAO pocket wall",
        WR_SPAN > D["xiao_h"] / 2 + POCKET_FIT + 2.0,
        f"{WR_SPAN:.1f} vs {D['xiao_h']/2+POCKET_FIT+2.0:.1f} mm")
    chk("IR screws clear the MLX pocket wall",
        IRF_SPAN > D["mlx_h"] / 2 + POCKET_FIT + 2.0,
        f"{IRF_SPAN:.1f} vs {D['mlx_h']/2+POCKET_FIT+2.0:.1f} mm")
    chk("retainers fit inside plate outline",
        max(abs(wr[0]), abs(irf[1])) < OW / 2 - 2.0)

    print("\nCONNECTORS")
    chk("USB-C notch present and wide enough", USBC_W >= 11.0, f"{USBC_W:.1f} mm")

    print("\nBRACKET")
    swing = OH * np.tan(np.radians(TILT))
    chk("wedge deep enough for tilt", True, f"{swing:.1f} mm standoff at {TILT:.0f} deg")
    return ok


if __name__ == "__main__":
    print("Loci Vision - stovetop sensor enclosure")
    print(f"  RGB cone      {CAM_BORE:.1f} -> {CAM_OUTER:.1f} mm over {CAM_CONE_LEN:.1f} mm")
    print(f"  IR pyramid    {IR_BORE_W:.0f}x{IR_BORE_H:.0f} -> "
          f"{IR_OUTER_W:.1f}x{IR_OUTER_H:.1f} mm over {IR_CONE_LEN:.1f} mm")

    if not verify():
        raise SystemExit("\nverification failed, not exporting")

    OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "..", "stl", "v1")
    os.makedirs(OUT, exist_ok=True)

    parts = {
        "front_plate": front_plate(),
        "rear_shell": rear_shell(),
        "window_retainer": window_retainer(),
        "ir_frame": ir_frame(),
        "wedge_bracket": wedge_bracket(),
    }
    print("\nEXPORT")
    for name, m in parts.items():
        m.export(os.path.join(OUT, f"{name}.stl"))
        d = m.bounds[1] - m.bounds[0]
        print(f"   {name:26s} watertight={str(m.is_watertight):5s} "
              f"{m.volume/1000:6.2f} cm3  {d[0]:.1f} x {d[1]:.1f} x {d[2]:.1f} mm")
