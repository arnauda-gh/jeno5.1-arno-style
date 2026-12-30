#!/usr/bin/env python3
"""Build slim Front Bumper 25 deg ArnoStyle V4 (wide camera FOV bevel + under-chin captive Crossfire Immortal-T mount) in FreeCAD."""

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


# 1. Slim symmetric cheeks wrapping cam plates (X=[10,13]) with outer face at X=±15.4 mm (2.4 mm outer wall)
#    and slim ~2.6 mm front bumper wall parallel to the 25 deg cam plate leading edge.
X_OUT = 15.4
X_IN = 9.85
cheek_pts = [
    (46.0, -4.6), (59.2, -4.6), (63.7, 0.2), (63.4, 5.2),
    (50.2, 31.6), (45.6, 33.8), (40.4, 32.5), (40.4, 25.4),
    (45.5, 22.8), (52.4, 9.2), (49.6, 4.0), (46.0, 0.8),
]
cheek_radii = [1.4, 2.4, 2.4, 2.6, 2.6, 2.4, 1.8, 1.8, 2.4, 2.4, 1.8, 1.2]
cheek_r = make_rounded_yz_face(cheek_pts, cheek_radii, x=X_IN).extrude(Vector(X_OUT - X_IN, 0, 0))
cheek_l = make_rounded_yz_face(cheek_pts, cheek_radii, x=-X_OUT).extrude(Vector(X_OUT - X_IN, 0, 0))

# 2. Slim lower chin bridge + integrated under-chin Crossfire Immortal-T skid pod:
#    - Tucked strictly underneath the bottom plate (Y=51.8, Z=-5.45), well behind the sloped front impact nose.
#    - Solid 1.75 mm bottom skid wall under sleeves (Z=-9.4) and 1.2 mm under center T-hub cradle.
#    - Clean rear termination above bottom plate (no thin sliver extending backward on top of carbon).
chin_pts = [
    (45.8, -2.5), (47.4, -9.4), (55.6, -9.4), (59.6, -4.8),
    (63.7, 0.2), (63.4, 4.8), (58.2, 8.4), (53.2, 8.4),
    (52.2, 2.2), (50.8, 0.0),
]
chin_radii = [1.0, 2.2, 2.4, 2.0, 2.4, 2.4, 2.0, 1.8, 1.4, 0.8]
chin = make_rounded_yz_face(chin_pts, chin_radii, x=-X_OUT).extrude(Vector(2.0 * X_OUT, 0, 0))

bumper_raw = cheek_r.fuse(cheek_l).fuse(chin).removeSplitter()

# 3. Wide camera FOV inner bevels on both cheeks (just like original JeNo / V3 bumper, symmetric):
#    Slices off the inner front cheek corners at ~50 deg outward from the cam plate leading edge (X=±10.0)
#    all the way up to the top, plus a 35 deg bevel on the chin top edge for maximum camera FOV.
def make_fov_wedge(side: int) -> Part.Shape:
    slope_y_per_z = (47.7 - 61.1) / (31.0 - 4.0)  # -0.4963

    def sec_wire(z):
        y_cam = 61.1 + slope_y_per_z * (z - 4.0)
        pts_r = [
            (0.0, y_cam - 0.6),
            (9.85, y_cam - 0.6),
            (13.85, y_cam + 2.75),
            (13.85, y_cam + 12.0),
            (0.0, y_cam + 12.0),
        ]
        pts = pts_r if side > 0 else [(-x, y) for x, y in reversed(pts_r)]
        return wire_xy(pts, z)

    return Part.makeLoft([sec_wire(5.8), sec_wire(35.5)], True, True)


fov_cut_r = make_fov_wedge(+1)
fov_cut_l = make_fov_wedge(-1)
chin_fov_cut = Part.Face(wire_yz([(57.2, 8.8), (66.0, 8.8), (66.0, 3.2)], x=-9.85)).extrude(Vector(19.70, 0, 0))

# 4. Exact frame cutouts (cam plates, bottom plate, lower standoff, M3 screws)
cam_tol_face = Part.Face(wire_yz(dxf["cam_tol"], 0.0))
cam_cut_r = cam_tol_face.copy()
cam_cut_r.translate(Vector(9.85, 0, 0))
cam_cut_r = cam_cut_r.extrude(Vector(3.30, 0, 0))
cam_cut_l = cam_tol_face.copy()
cam_cut_l.translate(Vector(-13.15, 0, 0))
cam_cut_l = cam_cut_l.extrude(Vector(3.30, 0, 0))

bot_cut = Part.Face(wire_xy(dxf["bottom_tol"], -2.65)).extrude(Vector(0, 0, 2.80))
bot_slide_cut = Part.makeBox(34.0, 20.0, 2.80, Vector(-17.0, 38.0, -2.65))

