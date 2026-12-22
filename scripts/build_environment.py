"""
Scenic Italian/Alpine proving-ground driving environment & golden-hour commercial lighting.
Builds:
  - Continuous precision asphalt road locked strictly to Z = 0.000 along TRACK
  - Crisp dashed center markings, solid white edge lines, and FIA red/white apex curbs
  - Modern architectural concrete/glass Lamborghini launch pavilion & cantilevered light overhang
  - Finish overlook architectural pergola/terrace for Scene F Final Hero Orbit
  - Rhythmic minimalist highway LED light poles & steel guardrails (high-speed motion parallax!)
  - Sculpted golden-hour Alpine mountain ridge landscape & Mediterranean cypress trees
  - Physical Nishita golden-hour sky + subtle warm key sun + overhead automotive reflection light-rig
"""

import math
import random
import bpy
import bmesh
from mathutils import Matrix, Vector

from track_path import TRACK, S_MIN, S_MAX, ROAD_HALF_WIDTH


def _link(obj, col):
    col.objects.link(obj)
    return obj


def _smooth(obj):
    for p in obj.data.polygons:
        p.use_smooth = True


def _build_road_and_markings(col, mats):
    """Builds the exact Z=0.000 asphalt road surface, shoulders, dashed lane markings, and FIA curbs."""
    # 1. Main Asphalt Road Ribbon (s from S_MIN to S_MAX, exact Z = 0.000!)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    step_s = 1.5
    s_vals = []
    s = S_MIN
    while s <= S_MAX:
        s_vals.append(s)
        s += step_s

    hw = ROAD_HALF_WIDTH
    grid = []
    for s in s_vals:
        p, T, R, _, _ = TRACK.sample(s)
        # Road crown completely flat Z=0.000 across drivable surface [-hw, +hw], with outer paved verge sloping down
        row = [
            bm.verts.new(p + R * (-hw - 2.2) + Vector((0, 0, -0.06))),
            bm.verts.new(p + R * (-hw)       + Vector((0, 0,  0.00))),
            bm.verts.new(p                   + Vector((0, 0,  0.00))),
            bm.verts.new(p + R * (+hw)       + Vector((0, 0,  0.00))),
            bm.verts.new(p + R * (+hw + 2.2) + Vector((0, 0, -0.06))),
        ]
        grid.append((s, row))

    for i in range(len(grid) - 1):
        s0, r0 = grid[i]
        s1, r1 = grid[i + 1]
        for j in range(4):
            f = bm.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))
            u0 = j / 4.0 * 2.5
            u1 = (j + 1) / 4.0 * 2.5
            v0 = s0 / 6.0
            v1 = s1 / 6.0
            for loop, uv in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                loop[uv_layer].uv = uv

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Env_Road_Asphalt_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj_road = bpy.data.objects.new("Env_Road_Asphalt", mesh)
    obj_road.data.materials.append(mats["asphalt"])
    _link(obj_road, col)

    # 2. Solid White Edge Lines + Dashed Center Line (slightly proud at Z = 0.003m to avoid Z-fighting!)
    bm_m = bmesh.new()
    # Continuous edge lines at ±(hw - 0.55)
    for lat in (-(hw - 0.55), +(hw - 0.55)):
        w_line = 0.16
        prev = None
        for s in s_vals:
            p, T, R, _, _ = TRACK.sample(s)
            v0 = bm_m.verts.new(p + R * (lat - w_line * 0.5) + Vector((0, 0, 0.003)))
            v1 = bm_m.verts.new(p + R * (lat + w_line * 0.5) + Vector((0, 0, 0.003)))
            if prev:
                bm_m.faces.new((prev[0], prev[1], v1, v0))
            prev = (v0, v1)

    # Dashed center line (3.5 m paint, 4.5 m gap)
    s_dash = S_MIN + 2.0
    while s_dash < S_MAX - 5.0:
        p0, _, R0, _, _ = TRACK.sample(s_dash)
        p1, _, R1, _, _ = TRACK.sample(s_dash + 3.4)
        hw_l = 0.09
        v0 = bm_m.verts.new(p0 - R0 * hw_l + Vector((0, 0, 0.003)))
        v1 = bm_m.verts.new(p0 + R0 * hw_l + Vector((0, 0, 0.003)))
        v2 = bm_m.verts.new(p1 + R1 * hw_l + Vector((0, 0, 0.003)))
        v3 = bm_m.verts.new(p1 - R1 * hw_l + Vector((0, 0, 0.003)))
        bm_m.faces.new((v0, v1, v2, v3))
        s_dash += 8.0

    bmesh.ops.recalc_face_normals(bm_m, faces=bm_m.faces)
    mm = bpy.data.meshes.new("Env_Road_Markings_Mesh")
    bm_m.to_mesh(mm)
    bm_m.free()
    om = bpy.data.objects.new("Env_Road_Markings", mm)
    om.data.materials.append(mats["road_white"])
    _link(om, col)

    # 3. Red & White FIA Proving-Ground Apex Curbs through the S-Bend (s = 110..202)
    bm_cb = bmesh.new()
    seg_len = 2.0
    idx = 0
    s_c = 110.0
    while s_c < 202.0:
        p0, _, R0, _, _ = TRACK.sample(s_c)
        p1, _, R1, _, _ = TRACK.sample(s_c + seg_len)
        mat_idx = 0 if (idx % 2 == 0) else 1
        for side in (-1.0, 1.0):
            r_in = side * (hw - 0.10)
            r_out = side * (hw + 0.85)
            z_in = 0.008
            z_out = 0.055
            v0 = bm_cb.verts.new(p0 + R0 * r_in  + Vector((0, 0, z_in)))
            v1 = bm_cb.verts.new(p0 + R0 * r_out + Vector((0, 0, z_out)))
            v2 = bm_cb.verts.new(p1 + R1 * r_out + Vector((0, 0, z_out)))
            v3 = bm_cb.verts.new(p1 + R1 * r_in  + Vector((0, 0, z_in)))
            f = bm_cb.faces.new((v0, v1, v2, v3) if side > 0 else (v3, v2, v1, v0))
            f.material_index = mat_idx
        s_c += seg_len
        idx += 1

    bmesh.ops.recalc_face_normals(bm_cb, faces=bm_cb.faces)
    mcb = bpy.data.meshes.new("Env_Track_Curbs_Mesh")
    bm_cb.to_mesh(mcb)
    bm_cb.free()
    mcb.materials.append(mats["curb_red"])
    mcb.materials.append(mats["road_white"])
    ocb = bpy.data.objects.new("Env_Track_Curbs", mcb)
    _link(ocb, col)


