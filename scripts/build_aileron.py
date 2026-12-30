#!/usr/bin/env python3
"""Build aerodynamic tapered ArnoStyle Fin V3:
- Stops directly behind the front top-plate M3 screw holes (Y >= 22.8 mm) for maximum LiPo clearance
- Aerodynamic wedge cross-section: slim rounded leading nose (+Y), widening toward the rear (-Y)
- Narrow central standoff boss (11 mm on the 20 mm upper standoff)
- Open-truss light/flexible design with continuous 4.0+ mm front spine & rear inner arch
"""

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
front_st_x, front_st_y = abs(dxf["standoffs"]["front_vert_xy"][0][0]), dxf["standoffs"]["front_vert_xy"][0][1]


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


def tapered_xy_wire(x_back, x_front, y_back, y_front, z, r_back=2.0, r_front=None):
    """Aerodynamic tapered wedge cross-section in XY: slim rounded front nose (+Y), wider rear (-Y)."""
    if r_front is None:
        r_front = min(x_front * 0.84, (y_front - y_back) * 0.42)
    r_back = min(r_back, x_back * 0.42, (y_front - y_back) * 0.42)
    r_front = min(r_front, x_front * 0.85, (y_front - y_back) * 0.42)
    pts = [
        (-x_back, y_back),
        (x_back, y_back),
        (x_front, y_front),
        (-x_front, y_front),
    ]
    return make_rounded_face(pts, [r_back, r_back, r_front, r_front], plane="xy", coord=z).OuterWire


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


# 1. Aerodynamic tapered fin outer shell:
#    - Stops strictly at Y_back >= 22.8 mm (right behind front M3 screw holes Y=26.52 mm -> maximum LiPo space!)
#    - Slim rounded front nose (x_front = 4.8 -> 2.2 mm), widening cleanly toward the rear (x_back = 13.4 -> 6.2 mm)
#    (z, x_back, x_front, y_back, y_front, r_back)
loft_sections = [
    (27.0, 13.4, 4.8, 22.8, 43.2, 2.2),
    (32.0, 12.4, 4.4, 23.0, 43.6, 2.1),
    (38.0, 11.2, 3.9, 23.4, 41.8, 2.0),
    (45.0, 10.0, 3.5, 23.8, 38.8, 1.9),
    (52.0, 9.0,  3.1, 23.9, 35.0, 1.8),
    (59.0, 8.1,  2.8, 23.6, 30.8, 1.6),
    (65.0, 7.2,  2.5, 23.1, 27.2, 1.5),
    (67.5, 6.2,  2.2, 23.0, 25.8, 1.2),
    (68.8, 4.4,  1.5, 23.3, 25.1, 1.0),
]
fin_shell = Part.makeLoft(
    [tapered_xy_wire(xb, xf, yb, yf, z, rb) for (z, xb, xf, yb, yf, rb) in loft_sections],
    True,
    False,
)

# 2. Compact base flange stopping right behind front M3 screw holes (Y_back = 22.8 mm)
base_pts_xy = [
    (-16.5, 22.8), (16.5, 22.8),
    (20.1, 24.2), (20.3, 26.52), (19.6, 29.8),
    (12.2, 31.8), (7.6, 35.6), (-7.6, 35.6), (-12.2, 31.8),
    (-19.6, 29.8), (-20.3, 26.52), (-20.1, 24.2),
]
base_radii = [2.2, 2.2, 2.2, 3.4, 2.2, 2.0, 2.0, 2.0, 2.0, 2.2, 3.4, 2.2]
base_solid = make_rounded_face(base_pts_xy, base_radii, plane="xy", coord=27.0).extrude(Vector(0, 0, 2.2))

# 3. Narrow front standoff boss (11.0 mm wide centered on the 20 mm standoff, NOT full standoff width!)
#    with smooth matching neck blending cleanly into the slim rounded nose.
BOSS_HALF_X = 5.5
boss_cyl = Part.makeCylinder(4.35, 2.0 * BOSS_HALF_X, Vector(-BOSS_HALF_X, up_y, up_z), Vector(1, 0, 0))
neck_pts = [(35.0, 27.0), (44.75, 24.55), (48.8, 27.8), (48.3, 31.6), (41.5, 37.2), (35.0, 32.5)]
neck_solid = make_rounded_face(neck_pts, [1.5, 3.0, 2.0, 2.0, 2.0, 1.5], plane="yz", coord=-4.7).extrude(Vector(9.4, 0, 0))

fin_body = fin_shell.fuse(base_solid).fuse(boss_cyl).fuse(neck_solid).removeSplitter()

