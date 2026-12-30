#!/usr/bin/env python3
"""Build slim, vented Arm Bumper V2 (2406 motor compatible, Ø32.2mm bell clearance, open arm tip airflow cutout) in FreeCAD."""

import json
from pathlib import Path

import FreeCAD  # noqa: F401
import MeshPart
import Part
from FreeCAD import Vector

REPO = Path(__file__).resolve().parent.parent if "__file__" in globals() else Path.cwd()
BUILD = REPO / ".build"
OUT_DIR = REPO / "02-tpu"

ad = json.loads((BUILD / "arm_polys.json").read_text())


def wire_xy(pts, z=0.0):
    vecs = [Vector(p[0], p[1], z) for p in pts]
    if (vecs[0] - vecs[-1]).Length > 1e-4:
        vecs.append(vecs[0])
    return Part.makePolygon(vecs)


# 1. Slim 2.0 mm beveled bottom skid + 1.7 mm full-wrap collar closely following the carbon arm (~24.9 mm wide max)
skid_chamfer = Part.makeLoft([wire_xy(ad["skid_bevel"], -2.0), wire_xy(ad["outer_collar"], -1.0)], True, True)
collar_body = Part.Face(wire_xy(ad["outer_collar"], -1.0)).extrude(Vector(0, 0, 7.8))

# 2. Low-profile front bell guard (+6.2 mm above arm, Ø32.2 mm clearance for 2406 motors, no bulky side bulge)
bell_tower = Part.Face(wire_xy(ad["outer_collar"], 6.0)).extrude(Vector(0, 0, 6.2))
bell_clear = Part.makeCylinder(16.1, 18.0, Vector(0, 0, 6.0), Vector(0, 0, 1))
slope_pts = [(-25.0, -20.0, 6.8), (-25.0, 10.5, 6.8), (-25.0, 16.5, 12.2), (-25.0, 16.5, 18.0), (-25.0, -20.0, 18.0)]
slope_cut = Part.Face(Part.makePolygon([Vector(*p) for p in slope_pts + [slope_pts[0]]])).extrude(Vector(50.0, 0, 0))
tip_bevel_pts = [(-25.0, 21.5, 12.2), (-25.0, 28.0, 12.2), (-25.0, 28.0, 9.8), (-25.0, 23.6, 11.0)]
tip_bevel_cut = Part.Face(Part.makePolygon([Vector(*p) for p in tip_bevel_pts + [tip_bevel_pts[0]]])).extrude(Vector(50.0, 0, 0))
bell_guard = bell_tower.cut(Part.makeCompound([bell_clear, slope_cut, tip_bevel_cut]))

guard_raw = skid_chamfer.fuse(collar_body).fuse(bell_guard).removeSplitter()

# 3. Arm pocket, open rear entry, open motor top (Ø32.2 mm), open shaft hole (Ø8.6 mm),
#    4 recessed M3 motor screw seats, AND open arm-tip ventilation hole matching the carbon arm cutout!
arm_cut = Part.Face(wire_xy(ad["arm_tol"], -0.05)).extrude(Vector(0, 0, 6.20))
rear_open = Part.makeBox(18.0, 12.0, 12.0, Vector(-9.0, -21.2, -0.05))
motor_top_open = Part.makeCylinder(16.1, 16.0, Vector(0, 0, 6.0), Vector(0, 0, 1))
shaft_hole = Part.makeCylinder(4.3, 12.0, Vector(0, 0, -4.0), Vector(0, 0, 1))

tip_vent_cuts = [Part.Face(wire_xy(hl, -4.0)).extrude(Vector(0, 0, 12.0)) for hl in ad.get("tip_holes", [])]

screw_cuts = []
for mx, my, mr in ad["motor_holes"]:
    if abs(mr - 1.5) < 0.2:
        screw_cuts.append(Part.makeCylinder(1.65, 12.0, Vector(mx, my, -4.0), Vector(0, 0, 1)))
        screw_cuts.append(Part.makeCylinder(3.10, 0.90, Vector(mx, my, -2.10), Vector(0, 0, 1)))

guard = guard_raw.cut(Part.makeCompound(
    [arm_cut, rear_open, motor_top_open, shaft_hole] + tip_vent_cuts + screw_cuts
)).removeSplitter()
guard = max(guard.Solids, key=lambda s: s.Volume)

stem = OUT_DIR / "jeno5_1.x_arm_arnostyle_v2"
guard.exportStep(f"{stem}.step")
m = MeshPart.meshFromShape(Shape=guard, LinearDeflection=0.05, AngularDeflection=0.10, Relative=False)
m.write(f"{stem}.stl")
print(f"Built {stem.name}: {guard.Volume:.1f} mm^3 (~{guard.Volume * 0.00121:.1f} g), facets={m.CountFacets}", flush=True)
