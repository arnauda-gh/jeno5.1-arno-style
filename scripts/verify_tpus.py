#!/usr/bin/env python3
"""Verify watertightness, manifold integrity, weights, and 0.0000 mm3 collisions for all custom TPUs."""

import sys
from collections import Counter
from pathlib import Path

import numpy as np
import trimesh

REPO = Path(__file__).resolve().parent.parent
REF = REPO / ".build" / "ref"
TPU_DIR = REPO / "02-tpu"
TPU_DENSITY_G_CM3 = 1.21  # TPU 95A


def load_mesh(path: Path) -> trimesh.Trimesh:
    m = trimesh.load(str(path), force="mesh")
    if m.volume < 0:
        m.invert()
    return m


def check_mesh_quality(name: str, m: trimesh.Trimesh) -> list[str]:
    errs = []
    ec = Counter(map(tuple, m.edges_sorted))
    open_e = sum(1 for v in ec.values() if v == 1)
    nonm_e = sum(1 for v in ec.values() if v > 2)
    comps = len(m.split(only_watertight=False))
    vol_cm3 = abs(m.volume) / 1000.0
    weight_g = vol_cm3 * TPU_DENSITY_G_CM3
    print(
        f"  [MESH] {name:42s} | watertight={m.is_watertight} | open={open_e} | nonm={nonm_e} "
        f"| comps={comps} | {weight_g:5.2f} g"
    )
    if not m.is_watertight or open_e > 0 or nonm_e > 0 or comps != 1:
        errs.append(f"{name}: mesh quality check failed (watertight={m.is_watertight}, open={open_e}, nonm={nonm_e}, comps={comps})")
    return errs


def check_collision(label: str, a: trimesh.Trimesh, b: trimesh.Trimesh, tol: float = 1e-4) -> list[str]:
    inter = trimesh.boolean.intersection([a, b], engine="manifold", check_volume=False)
    vol = abs(inter.volume) if (inter is not None and not inter.is_empty) else 0.0
    status = "OK" if vol <= tol else "FAIL"
    print(f"  [{status:4s}] {label:42s} | intersection = {vol:.4f} mm3")
    if vol > tol:
        return [f"{label}: collision {vol:.4f} mm3 > {tol} mm3"]
    return []


def main() -> int:
    errors: list[str] = []

    m_bot = load_mesh(REF / "bottom.stl")
    m_top = load_mesh(REF / "top.stl")
    m_cams = load_mesh(REF / "cams.stl")
    m_st = load_mesh(REF / "standoffs.stl")
    m_vtx = load_mesh(REF / "vtx_walksnail.stl")
    m_arm = load_mesh(REF / "arm_single.stl")

    # 2406 motor bell mockup: OD 31.2mm (r=15.6mm), Z=[6.0, 21.0]
    m_bell_2406 = trimesh.creation.cylinder(radius=15.6, height=15.0, sections=48)
    m_bell_2406.apply_translation([0.0, 0.0, 13.5])

    bumper = load_mesh(TPU_DIR / "jeno5_1.6_bumper_front_25deg_arnostyle_v4.stl")
    aileron = load_mesh(TPU_DIR / "jeno5_arnostyle_aileron_v3.stl")
    arm_bmp = load_mesh(TPU_DIR / "jeno5_1.x_arm_arnostyle_v2.stl")
    ant = load_mesh(TPU_DIR / "jeno5_arnostyle_antennas_truerc.stl")
    xfire = load_mesh(TPU_DIR / "jeno5_arnostyle_crossfire_mount.stl")

    print("=== 1. Mesh quality & weight (TPU 95A @ 1.21 g/cm3) ===")
    for name, mesh in [
        ("front_bumper_v4", bumper),
        ("aileron_v3", aileron),
        ("arm_bumper_v2", arm_bmp),
        ("antennas_truerc", ant),
        ("crossfire_mount", xfire),
    ]:
        errors.extend(check_mesh_quality(name, mesh))

    print("\n=== 2. Boolean collision checks (manifold3d) ===")
    checks = [
        ("front_bumper_v4 vs bottom", bumper, m_bot),
        ("front_bumper_v4 vs cams", bumper, m_cams),
        ("front_bumper_v4 vs standoffs", bumper, m_st),
        ("front_bumper_v4 vs aileron_v3", bumper, aileron),
        ("front_bumper_v4 vs crossfire_mount", bumper, xfire),
        ("crossfire_mount vs bottom", xfire, m_bot),
        ("crossfire_mount vs cams", xfire, m_cams),
        ("aileron_v3 vs top", aileron, m_top),
        ("aileron_v3 vs cams", aileron, m_cams),
        ("aileron_v3 vs standoffs", aileron, m_st),
        ("arm_bumper_v2 vs arm_single", arm_bmp, m_arm),
        ("arm_bumper_v2 vs motor_bell_2406", arm_bmp, m_bell_2406),
        ("antennas_truerc vs bottom", ant, m_bot),
        ("antennas_truerc vs top", ant, m_top),
        ("antennas_truerc vs standoffs", ant, m_st),
        ("antennas_truerc vs vtx_walksnail", ant, m_vtx),
    ]
    for label, a, b in checks:
        errors.extend(check_collision(label, a, b))

    # Extra clearance assertion: slim C-clip TrueRC mount stays strictly behind VTX (Y_vtx_min = -63.50)
    ant_ymax = float(ant.bounds[1][1])
    vtx_gap = -63.50 - ant_ymax
    print(f"\n=== 3. Walksnail VTX rear clearance ===")
    print(f"  antennas_truerc Y_max = {ant_ymax:.2f} mm (VTX rear = -63.50 mm -> gap = +{vtx_gap:.2f} mm)")
    if vtx_gap < 0.8:
        errors.append(f"antennas_truerc too close to VTX: gap={vtx_gap:.2f} mm (< 0.8 mm)")

    if errors:
        print("\nVERIFICATION FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print("\nALL VERIFICATION CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
