#!/usr/bin/env python3
"""Build Front Bumper 25 deg ArnoStyle V4 (with Crossfire Immortal-T mount) in FreeCAD."""

import json
import math
from pathlib import Path

import FreeCAD  # noqa: F401
import MeshPart
import Part
from FreeCAD import Vector

REPO = Path(__file__).resolve().parent.parent if "__file__" in globals() else Path.cwd()
BUILD = REPO / ".build"
OUT_DIR = REPO / "02-tpu"

dxf = json.loads((BUILD / "dxf_fast.json").read_text())
lo_y, lo_z = dxf["standoffs"]["lower_front_yz"]
up_y, up_z = dxf["standoffs"]["upper_front_yz"]


def wire_xy(pts, z=0.0):
    vecs = [Vector(p[0], p[1], z) for p in pts]
    if (vecs[0] - vecs[-1]).Length > 1e-4:
        vecs.append(vecs[0])
    return Part.makePolygon(vecs)


def wire_yz(pts, x=0.0):
    vecs = [Vector(x, p[0], p[1]) for p in pts]
    if (vecs[0] - vecs[-1]).Length > 1e-4:
        vecs.append(vecs[0])
    return Part.makePolygon(vecs)


def make_rounded_yz_face(pts_yz, radii, x=0.0):
    n = len(pts_yz)
    edges, arc_s, arc_e, arc_m = [], [], [], []
    for i in range(n):
        pp = Vector(x, pts_yz[(i - 1) % n][0], pts_yz[(i - 1) % n][1])
        pc = Vector(x, pts_yz[i][0], pts_yz[i][1])
        pn = Vector(x, pts_yz[(i + 1) % n][0], pts_yz[(i + 1) % n][1])
        r = radii[i]
        v1, v2 = pp - pc, pn - pc
        l1, l2 = v1.Length, v2.Length
        u1, u2 = v1 * (1.0 / l1), v2 * (1.0 / l2)
        ang = math.acos(max(-1.0, min(1.0, u1.dot(u2))))
        if r <= 0.05 or abs(math.pi - ang) < 0.02:
            arc_s.append(pc)
            arc_e.append(pc)
            arc_m.append(None)
        else:
            d = min(r / math.tan(ang / 2.0), l1 * 0.45, l2 * 0.45)
            r_eff = d * math.tan(ang / 2.0)
            t1, t2 = pc + u1 * d, pc + u2 * d
            bis = u1 + u2
            bis.normalize()
            center = pc + bis * (r_eff / math.sin(ang / 2.0))
            mid = center - bis * r_eff
            arc_s.append(t1)
            arc_e.append(t2)
            arc_m.append(mid)
    for i in range(n):
        if arc_m[i] is not None:
            edges.append(Part.Arc(arc_s[i], arc_m[i], arc_e[i]).toShape())
        if (arc_s[(i + 1) % n] - arc_e[i]).Length > 1e-4:
            edges.append(Part.makeLine(arc_e[i], arc_s[(i + 1) % n]))
    return Part.Face(Part.Wire(edges))


cheek_pts = [
    (41.5, -5.6), (61.5, -5.6), (66.5, -0.2), (65.4, 5.6),
    (52.0, 32.4), (46.2, 34.8), (39.4, 33.2), (39.4, 24.4),
    (46.0, 21.5), (51.0, 10.5), (46.8, 4.0), (41.5, 1.2), (39.0, -2.5),
]
cheek_radii = [1.5, 3.0, 3.0, 3.2, 3.2, 3.0, 2.2, 2.2, 3.0, 3.0, 2.0, 1.2, 1.0]
cheek_r = make_rounded_yz_face(cheek_pts, cheek_radii, x=9.85).extrude(Vector(7.65, 0, 0))
cheek_l = make_rounded_yz_face(cheek_pts, cheek_radii, x=-17.50).extrude(Vector(7.65, 0, 0))

chin_pts = [
    (49.0, -5.6), (61.5, -5.6), (66.5, -0.2), (65.4, 5.6),
    (60.5, 8.5), (53.5, 8.5), (52.0, 2.5), (49.0, 1.2), (46.8, -2.5),
]
chin_radii = [1.5, 3.0, 3.0, 3.2, 2.5, 2.2, 1.8, 1.2, 1.0]
chin = make_rounded_yz_face(chin_pts, chin_radii, x=-17.5).extrude(Vector(35.0, 0, 0))

bumper_raw = cheek_r.fuse(cheek_l).fuse(chin).removeSplitter()