def _build_guardrails_and_light_poles(col, mats):
    """
    Builds sleek European motorsport steel guardrails and rhythmic minimalist LED
    track light poles along both sides of the proving ground (high-speed motion parallax
    and crisp specular streak reflections on the Urus paint!).
    Strictly outside ROAD_HALF_WIDTH + 1.5 m clearance!
    """
    bm_rail = bmesh.new()
    bm_pole = bmesh.new()
    bm_lamp = bmesh.new()

    rail_offset = ROAD_HALF_WIDTH + 1.7
    step = 3.0
    s_vals = [S_MIN + i * step for i in range(int((S_MAX - S_MIN) / step) + 1)]

    # Continuous twin-beam architectural steel guardrail on both sides (skip launch pavilion bay on left)
    for side in (-1.0, 1.0):
        prev_ring = None
        for s in s_vals:
            # Leave clean architectural opening at launch pavilion (left side s in [-12, 16]) and finish overlook (right side s in [216, 252])
            if (side < 0 and -12.0 <= s <= 16.0) or (side > 0 and 216.0 <= s <= 252.0):
                prev_ring = None
                continue
            p, T, R, _, _ = TRACK.sample(s)
            base = p + R * (side * rail_offset)
            ring = [
                bm_rail.verts.new(base + Vector((0, 0, 0.42))),
                bm_rail.verts.new(base + R * (side * 0.10) + Vector((0, 0, 0.42))),
                bm_rail.verts.new(base + R * (side * 0.10) + Vector((0, 0, 0.78))),
                bm_rail.verts.new(base + Vector((0, 0, 0.78))),
            ]
            if prev_ring:
                for k in range(4):
                    kn = (k + 1) % 4
                    bm_rail.faces.new((prev_ring[k], ring[k], ring[kn], prev_ring[kn]))
            prev_ring = ring

            # Vertical steel stanchion post every 3 m
            m_post = Matrix.Translation(base + R * (side * 0.08) + Vector((0, 0, 0.40))) @ Matrix.Diagonal((0.08, 0.08, 0.80, 1.0))
            bmesh.ops.create_cube(bm_rail, size=1.0, matrix=m_post)

    bmesh.ops.recalc_face_normals(bm_rail, faces=bm_rail.faces)
    mr = bpy.data.meshes.new("Env_Guardrails_Mesh")
    bm_rail.to_mesh(mr)
    bm_rail.free()
    or_obj = bpy.data.objects.new("Env_Guardrails", mr)
    or_obj.data.materials.append(mats["aluminum"])
    _link(or_obj, col)

    # Rhythmic Minimalist Architectural LED Highway Light Poles every 18 meters!
    pole_offset = ROAD_HALF_WIDTH + 2.3
    s_p = -20.0
    while s_p <= 320.0:
        p, T, R, psi, _ = TRACK.sample(s_p)
        rot_z = Matrix.Rotation(psi, 4, "Z")
        for side in (-1.0, 1.0):
            base = p + R * (side * pole_offset)
            # Sleek tapered black mast (height 7.8m)
            m_mast = Matrix.Translation(base + Vector((0, 0, 3.9))) @ rot_z @ Matrix.Diagonal((0.18, 0.18, 7.8, 1.0))
            bmesh.ops.create_cube(bm_pole, size=1.0, matrix=m_mast)
            # Angled cantilevered arm extending over shoulder
            arm_center = base - R * (side * 1.45) + Vector((0, 0, 7.75))
            m_arm = Matrix.Translation(arm_center) @ rot_z @ Matrix.Diagonal((3.1, 0.16, 0.14, 1.0))
            bmesh.ops.create_cube(bm_pole, size=1.0, matrix=m_arm)
            # Glowing LED light bar strip underneath arm
            lamp_center = base - R * (side * 1.95) + Vector((0, 0, 7.66))
            m_lmp = Matrix.Translation(lamp_center) @ rot_z @ Matrix.Diagonal((1.8, 0.12, 0.05, 1.0))
            bmesh.ops.create_cube(bm_lamp, size=1.0, matrix=m_lmp)
        s_p += 18.0

    bmesh.ops.recalc_face_normals(bm_pole, faces=bm_pole.faces)
    mp = bpy.data.meshes.new("Env_LightPoles_Mesh")
    bm_pole.to_mesh(mp)
    bm_pole.free()
    op = bpy.data.objects.new("Env_LightPoles", mp)
    op.data.materials.append(mats["satin_black"])
    _link(op, col)

    bmesh.ops.recalc_face_normals(bm_lamp, faces=bm_lamp.faces)
    ml = bpy.data.meshes.new("Env_LightPole_LEDs_Mesh")
    bm_lamp.to_mesh(ml)
    bm_lamp.free()
    ol = bpy.data.objects.new("Env_LightPole_LEDs", ml)
    ol.data.materials.append(mats["arch_light"])
    _link(ol, col)


