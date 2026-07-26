"""
Regenerates the preview images in docs/images/ from the STL and KiCad sources.

    python docs/src/render_previews.py

Requires matplotlib in addition to the mechanical/electronics dependencies.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
IMG = os.path.join(ROOT, "docs", "images")
os.makedirs(IMG, exist_ok=True)


def render_mesh(ax, mesh, elev, azim, title):
    """Orthographic render with backface culling and painter sort."""
    e, a = np.radians(elev), np.radians(azim)
    fwd = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    right = np.cross([0, 0, 1.0], fwd)
    right /= np.linalg.norm(right)
    up = np.cross(fwd, right)

    v = mesh.vertices - mesh.bounds.mean(axis=0)
    tris, n = v[mesh.faces], mesh.face_normals
    keep = n @ fwd > 0
    tris, n = tris[keep], n[keep]
    order = np.argsort(tris.reshape(-1, 3, 3).mean(axis=1) @ fwd)
    tris, n = tris[order], n[order]

    proj = np.stack([tris @ right, tris @ up], axis=-1)
    light = np.array([-0.4, -0.7, 0.6])
    light /= np.linalg.norm(light)
    s = 0.32 + 0.68 * np.clip(n @ light, 0, 1)
    cols = np.clip(s[:, None] * np.array([0.36, 0.62, 0.82])[None, :] + 0.1, 0, 1)

    ax.add_collection(PolyCollection(proj, facecolors=cols,
                                     edgecolors=(0, 0, 0, 0.12), linewidths=0.2))
    lim = np.abs(proj).max() * 1.08
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect("equal")
    ax.axis("off")
    d = mesh.bounds[1] - mesh.bounds[0]
    ax.set_title(f"{title}\n{d[0]:.1f} x {d[1]:.1f} x {d[2]:.1f} mm", fontsize=10.5)


def enclosure_sheet():
    stl = os.path.join(ROOT, "mechanical", "stl", "v1")
    views = [
        ("front_plate", "Front plate (outside)", 12, -100),
        ("front_plate", "Front plate (inside, board pockets)", 18, 80),
        ("rear_shell", "Rear shell (interior)", 22, -75),
        ("window_retainer", "RGB window retainer", 20, -105),
        ("ir_frame", "IR film frame", 20, -105),
        ("wedge_bracket", "Wedge bracket", 10, -110),
    ]
    fig, axes = plt.subplots(2, 3, figsize=(15, 9.5), facecolor="white")
    for ax, (fn, title, elev, azim) in zip(axes.ravel(), views):
        render_mesh(ax, trimesh.load(os.path.join(stl, fn + ".stl")),
                    elev, azim, title)
    plt.tight_layout()
    plt.savefig(os.path.join(IMG, "enclosure-v1.png"), dpi=95,
                bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("  docs/images/enclosure-v1.png")


def cradle_sheet():
    m = trimesh.load(os.path.join(ROOT, "mechanical", "stl", "v0", "cradle.stl"))
    fig, axes = plt.subplots(1, 2, figsize=(11, 5), facecolor="white")
    render_mesh(axes[0], m, 18, -70, "V0 cradle - front (board mounts here)")
    render_mesh(axes[1], m, 20, 110, "V0 cradle - back")
    plt.tight_layout()
    plt.savefig(os.path.join(IMG, "cradle-v0.png"), dpi=95,
                bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("  docs/images/cradle-v0.png")


def schematic_sheet():
    sys.path.insert(0, os.path.join(ROOT, "electronics"))
    from gen_kicad import parse_sexp
    from matplotlib.patches import Rectangle

    sch = open(os.path.join(ROOT, "electronics",
                            "loci_vision_v0.kicad_sch")).read()
    t = parse_sexp(sch)

    def find(n, k):
        return [x for x in n if isinstance(x, list) and x[0] == k]

    def val(n, k, i=1):
        m = find(n, k)
        return m[0][i] if m else None

    libs = find(t, "lib_symbols")[0]
    defs = {}
    for sym in find(libs, "symbol"):
        nm, rect, pins = sym[1].strip('"'), None, []
        for sub in sym:
            if isinstance(sub, list) and sub[0] == "symbol":
                for r in find(sub, "rectangle"):
                    s, e = find(r, "start")[0], find(r, "end")[0]
                    rect = (float(s[1]), float(s[2]), float(e[1]), float(e[2]))
                for p in find(sub, "pin"):
                    at = find(p, "at")[0]
                    pins.append((float(at[1]), float(at[2]), float(at[3]),
                                 find(p, "name")[0][1].strip('"')))
        if pins:
            defs[nm] = (rect, pins)

    fig, ax = plt.subplots(figsize=(13, 8.5), facecolor="white")
    COL = {"XIAO": "#2d5f8a", "SHT40": "#3a7d5a",
           "WS2812B": "#8a5a2d", "Buzzer": "#6a4a7a"}

    for sym in find(t, "symbol"):
        lid = val(sym, "lib_id")
        if lid is None:
            continue
        lid = lid.strip('"')
        at = find(sym, "at")[0]
        x, y = float(at[1]), float(at[2])
        props = {p[1].strip('"'): p[2].strip('"') for p in find(sym, "property")}
        rect, pins = defs[lid]
        c = COL[([k for k in COL if k in lid] or ["XIAO"])[0]]
        if rect:
            sx, sy, ex, ey = rect
            ax.add_patch(Rectangle((x + sx, y - sy), ex - sx, sy - ey,
                                   facecolor=c + "22", edgecolor=c, lw=1.6, zorder=2))
        ax.text(x, y - (rect[1] if rect else 8) - 3,
                f"{props.get('Reference','')}  {props.get('Value','')}",
                ha="center", fontsize=9, fontweight="bold", color=c, zorder=5)
        for px, py, ang, pn in pins:
            ax.plot([x + px], [y - py], 'o', ms=4, color=c, zorder=4)
            dx = -3 if ang == 0 else (3 if ang == 180 else 0)
            ha = "right" if ang == 0 else ("left" if ang == 180 else "center")
            ax.text(x + px + dx, y - py, pn, fontsize=6.5, ha=ha,
                    va="center", color="#444", zorder=4)

    NETC = {"GND": "#333", "+3V3": "#c0392b", "+5V": "#c0392b", "SDA": "#2980b9",
            "SCL": "#2980b9", "LED_DIN": "#e67e22", "BUZZ": "#8e44ad"}
    pts = {}
    for l in find(t, "label"):
        at = find(l, "at")[0]
        net = l[1].strip('"')
        x, y, a = float(at[1]), float(at[2]), float(at[3])
        pts.setdefault(net, []).append((x, y))
        dx = 4 if a == 0 else (-4 if a == 180 else 0)
        dy = 0 if a in (0, 180) else (-4 if a == 90 else 4)
        ax.annotate(net, (x, y), (x + dx, y + dy), fontsize=7, fontweight="bold",
                    color=NETC.get(net, "#555"),
                    ha="left" if a == 0 else ("right" if a == 180 else "center"),
                    va="center", zorder=6)
    for net, ps in pts.items():
        for i in range(len(ps) - 1):
            ax.plot([ps[i][0], ps[i + 1][0]], [ps[i][1], ps[i + 1][1]],
                    ls=":", lw=0.9, color=NETC.get(net, "#999"), alpha=0.55, zorder=1)
    for nc in find(t, "no_connect"):
        at = find(nc, "at")[0]
        x, y = float(at[1]), float(at[2])
        ax.plot([x - 1.2, x + 1.2], [y - 1.2, y + 1.2], color="#aaa", lw=1.2, zorder=3)
        ax.plot([x - 1.2, x + 1.2], [y + 1.2, y - 1.2], color="#aaa", lw=1.2, zorder=3)

    ax.set_xlim(70, 230)
    ax.set_ylim(180, 55)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Loci Vision V0 schematic  (dotted = same net, X = no connect)",
                 fontsize=12, pad=14)
    plt.tight_layout()
    plt.savefig(os.path.join(IMG, "schematic-v0.png"), dpi=100,
                bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("  docs/images/schematic-v0.png")


if __name__ == "__main__":
    print("Rendering previews...")
    enclosure_sheet()
    cradle_sheet()
    schematic_sheet()
    print("done")
