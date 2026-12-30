#!/usr/bin/env python3
"""Extract exact 2D plate contours and 3D reference STLs from the latest ArnoStyle DXF."""

import glob
import json
import os
import re
from pathlib import Path

import ezdxf
import ezdxf.path
import numpy as np
import trimesh
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

REPO = Path(__file__).resolve().parent.parent
BUILD = REPO / ".build"
REF_DIR = BUILD / "ref"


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


def flatten_exact(e, sagitta: float = 0.02):
    p = ezdxf.path.make_path(e)
    pts = [(float(v.x), float(v.y)) for v in p.flattening(sagitta)]
    if not pts:
        return []
    clean = [pts[0]]
    for pt in pts[1:]:
        if np.hypot(pt[0] - clean[-1][0], pt[1] - clean[-1][1]) > 1e-4:
            clean.append(pt)
    if len(clean) > 1 and np.hypot(clean[0][0] - clean[-1][0], clean[0][1] - clean[-1][1]) < 1e-4:
        clean.pop()
    return clean


def poly_area(pts) -> float:
    arr = np.array(pts)
    return float(0.5 * abs(np.dot(arr[:, 0], np.roll(arr[:, 1], -1)) - np.dot(arr[:, 1], np.roll(arr[:, 0], -1))))


def extract_plate(msp, xmin: float, xmax: float, x_off: float, y_off: float):
    outers = []
    circles = []
    for e in msp:
        if is_construction(e):
            continue
        t = e.dxftype()
        if t == "LWPOLYLINE":
            fp = flatten_exact(e)
            if len(fp) < 3:
                continue
            xs = [p[0] for p in fp]
            cx = (min(xs) + max(xs)) / 2
            if xmin < cx < xmax:
                shifted = [[p[0] - x_off, p[1] - y_off] for p in fp]
                outers.append((poly_area(shifted), shifted))
        elif t == "CIRCLE" and xmin < e.dxf.center.x < xmax:
            circles.append([float(e.dxf.center.x - x_off), float(e.dxf.center.y - y_off), float(e.dxf.radius)])
    outers.sort(key=lambda x: x[0], reverse=True)
    return {"outer": outers[0][1], "holes": [x[1] for x in outers[1:]], "circles": circles}


def clean_poly(pts, tol: float = 0.05, offset: float = 0.0):
    p = Polygon(pts).buffer(0)
    if offset != 0.0:
        p = p.buffer(offset, join_style=2, quad_segs=6)
    p = p.simplify(tol, preserve_topology=True)
    return [[round(x, 3), round(y, 3)] for x, y in list(p.exterior.coords)[:-1]]


def extrude_plate_xy(pdata, z0: float, h: float) -> trimesh.Trimesh:
    p = Polygon(pdata["outer"]).buffer(0)
    for hl in pdata["holes"]:
        if len(hl) >= 3:
            p = p.difference(Polygon(hl).buffer(0))
    for cx, cy, r in pdata["circles"]:
        p = p.difference(Point(cx, cy).buffer(r, resolution=24))
    m = trimesh.creation.extrude_polygon(p, h)
    m.apply_translation([0, 0, z0])
    if m.volume < 0:
        m.invert()
    return m