# 4. Open-truss side windows strictly inside front/rear spines:
#    - Rear inner arch stays >= 4.2 mm thick everywhere!
#    - Front leading aero spine stays >= 4.3 mm thick continuous from base to tip!
side_cuts = [
    make_rounded_face([(27.6, 31.2), (38.8, 33.4), (36.4, 40.0), (28.0, 38.0)], [2.2] * 4, "yz", -22.0).extrude(Vector(44.0, 0, 0)),
    make_rounded_face([(28.0, 42.8), (34.4, 44.2), (30.8, 51.4), (28.0, 50.2)], [1.8] * 4, "yz", -22.0).extrude(Vector(44.0, 0, 0)),
]

# 5. Tapered hollow core matching the aerodynamic outer wedge (sides >= 2.2 mm, front >= 4.2 mm, rear >= 4.0 mm)
inner_core_sections = [
    (29.4, 10.6, 2.4, 27.0, 39.0, 1.5),
    (36.0, 9.2,  2.1, 27.5, 38.2, 1.4),
    (43.0, 7.8,  1.8, 28.0, 35.6, 1.3),
    (50.0, 6.6,  1.5, 28.1, 32.0, 1.1),
    (55.5, 5.4,  1.2, 27.8, 29.3, 0.9),
]
inner_cavity = Part.makeLoft(
    [tapered_xy_wire(xb, xf, yb, yf, z, rb) for (z, xb, xf, yb, yf, rb) in inner_core_sections],
    True,
    False,
)

# 6. Rear face lightening/flex vents (strictly behind y_front - 4.2 mm so the smooth aero leading nose is NEVER pierced!)
rvent1 = make_rounded_xz_slot(5.2, 31.6, 39.8, 19.0, 16.0, r=2.0)  # Y <= 35.0 (y_front >= 40.9)
rvent2 = make_rounded_xz_slot(4.4, 42.8, 51.0, 19.0, 12.0, r=1.8)  # Y <= 31.0 (y_front >= 35.5)
rvent3 = make_rounded_xz_slot(3.5, 54.0, 61.2, 19.0, 7.0,  r=1.4)  # Y <= 26.0 (y_front >= 29.5)

# Small center base relief cutout
base_cut = make_rounded_face([(-5.2, 25.4), (5.2, 25.4), (3.8, 33.2), (-3.8, 33.2)], [1.8] * 4, "xy", 25.0).extrude(Vector(0, 0, 6.0))

# 7. Exact frame, standoff, screw & bumper clearances
cam_fin_face = Part.Face(wire_yz(dxf["cam_tol_fin"], 0.0))
cam_fin_l = cam_fin_face.copy()
cam_fin_l.translate(Vector(-13.25, 0, 0))
cam_fin_l = cam_fin_l.extrude(Vector(3.50, 0, 0))
cam_fin_r = cam_fin_face.copy()
cam_fin_r.translate(Vector(9.75, 0, 0))
cam_fin_r = cam_fin_r.extrude(Vector(3.50, 0, 0))

up_bore = Part.makeCylinder(2.60, 22.0, Vector(-11.0, up_y, up_z), Vector(1, 0, 0))
ear_m3_l = Part.makeCylinder(1.65, 10.0, Vector(-front_st_x, front_st_y, 25.0), Vector(0, 0, 1))
ear_m3_r = Part.makeCylinder(1.65, 10.0, Vector(front_st_x, front_st_y, 25.0), Vector(0, 0, 1))
top_plane_cut = Part.makeBox(50.0, 28.0, 10.0, Vector(-25.0, 10.0, 17.0))
top_tol_solid = Part.Face(wire_xy(dxf["top_tol"], 25.0)).extrude(Vector(0, 0, 2.0))
bumper_clr_r = Part.makeBox(15.0, 20.0, 14.0, Vector(9.55, 38.6, 22.0))
bumper_clr_l = Part.makeBox(15.0, 20.0, 14.0, Vector(-24.55, 38.6, 22.0))

fin = fin_body.cut(Part.makeCompound(
    side_cuts + [
        inner_cavity, rvent1, rvent2, rvent3, base_cut,
        up_bore, ear_m3_l, ear_m3_r, top_plane_cut,
        cam_fin_l, cam_fin_r, top_tol_solid, bumper_clr_r, bumper_clr_l,
    ]
)).removeSplitter()
fin = max(fin.Solids, key=lambda s: s.Volume)

stem = OUT_DIR / "jeno5_arnostyle_aileron_v3"
fin.exportStep(f"{stem}.step")
m = MeshPart.meshFromShape(Shape=fin, LinearDeflection=0.06, AngularDeflection=0.12, Relative=False)
m.write(f"{stem}.stl")
print(f"Built {stem.name}: {fin.Volume:.1f} mm^3 (~{fin.Volume * 0.00121:.1f} g), facets={m.CountFacets}", flush=True)
