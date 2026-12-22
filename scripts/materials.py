"""
Automotive PBR material library for Lamborghini Urus (Blender 4.2 Cycles + AgX).
All materials use physical Principled BSDF parameters with multi-layer clearcoat,
metallic micro-flake roughness, external PBR image maps, and animatable emissive shaders.
"""

import os
import bpy

TEX_DIR = "/home/antigravity/lamborghini_urus/textures"


def _load_image(filename: str, colorspace: str = "sRGB"):
    path = os.path.join(TEX_DIR, filename)
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = colorspace
    return img


def _new_mat(name: str):
    if name in bpy.data.materials:
        mat = bpy.data.materials[name]
        mat.node_tree.nodes.clear()
    else:
        mat = bpy.data.materials.new(name=name)
        mat.use_nodes = True
        mat.node_tree.nodes.clear()
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    out = nodes.new("ShaderNodeOutputMaterial")
    out.location = (600, 0)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (220, 0)
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat, nodes, links, bsdf, out


def build_all_materials():
    """Creates and returns a dictionary of all automotive & environment PBR materials."""
    mats = {}

    # 1. GIALLO AUGE — Multi-layer Lamborghini Pearl Metallic Yellow Paint
    mat, nodes, links, bsdf, _ = _new_mat("MAT_Paint_GialloAuge")
    tex_coord = nodes.new("ShaderNodeTexCoord")
    # Layer weight for subtle pearl-gold angle shift (darker rich amber at grazing angles, vivid yellow face-on)
    lw = nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.28
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.98, 0.68, 0.010, 1.0)   # Vivid Lamborghini Giallo Auge
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (0.64, 0.31, 0.004, 1.0)   # Rich warm golden-amber flop
    links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    # Metallic micro-flake variation (subtle sparkle + clearcoat orange-peel micro-normal)
    vor = nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 480.0
    links.new(tex_coord.outputs["Object"], vor.inputs["Vector"])

    mr = nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 1.0
    mr.inputs["To Min"].default_value = 0.14
    mr.inputs["To Max"].default_value = 0.22
    links.new(vor.outputs["Distance"], mr.inputs["Value"])
    links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bsdf.inputs["Metallic"].default_value = 0.56
    bsdf.inputs["Specular IOR Level"].default_value = 0.58
    bsdf.inputs["Coat Weight"].default_value = 1.0
    bsdf.inputs["Coat Roughness"].default_value = 0.025
    bsdf.inputs["Coat IOR"].default_value = 1.54

    # Ultra-subtle clearcoat orange peel
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 120.0
    noise.inputs["Detail"].default_value = 3.0
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.015
    bump.inputs["Distance"].default_value = 0.001
    links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Coat Normal"])
    mats["paint"] = mat

    # 2. GLOSS CARBON FIBER (2x2 Twill Weave + Clearcoat)
    mat, nodes, links, bsdf, _ = _new_mat("MAT_CarbonFiber")
    tc = nodes.new("ShaderNodeTexCoord")
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (28.0, 28.0, 28.0)
    links.new(tc.outputs["Object"], mp.inputs["Vector"])

    img_alb = nodes.new("ShaderNodeTexImage")
    img_alb.image = _load_image("carbon_weave_albedo.png", "sRGB")
    img_alb.projection = "BOX"
    img_alb.projection_blend = 0.15
    links.new(mp.outputs["Vector"], img_alb.inputs["Vector"])
    links.new(img_alb.outputs["Color"], bsdf.inputs["Base Color"])

    img_bmp = nodes.new("ShaderNodeTexImage")
    img_bmp.image = _load_image("carbon_weave_bump.png", "Non-Color")
    img_bmp.projection = "BOX"
    img_bmp.projection_blend = 0.15
    links.new(mp.outputs["Vector"], img_bmp.inputs["Vector"])

    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.002
    links.new(img_bmp.outputs["Color"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    bsdf.inputs["Metallic"].default_value = 0.35
    bsdf.inputs["Roughness"].default_value = 0.28
    bsdf.inputs["Coat Weight"].default_value = 1.0
    bsdf.inputs["Coat Roughness"].default_value = 0.04
    mats["carbon"] = mat

    # 3. GLOSS BLACK TRIM (Roof, grilles, pillars, mirror bases, rear bridge)
    mat, nodes, links, bsdf, _ = _new_mat("MAT_GlossBlack")
    bsdf.inputs["Base Color"].default_value = (0.012, 0.013, 0.015, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.15
    bsdf.inputs["Roughness"].default_value = 0.06
    bsdf.inputs["Coat Weight"].default_value = 1.0
    bsdf.inputs["Coat Roughness"].default_value = 0.02
    mats["gloss_black"] = mat

    # 4. SATIN BLACK PLASTIC / RUBBER SEALS / WHEEL LINERS
    mat, nodes, links, bsdf, _ = _new_mat("MAT_SatinBlack")
    bsdf.inputs["Base Color"].default_value = (0.024, 0.025, 0.028, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.05
    bsdf.inputs["Roughness"].default_value = 0.42
    mats["satin_black"] = mat

    # 5. MATTE RUBBER SEAL / UNDERBODY
    mat, nodes, links, bsdf, _ = _new_mat("MAT_RubberSeal")
    bsdf.inputs["Base Color"].default_value = (0.018, 0.019, 0.021, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.62
    mats["rubber"] = mat

    # 6. HONEYCOMB GRILLE MESH (Dark Anodized Metal)
    mat, nodes, links, bsdf, _ = _new_mat("MAT_GrilleMesh")
    bsdf.inputs["Base Color"].default_value = (0.02, 0.022, 0.025, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.65
    bsdf.inputs["Roughness"].default_value = 0.32
    mats["grille"] = mat

    # 7. CHROME / EXHAUST / BADGE TRIM
    mat, nodes, links, bsdf, _ = _new_mat("MAT_Chrome")
    bsdf.inputs["Base Color"].default_value = (0.88, 0.89, 0.91, 1.0)
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = 0.06
    mats["chrome"] = mat

    # 8. BRUSHED ALUMINUM / DIAMOND-CUT ALLOY RIM FACE / SUSPENSION ARMS
    mat, nodes, links, bsdf, _ = _new_mat("MAT_BrushedAluminum")
    bsdf.inputs["Base Color"].default_value = (0.76, 0.78, 0.80, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.96
    bsdf.inputs["Roughness"].default_value = 0.18
    bsdf.inputs["Anisotropic"].default_value = 0.45
    mats["aluminum"] = mat

    # 9. FORGED GLOSS GUNMETAL / DARK TITANIUM ALLOY RIM
    mat, nodes, links, bsdf, _ = _new_mat("MAT_RimAlloy")
    bsdf.inputs["Base Color"].default_value = (0.06, 0.065, 0.072, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.92
    bsdf.inputs["Roughness"].default_value = 0.14
    bsdf.inputs["Coat Weight"].default_value = 0.7
    bsdf.inputs["Coat Roughness"].default_value = 0.05
    mats["rim_dark"] = mat

    # 10. CARBON-CERAMIC BRAKE ROTOR (Radial brushed dark grey metallic)
    mat, nodes, links, bsdf, _ = _new_mat("MAT_BrakeDisc")
    tc = nodes.new("ShaderNodeTexCoord")
    wave = nodes.new("ShaderNodeTexWave")
    wave.wave_type = "RINGS"
    wave.rings_direction = "X"
    wave.inputs["Scale"].default_value = 48.0
    wave.inputs["Distortion"].default_value = 0.8
    links.new(tc.outputs["Object"], wave.inputs["Vector"])
    mr = nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.22
    mr.inputs["To Max"].default_value = 0.38
    links.new(wave.outputs["Fac"], mr.inputs["Value"])
    links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Base Color"].default_value = (0.28, 0.29, 0.31, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.88
    mats["brake_disc"] = mat

    # 11. BRAKE CALIPER — GIALLO YELLOW METALLIC WITH LAMBORGHINI LOGO
    mat, nodes, links, bsdf, _ = _new_mat("MAT_BrakeCaliper")
    bsdf.inputs["Base Color"].default_value = (0.90, 0.58, 0.01, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.45
    bsdf.inputs["Roughness"].default_value = 0.16
    bsdf.inputs["Coat Weight"].default_value = 0.95
    bsdf.inputs["Coat Roughness"].default_value = 0.04
    mats["caliper"] = mat

    # 12. TIRE RUBBER (Deep vulcanized rubber + micro-grain bump)
    mat, nodes, links, bsdf, _ = _new_mat("MAT_TireRubber")
    tc = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 320.0
    noise.inputs["Detail"].default_value = 6.0
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.002
    links.new(tc.outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Base Color"].default_value = (0.016, 0.017, 0.019, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.64
    bsdf.inputs["Specular IOR Level"].default_value = 0.35
    mats["tire"] = mat

    # 13. TIRE SIDEWALL (Uses radial PIRELLI P ZERO molded bump texture)
    mat, nodes, links, bsdf, _ = _new_mat("MAT_TireSidewall")
    tc = nodes.new("ShaderNodeTexCoord")
    img = nodes.new("ShaderNodeTexImage")
    img.image = _load_image("tire_sidewall_bump.png", "Non-Color")
    links.new(tc.outputs["UV"], img.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.003
    links.new(img.outputs["Color"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Base Color"].default_value = (0.019, 0.020, 0.022, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.58
    bsdf.inputs["Specular IOR Level"].default_value = 0.38
    mats["tire_sidewall"] = mat

    # 14. TINTED AUTOMOTIVE GLASS (Architectural/Automotive Fresnel clear glass with subtle privacy tint)
    mat, nodes, links, bsdf, out = _new_mat("MAT_AutoGlass")
    # Physically-grounded thin automotive glass: mixes glossy reflection + tinted transparent pass so interior stays visible!
    nodes.remove(bsdf)
    fres = nodes.new("ShaderNodeFresnel")
    fres.inputs["IOR"].default_value = 1.52
    mix = nodes.new("ShaderNodeMixShader")
    trans = nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.20, 0.24, 0.26, 1.0)  # Subtle luxury tint, interior visible!
    gloss = nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.94, 0.97, 1.0, 1.0)
    gloss.inputs["Roughness"].default_value = 0.015
    links.new(fres.outputs["Fac"], mix.inputs["Fac"])
    links.new(trans.outputs["BSDF"], mix.inputs[1])
    links.new(gloss.outputs["BSDF"], mix.inputs[2])
    links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mats["glass"] = mat

    # 15. CLEAR HEADLIGHT LENS GLASS
    mat, nodes, links, bsdf, out = _new_mat("MAT_HeadlightGlass")
    nodes.remove(bsdf)
    fres = nodes.new("ShaderNodeFresnel")
    fres.inputs["IOR"].default_value = 1.50
    mix = nodes.new("ShaderNodeMixShader")
    trans = nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.95, 0.97, 0.99, 1.0)
    gloss = nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    gloss.inputs["Roughness"].default_value = 0.01
    links.new(fres.outputs["Fac"], mix.inputs["Fac"])
    links.new(trans.outputs["BSDF"], mix.inputs[1])
    links.new(gloss.outputs["BSDF"], mix.inputs[2])
    links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mats["headlight_glass"] = mat

    # 16. SMOKED TAILLIGHT LENS GLASS
    mat, nodes, links, bsdf, out = _new_mat("MAT_TaillightGlass")
    nodes.remove(bsdf)
    fres = nodes.new("ShaderNodeFresnel")
    fres.inputs["IOR"].default_value = 1.52
    mix = nodes.new("ShaderNodeMixShader")
    trans = nodes.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.45, 0.08, 0.08, 1.0)
    gloss = nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.95, 0.85, 0.85, 1.0)
    gloss.inputs["Roughness"].default_value = 0.018
    links.new(fres.outputs["Fac"], mix.inputs["Fac"])
    links.new(trans.outputs["BSDF"], mix.inputs[1])
    links.new(gloss.outputs["BSDF"], mix.inputs[2])
    links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mats["taillight_glass"] = mat

    # 17. ANIMATABLE EMISSIVE LIGHTS
    # Headlight Y-DRL (cool crisp 6000K white)
    mat, nodes, links, bsdf, _ = _new_mat("MAT_LED_DRL")
    bsdf.inputs["Base Color"].default_value = (0.95, 0.97, 1.0, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.1
    bsdf.inputs["Emission Color"].default_value = (0.90, 0.95, 1.0, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 22.0
    mats["led_drl"] = mat

    # Headlight Main Projector LED
    mat, nodes, links, bsdf, _ = _new_mat("MAT_LED_Headlight")
    bsdf.inputs["Base Color"].default_value = (0.95, 0.97, 1.0, 1.0)
    bsdf.inputs["Emission Color"].default_value = (0.92, 0.96, 1.0, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 35.0
    mats["led_headlight"] = mat

    # Taillight Running Y-LED (deep crimson)
    mat, nodes, links, bsdf, _ = _new_mat("MAT_LED_Taillight")
    bsdf.inputs["Base Color"].default_value = (0.65, 0.01, 0.01, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.025, 0.01, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 14.0
    mats["led_taillight"] = mat

    # Brake Light LED (bright intense crimson — keyframed ON during braking & startup!)
    mat, nodes, links, bsdf, _ = _new_mat("MAT_LED_Brake")
    bsdf.inputs["Base Color"].default_value = (0.75, 0.01, 0.01, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.02, 0.008, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 0.5
    mats["led_brake"] = mat

    # Mirror Amber Turn Indicator
    mat, nodes, links, bsdf, _ = _new_mat("MAT_LED_Indicator")
    bsdf.inputs["Base Color"].default_value = (0.9, 0.4, 0.02, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.38, 0.01, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 2.0
    mats["led_indicator"] = mat

    # 18. LAMBORGHINI SHIELD EMBLEM & BADGES
    mat, nodes, links, bsdf, _ = _new_mat("MAT_Badge_Shield")
    tc = nodes.new("ShaderNodeTexCoord")
    img = nodes.new("ShaderNodeTexImage")
    img.image = _load_image("lamborghini_shield.png", "sRGB")
    links.new(tc.outputs["UV"], img.inputs["Vector"])
    links.new(img.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(img.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Metallic"].default_value = 0.85
    bsdf.inputs["Roughness"].default_value = 0.18
    bsdf.inputs["Coat Weight"].default_value = 1.0
    bsdf.inputs["Coat Roughness"].default_value = 0.04
    mats["shield"] = mat

    mat, nodes, links, bsdf, _ = _new_mat("MAT_Badge_Script")
    tc = nodes.new("ShaderNodeTexCoord")
    img = nodes.new("ShaderNodeTexImage")
    img.image = _load_image("lamborghini_script.png", "sRGB")
    links.new(tc.outputs["UV"], img.inputs["Vector"])
    links.new(img.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(img.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Metallic"].default_value = 0.98
    bsdf.inputs["Roughness"].default_value = 0.12
    mats["script"] = mat

    # 19. INTERIOR LUXURY MATERIALS
    # Nero Ade Perforated Leather
    mat, nodes, links, bsdf, _ = _new_mat("MAT_Leather_Nero")
    tc = nodes.new("ShaderNodeTexCoord")
    vor = nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 220.0
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.002
    links.new(tc.outputs["Object"], vor.inputs["Vector"])
    links.new(vor.outputs["Distance"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Base Color"].default_value = (0.025, 0.026, 0.029, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.42
    bsdf.inputs["Sheen Weight"].default_value = 0.25
    mats["leather_black"] = mat

    # Giallo Taurus Contrast Leather / Stitching Accent
    mat, nodes, links, bsdf, _ = _new_mat("MAT_Leather_Giallo")
    bsdf.inputs["Base Color"].default_value = (0.82, 0.52, 0.02, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.44
    bsdf.inputs["Sheen Weight"].default_value = 0.2
    mats["leather_yellow"] = mat

    # Dark Alcantara Headliner & Dash Binnacle
    mat, nodes, links, bsdf, _ = _new_mat("MAT_Alcantara")
    bsdf.inputs["Base Color"].default_value = (0.022, 0.022, 0.025, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Sheen Weight"].default_value = 0.6
    mats["alcantara"] = mat

    # Red Flip-Up Start Button Flap
    mat, nodes, links, bsdf, _ = _new_mat("MAT_RedAccent")
    bsdf.inputs["Base Color"].default_value = (0.72, 0.02, 0.02, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.25
    bsdf.inputs["Roughness"].default_value = 0.22
    bsdf.inputs["Coat Weight"].default_value = 0.8
    mats["red_accent"] = mat

    # Emissive Dashboard Cluster Screen (keyframed ON in Scene A)
    for key, mat_name, tex_name in [
        ("screen_cluster", "MAT_Screen_Cluster", "dashboard_cluster.png"),
        ("screen_info_top", "MAT_Screen_InfoTop", "infotainment_upper.png"),
        ("screen_info_bot", "MAT_Screen_InfoBot", "infotainment_lower.png"),
    ]:
        mat, nodes, links, bsdf, _ = _new_mat(mat_name)
        tc = nodes.new("ShaderNodeTexCoord")
        img = nodes.new("ShaderNodeTexImage")
        img.image = _load_image(tex_name, "sRGB")
        links.new(tc.outputs["UV"], img.inputs["Vector"])
        links.new(img.outputs["Color"], bsdf.inputs["Base Color"])
        links.new(img.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Roughness"].default_value = 0.05
        bsdf.inputs["Coat Weight"].default_value = 1.0
        bsdf.inputs["Emission Strength"].default_value = 4.5
        mats[key] = mat

    # 20. SUSPENSION COIL SPRING YELLOW & SHOCK BODY
    mat, nodes, links, bsdf, _ = _new_mat("MAT_CoilSpring")
    bsdf.inputs["Base Color"].default_value = (0.85, 0.56, 0.01, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.3
    bsdf.inputs["Roughness"].default_value = 0.22
    mats["coil_spring"] = mat

    # 21. ENVIRONMENT MATERIALS
    # High-detail Track Asphalt
    mat, nodes, links, bsdf, _ = _new_mat("MAT_Asphalt")
    tc = nodes.new("ShaderNodeTexCoord")
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    links.new(tc.outputs["UV"], mp.inputs["Vector"])

    img_a = nodes.new("ShaderNodeTexImage")
    img_a.image = _load_image("asphalt_albedo.png", "sRGB")
    links.new(mp.outputs["Vector"], img_a.inputs["Vector"])
    links.new(img_a.outputs["Color"], bsdf.inputs["Base Color"])

    img_r = nodes.new("ShaderNodeTexImage")
    img_r.image = _load_image("asphalt_roughness.png", "Non-Color")
    links.new(mp.outputs["Vector"], img_r.inputs["Vector"])
    mr = nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.36
    mr.inputs["To Max"].default_value = 0.78
    links.new(img_r.outputs["Color"], mr.inputs["Value"])
    links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    img_b = nodes.new("ShaderNodeTexImage")
    img_b.image = _load_image("asphalt_bump.png", "Non-Color")
    links.new(mp.outputs["Vector"], img_b.inputs["Vector"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.008
    links.new(img_b.outputs["Color"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    mats["asphalt"] = mat

    # Road Markings White Paint
    mat, nodes, links, bsdf, _ = _new_mat("MAT_RoadWhite")
    bsdf.inputs["Base Color"].default_value = (0.82, 0.82, 0.80, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.55
    mats["road_white"] = mat

    # FIA Track Curb Red
    mat, nodes, links, bsdf, _ = _new_mat("MAT_CurbRed")
    bsdf.inputs["Base Color"].default_value = (0.62, 0.04, 0.03, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.52
    mats["curb_red"] = mat

    # Architectural Concrete
    mat, nodes, links, bsdf, _ = _new_mat("MAT_Concrete")
    tc = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 8.0
    noise.inputs["Detail"].default_value = 6.0
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.16, 0.165, 0.17, 1.0)
    ramp.color_ramp.elements[1].color = (0.28, 0.285, 0.29, 1.0)
    links.new(tc.outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.72
    mats["concrete"] = mat

    # Architectural Warm Glow Strip (for pavilion & track light poles)
    mat, nodes, links, bsdf, _ = _new_mat("MAT_ArchLight")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.92, 0.80, 1.0)
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.88, 0.70, 1.0)
    bsdf.inputs["Emission Strength"].default_value = 18.0
    mats["arch_light"] = mat

    # Mountain Terrain / Coastal Alpine Rock & Scrub
    mat, nodes, links, bsdf, _ = _new_mat("MAT_Terrain")
    tc = nodes.new("ShaderNodeTexCoord")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.04
    noise.inputs["Detail"].default_value = 8.0
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.045, 0.055, 0.038, 1.0)  # Mediterranean scrub green-brown
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (0.14, 0.125, 0.105, 1.0)   # Sun-baked alpine limestone
    links.new(tc.outputs["Object"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88
    mats["terrain"] = mat

    # Mediterranean Cypress Foliage
    mat, nodes, links, bsdf, _ = _new_mat("MAT_Foliage")
    bsdf.inputs["Base Color"].default_value = (0.025, 0.055, 0.022, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.78
    mats["foliage"] = mat

    return mats
