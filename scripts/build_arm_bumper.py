#!/usr/bin/env python3
"""Build reinforced Arm Bumper V2 (2406 motor compatible, Ø32.2mm bell clearance) in FreeCAD."""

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


skid_chamfer = Part.makeLoft([wire_xy(ad["skid_bevel"], -2.0), wire_xy(ad["outer_collar"], -1.0)], True, True)
collar_body = Part.Face(wire_xy(ad["outer_collar"], -1.0)).extrude(Vector(0, 0, 8.0))

bell_tower = Part.Face(wire_xy(ad["outer_collar"], 6.0)).extrude(Vector(0, 0, 7.4))
bell_clear = Part.makeCylinder(16.1, 18.0, Vector(0, 0, 6.0), Vector(0, 0, 1))
slope_pts = [(-25.0, -20.0, 7.0), (-25.0, 8.0, 7.0), (-25.0, 15.5, 13.4), (-25.0, 15.5, 18.0), (-25.0, -20.0, 18.0)]
slope_cut = Part.Face(Part.makePolygon([Vector(*p) for p in slope_pts + [slope_pts[0]]])).extrude(Vector(50.0, 0, 0))
tip_bevel_pts = [(-25.0, 21.5, 13.4), (-25.0, 28.0, 13.4), (-25.0, 28.0, 10.8), (-25.0, 24.0, 12.0)]
tip_bevel_cut = Part.Face(Part.makePolygon([Vector(*p) for p in tip_bevel_pts + [tip_bevel_pts[0]]])).extrude(Vector(50.0, 0, 0))
bell_guard = bell_tower.cut(Part.makeCompound([bell_clear, slope_cut, tip_bevel_cut]))

guard_raw = skid_chamfer.fuse(collar_body).fuse(bell_guard).removeSplitter()

arm_cut = Part.Face(wire_xy(ad["arm_tol"], -0.05)).extrude(Vector(0, 0, 6.20))
rear_open = Part.makeBox(18.0, 12.0, 12.0, Vector(-9.0, -21.8, -0.05))
motor_top_open = Part.makeCylinder(16.1, 16.0, Vector(0, 0, 6.0), Vector(0, 0, 1))
shaft_hole = Part.makeCylinder(4.3, 12.0, Vector(0, 0, -4.0), Vector(0, 0, 1))
screw_cuts = []
for mx, my, mr in ad["motor_holes"]:
    if abs(mr - 1.5) < 0.2:
        screw_cuts.append(Part.makeCylinder(1.65, 12.0, Vector(mx, my, -4.0), Vector(0, 0, 1)))
        screw_cuts.append(Part.makeCylinder(3.10, 0.90, Vector(mx, my, -2.10), Vector(0, 0, 1)))

guard = guard_raw.cut(Part.makeCompound([arm_cut, rear_open, motor_top_open, shaft_hole] + screw_cuts)).removeSplitter()
guard = max(guard.Solids, key=lambda s: s.Volume)

stem = OUT_DIR / "jeno5_1.x_arm_arnostyle_v2"
guard.exportStep(f"{stem}.step")
m = MeshPart.meshFromShape(Shape=guard, LinearDeflection=0.05, AngularDeflection=0.10, Relative=False)
m.write(f"{stem}.stl")
print(f"Built {stem.name}: {guard.Volume:.1f} mm^3 (~{guard.Volume * 0.00121:.1f} g), facets={m.CountFacets}", flush=True)
