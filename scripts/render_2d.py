#!/usr/bin/env python3
"""Generate 2D machining guide (arno_tutorial.png) and 2D comparison (comparison_frames_2d.png) from the latest DXF."""

import glob
import os
import re
import subprocess
import urllib.request
from pathlib import Path

import ezdxf
import ezdxf.path
import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from matplotlib.lines import Line2D

REPO = Path(__file__).resolve().parent.parent
BUILD = REPO / ".build"
REF_DIR = BUILD / "ref"
IMAGES = REPO / "images"
BASE_STL_URL = "https://raw.githubusercontent.com/WE-are-FPV/JeNo-5.1/main/01-FRAME/JeNo%205_1.6.0.stl"


def find_latest_dxf() -> Path:
    env_dxf = os.environ.get("DXF_FILE")
    if env_dxf:
        return Path(env_dxf).resolve()
    candidates = glob.glob(str(REPO / "01-frame" / "*arnostyle*.dxf"))
    if not candidates:
        raise FileNotFoundError("No ArnoStyle DXF found in 01-frame/")

    def ver_key(p: str) -> int:
        m = re.search(r"_v(\d+)\.dxf$", p)
        return int(m.group(1)) if m else 0

    candidates.sort(key=ver_key)
    return Path(candidates[-1])


def is_construction(e) -> bool:
    lt = str(e.dxf.get("linetype", "")).upper()
    return "DASH" in lt or "CENTER" in lt or "HIDDEN" in lt


def ensure_base_stl() -> Path:
    REF_DIR.mkdir(parents=True, exist_ok=True)
    base_stl = REF_DIR / "jeno_5_1.6.0_base.stl"
    if base_stl.exists() and base_stl.stat().st_size > 1000:
        return base_stl

    # Try extracting from local git history (upstream commit from WE-are-FPV/JeNo-5.1)
    try:
        res = subprocess.run(
            ["git", "-C", str(REPO), "show", "b04b74d:01-FRAME/JeNo 5_1.6.0.stl"],
            capture_output=True,
            check=True,
        )
        if len(res.stdout) > 1000:
            base_stl.write_bytes(res.stdout)
            return base_stl
    except Exception:
        pass

    # Fallback: download official base STL from upstream GitHub
    print(f"Downloading base JeNo 5.1 STL from {BASE_STL_URL} ...")
    urllib.request.urlretrieve(BASE_STL_URL, str(base_stl))
    return base_stl


def render_tutorial(msp) -> None:
    fig, ax = plt.subplots(figsize=(16.5, 10.5), facecolor="white")
    ax.set_facecolor("white")

    def plot_plate_box(xmin, xmax, target_cx, target_cy, color="black", lw=1.35):
        ents = []
        for e in msp:
            if is_construction(e):
                continue
            try:
                pts = np.array([[v.x, v.y] for v in ezdxf.path.make_path(e).flattening(0.03)])
                if len(pts) >= 2 and xmin <= pts[:, 0].mean() <= xmax:
                    ents.append((e, pts))
            except Exception:
                pass
        all_pts = np.vstack([p for _, p in ents])
        cx = (all_pts[:, 0].min() + all_pts[:, 0].max()) / 2
        cy = (all_pts[:, 1].min() + all_pts[:, 1].max()) / 2
        for e, pts in ents:
            c, w = color, lw
            span = max(np.ptp(pts[:, 0]), np.ptp(pts[:, 1]))
            if xmin == 50 and e.dxftype() == "CIRCLE" and e.dxf.center.y < 140 and e.dxf.radius > 1.8:
                c, w = "#dc2626", 2.0
            elif xmin == 380 and span < 15.0 and 160 < pts[:, 1].mean() < 188 and 428 < pts[:, 0].mean() < 440:
                c, w = "#dc2626", 1.8
            elif xmin == 560 and e.dxftype() == "CIRCLE" and abs(e.dxf.radius - 3.0) < 0.2:
                c, w = "#16a34a", 2.2
            elif xmin == 730 and e.dxftype() == "CIRCLE" and (abs(e.dxf.radius - 3.4) < 0.2 or abs(e.dxf.radius - 2.25) < 0.2):
                c, w = "#16a34a", 2.2
            ax.plot(pts[:, 0] - cx + target_cx, pts[:, 1] - cy + target_cy, color=c, lw=w)

    plot_plate_box(50, 150, 22, 0)
    plot_plate_box(240, 310, 54, 45)
    plot_plate_box(380, 500, 108, -5)
    plot_plate_box(560, 680, 178, -5)
    plot_plate_box(730, 850, 245, 15)
    plot_plate_box(1040, 1120, 314, 22)

    for vx in [70, 152, 204, 286]:
        ax.axvline(vx, color="#0f172a", lw=2.2)

    for tx, ty, txt in [
        (22, 95, "Arm\n6mm (x4)"),
        (54, 82, "Key\n6mm (x1)"),
        (108, 95, "Bottom\n2.5mm (x1)"),
        (178, 95, "Top 01\n2mm (x1)"),
        (245, 88, "Mid plate\n2.5mm (x1)"),
        (314, 85, "Cam plates 25°\n3mm (x2)"),
    ]:
        ax.text(tx, ty, txt, ha="center", va="center", fontsize=12.5, fontweight="bold", color="#0f172a")

    ax.text(22, -74, "chamfered\n(2 sides : 1mm)", ha="center", va="top", fontsize=10, color="#d97706", fontweight="bold")
    ax.text(22, -89, "+ pressnuts\nØ6.4 × 3.5mm\nØ4.3 × 4mm", ha="center", va="top", fontsize=9, color="#dc2626", fontweight="bold")
    ax.text(108, -78, "chamfered (1mm)", ha="center", va="top", fontsize=10.5, color="#d97706", fontweight="bold")
    ax.text(108, -89, "+ 4 pockets : depth 0.5mm", ha="center", va="top", fontsize=10.5, color="#dc2626", fontweight="bold")
    ax.text(178, -68, "chamfered (0.7mm)", ha="center", va="top", fontsize=9.5, color="#d97706", fontweight="bold")
    ax.text(178, -77, "+ 4 countersunk", ha="center", va="top", fontsize=10, color="#16a34a", fontweight="bold")
    ax.text(245, -24, "4 countersunk M3\n4 countersunk M2", ha="center", va="top", fontsize=11, color="#16a34a", fontweight="bold")

    ax.set_xlim(-2, 344)
    ax.set_ylim(-106, 112)
    ax.set_aspect("equal")
    ax.axis("off")
    plt.tight_layout(pad=0.3)
    out = IMAGES / "arno_tutorial.png"
    plt.savefig(str(out), dpi=150, bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"Saved {out.relative_to(REPO)}")


