#!/usr/bin/env python3
"""Build slim C-clip Dual TrueRC Stick Antenna Mount (25mm standoffs) in FreeCAD."""

import json
from pathlib import Path

import FreeCAD  # noqa: F401
import MeshPart
import Part
from FreeCAD import Vector

REPO = Path(__file__).resolve().parent.parent if "__file__" in globals() else Path.cwd()
BUILD = REPO / ".build"
OUT_DIR = REPO / "02-tpu"

dxf = json.loads((BUILD / "dxf_fast.json").read_text())
rx, ry = 11.500, -66.292


def wire_xy(pts, z=0.0):
    vecs = [Vector(p[0], p[1], z) for p in pts]
    if (vecs[0] - vecs[-1]).Length > 1e-4:
        vecs.append(vecs[0])
    return Part.makePolygon(vecs)


def make_angled_cyl(base_pt, dir_vec, radius, length, start_offset=0.0):
    d = Vector(dir_vec)
    d.normalize()
    return Part.makeCylinder(radius, length, Vector(base_pt) + d * start_offset, d)


def make_slit(base_pt, dir_vec, side_vec, width=1.9, depth=9.0, length=36.0):
    d = Vector(dir_vec)
    d.normalize()
    s = Vector(side_vec)
    s = s - d * s.dot(d)
    s.normalize()
    n = d.cross(s)
    n.normalize()
    p0 = Vector(base_pt) - d * 6.0
    hw = width / 2.0
    w = Part.makePolygon([p0 - n * hw, p0 + n * hw, p0 + n * hw + s * depth, p0 - n * hw + s * depth, p0 - n * hw])
    return Part.Face(w).extrude(d * length)


sl_l = Part.makeCylinder(4.1, 24.6, Vector(-rx, ry, 0.2), Vector(0, 0, 1))
sl_r = Part.makeCylinder(4.1, 24.6, Vector(+rx, ry, 0.2), Vector(0, 0, 1))
bridge_upper = Part.makeBox(23.0, 6.0, 14.3, Vector(-11.5, ry - 6.0, 10.5))

dir_l = Vector(-0.42, -0.44, 0.795)
dir_l.normalize()
dir_r = Vector(+0.42, -0.44, 0.795)
dir_r.normalize()
base_l = Vector(-6.2, ry - 4.2, 13.0)
base_r = Vector(+6.2, ry - 4.2, 13.0)

tube_l = make_angled_cyl(base_l, dir_l, 4.5, 28.0, start_offset=-1.5)
tube_r = make_angled_cyl(base_r, dir_r, 4.5, 28.0, start_offset=-1.5)
gusset_l = Part.makeBox(7.5, 7.2, 12.2, Vector(-13.0, ry - 8.2, 12.3))
gusset_r = Part.makeBox(7.5, 7.2, 12.2, Vector(5.5, ry - 8.2, 12.3))
center_web = Part.makeCylinder(4.8, 14.0, Vector(0, ry - 5.2, 10.8), Vector(0, 0, 1))

mount_raw = sl_l.fuse(sl_r).fuse(bridge_upper).fuse(tube_l).fuse(tube_r).fuse(gusset_l).fuse(gusset_r).fuse(center_web).removeSplitter()

st_bore_l = Part.makeCylinder(2.55, 30.0, Vector(-rx, ry, -2.0), Vector(0, 0, 1))
st_bore_r = Part.makeCylinder(2.55, 30.0, Vector(+rx, ry, -2.0), Vector(0, 0, 1))
front_cclip_cut = Part.makeBox(50.0, 20.0, 35.0, Vector(-25.0, -64.55, -2.0))
ant_bore_l = make_angled_cyl(base_l, dir_l, 2.10, 36.0, start_offset=-6.0)
ant_bore_r = make_angled_cyl(base_r, dir_r, 2.10, 36.0, start_offset=-6.0)
slit_l = make_slit(base_l, dir_l, Vector(-0.2, -1.0, 0.0))
slit_r = make_slit(base_r, dir_r, Vector(+0.2, -1.0, 0.0))
bot_plane = Part.makeBox(60.0, 40.0, 10.0, Vector(-30.0, -95.0, -9.85))
top_tol_solid = Part.Face(wire_xy(dxf["top_tol"], 24.85)).extrude(Vector(0, 0, 3.0))

mount = mount_raw.cut(Part.makeCompound([
    st_bore_l, st_bore_r, front_cclip_cut,
    ant_bore_l, ant_bore_r, slit_l, slit_r,
    bot_plane, top_tol_solid,
])).removeSplitter()
mount = max(mount.Solids, key=lambda s: s.Volume)

stem = OUT_DIR / "jeno5_arnostyle_antennas_truerc"
mount.exportStep(f"{stem}.step")
m = MeshPart.meshFromShape(Shape=mount, LinearDeflection=0.06, AngularDeflection=0.12, Relative=False)
m.write(f"{stem}.stl")
print(f"Built {stem.name}: {mount.Volume:.1f} mm^3 (~{mount.Volume * 0.00121:.1f} g), facets={m.CountFacets}", flush=True)