lo_st_cut = Part.makeCylinder(2.60, 20.4, Vector(-10.2, lo_y, lo_z), Vector(1, 0, 0))
snap_box = Part.makeBox(20.4, 8.0, 4.1, Vector(-10.2, lo_y - 8.0, lo_z - 2.05))
snap_box.rotate(Vector(0, lo_y, lo_z), Vector(1, 0, 0), -18.0)

lo_m3_cut = Part.makeCylinder(1.65, 36.0, Vector(-18.0, lo_y, lo_z), Vector(1, 0, 0))
up_m3_cut = Part.makeCylinder(1.65, 36.0, Vector(-18.0, up_y, up_z), Vector(1, 0, 0))
cb_cuts = [
    Part.makeCylinder(3.05, 3.0, Vector(14.5, lo_y, lo_z), Vector(1, 0, 0)),
    Part.makeCylinder(3.05, 3.0, Vector(-14.5, lo_y, lo_z), Vector(-1, 0, 0)),
    Part.makeCylinder(3.05, 3.0, Vector(14.5, up_y, up_z), Vector(1, 0, 0)),
    Part.makeCylinder(3.05, 3.0, Vector(-14.5, up_y, up_z), Vector(-1, 0, 0)),
]

# 5. Under-chin CAPTIVE Crossfire Immortal-T mount (tucked underneath bottom plate at Y=51.8, Z=-5.45):
#    - Left & right 360-deg CLOSED sleeves (Ø4.4 mm bore, X=[-15.4,-6.2] and [+6.2,+15.4]):
#      NO open bottom slit -> antenna is mechanically captive and CANNOT pop out in crashes!
#      Install without unplugging U.FL: slide one tip through right sleeve -> center -> left sleeve,
#      then pull the center T-hub forward into the rear-entry cradle.
#    - Center T-hub cradle (X=[-6.2,+6.2], closed bottom & front, open toward -Y for coax exit).
#    - Optional zip-tie strain-relief channels behind the cradle on either side of the coax.
ant_y, ant_z = 51.8, -5.45
ant_closed_sleeves = Part.makeCylinder(2.20, 34.0, Vector(-17.0, ant_y, ant_z), Vector(1, 0, 0))
ant_hub_cyl = Part.makeCylinder(2.75, 12.4, Vector(-6.2, ant_y, ant_z), Vector(1, 0, 0))
ant_hub_rear = Part.makeBox(12.4, 8.0, 5.2, Vector(-6.2, ant_y - 8.0, -7.85))
coax_rear = Part.makeBox(4.4, 10.0, 5.2, Vector(-2.2, 43.0, -7.7))
ziptie_l = Part.makeBox(2.4, 3.0, 3.8, Vector(-5.8, 46.8, -7.6))
ziptie_r = Part.makeBox(2.4, 3.0, 3.8, Vector(3.4, 46.8, -7.6))

bumper = bumper_raw.cut(Part.makeCompound([
    fov_cut_r, fov_cut_l, chin_fov_cut,
    cam_cut_r, cam_cut_l, bot_cut, bot_slide_cut,
    lo_st_cut, snap_box, lo_m3_cut, up_m3_cut,
    ant_closed_sleeves, ant_hub_cyl, ant_hub_rear, coax_rear, ziptie_l, ziptie_r,
] + cb_cuts)).removeSplitter()
bumper = max(bumper.Solids, key=lambda s: s.Volume)

try:
    outer_edges = [
        e for e in bumper.Edges
        if ((abs(e.BoundBox.XMin + X_OUT) < 0.05 and abs(e.BoundBox.XMax + X_OUT) < 0.05) or
            (abs(e.BoundBox.XMin - X_OUT) < 0.05 and abs(e.BoundBox.XMax - X_OUT) < 0.05))
        and e.Length > 2.0
        and not (isinstance(e.Curve, Part.Circle) and (abs(e.Curve.Radius - 3.05) < 0.25 or abs(e.Curve.Radius - 2.20) < 0.25))
    ]
    if outer_edges:
        bf = bumper.makeFillet(0.8, outer_edges)
        if bf.isValid():
            bumper = bf
except Exception:
    pass

stem = OUT_DIR / "jeno5_1.6_bumper_front_25deg_arnostyle_v4"
bumper.exportStep(f"{stem}.step")
m = MeshPart.meshFromShape(Shape=bumper, LinearDeflection=0.06, AngularDeflection=0.12, Relative=False)
m.write(f"{stem}.stl")
print(f"Built {stem.name}: {bumper.Volume:.1f} mm^3 (~{bumper.Volume * 0.00121:.1f} g), facets={m.CountFacets}", flush=True)