def _build_architectural_structures(col, mats):
    """
    Builds:
      1. Modern Sant'Agata Concrete/Glass Launch Pavilion beside Scene A start (s = 0)
      2. Dramatic Architectural Overlook Portal & Illuminated Concrete Wall at Scene F stop (s = 232)
    """
    bm_conc = bmesh.new()
    bm_blk = bmesh.new()
    bm_glow = bmesh.new()

    # 1. Launch Pavilion (left side of track at s = 0, safely outside road at X = -9.5..-16.5)
    # Sleek concrete backdrop wall
    bmesh.ops.create_cube(bm_conc, size=1.0, matrix=Matrix.Translation((-13.5, 2.0, 3.2)) @ Matrix.Diagonal((1.2, 26.0, 6.4, 1.0)))
    # Cantilevered angular Lamborghini roof overhang reaching cleanly toward road shoulder (stays above Z=5.8m!)
    bmesh.ops.create_cube(bm_blk, size=1.0, matrix=Matrix.Translation((-8.8, 2.0, 6.2)) @ Matrix.Diagonal((11.0, 24.0, 0.55, 1.0)))
    # Twin support monolith columns
    for cy in (-8.0, 12.0):
        bmesh.ops.create_cube(bm_conc, size=1.0, matrix=Matrix.Translation((-8.2, cy, 3.0)) @ Matrix.Diagonal((0.9, 1.4, 6.0, 1.0)))
    # Architectural warm LED light ribbons along pavilion soffit (creates gorgeous hood reflections in Scene A!)
    for ry in (-6.0, 0.0, 6.0):
        bmesh.ops.create_cube(bm_glow, size=1.0, matrix=Matrix.Translation((-6.5, ry, 5.90)) @ Matrix.Diagonal((5.5, 0.22, 0.08, 1.0)))

    # 2. Architectural Overlook Portal at Finish Stop (s = 232.0) for Scene F Final Hero Orbit!
    p_end, T_end, R_end, psi_end, _ = TRACK.sample(232.0)
    rot_end = Matrix.Rotation(psi_end, 4, "Z")
    # Sculpted modern concrete wing-wall & warm linear architectural bollards on right overlook (offset +9.8m)
    wall_pos = p_end + R_end * 10.5 + Vector((0, 0, 2.4))
    bmesh.ops.create_cube(bm_conc, size=1.0, matrix=Matrix.Translation(wall_pos) @ rot_end @ Matrix.Diagonal((0.9, 28.0, 4.8, 1.0)))
    # Dark steel canopy ribs over the finish wall
    for ds_rib in (-10.0, -5.0, 0.0, 5.0, 10.0):
        rp = p_end + T_end * ds_rib + R_end * 8.6 + Vector((0, 0, 5.0))
        bmesh.ops.create_cube(bm_blk, size=1.0, matrix=Matrix.Translation(rp) @ rot_end @ Matrix.Diagonal((5.2, 0.45, 0.35, 1.0)))
    # Warm architectural accent light ribbon along overlook concrete wall
    glow_pos = p_end + R_end * 9.95 + Vector((0, 0, 0.65))
    bmesh.ops.create_cube(bm_glow, size=1.0, matrix=Matrix.Translation(glow_pos) @ rot_end @ Matrix.Diagonal((0.12, 26.0, 0.16, 1.0)))

    for bm_src, name, mat in [
        (bm_conc, "Env_Architecture_Concrete", mats["concrete"]),
        (bm_blk,  "Env_Architecture_Steel",    mats["satin_black"]),
        (bm_glow, "Env_Architecture_Lighting", mats["arch_light"]),
    ]:
        bmesh.ops.recalc_face_normals(bm_src, faces=bm_src.faces)
        mesh = bpy.data.meshes.new(name + "_Mesh")
        bm_src.to_mesh(mesh)
        bm_src.free()
        obj = bpy.data.objects.new(name, mesh)
        obj.data.materials.append(mat)
        _link(obj, col)