def extrude_cam(pdata, x0: float, h: float) -> trimesh.Trimesh:
    p = Polygon(pdata["outer"]).buffer(0)
    for hl in pdata["holes"]:
        if len(hl) >= 3:
            p = p.difference(Polygon(hl).buffer(0))
    for cy, cz, r in pdata["circles"]:
        p = p.difference(Point(cy, cz).buffer(r, resolution=24))
    m = trimesh.creation.extrude_polygon(p, h)
    v = m.vertices.copy()
    m.vertices = np.column_stack([v[:, 2] + x0, v[:, 0], v[:, 1]])
    m.fix_normals()
    if m.volume < 0:
        m.invert()
    return m


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    REF_DIR.mkdir(parents=True, exist_ok=True)

    dxf_path = find_latest_dxf()
    print(f"Extracting DXF: {dxf_path.relative_to(REPO)}")
    doc = ezdxf.readfile(str(dxf_path))
    msp = doc.modelspace()

    # Exact plate alignments anchored to DXF coordinates
    bot = extract_plate(msp, 395, 475, 433.6165, 173.990)
    top = extract_plate(msp, 585, 655, 616.897, 174.752)
    mid = extract_plate(msp, 740, 840, 787.245, 172.405)
    cam = extract_plate(msp, 1040, 1120, 1039.452, 135.889)

    # Upper front cam standoff is encoded as 2 arcs at (1084.205, 164.783) r=1.5
    up_arcs = [e for e in msp if not is_construction(e) and e.dxftype() == "ARC" and e.dxf.center.x > 1040 and abs(e.dxf.radius - 1.5) < 0.1]
    if up_arcs:
        up_y = float(up_arcs[0].dxf.center.x - 1039.452)
        up_z = float(up_arcs[0].dxf.center.y - 135.889)
    else:
        up_y, up_z = 44.758, 28.891
    cam["circles"].append([up_y, up_z, 1.5])
    lo_y, lo_z = cam["circles"][0][0], cam["circles"][0][1]

    standoffs = {
        "lower_front_yz": [lo_y, lo_z],
        "upper_front_yz": [up_y, up_z],
        "front_vert_xy": [[-16.4825, 26.520], [16.4825, 26.520]],
        "mid_vert_xy": [[-15.3425, -26.627], [15.3425, -26.627]],
        "rear_vert_xy": [[-11.500, -66.292], [11.500, -66.292]],
    }

    exact_data = {"dxf_file": str(dxf_path.relative_to(REPO)), "bottom": bot, "top": top, "mid": mid, "cam": cam, "standoffs": standoffs}
    (BUILD / "dxf_exact.json").write_text(json.dumps(exact_data, indent=2))

    fast_data = {
        "bottom_outer": clean_poly(bot["outer"], 0.04, 0.0),
        "bottom_tol": clean_poly(bot["outer"], 0.06, 0.20),
        "top_outer": clean_poly(top["outer"], 0.04, 0.0),
        "top_tol": clean_poly(top["outer"], 0.06, 0.15),
        "cam_outer": clean_poly(cam["outer"], 0.04, 0.0),
        "cam_tol": clean_poly(cam["outer"], 0.06, 0.18),
        "cam_tol_fin": clean_poly(cam["outer"], 0.06, 0.25),
        "standoffs": standoffs,
    }
    (BUILD / "dxf_fast.json").write_text(json.dumps(fast_data))

    # Extract arm centered on motor shaft hole (r=3.5) with tip pointing +Y
    arm_raw = extract_plate(msp, 60, 120, 0.0, 0.0)
    mc_x, mc_y = [(x, y) for x, y, r in arm_raw["circles"] if abs(r - 3.5) < 0.2][0]
    arm_pts = [[p[0] - mc_x, p[1] - mc_y] for p in arm_raw["outer"]]
    arm_holes = [[[p[0] - mc_x, p[1] - mc_y] for p in hl] for hl in arm_raw["holes"]]
    motor_holes = [[x - mc_x, y - mc_y, r] for x, y, r in arm_raw["circles"] if y > mc_y - 20]

    p_arm = Polygon(arm_pts).buffer(0)
    p_arm_tip = p_arm.intersection(box(-25, -10.6, 25, 30))
    p_arm_tol = p_arm.buffer(0.16, join_style=2, quad_segs=8).simplify(0.05, preserve_topology=True)
    # Slim collar following the carbon arm contour closely (+1.7 mm/side, ~24.9 mm wide max — no bulky side flare!)
    p_outer = p_arm_tip.buffer(1.7, join_style=1, quad_segs=12).simplify(0.06, preserve_topology=True)
    p_skid = p_outer.buffer(-0.85, join_style=1, quad_segs=12).simplify(0.06, preserve_topology=True)

    # Extract arm tip ventilation hole (exact DXF cutout ahead of motor screws)
    tip_holes = []
    for hl in arm_holes:
        ph = Polygon(hl).buffer(0)
        if ph.centroid.y > 5.0:
            ph_s = ph.simplify(0.05, preserve_topology=True)
            tip_holes.append([[round(x, 3), round(y, 3)] for x, y in list(ph_s.exterior.coords)[:-1]])

    arm_data = {
        "arm_exact": [[round(x, 3), round(y, 3)] for x, y in list(p_arm.simplify(0.04, preserve_topology=True).exterior.coords)[:-1]],
        "arm_tol": [[round(x, 3), round(y, 3)] for x, y in list(p_arm_tol.exterior.coords)[:-1]],
        "outer_collar": [[round(x, 3), round(y, 3)] for x, y in list(p_outer.exterior.coords)[:-1]],
        "skid_bevel": [[round(x, 3), round(y, 3)] for x, y in list(p_skid.exterior.coords)[:-1]],
        "tip_holes": tip_holes,
        "motor_holes": motor_holes,
    }
    (BUILD / "arm_polys.json").write_text(json.dumps(arm_data))

    # Build 3D reference meshes for collision verification & Blender renders
    m_bot = extrude_plate_xy(bot, -2.5, 2.5)
    m_top = extrude_plate_xy(top, 25.0, 2.0)
    m_mid = extrude_plate_xy(mid, 6.0, 2.5)
    m_cam_l = extrude_cam(cam, -13.0, 3.0)
    m_cam_r = extrude_cam(cam, 10.0, 3.0)
    m_cams = trimesh.util.concatenate([m_cam_l, m_cam_r])

    # Extract 6mm arms & key from existing 01-frame/jeno_5_1.6.0_arnostyle.stl
    arno_stl = trimesh.load(str(REPO / "01-frame" / "jeno_5_1.6.0_arnostyle.stl"), force="mesh")
    arms_key_comps = [
        c for c in arno_stl.split(only_watertight=False)
        if abs(c.bounds[0][2]) < 0.2 and ((c.bounds[1][0] - c.bounds[0][0]) > 90 or (14 < (c.bounds[1][0] - c.bounds[0][0]) < 20))
    ]
    m_arms_key = trimesh.util.concatenate(arms_key_comps)

    # Detect exact 4 motor centers & arm directions for hero render
    sec = m_arms_key.section(plane_origin=[0, 0, 3.0], plane_normal=[0, 0, 1])
    motors, tips = [], []
    for e in sec.entities:
        pts = sec.vertices[e.points][:, :2]
        w, h = pts[:, 0].max() - pts[:, 0].min(), pts[:, 1].max() - pts[:, 1].min()
        cx, cy = pts[:, 0].mean(), pts[:, 1].mean()
        if 6.5 < w < 7.5 and 6.5 < h < 7.5 and abs(cx) > 60:
            motors.append((cx, cy))
        if max(w, h) > 80:
            idx = int(np.argmax(np.hypot(pts[:, 0], pts[:, 1])))
            tips.append((pts[idx, 0], pts[idx, 1]))
    arm_poses = []
    for mx, my in sorted(motors):
        tx, ty = min(tips, key=lambda t: np.hypot(t[0] - mx, t[1] - my))
        rot_z = float(np.arctan2(ty - my, tx - mx) - np.pi / 2)
        arm_poses.append({"x": float(mx), "y": float(my), "rot_z": rot_z})
    (BUILD / "arm_poses.json").write_text(json.dumps(arm_poses, indent=2))

    # Single exact 6mm arm tip for arm bumper collision check (including tip airflow cutout)
    m_arm_single = extrude_plate_xy({"outer": arm_pts, "holes": arm_holes, "circles": motor_holes}, 0.0, 6.0)

    # Standoffs (6 x 25mm vertical + 2 x 20mm horizontal)
    sts = []
    for sx, sy in standoffs["front_vert_xy"] + standoffs["mid_vert_xy"] + standoffs["rear_vert_xy"]:
        c = trimesh.creation.cylinder(radius=2.5, height=25.0, sections=32)
        c.apply_translation([sx, sy, 12.5])
        sts.append(c)
    for sy, sz in [(lo_y, lo_z), (up_y, up_z)]:
        c = trimesh.creation.cylinder(radius=2.5, height=20.0, sections=32)
        c.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
        c.apply_translation([0, sy, sz])
        sts.append(c)
    m_standoffs = trimesh.util.concatenate(sts)

    # Walksnail Avatar HD V2 Pro Dual Antenna VTX (33.5 x 33.5 x 10.5 mm)
    m_vtx = trimesh.creation.box(extents=[33.5, 33.5, 10.5])
    m_vtx.apply_translation([0, -46.75, 6.75])

    m_bot.export(str(REF_DIR / "bottom.stl"))
    m_top.export(str(REF_DIR / "top.stl"))
    m_cams.export(str(REF_DIR / "cams.stl"))
    m_standoffs.export(str(REF_DIR / "standoffs.stl"))
    m_vtx.export(str(REF_DIR / "vtx_walksnail.stl"))
    m_arm_single.export(str(REF_DIR / "arm_single.stl"))
    trimesh.util.concatenate([m_bot, m_top, m_mid, m_cams, m_arms_key]).export(str(REF_DIR / "carbon.stl"))
    print(f"Exported exact JSON & reference STLs to {BUILD.relative_to(REPO)}/")


if __name__ == "__main__":
    main()
