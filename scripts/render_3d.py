#!/usr/bin/env python3
"""Render textured Cycles 3D visuals (images/tpu_kit.png and images/render_arnostyle_hero.png) in Blender."""

import json
import math
import os
from pathlib import Path

import bpy
from mathutils import Vector

REPO = Path(__file__).resolve().parent.parent if "__file__" in globals() else Path.cwd()
BUILD = REPO / ".build"
REF_DIR = BUILD / "ref"
TPU_DIR = REPO / "02-tpu"
IMGS = REPO / "images"
SAMPLES = int(os.environ.get("BLENDER_SAMPLES", "44"))

arm_poses = json.loads((BUILD / "arm_poses.json").read_text())


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def setup_render(width, height, samples=SAMPLES):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    scene.cycles.max_bounces = 6
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.image_settings.file_format = "PNG"
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.90, 0.91, 0.94, 1.0)
        bg.inputs[1].default_value = 0.62


def make_realistic_tpu_mat(name="TPU95A_Textured", base_color=(0.86, 0.22, 0.03, 1.0)):
    """Matte 3D-printed TPU 95A shader: subtle 0.2mm FDM layer lines + fine matte rubber micro-grain."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")

    noise_grain = nt.nodes.new("ShaderNodeTexNoise")
    noise_grain.inputs["Scale"].default_value = 420.0
    noise_grain.inputs["Detail"].default_value = 8.0
    noise_grain.inputs["Roughness"].default_value = 0.65
    nt.links.new(tc.outputs["Object"], noise_grain.inputs["Vector"])

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Z"
    wave.wave_profile = "SIN"
    wave.inputs["Scale"].default_value = 115.0
    wave.inputs["Distortion"].default_value = 0.45
    wave.inputs["Detail"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.inputs["A"].default_value = base_color
    mix_col.inputs["B"].default_value = (base_color[0] * 0.72, base_color[1] * 0.72, base_color[2] * 0.72, 1.0)
    m_col_fac = nt.nodes.new("ShaderNodeMath")
    m_col_fac.operation = "MULTIPLY"
    m_col_fac.inputs[1].default_value = 0.22
    nt.links.new(noise_grain.outputs["Fac"], m_col_fac.inputs[0])
    nt.links.new(m_col_fac.outputs["Value"], mix_col.inputs["Factor"])
    nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])

    map_r = nt.nodes.new("ShaderNodeMapRange")
    map_r.inputs["To Min"].default_value = 0.54
    map_r.inputs["To Max"].default_value = 0.68
    nt.links.new(noise_grain.outputs["Fac"], map_r.inputs["Value"])
    nt.links.new(map_r.outputs["Result"], bsdf.inputs["Roughness"])

    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.20
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = 0.18
        bsdf.inputs["Sheen Roughness"].default_value = 0.65

    bump_grain = nt.nodes.new("ShaderNodeBump")
    bump_grain.inputs["Strength"].default_value = 0.22
    bump_grain.inputs["Distance"].default_value = 0.0012
    nt.links.new(noise_grain.outputs["Fac"], bump_grain.inputs["Height"])

    bump_layers = nt.nodes.new("ShaderNodeBump")
    bump_layers.inputs["Strength"].default_value = 0.16
    bump_layers.inputs["Distance"].default_value = 0.0010
    nt.links.new(wave.outputs["Fac"], bump_layers.inputs["Height"])
    nt.links.new(bump_grain.outputs["Normal"], bump_layers.inputs["Normal"])
    nt.links.new(bump_layers.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_carbon():
    mat = bpy.data.materials.new("Carbon3K")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ch = nt.nodes.new("ShaderNodeTexChecker")
    ch.inputs["Scale"].default_value = 180.0
    ch.inputs["Color1"].default_value = (0.022, 0.024, 0.027, 1.0)
    ch.inputs["Color2"].default_value = (0.068, 0.072, 0.080, 1.0)
    nt.links.new(tc.outputs["Object"], ch.inputs["Vector"])
    nt.links.new(ch.outputs["Color"], bsdf.inputs["Base Color"])
    bump_cf = nt.nodes.new("ShaderNodeBump")
    bump_cf.inputs["Strength"].default_value = 0.12
    bump_cf.inputs["Distance"].default_value = 0.0008
    nt.links.new(ch.outputs["Fac"], bump_cf.inputs["Height"])
    nt.links.new(bump_cf.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Metallic"].default_value = 0.22
    bsdf.inputs["Roughness"].default_value = 0.36
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.30
        bsdf.inputs["Coat Roughness"].default_value = 0.22
    return mat


def make_metal(name, color, rough=0.25):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 250.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    bump.inputs["Distance"].default_value = 0.0005
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Metallic"].default_value = 0.90
    bsdf.inputs["Roughness"].default_value = rough
    return mat


def import_stl(path: Path, mat, loc=(0, 0, 0), rot=(0, 0, 0), scale=0.01, smooth=False):
    bpy.ops.wm.stl_import(filepath=str(path))
    obj = bpy.context.active_object
    obj.scale = (scale, scale, scale)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.rotation_euler = rot
    obj.location = loc
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    if smooth:
        for p in obj.data.polygons:
            p.use_smooth = True
    return obj


def import_centered(path: Path, mat, target_xy, rot_z=0.0, rot_x=0.0, scale=0.01):
    bpy.ops.wm.stl_import(filepath=str(path))
    obj = bpy.context.active_object
    obj.scale = (scale, scale, scale)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.context.view_layer.update()
    corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    cx = (min(v.x for v in corners) + max(v.x for v in corners)) / 2
    cy = (min(v.y for v in corners) + max(v.y for v in corners)) / 2
    cz = min(v.z for v in corners)
    for v in obj.data.vertices:
        v.co.x -= cx
        v.co.y -= cy
        v.co.z -= cz
    obj.data.update()
    obj.rotation_euler = (rot_x, 0.0, rot_z)
    bpy.context.view_layer.update()
    zmin = min((obj.matrix_world @ Vector(c)).z for c in obj.bound_box)
    obj.location = (target_xy[0], target_xy[1], -zmin)
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj


def add_floor(z=0.0):
    bpy.ops.mesh.primitive_plane_add(size=20.0, location=(0, 0, z))
    plane = bpy.context.active_object
    fmat = bpy.data.materials.new("Floor")
    fmat.use_nodes = True
    fmat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.94, 0.95, 0.97, 1.0)
    fmat.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.72
    plane.data.materials.append(fmat)


def add_lights(center, dist):
    cx, cy, cz = center
    s = (dist / 2.8) ** 2
    for name, pos, energy, size in [
        ("Key", (cx + dist * 0.85, cy + dist * 0.85, cz + dist * 1.05), 145 * s, dist * 0.55),
        ("Fill", (cx - dist * 1.00, cy + dist * 0.45, cz + dist * 0.70), 60 * s, dist * 0.80),
        ("Rim", (cx - dist * 0.20, cy - dist * 1.05, cz + dist * 0.80), 95 * s, dist * 0.50),
    ]:
        ld = bpy.data.lights.new(name=name, type="AREA")
        ld.energy = energy
        ld.size = size
        lo = bpy.data.objects.new(name=name, object_data=ld)
        bpy.context.collection.objects.link(lo)
        lo.location = pos
        lo.rotation_euler = (Vector(center) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()


def add_camera(pos, target, lens=50):
    cd = bpy.data.cameras.new("Cam")
    cd.lens = lens
    co = bpy.data.objects.new("Cam", cd)
    bpy.context.collection.objects.link(co)
    co.location = pos
    co.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = co


IMGS.mkdir(parents=True, exist_ok=True)

# 1. Unified TPU kit studio shot (all 5 custom pieces together)
print(">>> Rendering 1/2: images/tpu_kit.png", flush=True)
clear_scene()
setup_render(1800, 680)
m_tpu = make_realistic_tpu_mat()
import_centered(TPU_DIR / "jeno5_1.6_bumper_front_25deg_arnostyle_v4.stl", m_tpu, (+0.95, 0.0), rot_z=0.38)
import_centered(TPU_DIR / "jeno5_arnostyle_aileron_v3.stl", m_tpu, (+0.45, 0.0), rot_z=0.55)
import_centered(TPU_DIR / "jeno5_arnostyle_antennas_truerc.stl", m_tpu, (-0.05, 0.0), rot_z=math.pi - 0.30)
import_centered(TPU_DIR / "jeno5_arnostyle_crossfire_mount.stl", m_tpu, (-0.52, 0.0), rot_z=math.pi - 0.35)
import_centered(TPU_DIR / "jeno5_1.x_arm_arnostyle_v2.stl", m_tpu, (-0.98, 0.0), rot_z=-0.50)
add_floor(z=0.0)
add_lights(center=(0, 0, 0.18), dist=3.1)
add_camera(pos=(0.0, 2.95, 1.18), target=(0.0, 0.0, 0.16), lens=48)
bpy.context.scene.render.filepath = str(IMGS / "tpu_kit.png")
bpy.ops.render.render(write_still=True)

# 2. Full hero shot (no antennas, textured TPU + 3K carbon + brushed standoffs + Walksnail VTX)
print(">>> Rendering 2/2: images/render_arnostyle_hero.png", flush=True)
clear_scene()
setup_render(1800, 1080)
m_cf = make_carbon()
m_st = make_metal("Standoffs", (0.76, 0.78, 0.82, 1.0), 0.24)
m_vtx = make_metal("VTX", (0.08, 0.28, 0.52, 1.0), 0.32)
m_tpu = make_realistic_tpu_mat()

import_stl(REF_DIR / "carbon.stl", m_cf)
import_stl(REF_DIR / "standoffs.stl", m_st, smooth=True)
import_stl(REF_DIR / "vtx_walksnail.stl", m_vtx)
import_stl(TPU_DIR / "jeno5_1.6_bumper_front_25deg_arnostyle_v4.stl", m_tpu)
import_stl(TPU_DIR / "jeno5_arnostyle_aileron_v3.stl", m_tpu)
import_stl(TPU_DIR / "jeno5_arnostyle_antennas_truerc.stl", m_tpu)
import_stl(TPU_DIR / "jeno5_arnostyle_crossfire_mount.stl", m_tpu)
for ap in arm_poses:
    import_stl(
        TPU_DIR / "jeno5_1.x_arm_arnostyle_v2.stl",
        m_tpu,
        loc=(ap["x"] * 0.01, ap["y"] * 0.01, 0.0),
        rot=(0.0, 0.0, ap["rot_z"]),
    )

add_floor(z=-0.056)
add_lights(center=(0, -0.05, 0.18), dist=3.3)
add_camera(pos=(2.90, 3.00, 1.98), target=(0.0, -0.05, 0.18), lens=45)
bpy.context.scene.render.filepath = str(IMGS / "render_arnostyle_hero.png")
bpy.ops.render.render(write_still=True)
print("3D renders complete.", flush=True)