def _build_terrain_and_scenery(col, mats):
    """
    Constructs surrounding Alpine/Italian coastal mountain terrain (strictly depressed below Z=-0.12m
    under the road corridor so it NEVER pokes through the asphalt!) plus Mediterranean cypress trees.
    """
    # Pre-sample track centerline for fast distance clearance check
    track_pts = []
    s = S_MIN - 20.0
    while s <= S_MAX + 20.0:
        p, _, _, _, _ = TRACK.sample(s)
        track_pts.append((p.x, p.y))
        s += 4.0

    def min_dist_to_track(x, y):
        best = 1e9
        for tx, ty in track_pts:
            d2 = (x - tx) ** 2 + (y - ty) ** 2
            if d2 < best:
                best = d2
        return math.sqrt(best)

    # Terrain grid spanning X in [-160, 260], Y in [-120, 380]
    bm = bmesh.new()
    nx, ny = 72, 82
    x0, x1 = -180.0, 280.0
    y0, y1 = -120.0, 400.0
    grid = []
    for iy in range(ny):
        ty = iy / float(ny - 1)
        y = y0 + (y1 - y0) * ty
        row = []
        for ix in range(nx):
            tx = ix / float(nx - 1)
            x = x0 + (x1 - x0) * tx
            d = min_dist_to_track(x, y)
            if d < 12.5:
                # Strictly flat apron below road level so zero grass/rock penetrates road!
                z = -0.14
            else:
                # Smoothly rise into dramatic Alpine foothills & distant peaks!
                blend = min(1.0, (d - 12.5) / 48.0) ** 1.65
                ridge = (
                    26.0 * math.sin(x * 0.018 + 0.5) * math.cos(y * 0.015)
                    + 18.0 * math.sin(x * 0.032 - y * 0.024)
                    + 9.0 * math.cos(x * 0.065 + y * 0.055)
                    + 34.0 * max(0.0, (d - 40.0) / 140.0)
                )
                z = -0.14 + blend * max(0.5, ridge + 14.0)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)

    for iy in range(ny - 1):
        for ix in range(nx - 1):
            bm.faces.new((grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mt = bpy.data.meshes.new("Env_AlpineTerrain_Mesh")
    bm.to_mesh(mt)
    bm.free()
    ot = bpy.data.objects.new("Env_AlpineTerrain", mt)
    ot.data.materials.append(mats["terrain"])
    _smooth(ot)
    _link(ot, col)

    # Mediterranean Cypress Trees safely placed along outer scenic corridor (great speed parallax!)
    bm_tr = bmesh.new()
    rng = random.Random(101)
    s_t = 15.0
    while s_t < 310.0:
        p, T, R, _, _ = TRACK.sample(s_t)
        for side in (-1.0, 1.0):
            if side < 0 and -15.0 <= s_t <= 22.0:
                continue
            if side > 0 and 242.0 <= s_t <= 288.0:
                continue
            if rng.random() < 0.72:
                dist = ROAD_HALF_WIDTH + rng.uniform(5.8, 12.5)
                h_tree = rng.uniform(5.5, 9.5)
                r_tree = h_tree * rng.uniform(0.11, 0.14)
                pos = p + R * (side * dist) + Vector((0, 0, h_tree * 0.52))
                bmesh.ops.create_cone(
                    bm_tr, cap_ends=True, segments=10,
                    radius1=r_tree, radius2=0.06, depth=h_tree,
                    matrix=Matrix.Translation(pos)
                )
        s_t += 14.0

    bmesh.ops.recalc_face_normals(bm_tr, faces=bm_tr.faces)
    mtr = bpy.data.meshes.new("Env_CypressTrees_Mesh")
    bm_tr.to_mesh(mtr)
    bm_tr.free()
    otr = bpy.data.objects.new("Env_CypressTrees", mtr)
    otr.data.materials.append(mats["foliage"])
    _smooth(otr)
    _link(otr, col)


def setup_golden_hour_lighting(col_light, master_ctrl):
    """
    Configures physically-based Golden-Hour Nishita Sky for Cycles + AgX,
    plus a subtle moving overhead automotive softbox reflection rig parented
    to master_ctrl so the Urus's sculpted hood & flanks catch liquid commercial highlights!
    """
    scene = bpy.context.scene
    world = bpy.data.worlds.new("World_GoldenHour_ProvingGround")
    scene.world = world
    world.use_nodes = True
    nodes = world.node_tree.nodes
    links = world.node_tree.links
    nodes.clear()

    out = nodes.new("ShaderNodeOutputWorld")
    bg = nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.85

    sky = nodes.new("ShaderNodeTexSky")
    sky.sky_type = "NISHITA"
    sky.sun_disc = True
    sky.sun_size = math.radians(1.2)
    sky.sun_intensity = 0.85
    sky.sun_elevation = math.radians(14.5)       # Dramatic warm golden-hour sun!
    sky.sun_rotation = math.radians(128.0)       # Raking 3/4 sunlight grazing Urus body creases!
    sky.altitude = 450.0
    sky.air_density = 1.35
    sky.dust_density = 1.65
    sky.ozone_density = 1.2

    links.new(sky.outputs["Color"], bg.inputs["Color"])
    links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Subtle warm overhead diffuse fill (invisible to glossy glass/paint so Nishita sky & track lights give natural reflections!)
    ld = bpy.data.lights.new("Light_CarSoftbox_Top", type="AREA")
    ld.shape = "DISK"
    ld.size = 6.0
    ld.energy = 180.0
    ld.color = (1.0, 0.94, 0.84)
    lo = bpy.data.objects.new("Light_CarSoftbox_Top", ld)
    lo.location = (0.0, 0.2, 5.5)
    lo.rotation_euler = (0.0, 0.0, 0.0)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo.visible_shadow = False
    col_light.objects.link(lo)
    lo.parent = master_ctrl

    # Real Forward-Projecting LED Headlight Spot Beams (parented to vehicle chassis, keyframed ON in Scene A!)
    headlight_spots = []
    for side_lbl, sx in [("L", -0.68), ("R", +0.68)]:
        sp_d = bpy.data.lights.new(f"Light_HeadlightBeam_{side_lbl}", type="SPOT")
        sp_d.energy = 2400.0
        sp_d.color = (0.92, 0.96, 1.0)
        sp_d.spot_size = math.radians(52.0)
        sp_d.spot_blend = 0.45
        sp_d.shadow_soft_size = 0.08
        sp_o = bpy.data.objects.new(f"Light_HeadlightBeam_{side_lbl}", sp_d)
        sp_o.location = (sx, 2.40, 0.78)
        # Aim forward (+Y) and slightly downward (-7 deg) onto road asphalt
        sp_o.rotation_euler = (math.radians(83.0), 0.0, 0.0)
        col_light.objects.link(sp_o)
        headlight_spots.append(sp_o)

    return headlight_spots


def build_environment(col_env, col_light, master_ctrl, mats):
    """Builds the entire proving-ground driving environment and golden-hour lighting."""
    _build_road_and_markings(col_env, mats)
    _build_guardrails_and_light_poles(col_env, mats)
    _build_architectural_structures(col_env, mats)
    _build_terrain_and_scenery(col_env, mats)
    headlight_spots = setup_golden_hour_lighting(col_light, master_ctrl)
    return headlight_spots