cam_tol_face = Part.Face(wire_yz(dxf["cam_tol"], 0.0))
cam_cut_r = cam_tol_face.copy()
cam_cut_r.translate(Vector(9.85, 0, 0))
cam_cut_r = cam_cut_r.extrude(Vector(3.30, 0, 0))
cam_cut_l = cam_tol_face.copy()
cam_cut_l.translate(Vector(-13.15, 0, 0))
cam_cut_l = cam_cut_l.extrude(Vector(3.30, 0, 0))

bot_cut = Part.Face(wire_xy(dxf["bottom_tol"], -2.65)).extrude(Vector(0, 0, 2.80))
bot_slide_cut = Part.makeBox(32.6, 22.0, 2.80, Vector(-16.3, 36.0, -2.65))

lo_st_cut = Part.makeCylinder(2.60, 20.4, Vector(-10.2, lo_y, lo_z), Vector(1, 0, 0))
snap_box = Part.makeBox(20.4, 8.0, 4.1, Vector(-10.2, lo_y - 8.0, lo_z - 2.05))
snap_box.rotate(Vector(0, lo_y, lo_z), Vector(1, 0, 0), -18.0)

lo_m3_cut = Part.makeCylinder(1.65, 36.0, Vector(-18.0, lo_y, lo_z), Vector(1, 0, 0))
up_m3_cut = Part.makeCylinder(1.65, 36.0, Vector(-18.0, up_y, up_z), Vector(1, 0, 0))
cb_cuts = [
    Part.makeCylinder(3.15, 5.0, Vector(15.2, lo_y, lo_z), Vector(1, 0, 0)),
    Part.makeCylinder(3.15, 5.0, Vector(-15.2, lo_y, lo_z), Vector(-1, 0, 0)),
    Part.makeCylinder(3.15, 5.0, Vector(15.2, up_y, up_z), Vector(1, 0, 0)),
    Part.makeCylinder(3.15, 5.0, Vector(-15.2, up_y, up_z), Vector(-1, 0, 0)),
]

# Crossfire Immortal-T integrated mount under nose
ant_y, ant_z = 62.6, -1.9
ant_arm_bore = Part.makeCylinder(1.75, 36.0, Vector(-18.0, ant_y, ant_z), Vector(1, 0, 0))
ant_hub_bore = Part.makeCylinder(2.80, 15.0, Vector(-7.5, ant_y, ant_z), Vector(1, 0, 0))
ant_snap_slit = Part.makeBox(36.0, 2.1, 5.5, Vector(-18.0, ant_y - 1.05, ant_z - 5.5))
coax_channel = Part.makeBox(3.8, 17.5, 4.2, Vector(-1.9, 46.0, -5.8))
ziptie_cuts = [
    Part.makeBox(3.0, 3.5, 1.8, Vector(-10.5, ant_y - 4.0, -5.8)),
    Part.makeBox(3.0, 3.5, 1.8, Vector(7.5, ant_y - 4.0, -5.8)),
    Part.makeBox(3.0, 2.2, 6.5, Vector(-10.5, ant_y - 3.6, -5.8)),
    Part.makeBox(3.0, 2.2, 6.5, Vector(7.5, ant_y - 3.6, -5.8)),
]

bumper = bumper_raw.cut(Part.makeCompound([
    cam_cut_r, cam_cut_l, bot_cut, bot_slide_cut,
    lo_st_cut, snap_box, lo_m3_cut, up_m3_cut,
    ant_arm_bore, ant_hub_bore, ant_snap_slit, coax_channel,
] + cb_cuts + ziptie_cuts)).removeSplitter()
bumper = max(bumper.Solids, key=lambda s: s.Volume)

try:
    outer_edges = [
        e for e in bumper.Edges
        if ((abs(e.BoundBox.XMin + 17.5) < 0.05 and abs(e.BoundBox.XMax + 17.5) < 0.05) or
            (abs(e.BoundBox.XMin - 17.5) < 0.05 and abs(e.BoundBox.XMax - 17.5) < 0.05))
        and e.Length > 2.0
        and not (isinstance(e.Curve, Part.Circle) and abs(e.Curve.Radius - 3.15) < 0.25)
    ]
    if outer_edges:
        bf = bumper.makeFillet(1.0, outer_edges)
        if bf.isValid():
            bumper = bf
except Exception:
    pass

stem = OUT_DIR / "jeno5_1.6_bumper_front_25deg_arnostyle_v4"
bumper.exportStep(f"{stem}.step")
m = MeshPart.meshFromShape(Shape=bumper, LinearDeflection=0.06, AngularDeflection=0.12, Relative=False)
m.write(f"{stem}.stl")
print(f"Built {stem.name}: {bumper.Volume:.1f} mm^3 (~{bumper.Volume * 0.00121:.1f} g), facets={m.CountFacets}", flush=True)
