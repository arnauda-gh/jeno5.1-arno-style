#!/usr/bin/env python3
"""Build lightweight ziptie-locked triangular-skid TBS Crossfire Immortal-T mount in FreeCAD:
- Front-and-rear triangular glider profile (Y-Z) + beveled sides (X-Z) so impacts deflect smoothly underneath
- Dual mechanical lock (ZERO lift / ZERO flip):
    * Rear: 2 front bottom-plate M3 standoff screws (X=±16.4825, Y=26.520)
    * Center/Front: recessed 4.2 mm triangular-contour ziptie channel wrapping through hole 0 & triangle hole 2 around the carbon bridge
- Zero TPU between antenna and carbon (top-loading T-hub & dipole U-channels closed directly by the carbon plate once locked)
- Oversized center pocket (18.4 mm wide x 8.6 mm deep x 7.7 mm tall) with solid unbroken bottom wall for thick molded T-hub
- Rear coax exit opens directly into the front bottom-plate triangle (Y=15..29.5 mm)
- Prints 100% flat with ZERO supports (~2.6 g)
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
st_x, st_y = abs(dxf["standoffs"]["front_vert_xy"][0][0]), dxf["standoffs"]["front_vert_xy"][0][1]


def make_rounded_face(pts, radii, plane="xy", coord=0.0):
    n = len(pts)
    edges, arc_s, arc_e, arc_m = [], [], [], []

    def to_vec(pt):
        if plane == "yz":
            return Vector(coord, pt[0], pt[1])
        if plane == "xz":
            return Vector(pt[0], coord, pt[1])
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


Z_TOP = -2.55
ANT_Y = 32.0

# 1. Slim 2.0 mm rear M3 screw ears (±16.4825, 26.520)
ears_pts = [
    (-19.6, 23.2), (-13.0, 23.2), (-11.0, 27.8),
    (11.0, 27.8), (13.0, 23.2), (19.6, 23.2),
    (20.4, 26.52), (19.0, 30.6), (17.2, 35.0),
    (-17.2, 35.0), (-19.0, 30.6), (-20.4, 26.52),
]
ears_radii = [2.2, 1.8, 2.0, 2.0, 1.8, 2.2, 3.3, 2.0, 2.0, 2.0, 2.0, 3.3]
ears = make_rounded_face(ears_pts, ears_radii, plane="xy", coord=Z_TOP - 2.0).extrude(Vector(0, 0, 2.0))

# 2. Front-and-rear triangular glider hull (Y-Z) + beveled sides (X-Z)
hull_yz = make_rounded_face(
    [
        (22.4, Z_TOP),
        (44.2, Z_TOP),
        (34.6, -12.6),
        (29.4, -12.6),
    ],
    [0.8, 0.8, 3.0, 3.0],
    plane="yz",
    coord=-20.0,
).extrude(Vector(40.0, 0, 0))

hull_xz = make_rounded_face(
    [
        (-17.6, Z_TOP),
        (17.6, Z_TOP),
        (16.6, -6.9),
        (9.6, -12.6),
        (-9.6, -12.6),
        (-16.6, -6.9),
    ],
    [0.8, 0.8, 2.0, 2.8, 2.8, 2.0],
    plane="xz",
    coord=20.0,
).extrude(Vector(0, 28.0, 0))

mount_raw = ears.fuse(hull_yz.common(hull_xz)).removeSplitter()

# 3. Top-loading antenna pockets (ZERO TPU between antenna and carbon, SOLID unbroken 1.2 mm floor above ziptie!)
hub_pocket = make_rounded_face(
    [(-9.2, 27.6), (9.2, 27.6), (9.2, 36.2), (-9.2, 36.2)],
    [2.0, 2.0, 2.4, 2.4],
    plane="xy",
    coord=-10.25,
).extrude(Vector(0, 0, 9.0))

arm_cyl = Part.makeCylinder(2.30, 40.0, Vector(-20.0, ANT_Y, -4.90), Vector(1, 0, 0))
arm_top_open = Part.makeBox(40.0, 4.60, 4.0, Vector(-20.0, ANT_Y - 2.30, -4.90))

coax_exit = make_rounded_face(
    [(-5.0, 21.0), (5.0, 21.0), (5.6, 29.2), (-5.6, 29.2)],
    [1.6, 1.6, 1.6, 1.6],
    plane="xy",
    coord=-8.4,
).extrude(Vector(0, 0, 7.0))

# Contour-following recessed ziptie channel (4.2 mm wide x 1.25 mm deep along the triangular keel & ramps,
# keeping >= 1.1 mm solid TPU floor under the T-hub pocket at Z=-10.25 -> ZERO breakthrough hole!)
zt_outer = Part.makeBox(4.2, 25.0, 12.0, Vector(-2.1, 22.0, -14.0))
zt_inner_keep = make_rounded_face(
    [
        (24.8, Z_TOP),
        (41.4, Z_TOP),
        (34.0, -11.35),
        (30.0, -11.35),
    ],
    [0.6, 0.6, 2.2, 2.2],
    plane="yz",
    coord=-3.0,
).extrude(Vector(6.0, 0, 0))
zt_contour_groove = zt_outer.cut(zt_inner_keep)
# Vertical entry/exit slots through front ramp (into hole 0 at Y=40.0..42.2) and rear ramp (into triangle hole 2 at Y=24.8..27.0)
zt_front_slot = Part.makeBox(4.2, 2.2, 12.0, Vector(-2.1, 39.8, -13.5))
zt_rear_slot = Part.makeBox(4.2, 2.2, 10.0, Vector(-2.1, 24.8, -13.5))

m3_cuts = []
for sx in (-st_x, st_x):
    m3_cuts.append(Part.makeCylinder(1.65, 12.0, Vector(sx, st_y, -12.0), Vector(0, 0, 1)))
    m3_cuts.append(Part.makeCylinder(3.10, 4.0, Vector(sx, st_y, Z_TOP - 5.1), Vector(0, 0, 1)))

mount = mount_raw.cut(Part.makeCompound([
    hub_pocket, arm_cyl, arm_top_open, coax_exit,
    zt_contour_groove, zt_front_slot, zt_rear_slot,
] + m3_cuts)).removeSplitter()
mount = max(mount.Solids, key=lambda s: s.Volume)

stem = OUT_DIR / "jeno5_arnostyle_crossfire_mount"
mount.exportStep(f"{stem}.step")
m = MeshPart.meshFromShape(Shape=mount, LinearDeflection=0.05, AngularDeflection=0.10, Relative=False)
m.write(f"{stem}.stl")
print(f"Built {stem.name}: {mount.Volume:.1f} mm^3 (~{mount.Volume * 0.00121:.1f} g), facets={m.CountFacets}", flush=True)
