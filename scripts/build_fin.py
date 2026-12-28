#!/usr/bin/env python3
"""Build slim reinforced ArnoStyle Fin V3 in FreeCAD."""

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


def make_rounded_face(pts, radii, plane="yz", coord=0.0):
    n = len(pts)
    edges, arc_s, arc_e, arc_m = [], [], [], []

    def to_vec(pt):
        if plane == "yz":
            return Vector(coord, pt[0], pt[1])
        return Vector(pt[0], pt[1], coord)

    for i in range(n):
        pp, pc, pn = to_vec(pts[(i - 1) % n]), to_vec(pts[i]), to_vec(pts[(i + 1) % n])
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


def rounded_rect_xy_wire(x_half, y_back, y_front, z, r=2.0):
    r = min(r, x_half * 0.45, (y_front - y_back) * 0.45)
    pts = [(-x_half, y_back), (x_half, y_back), (x_half, y_front), (-x_half, y_front)]
    return make_rounded_face(pts, [r] * 4, plane="xy", coord=z).OuterWire


def make_rounded_xz_slot(x_half, z_bot, z_top, y_start, y_len, r=1.8):
    r = min(r, x_half * 0.45, (z_top - z_bot) * 0.45)
    pts = [(-x_half, z_bot), (x_half, z_bot), (x_half, z_top), (-x_half, z_top)]
    edges, arc_s, arc_e, arc_m = [], [], [], []
    for i in range(4):
        pp = Vector(pts[(i - 1) % 4][0], y_start, pts[(i - 1) % 4][1])
        pc = Vector(pts[i][0], y_start, pts[i][1])
        pn = Vector(pts[(i + 1) % 4][0], y_start, pts[(i + 1) % 4][1])
        u1 = pp - pc
        u1.normalize()
        u2 = pn - pc
        u2.normalize()
        t1, t2 = pc + u1 * r, pc + u2 * r
        bis = u1 + u2
        bis.normalize()
        center = pc + bis * (r * math.sqrt(2.0))
        mid = center - bis * r
        arc_s.append(t1)
        arc_e.append(t2)
        arc_m.append(mid)
    for i in range(4):
        edges.append(Part.Arc(arc_s[i], arc_m[i], arc_e[i]).toShape())
        if (arc_s[(i + 1) % 4] - arc_e[i]).Length > 1e-4:
            edges.append(Part.makeLine(arc_e[i], arc_s[(i + 1) % 4]))
    return Part.Face(Part.Wire(edges)).extrude(Vector(0, y_len, 0))


loft_sections = [
    (27.0, 12.6, 11.5, 40.5, 2.4),
    (30.5, 11.8, 12.3, 42.0, 2.3),
    (35.0, 10.8, 13.4, 42.2, 2.1),
    (40.0, 9.9, 14.3, 40.8, 2.0),
    (46.0, 9.1, 14.8, 38.0, 1.9),
    (52.0, 8.5, 14.8, 34.2, 1.8),
    (58.0, 8.1, 14.3, 29.0, 1.7),
    (64.0, 7.8, 13.5, 22.5, 1.6),
    (68.0, 7.6, 12.6, 17.0, 1.5),
    (69.5, 6.6, 12.8, 15.8, 1.3),
]
fin_shell = Part.makeLoft([rounded_rect_xy_wire(xh, yb, yf, z, r) for (z, xh, yb, yf, r) in loft_sections], True, False)

base_pts_xy = [
    (-12.2, 11.5), (12.2, 11.5), (12.8, 21.8),
    (19.6, 23.0), (20.3, 26.52), (19.4, 30.0), (12.6, 32.0),
    (9.4, 35.5), (-9.4, 35.5), (-12.6, 32.0),
    (-19.4, 30.0), (-20.3, 26.52), (-19.6, 23.0), (-12.8, 21.8),
]
base_radii = [2.0, 2.0, 1.8, 2.0, 3.6, 2.2, 2.2, 1.8, 1.8, 2.2, 2.2, 3.6, 2.0, 1.8]
base_solid = make_rounded_face(base_pts_xy, base_radii, plane="xy", coord=27.0).extrude(Vector(0, 0, 2.2))

boss_cyl = Part.makeCylinder(4.35, 19.4, Vector(-9.70, up_y, up_z), Vector(1, 0, 0))
neck_pts = [(34.5, 27.0), (44.76, 24.55), (48.9, 27.5), (48.5, 31.8), (41.2, 38.5), (34.5, 33.2)]
neck_solid = make_rounded_face(neck_pts, [1.5, 3.2, 2.2, 2.2, 2.2, 1.5], plane="yz", coord=-9.70).extrude(Vector(19.4, 0, 0))

fin_body = fin_shell.fuse(base_solid).fuse(boss_cyl).fuse(neck_solid).removeSplitter()

