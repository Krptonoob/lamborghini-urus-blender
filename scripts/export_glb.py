#!/usr/bin/env python3
"""
Exports the exact modeled Lamborghini Urus (Vehicle_Body, Wheels_And_Tires,
Suspension_And_Mechanical, Interior, and Animation_Rig controllers) from
lamborghini_urus_commercial.blend into a clean, lightweight, PBR-accurate
WebGL glTF binary (lamborghini_urus.glb) ready for interactive Three.js!

Converts Cycles-only shader graphs (LayerWeight paint, custom Transparent/Glossy glass)
into native glTF 2.0 Principled BSDF (with KHR_materials_clearcoat & KHR_materials_emissive_strength)
in memory without modifying the source .blend file.
"""

import math
import os
import bpy

PROJECT_DIR = "/home/antigravity/lamborghini_urus"
BLEND_PATH = os.path.join(PROJECT_DIR, "lamborghini_urus_commercial.blend")
GLB_PATH = os.path.join(PROJECT_DIR, "lamborghini_urus.glb")


def _rebuild_gltf_principled(mat, base_color, metallic=0.0, roughness=0.5,
                             coat=0.0, coat_rough=0.04, alpha=1.0,
                             emission_color=None, emission_strength=0.0,
                             blend_mode="OPAQUE"):
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Coat Weight"].default_value = coat
    bsdf.inputs["Coat Roughness"].default_value = coat_rough
    bsdf.inputs["Alpha"].default_value = alpha
    if emission_color is not None and emission_strength > 0.0:
        bsdf.inputs["Emission Color"].default_value = (*emission_color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if hasattr(mat, "blend_method"):
        mat.blend_method = blend_mode


def prepare_materials_for_gltf():
    """Adapts Cycles-specific shader graphs into crisp glTF 2.0 PBR materials (in memory)."""
    # 1. Giallo Auge Metallic Clearcoat Paint
    if "MAT_Paint_GialloAuge" in bpy.data.materials:
        _rebuild_gltf_principled(
            bpy.data.materials["MAT_Paint_GialloAuge"],
            base_color=(0.94, 0.63, 0.008),
            metallic=0.62,
            roughness=0.18,
            coat=1.0,
            coat_rough=0.025,
        )

    # 2. Tinted Automotive Glass (alpha-blended so interior cockpit & screens are clearly visible!)
    if "MAT_AutoGlass" in bpy.data.materials:
        _rebuild_gltf_principled(
            bpy.data.materials["MAT_AutoGlass"],
            base_color=(0.04, 0.06, 0.08),
            metallic=0.15,
            roughness=0.04,
            coat=1.0,
            coat_rough=0.015,
            alpha=0.38,
            blend_mode="BLEND",
        )

    # 3. Crystal-clear Headlight Lens Glass
    if "MAT_HeadlightGlass" in bpy.data.materials:
        _rebuild_gltf_principled(
            bpy.data.materials["MAT_HeadlightGlass"],
            base_color=(0.92, 0.96, 1.0),
            metallic=0.05,
            roughness=0.02,
            coat=1.0,
            coat_rough=0.01,
            alpha=0.18,
            blend_mode="BLEND",
        )

    # 4. Smoked Ruby Taillight Glass
    if "MAT_TaillightGlass" in bpy.data.materials:
        _rebuild_gltf_principled(
            bpy.data.materials["MAT_TaillightGlass"],
            base_color=(0.35, 0.02, 0.02),
            metallic=0.05,
            roughness=0.03,
            coat=1.0,
            coat_rough=0.015,
            alpha=0.28,
            blend_mode="BLEND",
        )

    # 5. Clean procedural materials that used Voronoi/Noise without UVs
    if "MAT_CarbonFiber" in bpy.data.materials:
        _rebuild_gltf_principled(
            bpy.data.materials["MAT_CarbonFiber"],
            base_color=(0.032, 0.035, 0.040),
            metallic=0.38,
            roughness=0.24,
            coat=1.0,
            coat_rough=0.04,
        )

    if "MAT_BrakeDisc" in bpy.data.materials:
        _rebuild_gltf_principled(
            bpy.data.materials["MAT_BrakeDisc"],
            base_color=(0.32, 0.34, 0.36),
            metallic=0.88,
            roughness=0.28,
        )

    if "MAT_TireRubber" in bpy.data.materials:
        _rebuild_gltf_principled(
            bpy.data.materials["MAT_TireRubber"],
            base_color=(0.022, 0.023, 0.026),
            metallic=0.0,
            roughness=0.72,
        )

    if "MAT_TireSidewall" in bpy.data.materials:
        _rebuild_gltf_principled(
            bpy.data.materials["MAT_TireSidewall"],
            base_color=(0.025, 0.026, 0.029),
            metallic=0.0,
            roughness=0.62,
        )

    if "MAT_Leather_Nero" in bpy.data.materials:
        _rebuild_gltf_principled(
            bpy.data.materials["MAT_Leather_Nero"],
            base_color=(0.035, 0.037, 0.042),
            metallic=0.0,
            roughness=0.46,
        )

    # 6. Ensure Emissive LEDs & Cockpit Screens are ON and glowing cleanly for showroom start!
    emissive_defaults = {
        "MAT_LED_DRL":       ((0.94, 0.97, 1.0), 4.5),
        "MAT_LED_Headlight": ((0.95, 0.98, 1.0), 5.0),
        "MAT_LED_Taillight": ((1.0, 0.04, 0.02), 3.8),
        "MAT_LED_Brake":     ((1.0, 0.03, 0.01), 0.3),
        "MAT_LED_Indicator": ((1.0, 0.42, 0.02), 2.5),
    }
    for m_name, (col, strength) in emissive_defaults.items():
        if m_name in bpy.data.materials:
            mat = bpy.data.materials[m_name]
            if mat.node_tree.animation_data:
                mat.node_tree.animation_data_clear()
            for n in mat.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Emission Color"].default_value = (*col, 1.0)
                    n.inputs["Emission Strength"].default_value = strength

    for scr_name in ("MAT_Screen_Cluster", "MAT_Screen_InfoTop", "MAT_Screen_InfoBot"):
        if scr_name in bpy.data.materials:
            mat = bpy.data.materials[scr_name]
            if mat.node_tree.animation_data:
                mat.node_tree.animation_data_clear()
            for n in mat.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Emission Strength"].default_value = 2.2


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    scene.frame_set(1)

    # 1. Remove environment, lighting, cameras, and track curve so ONLY the Urus vehicle & rig export!
    keep_cols = {"Vehicle_Body", "Wheels_And_Tires", "Suspension_And_Mechanical", "Interior", "Animation_Rig"}
    for obj in list(bpy.data.objects):
        obj_cols = {c.name for c in obj.users_collection}
        if not (obj_cols & keep_cols):
            bpy.data.objects.remove(obj, do_unlink=True)
            continue
        if obj.type in ("LIGHT", "CAMERA", "CURVE") or obj.name.startswith("CAM_Target_") or obj.name == "Track_DrivingPath":
            bpy.data.objects.remove(obj, do_unlink=True)

    # 2. Clear animations and reset master/chassis/wheels cleanly to rest pose at world origin (0,0,0)
    for obj in bpy.data.objects:
        if obj.animation_data:
            obj.animation_data_clear()

    master = bpy.data.objects["URUS_MASTER_CTRL"]
    chassis = bpy.data.objects["URUS_CHASSIS_RIG"]
    master.location = (0.0, 0.0, 0.0)
    master.rotation_euler = (0.0, 0.0, 0.0)
    chassis.location = (0.0, 0.0, 0.0)
    chassis.rotation_euler = (0.0, 0.0, 0.0)

    for c in ("FL", "FR", "RL", "RR"):
        spin = bpy.data.objects.get(f"CTRL_WheelSpin_{c}")
        if spin:
            spin.rotation_euler = (0.0, 0.0, 0.0)
        steer = bpy.data.objects.get(f"CTRL_SteerPivot_{c}")
        if steer:
            steer.rotation_euler = (0.0, 0.0, 0.0)

    sw = bpy.data.objects.get("Interior_SteeringWheel_Pivot")
    if sw:
        sw.rotation_euler = (math.radians(-20.0), 0.0, 0.0)

    # 3. Bake suspension constraint transforms cleanly & keep modifiers balanced (Subsurf level 1 for crisp fast WebGL!)
    bpy.context.view_layer.update()
    for obj in bpy.data.objects:
        if obj.type == "MESH":
            for mod in obj.modifiers:
                if mod.type == "SUBSURF":
                    mod.levels = min(1, mod.levels)
                    mod.render_levels = min(1, mod.render_levels)
            if obj.constraints:
                mw = obj.matrix_world.copy()
                for con in list(obj.constraints):
                    obj.constraints.remove(con)
                obj.matrix_world = mw

    # 4. Adapt materials to native glTF 2.0 PBR
    prepare_materials_for_gltf()

    # 5. Select all remaining vehicle objects & export standard self-contained .glb!
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=GLB_PATH,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_texcoords=True,
        export_normals=True,
        export_materials="EXPORT",
        export_image_format="AUTO",
        export_draco_mesh_compression_enable=False,
        export_animations=False,
        export_yup=True,
    )

    size_kb = os.path.getsize(GLB_PATH) / 1024.0
    print(f"Exported WebGL Lamborghini Urus: {GLB_PATH} ({size_kb:.1f} KB / {size_kb/1024:.2f} MB)")


if __name__ == "__main__":
    main()
