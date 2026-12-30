#!/usr/bin/env python3
"""Build sleek, rounded/aerodynamic Front Bumper 25 deg ArnoStyle V4 in FreeCAD:
- Balanced ~3.6 mm front protection wall + full coverage of cam plates and front bottom plate sides (X=±17.4 mm)
- Rounded outer profile & generous fillets for aerodynamics and impact deflection
- Wide ~48 deg inner camera FOV bevels on both cheeks and lower bridge
- Clean underside (no antenna block — Crossfire Immortal-T has its own dedicated mount)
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


# 1. Balanced symmetric cheeks (X_OUT=17.4 mm fully wraps bottom plate corners at X=±16.0 mm and cam plates at ±13.0 mm)
#    with ~3.6 mm front bumper wall parallel to the 25 deg cam plates and smooth rounded contour.
X_OUT = 17.4
X_IN = 9.85
cheek_pts = [
    (44.2, -4.8), (60.0, -4.8), (64.8, 0.2), (64.5, 5.6),
    (51.3, 32.1), (45.8, 34.4), (39.6, 33.0), (39.6, 24.8),
    (45.2, 22.0), (51.8, 9.8), (48.4, 3.8), (44.2, 1.0),
]
cheek_radii = [1.8, 3.4, 3.6, 3.6, 3.2, 3.0, 2.2, 2.2, 3.0, 2.8, 2.0, 1.4]
cheek_r = make_rounded_yz_face(cheek_pts, cheek_radii, x=X_IN).extrude(Vector(X_OUT - X_IN, 0, 0))
cheek_l = make_rounded_yz_face(cheek_pts, cheek_radii, x=-X_OUT).extrude(Vector(X_OUT - X_IN, 0, 0))

# 2. Clean aerodynamic lower chin bridge (smooth flat underside at Z=-4.8 mm, rounded nose, no antenna block)
chin_pts = [
    (48.0, -4.8), (60.0, -4.8), (64.8, 0.2), (64.5, 5.4),
    (58.8, 8.6), (53.2, 8.6), (52.0, 2.2), (50.6, 0.0), (48.0, -2.5),
]
chin_radii = [1.6, 3.4, 3.6, 3.4, 2.2, 2.0, 1.6, 1.0, 1.0]
chin = make_rounded_yz_face(chin_pts, chin_radii, x=-X_OUT).extrude(Vector(2.0 * X_OUT, 0, 0))

bumper_raw = cheek_r.fuse(cheek_l).fuse(chin).removeSplitter()

# 3. Wide camera FOV inner bevels (~48 deg outward on both cheeks + beveled chin top edge)
def make_fov_wedge(side: int) -> Part.Shape:
    slope_y_per_z = (47.7 - 61.1) / (31.0 - 4.0)  # -0.4963

    def sec_wire(z):
        y_cam = 61.1 + slope_y_per_z * (z - 4.0)
        pts_r = [
            (0.0, y_cam - 0.5),
            (9.85, y_cam - 0.5),
            (14.55, y_cam + 3.95),
            (14.55, y_cam + 14.0),
            (0.0, y_cam + 14.0),
        ]
        pts = pts_r if side > 0 else [(-x, y) for x, y in reversed(pts_r)]
        return wire_xy(pts, z)

    return Part.makeLoft([sec_wire(5.8), sec_wire(36.0)], True, True)


fov_cut_r = make_fov_wedge(+1)
fov_cut_l = make_fov_wedge(-1)
chin_fov_cut = Part.Face(wire_yz([(57.6, 9.0), (67.0, 9.0), (67.0, 3.4)], x=-9.85)).extrude(Vector(19.70, 0, 0))

# 4. Aerodynamic outer taper along upper cheeks (slims outer upper edge gently above Z=6 mm for a sleeker profile
#    while keeping full X=±17.4 mm protection over the bottom plate corners!)
def make_outer_aero_cut(side: int) -> Part.Shape:
    # Cuts a gentle outer chamfer on the upper front-outside corner (X from 17.4 -> 15.8 at the very top)
    pts_r = [
        (17.4, 34.0, 6.0),
        (17.4, 68.0, 6.0),
        (15.6, 68.0, 36.0),
        (15.6, 34.0, 36.0),
    ]
    # Build a clean wedge prism outside that slanted plane
    p0 = Vector(17.5 * side, 34.0, 7.0)
    p1 = Vector(22.0 * side, 34.0, 7.0)
    p2 = Vector(22.0 * side, 34.0, 36.5)
    p3 = Vector(15.9 * side, 34.0, 36.5)
    vecs = [p0, p1, p2, p3, p0] if side > 0 else [p0, p3, p2, p1, p0]
    return Part.Face(Part.makePolygon(vecs)).extrude(Vector(0, 36.0, 0))


outer_taper_r = make_outer_aero_cut(+1)
outer_taper_l = make_outer_aero_cut(-1)

# 5. Exact frame cutouts (cam plates, bottom plate, lower standoff, M3 screws)
cam_tol_face = Part.Face(wire_yz(dxf["cam_tol"], 0.0))
cam_cut_r = cam_tol_face.copy()
cam_cut_r.translate(Vector(9.85, 0, 0))
cam_cut_r = cam_cut_r.extrude(Vector(3.30, 0, 0))
cam_cut_l = cam_tol_face.copy()
cam_cut_l.translate(Vector(-13.15, 0, 0))
cam_cut_l = cam_cut_l.extrude(Vector(3.30, 0, 0))

bot_cut = Part.Face(wire_xy(dxf["bottom_tol"], -2.65)).extrude(Vector(0, 0, 2.80))
bot_slide_cut = Part.makeBox(32.5, 22.0, 2.80, Vector(-16.25, 36.0, -2.65))

lo_st_cut = Part.makeCylinder(2.60, 20.4, Vector(-10.2, lo_y, lo_z), Vector(1, 0, 0))
snap_box = Part.makeBox(20.4, 8.0, 4.1, Vector(-10.2, lo_y - 8.0, lo_z - 2.05))
snap_box.rotate(Vector(0, lo_y, lo_z), Vector(1, 0, 0), -18.0)

lo_m3_cut = Part.makeCylinder(1.65, 38.0, Vector(-19.0, lo_y, lo_z), Vector(1, 0, 0))
up_m3_cut = Part.makeCylinder(1.65, 38.0, Vector(-19.0, up_y, up_z), Vector(1, 0, 0))
# Clean recessed M3 screw seats leaving >= 2.0 mm solid clamping wall against cam plates (X=±13.0)
cb_cuts = [
    Part.makeCylinder(3.10, 5.0, Vector(15.2, lo_y, lo_z), Vector(1, 0, 0)),
    Part.makeCylinder(3.10, 5.0, Vector(-15.2, lo_y, lo_z), Vector(-1, 0, 0)),
    Part.makeCylinder(3.10, 5.0, Vector(14.9, up_y, up_z), Vector(1, 0, 0)),
    Part.makeCylinder(3.10, 5.0, Vector(-14.9, up_y, up_z), Vector(-1, 0, 0)),
]

bumper = bumper_raw.cut(Part.makeCompound([
    fov_cut_r, fov_cut_l, chin_fov_cut,
    outer_taper_r, outer_taper_l,
    cam_cut_r, cam_cut_l, bot_cut, bot_slide_cut,
    lo_st_cut, snap_box, lo_m3_cut, up_m3_cut,
] + cb_cuts)).removeSplitter()
bumper = max(bumper.Solids, key=lambda s: s.Volume)

# Generous aerodynamic rounding on outer cheek perimeter edges
for rad in (1.6, 1.2, 0.9):
    try:
        outer_edges = [
            e for e in bumper.Edges
            if (e.BoundBox.XMax > 15.3 or e.BoundBox.XMin < -15.3)
            and e.Length > 2.2
            and not isinstance(e.Curve, Part.Circle)
        ]
        if outer_edges:
            bf = bumper.makeFillet(rad, outer_edges)
            if bf.isValid() and bf.Volume > 1000:
                bumper = bf
                break
    except Exception:
        continue

stem = OUT_DIR / "jeno5_1.6_bumper_front_25deg_arnostyle_v4"
bumper.exportStep(f"{stem}.step")
m = MeshPart.meshFromShape(Shape=bumper, LinearDeflection=0.05, AngularDeflection=0.10, Relative=False)
m.write(f"{stem}.stl")
print(f"Built {stem.name}: {bumper.Volume:.1f} mm^3 (~{bumper.Volume * 0.00121:.1f} g), facets={m.CountFacets}", flush=True)