def render_comparison(msp, ver_label: str) -> None:
    base_all = trimesh.load(str(ensure_base_stl()), force="mesh")
    b_comps = base_all.split(only_watertight=False)
    base_bot = [c for c in b_comps if c.bounds[0][2] < -2.0 and (c.bounds[1][1] - c.bounds[0][1]) > 100][0]
    base_top = [c for c in b_comps if c.bounds[0][2] > 28.0 and (c.bounds[1][1] - c.bounds[0][1]) > 100][0]
    base_cam = [
        c for c in b_comps
        if (c.bounds[1][2] - c.bounds[0][2]) > 35
        and 2.5 < (c.bounds[1][0] - c.bounds[0][0]) < 3.5
        and c.bounds[0][0] > 0
    ][0]

    def plot_sec(ax, mesh, origin, normal, axes_idx, color, lw=1.6, ls="--"):
        s = mesh.section(plane_origin=origin, plane_normal=normal)
        if s is None:
            return
        for e in s.entities:
            pts = s.vertices[e.points]
            ax.plot(pts[:, axes_idx[0]], pts[:, axes_idx[1]], color=color, lw=lw, ls=ls)

    def plot_dxf_exact_box(ax, xmin, xmax, x_off, y_off, color, lw=1.9):
        for e in msp:
            if is_construction(e):
                continue
            try:
                pts = np.array([[v.x, v.y] for v in ezdxf.path.make_path(e).flattening(0.03)])
                if len(pts) >= 2 and xmin <= pts[:, 0].mean() <= xmax:
                    ax.plot(pts[:, 0] - x_off, pts[:, 1] - y_off, color=color, lw=lw)
            except Exception:
                pass

    c_base, c_arno = "#2563eb", "#dc2626"
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    fig = plt.figure(figsize=(18, 11.2), facecolor="white")
    gs = fig.add_gridspec(2, 3, height_ratios=[0.92, 1.25], hspace=0.22, wspace=0.18)

    ax_side = fig.add_subplot(gs[0, :])
    ax_side.set_facecolor("white")
    plot_sec(ax_side, base_cam, [11.5, 0, 0], [1, 0, 0], (1, 2), c_base, 1.8, "--")
    ax_side.add_patch(patches.Rectangle((-74.37, -2.5), 158.50, 2.5, fill=False, ec=c_base, lw=1.6, ls="--"))
    ax_side.add_patch(patches.Rectangle((-73.40, 30.0), 134.09, 2.0, fill=False, ec=c_base, lw=1.6, ls="--"))
    for sy in [-69.28, -26.62, 26.62, 51.27]:
        ax_side.add_patch(patches.Rectangle((sy - 2.5, 0), 5.0, 30.0, fill=False, ec=c_base, lw=1.2, ls=":"))
    plot_dxf_exact_box(ax_side, 1040, 1120, 1039.452, 135.889, c_arno, 2.1)
    ax_side.add_patch(patches.Rectangle((-71.38, -2.5), 130.76, 2.5, fill=False, ec=c_arno, lw=2.0))
    ax_side.add_patch(patches.Rectangle((-70.50, 25.0), 106.44, 2.0, fill=False, ec=c_arno, lw=2.0))
    for sy in [-66.29, -26.63, 26.52]:
        ax_side.add_patch(patches.Rectangle((sy - 2.5, 0), 5.0, 25.0, fc=c_arno, alpha=0.12, ec=c_arno, lw=1.4))
    ax_side.set_xlim(-82, 94)
    ax_side.set_ylim(-6, 42)
    ax_side.set_aspect("equal")
    ax_side.set_title("Profil (Y–Z)", fontsize=12, fontweight="bold", color="#1e293b", pad=8)
    ax_side.grid(True, alpha=0.2)

    handles = [
        Line2D([0], [0], color=c_base, lw=2.0, ls="--", label="JeNo 5.1 Base (v1.6.0)"),
        Line2D([0], [0], color=c_arno, lw=2.2, ls="-", label=f"JeNo 5.1 ArnoStyle ({ver_label})"),
    ]
    fig.legend(handles=handles, loc="upper center", ncol=2, frameon=False, fontsize=12.5, bbox_to_anchor=(0.5, 0.985))

    ax_bot = fig.add_subplot(gs[1, 0])
    plot_sec(ax_bot, base_bot, [0, 0, -1.25], [0, 0, 1], (0, 1), c_base, 1.5, "--")
    plot_dxf_exact_box(ax_bot, 395, 475, 433.6165, 173.990, c_arno, 1.8)
    ax_bot.set_xlim(-44, 44)
    ax_bot.set_ylim(-80, 90)
    ax_bot.set_aspect("equal")
    ax_bot.set_title("Bottom Plate", fontsize=12, fontweight="bold", color="#1e293b", pad=6)
    ax_bot.grid(True, alpha=0.2)

    ax_top = fig.add_subplot(gs[1, 1])
    plot_sec(ax_top, base_top, [0, 0, 31.0], [0, 0, 1], (0, 1), c_base, 1.5, "--")
    plot_dxf_exact_box(ax_top, 585, 655, 616.897, 174.752, c_arno, 1.9)
    ax_top.set_xlim(-30, 30)
    ax_top.set_ylim(-80, 68)
    ax_top.set_aspect("equal")
    ax_top.set_title("Top Plate", fontsize=12, fontweight="bold", color="#1e293b", pad=6)
    ax_top.grid(True, alpha=0.2)

    ax_cam = fig.add_subplot(gs[1, 2])
    plot_sec(ax_cam, base_cam, [11.5, 0, 0], [1, 0, 0], (1, 2), c_base, 1.6, "--")
    plot_dxf_exact_box(ax_cam, 1040, 1120, 1039.452, 135.889, c_arno, 2.0)
    ax_cam.set_xlim(12, 92)
    ax_cam.set_ylim(-6, 44)
    ax_cam.set_aspect("equal")
    ax_cam.set_title("Cam Plate 25°", fontsize=12, fontweight="bold", color="#1e293b", pad=6)
    ax_cam.grid(True, alpha=0.2)

    for ax in [ax_side, ax_bot, ax_top, ax_cam]:
        for sp in ["top", "right"]:
            ax.spines[sp].set_visible(False)
        for sp in ["bottom", "left"]:
            ax.spines[sp].set_color("#cbd5e1")
        ax.tick_params(colors="#64748b", labelsize=8.5)

    out = IMAGES / "comparison_frames_2d.png"
    plt.savefig(str(out), dpi=150, bbox_inches="tight", facecolor="white")
    plt.close()
    print(f"Saved {out.relative_to(REPO)}")


def main() -> None:
    IMAGES.mkdir(parents=True, exist_ok=True)
    dxf_path = find_latest_dxf()
    m = re.search(r"_(v\d+)\.dxf$", dxf_path.name)
    ver_label = m.group(1) if m else "latest"
    print(f"Rendering 2D visuals from {dxf_path.relative_to(REPO)} ({ver_label})")
    doc = ezdxf.readfile(str(dxf_path))
    msp = doc.modelspace()
    render_tutorial(msp)
    render_comparison(msp, ver_label)


if __name__ == "__main__":
    main()