side_cuts = [
    make_rounded_face([(17.8, 30.6), (37.5, 34.4), (35.2, 41.2), (19.0, 37.8)], [2.4] * 4, "yz", -22.0).extrude(Vector(44.0, 0, 0)),
    make_rounded_face([(19.2, 41.4), (33.8, 44.8), (30.4, 51.6), (19.4, 49.0)], [2.4] * 4, "yz", -22.0).extrude(Vector(44.0, 0, 0)),
    make_rounded_face([(18.8, 52.6), (27.6, 54.8), (23.4, 61.5), (17.8, 59.8)], [2.2] * 4, "yz", -22.0).extrude(Vector(44.0, 0, 0)),
]

inner_core_sections = [
    (29.4, 9.7, 15.6, 37.8, 1.6),
    (35.0, 8.1, 17.4, 38.2, 1.5),
    (40.0, 7.2, 18.4, 36.6, 1.4),
    (46.0, 6.4, 18.9, 33.8, 1.3),
    (52.0, 5.8, 18.9, 30.0, 1.2),
    (58.0, 5.4, 18.4, 24.8, 1.1),
    (64.2, 4.9, 17.5, 19.2, 0.9),
]
inner_cavity = Part.makeLoft([rounded_rect_xy_wire(xh, yb, yf, z, r) for (z, xh, yb, yf, r) in inner_core_sections], True, False)

fvent1 = make_rounded_xz_slot(5.5, 34.5, 42.2, 26.0, 24.0, r=2.0)
fvent2 = make_rounded_xz_slot(5.0, 45.8, 53.2, 22.0, 24.0, r=1.8)
fvent3 = make_rounded_xz_slot(4.6, 56.6, 63.0, 16.0, 22.0, r=1.6)

rvent1 = make_rounded_xz_slot(5.5, 32.5, 40.5, 8.0, 14.0, r=2.0)
rvent2 = make_rounded_xz_slot(4.8, 44.2, 51.8, 8.0, 14.0, r=1.8)
rvent3 = make_rounded_xz_slot(4.3, 55.5, 62.5, 8.0, 14.0, r=1.6)

base_cut = make_rounded_face([(-5.2, 16.5), (5.2, 16.5), (5.2, 31.5), (-5.2, 31.5)], [2.0] * 4, "xy", 25.0).extrude(Vector(0, 0, 6.0))

cam_fin_face = Part.Face(wire_yz(dxf["cam_tol_fin"], 0.0))
cam_fin_l = cam_fin_face.copy()
cam_fin_l.translate(Vector(-13.25, 0, 0))
cam_fin_l = cam_fin_l.extrude(Vector(3.50, 0, 0))
cam_fin_r = cam_fin_face.copy()
cam_fin_r.translate(Vector(9.75, 0, 0))
cam_fin_r = cam_fin_r.extrude(Vector(3.50, 0, 0))

up_bore = Part.makeCylinder(2.60, 22.0, Vector(-11.0, up_y, up_z), Vector(1, 0, 0))
ear_m3_l = Part.makeCylinder(1.65, 10.0, Vector(-16.4825, 26.520, 25.0), Vector(0, 0, 1))
ear_m3_r = Part.makeCylinder(1.65, 10.0, Vector(16.4825, 26.520, 25.0), Vector(0, 0, 1))
top_plane_cut = Part.makeBox(50.0, 35.0, 10.0, Vector(-25.0, 2.0, 17.0))
top_tol_solid = Part.Face(wire_xy(dxf["top_tol"], 25.0)).extrude(Vector(0, 0, 2.0))
bumper_clr_r = Part.makeBox(15.0, 20.0, 14.0, Vector(9.55, 38.6, 22.0))
bumper_clr_l = Part.makeBox(15.0, 20.0, 14.0, Vector(-24.55, 38.6, 22.0))

fin = fin_body.cut(Part.makeCompound(
    side_cuts + [
        inner_cavity, fvent1, fvent2, fvent3, rvent1, rvent2, rvent3, base_cut,
        up_bore, ear_m3_l, ear_m3_r, top_plane_cut,
        cam_fin_l, cam_fin_r, top_tol_solid, bumper_clr_r, bumper_clr_l,
    ]
)).removeSplitter()
fin = max(fin.Solids, key=lambda s: s.Volume)

stem = OUT_DIR / "jeno5_arnostyle_fin_v3"
fin.exportStep(f"{stem}.step")
m = MeshPart.meshFromShape(Shape=fin, LinearDeflection=0.06, AngularDeflection=0.12, Relative=False)
m.write(f"{stem}.stl")
print(f"Built {stem.name}: {fin.Volume:.1f} mm^3 (~{fin.Volume * 0.00121:.1f} g), facets={m.CountFacets}", flush=True)
