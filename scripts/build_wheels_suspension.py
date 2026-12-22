"""
Hero-detail Lamborghini Urus wheels, tires, carbon-ceramic brakes, and articulated suspension.
Each corner (FL, FR, RL, RR) builds:
  - 23-inch forged 10-spoke twin-Y alloy rim (Taigete style) with concave barrel & lug bolts
  - Gold/black Lamborghini shield center cap
  - Realistic Pirelli P Zero low-profile tire with 3D directional tread blocks & molded sidewall bump
  - Cross-drilled 440mm/370mm carbon-ceramic brake rotor (spins with wheel)
  - Massive 10-piston/6-piston Giallo yellow Lamborghini brake caliper (steers with front knuckle, never spins)
  - Articulated upper & lower forged aluminum wishbones, coilover shock + helical yellow spring,
    steering knuckle, and CV driveshaft constrained directly to chassis & wheel hub!
"""

import math
import bpy
import bmesh
from mathutils import Matrix, Vector

from urus_specs import WHEEL_SPECS, RIM_RADIUS


def _link(obj, col, parent):
    col.objects.link(obj)
    obj.parent = parent
    return obj


def _smooth(obj):
    for p in obj.data.polygons:
        p.use_smooth = True


def _build_tire_mesh(name, radius, width, rim_r, mat_tread, mat_sidewall):
    """
    Constructs a detailed low-profile performance tire aligned along the X-axis
    (rolling around local X, outer contact crown at exact radius = `radius`).
    Includes realistic sidewall bulge, rim-protector bead, 4 deep rain channels,
    UV-mapped sidewalls for Pirelli P Zero molded lettering, and 3D tread blocks!
    """
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    hw = width * 0.5
    # Cross-section profile points (x_offset, r_val, mat_idx) around tire section
    # mat_idx: 0 = tread rubber, 1 = sidewall with molded Pirelli bump
    prof = [
        (-hw * 0.92, rim_r + 0.002, 1),     # Inner bead
        (-hw * 1.00, rim_r + 0.020, 1),     # Rim protector lip
        (-hw * 1.015, rim_r + 0.052, 1),    # Sidewall max bulge
        (-hw * 0.96, radius - 0.016, 1),    # Outer shoulder transition
        (-hw * 0.86, radius - 0.003, 0),    # Tread shoulder
        (-hw * 0.52, radius,         0),    # Outer tread rib
        (-hw * 0.45, radius - 0.009, 0),    # Rain groove 1
        (-hw * 0.39, radius,         0),    # Inner-outer rib
        (-hw * 0.16, radius,         0),
        (-hw * 0.10, radius - 0.009, 0),    # Center-left groove 2
        (-hw * 0.04, radius,         0),    # Center rib
        ( hw * 0.04, radius,         0),
        ( hw * 0.10, radius - 0.009, 0),    # Center-right groove 3
        ( hw * 0.16, radius,         0),
        ( hw * 0.39, radius,         0),
        ( hw * 0.45, radius - 0.009, 0),    # Rain groove 4
        ( hw * 0.52, radius,         0),
        ( hw * 0.86, radius - 0.003, 0),
        ( hw * 0.96, radius - 0.016, 1),
        ( hw * 1.015, rim_r + 0.052, 1),
        ( hw * 1.00, rim_r + 0.020, 1),
        ( hw * 0.92, rim_r + 0.002, 1),
    ]

    segs = 64
    rings = []
    for i in range(segs):
        ang = 2 * math.pi * i / segs
        ca, sa = math.cos(ang), math.sin(ang)
        ring = []
        for x_off, r_val, _ in prof:
            ring.append(bm.verts.new((x_off, r_val * ca, r_val * sa)))
        rings.append(ring)

    n_p = len(prof)
    for i in range(segs):
        inext = (i + 1) % segs
        for j in range(n_p - 1):
            f = bm.faces.new((rings[i][j], rings[inext][j], rings[inext][j + 1], rings[i][j + 1]))
            # Assign sidewall material on outer/inner flanks, tread on crown
            is_sw = (prof[j][2] == 1 and prof[j + 1][2] == 1)
            f.material_index = 1 if is_sw else 0
            if is_sw:
                # Planar polar UV mapping onto 1024x1024 tire_sidewall_bump.png
                for loop in f.loops:
                    co = loop.vert.co
                    u = 0.5 + (co.y / (radius * 2.02))
                    v = 0.5 + (co.z / (radius * 2.02))
                    loop[uv_layer].uv = (u, v)

    # Add actual 3D directional angled tread blocks around the circumference (visible in close-up & motion!)
    n_treads = 64
    r_tb = radius - 0.002
    for i in range(n_treads):
        ang = 2 * math.pi * i / n_treads
        ang_next = 2 * math.pi * (i + 0.58) / n_treads
        for x0, x1, skew in [
            (-hw * 0.84, -hw * 0.53, 0.04),
            (-hw * 0.37, -hw * 0.17, 0.02),
            ( hw * 0.17,  hw * 0.37, -0.02),
            ( hw * 0.53,  hw * 0.84, -0.04),
        ]:
            a0, a1 = ang, ang_next
            a0s, a1s = ang + skew, ang_next + skew
            pts_in = [
                (x0, (r_tb - 0.005) * math.cos(a0),  (r_tb - 0.005) * math.sin(a0)),
                (x1, (r_tb - 0.005) * math.cos(a0s), (r_tb - 0.005) * math.sin(a0s)),
                (x1, (r_tb - 0.005) * math.cos(a1s), (r_tb - 0.005) * math.sin(a1s)),
                (x0, (r_tb - 0.005) * math.cos(a1),  (r_tb - 0.005) * math.sin(a1)),
            ]
            pts_out = [
                (x0, radius * math.cos(a0),  radius * math.sin(a0)),
                (x1, radius * math.cos(a0s), radius * math.sin(a0s)),
                (x1, radius * math.cos(a1s), radius * math.sin(a1s)),
                (x0, radius * math.cos(a1),  radius * math.sin(a1)),
            ]
            vi = [bm.verts.new(p) for p in pts_in]
            vo = [bm.verts.new(p) for p in pts_out]
            f_top = bm.faces.new(vo)
            f_top.material_index = 0
            for k in range(4):
                kn = (k + 1) % 4
                fs = bm.faces.new((vi[k], vi[kn], vo[kn], vo[k]))
                fs.material_index = 0

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_tread)
    mesh.materials.append(mat_sidewall)
    return mesh


def _build_forged_rim_mesh(name, rim_r, width, side, mat_dark, mat_alu):
    """
    Constructs a 23-inch Lamborghini Taigete / Nath forged alloy rim:
      - Concave multi-step barrel (dark gloss gunmetal)
      - 5 sculpted twin-Y forked spokes (10 diamond-cut brushed aluminum spoke arms!)
      - Deep center lug pocket with 5 recessed metallic lug bolts + valve stem
    `side` = +1 for right wheels (outer face at +X), -1 for left wheels (outer face at -X).
    """
    bm = bmesh.new()
    hw = width * 0.46
    s = float(side)

    # 1. Rim Barrel (lathed profile around X-axis)
    barrel_prof = [
        (-s * hw,        rim_r + 0.005),
        (-s * hw * 0.85, rim_r - 0.015),
        (-s * hw * 0.45, rim_r - 0.022),
        ( s * hw * 0.55, rim_r - 0.020),
        ( s * hw * 0.88, rim_r - 0.008),
        ( s * hw * 0.99, rim_r + 0.006),
        ( s * hw * 0.95, rim_r + 0.009),
        ( s * hw * 0.82, rim_r - 0.018),
        (-s * hw * 0.88, rim_r - 0.028),
        (-s * hw,        rim_r - 0.010),
    ]
    segs = 48
    rings = []
    for i in range(segs):
        ang = 2 * math.pi * i / segs
        ca, sa = math.cos(ang), math.sin(ang)
        rings.append([bm.verts.new((px, pr * ca, pr * sa)) for px, pr in barrel_prof])
    nb = len(barrel_prof)
    for i in range(segs):
        inext = (i + 1) % segs
        for j in range(nb):
            jnext = (j + 1) % nb
            f = bm.faces.new((rings[i][j], rings[inext][j], rings[inext][jnext], rings[i][jnext]))
            # Diamond-cut bright outer lip accent
            f.material_index = 1 if j in (4, 5) else 0

    # 2. Central Hub Boss (concave recessed hub at x = s * hw * 0.38)
    hub_x_out = s * hw * 0.52
    hub_x_in  = s * hw * 0.15
    m_hub = Matrix.Translation(((hub_x_out + hub_x_in) * 0.5, 0, 0)) @ Matrix.Rotation(math.radians(90), 4, "Y")
    ret = bmesh.ops.create_cone(
        bm, cap_ends=True, segments=30,
        radius1=0.088, radius2=0.082, depth=abs(hub_x_out - hub_x_in), matrix=m_hub
    )
    for g in ret["verts"]:
        for f in g.link_faces:
            f.material_index = 0

    # 3. Five Sculpted Twin-Y Lamborghini Taigete Forged Spokes (10 outer spoke arms!)
    # Each Y-spoke starts from center hub (r = 0.068) -> splits at r = 0.145 -> reaches barrel at r = rim_r - 0.010!
    def _add_spoke_beam(p_a, p_b, w_tan=0.017, thick_x=0.024, mat_idx=1):
        va, vb = Vector(p_a), Vector(p_b)
        d = vb - va
        if d.length < 1e-4:
            return
        # Tangent perpendicular to spoke in YZ plane
        yz = Vector((0.0, d.y, d.z)).normalized()
        tan = Vector((0.0, -yz.z, yz.y))
        x_dir = Vector((s, 0.0, 0.0))
        pts = [
            va - tan * w_tan + x_dir * (thick_x * 0.5),
            vb - tan * (w_tan * 0.78) + x_dir * (thick_x * 0.45),
            vb + tan * (w_tan * 0.78) + x_dir * (thick_x * 0.45),
            va + tan * w_tan + x_dir * (thick_x * 0.5),
            va - tan * (w_tan * 0.85) - x_dir * (thick_x * 0.5),
            vb - tan * (w_tan * 0.65) - x_dir * (thick_x * 0.45),
            vb + tan * (w_tan * 0.65) - x_dir * (thick_x * 0.45),
            va + tan * (w_tan * 0.85) - x_dir * (thick_x * 0.5),
        ]
        vs = [bm.verts.new(p) for p in pts]
        faces_spec = [
            ((vs[0], vs[1], vs[2], vs[3]), mat_idx),  # Bright diamond-cut outer face!
            ((vs[7], vs[6], vs[5], vs[4]), 0),
            ((vs[0], vs[4], vs[5], vs[1]), 0),
            ((vs[2], vs[6], vs[7], vs[3]), 0),
            ((vs[0], vs[3], vs[7], vs[4]), 0),
            ((vs[1], vs[5], vs[6], vs[2]), 0),
        ]
        for fv, mi in faces_spec:
            f = bm.faces.new(fv)
            f.material_index = mi

    x_hub = s * hw * 0.48
    x_mid = s * hw * 0.68
    x_rim = s * hw * 0.88
    r_hub = 0.068
    r_fork = 0.145
    r_rim = rim_r - 0.012
    for k in range(5):
        base_ang = 2 * math.pi * k / 5.0
        p0 = (x_hub, r_hub * math.cos(base_ang), r_hub * math.sin(base_ang))
        p_fk = (x_mid, r_fork * math.cos(base_ang), r_fork * math.sin(base_ang))
        _add_spoke_beam(p0, p_fk, w_tan=0.020, thick_x=0.028, mat_idx=1)
        # Split into twin sharp Lamborghini Y-prongs (±17 degrees)
        for d_deg in (-16.5, +16.5):
            ang_p = base_ang + math.radians(d_deg)
            p_end = (x_rim, r_rim * math.cos(ang_p), r_rim * math.sin(ang_p))
            _add_spoke_beam(p_fk, p_end, w_tan=0.014, thick_x=0.024, mat_idx=1)

    # 4. Five Chrome Lug Bolts around center cap
    for k in range(5):
        ang = 2 * math.pi * (k + 0.5) / 5.0
        ly = 0.058 * math.cos(ang)
        lz = 0.058 * math.sin(ang)
        m_lug = Matrix.Translation((s * hw * 0.54, ly, lz)) @ Matrix.Rotation(math.radians(90), 4, "Y")
        ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.010, radius2=0.010, depth=0.022, matrix=m_lug)
        for g in ret["verts"]:
            for f in g.link_faces:
                f.material_index = 1

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_dark)
    mesh.materials.append(mat_alu)
    return mesh


def _build_brake_rotor(name, is_front, side, col, spin_parent, mats):
    """Builds a cross-drilled carbon-ceramic brake disc (440mm front / 370mm rear) that rotates with the wheel."""
    r_disc = 0.218 if is_front else 0.186
    s = float(side)
    x_pos = -s * 0.032

    bm = bmesh.new()
    m_rot = Matrix.Translation((x_pos, 0, 0)) @ Matrix.Rotation(math.radians(90), 4, "Y")
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=r_disc, radius2=r_disc, depth=0.026, matrix=m_rot)
    # Inner aluminum rotor hat
    m_hat = Matrix.Translation((x_pos + s * 0.018, 0, 0)) @ Matrix.Rotation(math.radians(90), 4, "Y")
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.105, radius2=0.095, depth=0.042, matrix=m_hat)

    # Visual cross-drilled ventilation dimples (dark pins slightly proud on outer face so they read sharply!)
    bm_holes = bmesh.new()
    for ring_idx, r_h in enumerate([r_disc * 0.62, r_disc * 0.74, r_disc * 0.86]):
        for k in range(18):
            ang = 2 * math.pi * (k + ring_idx * 0.28) / 18.0
            hy = r_h * math.cos(ang)
            hz = r_h * math.sin(ang)
            mh = Matrix.Translation((x_pos + s * 0.014, hy, hz)) @ Matrix.Rotation(math.radians(90), 4, "Y")
            bmesh.ops.create_cone(bm_holes, cap_ends=True, segments=8, radius1=0.0045, radius2=0.0045, depth=0.004, matrix=mh)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mats["brake_disc"])
    _smooth(obj)
    _link(obj, col, spin_parent)

    mesh_h = bpy.data.meshes.new(name + "_Drills_Mesh")
    bm_holes.to_mesh(mesh_h)
    bm_holes.free()
    obj_h = bpy.data.objects.new(name + "_Drills", mesh_h)
    obj_h.data.materials.append(mats["satin_black"])
    _link(obj_h, col, spin_parent)
    return obj


def _build_brake_caliper(name, is_front, side, col, steer_parent, mats):
    """
    Builds a massive sculpted Giallo yellow 10-piston (front) / 6-piston (rear)
    Lamborghini brake caliper mounted on the steering knuckle (does NOT spin with wheel!).
    """
    r_disc = 0.218 if is_front else 0.186
    s = float(side)
    # Front caliper sits on rear side (-Y) of disc; Rear caliper sits on front side (+Y) of disc!
    y_dir = -1.0 if is_front else +1.0
    ang_center = math.pi if y_dir < 0 else 0.0
    arc_span = math.radians(66 if is_front else 52)

    bm = bmesh.new()
    segs = 10
    r_in = r_disc - 0.058
    r_out = r_disc + 0.030
    x_in = -s * 0.072
    x_out = +s * 0.036

    prev = None
    for i in range(segs + 1):
        t = -0.5 + i / float(segs)
        ang = ang_center + t * arc_span
        ca, sa = math.cos(ang), math.sin(ang)
        ring = [
            bm.verts.new((x_in,  r_in * ca,  r_in * sa)),
            bm.verts.new((x_out, r_in * ca,  r_in * sa)),
            bm.verts.new((x_out, r_out * ca, r_out * sa)),
            bm.verts.new((x_in,  r_out * ca, r_out * sa)),
        ]
        if prev:
            for k in range(4):
                kn = (k + 1) % 4
                bm.faces.new((prev[k], ring[k], ring[kn], prev[kn]))
        prev = ring
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mats["caliper"])
    mod = obj.modifiers.new("Subsurf", "SUBSURF")
    mod.levels = 1
    mod.render_levels = 1
    _smooth(obj)
    return _link(obj, col, steer_parent)


def _build_center_cap(name, width, side, col, spin_parent, mats):
    """Builds the Lamborghini gold/black bull center cap at the rim hub."""
    s = float(side)
    x_cap = s * (width * 0.46 * 0.56)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    segs = 24
    r_cap = 0.036
    verts = []
    for i in range(segs):
        ang = 2 * math.pi * i / segs
        verts.append(bm.verts.new((x_cap, r_cap * math.cos(ang), r_cap * math.sin(ang))))
    f = bm.faces.new(verts if s > 0 else verts[::-1])
    for loop in f.loops:
        co = loop.vert.co
        # Orient crest upright when wheel rotation = 0
        u = 0.5 + (s * co.y) / (2.0 * r_cap)
        v = 0.5 + co.z / (2.0 * r_cap)
        loop[uv_layer].uv = (u, v)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mats["shield"])
    return _link(obj, col, spin_parent)


def _build_articulated_suspension(corner, spec, col_susp, chassis_parent, hub_ctrl, steer_ctrl, mats):
    """
    Constructs physically articulated visible suspension behind each wheel:
      - Aluminum Steering Knuckle / Upright (attached to steer_ctrl or hub_ctrl)
      - Forged Aluminum Upper & Lower Wishbone Control Arms (pivoting from chassis to wheel hub via DAMPED_TRACK!)
      - Coilover Shock Absorber + Helical Giallo Yellow Coil Spring (stretching & compressing between shock tower & lower arm!)
      - CV Half-Shaft / Driveshaft connecting subframe diff to wheel center!
    """
    s = float(spec["side"])
    wx, wy, wz = spec["x"], spec["y"], spec["z"]
    knuckle_parent = steer_ctrl if steer_ctrl is not None else hub_ctrl

    # 1. Steering Knuckle / Upright Hub (on wheel side)
    bm_k = bmesh.new()
    m_k = Matrix.Translation((-s * 0.10, 0.0, 0.01)) @ Matrix.Diagonal((0.065, 0.13, 0.25, 1.0))
    bmesh.ops.create_cube(bm_k, size=1.0, matrix=m_k)
    mk = bpy.data.meshes.new(f"Susp_Knuckle_{corner}_Mesh")
    bm_k.to_mesh(mk)
    bm_k.free()
    ok = bpy.data.objects.new(f"Susp_Knuckle_{corner}", mk)
    ok.data.materials.append(mats["aluminum"])
    _smooth(ok)
    _link(ok, col_susp, knuckle_parent)

    # Target Empties on Wheel Hub for dynamic tracking
    tgt_lower = bpy.data.objects.new(f"Susp_TgtLower_{corner}", None)
    tgt_lower.location = (-s * 0.12, 0.0, -0.10)
    tgt_lower.empty_display_size = 0.03
    _link(tgt_lower, col_susp, hub_ctrl)

    tgt_upper = bpy.data.objects.new(f"Susp_TgtUpper_{corner}", None)
    tgt_upper.location = (-s * 0.13, 0.0, +0.13)
    tgt_upper.empty_display_size = 0.03
    _link(tgt_upper, col_susp, hub_ctrl)

    tgt_axle = bpy.data.objects.new(f"Susp_TgtAxle_{corner}", None)
    tgt_axle.location = (-s * 0.12, 0.0, 0.0)
    tgt_axle.empty_display_size = 0.03
    _link(tgt_axle, col_susp, hub_ctrl)

    # Helper: create a control arm / link oriented along local +Z of length L from chassis anchor, constrained to track target!
    def _make_articulated_link(name, anchor_chassis, target_empty, radius_a, length_nom, mat, is_wishbone=False):
        bm = bmesh.new()
        if is_wishbone:
            # True triangular A-arm wishbone!
            p_f = Vector((0.0, +0.14, 0.0))
            p_r = Vector((0.0, -0.14, 0.0))
            p_tip = Vector((0.0, 0.0, length_nom))
            for pa, pb in [(p_f, p_tip), (p_r, p_tip), (p_f, p_r)]:
                d = pb - pa
                mid = (pa + pb) * 0.5
                q = d.normalized().to_track_quat("Z", "X").to_matrix().to_4x4()
                bmesh.ops.create_cone(
                    bm, cap_ends=True, segments=10, radius1=radius_a, radius2=radius_a * 0.85,
                    depth=d.length, matrix=Matrix.Translation(mid) @ q
                )
        else:
            bmesh.ops.create_cone(
                bm, cap_ends=True, segments=14, radius1=radius_a, radius2=radius_a,
                depth=length_nom, matrix=Matrix.Translation((0.0, 0.0, length_nom * 0.5))
            )
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mesh = bpy.data.meshes.new(name + "_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        obj.location = anchor_chassis
        obj.data.materials.append(mat)
        _smooth(obj)
        _link(obj, col_susp, chassis_parent)

        con = obj.constraints.new("DAMPED_TRACK")
        con.target = target_empty
        con.track_axis = "TRACK_Z"
        return obj

    arm_span = abs(wx) - 0.12 - 0.42
    # Lower Wishbone A-Arm
    _make_articulated_link(
        f"Susp_LowerWishbone_{corner}",
        (s * 0.42, wy, wz - 0.11), tgt_lower, 0.017, arm_span, mats["aluminum"], is_wishbone=True
    )
    # Upper Wishbone A-Arm
    _make_articulated_link(
        f"Susp_UpperWishbone_{corner}",
        (s * 0.44, wy, wz + 0.14), tgt_upper, 0.014, arm_span - 0.02, mats["aluminum"], is_wishbone=True
    )
    # CV Driveshaft (AWD Lamborghini Urus — all 4 wheels driven!)
    _make_articulated_link(
        f"Susp_Driveshaft_{corner}",
        (s * 0.36, wy, wz), tgt_axle, 0.019, arm_span + 0.06, mats["satin_black"], is_wishbone=False
    )

    # 2. Coilover Shock Absorber + Helical Giallo Yellow Spring (STRETCH_TO between upper tower & lower hub!)
    shock_top = Vector((s * 0.56, wy, wz + 0.36))
    shock_bot_nom = Vector((wx - s * 0.12, wy, wz - 0.06))
    shock_len = (shock_bot_nom - shock_top).length

    # Damper cylinder + helical yellow coil spring mesh aligned along local +Y (STRETCH_TO default axis!)
    bm_sp = bmesh.new()
    # Central damper tube along +Y from 0 to shock_len
    m_cyl = Matrix.Translation((0.0, shock_len * 0.5, 0.0)) @ Matrix.Rotation(math.radians(-90), 4, "X")
    bmesh.ops.create_cone(bm_sp, cap_ends=True, segments=14, radius1=0.022, radius2=0.020, depth=shock_len, matrix=m_cyl)
    m_shk = bpy.data.meshes.new(f"Susp_ShockBody_{corner}_Mesh")
    bm_sp.to_mesh(m_shk)
    bm_sp.free()
    o_shk = bpy.data.objects.new(f"Susp_ShockAbsorber_{corner}", m_shk)
    o_shk.location = shock_top
    o_shk.data.materials.append(mats["satin_black"])
    _smooth(o_shk)
    _link(o_shk, col_susp, chassis_parent)
    con_s = o_shk.constraints.new("STRETCH_TO")
    con_s.target = tgt_lower
    con_s.rest_length = shock_len
    con_s.volume = "NO_VOLUME"

    # Helical Giallo Yellow Coil Spring (8 turns around shock body, stretches/compresses live!)
    bm_hlx = bmesh.new()
    n_turns = 7.5
    steps = 110
    r_coil = 0.044
    r_wire = 0.0085
    y0, y1 = shock_len * 0.14, shock_len * 0.84
    prev_ring = None
    segs_w = 8
    for i in range(steps + 1):
        t = i / float(steps)
        ang = 2 * math.pi * n_turns * t
        py = y0 + (y1 - y0) * t
        px = r_coil * math.cos(ang)
        pz = r_coil * math.sin(ang)
        center = Vector((px, py, pz))
        # Local tangent & normal
        rad_v = Vector((math.cos(ang), 0.0, math.sin(ang)))
        y_v = Vector((0.0, 1.0, 0.0))
        ring = []
        for j in range(segs_w):
            b = 2 * math.pi * j / segs_w
            pt = center + (rad_v * math.cos(b) + y_v * math.sin(b)) * r_wire
            ring.append(bm_hlx.verts.new(pt))
        if prev_ring:
            for j in range(segs_w):
                jn = (j + 1) % segs_w
                bm_hlx.faces.new((prev_ring[j], ring[j], ring[jn], prev_ring[jn]))
        prev_ring = ring
    bmesh.ops.recalc_face_normals(bm_hlx, faces=bm_hlx.faces)
    m_hlx = bpy.data.meshes.new(f"Susp_CoilSpring_{corner}_Mesh")
    bm_hlx.to_mesh(m_hlx)
    bm_hlx.free()
    o_hlx = bpy.data.objects.new(f"Susp_CoilSpring_{corner}", m_hlx)
    o_hlx.location = shock_top
    o_hlx.data.materials.append(mats["coil_spring"])
    _smooth(o_hlx)
    _link(o_hlx, col_susp, chassis_parent)
    con_h = o_hlx.constraints.new("STRETCH_TO")
    con_h.target = tgt_lower
    con_h.rest_length = shock_len
    con_h.volume = "NO_VOLUME"


def build_wheels_and_suspension(col_wheels, col_susp, col_rig, master_ctrl, chassis_ctrl, mats):
    """
    Constructs the 4 independent wheel & suspension rig hierarchies:
      master_ctrl -> WH_HUB_<c> -> [STEER_PIVOT_<c> (front)] -> SPIN_HUB_<c> -> Tire + Rim + Rotor + Cap
    Returns a dict of rig controllers per corner for physics animation.
    """
    wheel_rig = {}

    for corner, spec in WHEEL_SPECS.items():
        # 1. Wheel Hub Controller (handles vertical suspension travel Z relative to master_ctrl)
        hub_ctrl = bpy.data.objects.new(f"CTRL_WheelHub_{corner}", None)
        hub_ctrl.empty_display_type = "PLAIN_AXES"
        hub_ctrl.empty_display_size = 0.25
        hub_ctrl.location = (spec["x"], spec["y"], spec["z"])
        _link(hub_ctrl, col_rig, master_ctrl)

        # 2. Front Steering Pivot (rotates around Z for Ackermann steering)
        steer_ctrl = None
        if spec["is_front"]:
            steer_ctrl = bpy.data.objects.new(f"CTRL_SteerPivot_{corner}", None)
            steer_ctrl.empty_display_type = "SINGLE_ARROW"
            steer_ctrl.empty_display_size = 0.30
            steer_ctrl.location = (0.0, 0.0, 0.0)
            _link(steer_ctrl, col_rig, hub_ctrl)
            spin_parent = steer_ctrl
        else:
            spin_parent = hub_ctrl

        # 3. Wheel Spin Controller (rotates around local X based on exact travelled arc length!)
        spin_ctrl = bpy.data.objects.new(f"CTRL_WheelSpin_{corner}", None)
        spin_ctrl.empty_display_type = "CIRCLE"
        spin_ctrl.empty_display_size = 0.32
        spin_ctrl.location = (0.0, 0.0, 0.0)
        _link(spin_ctrl, col_rig, spin_parent)

        # 4. Tire Mesh (3D tread + UV Pirelli sidewall)
        tire_mesh = _build_tire_mesh(
            f"Wheel_Tire_{corner}", spec["radius"], spec["width"], RIM_RADIUS,
            mats["tire"], mats["tire_sidewall"]
        )
        tire_obj = bpy.data.objects.new(f"Wheel_Tire_{corner}", tire_mesh)
        _smooth(tire_obj)
        _link(tire_obj, col_wheels, spin_ctrl)

        # 5. 23" Forged Twin-Y Alloy Rim
        rim_mesh = _build_forged_rim_mesh(
            f"Wheel_Rim_{corner}", RIM_RADIUS, spec["width"], spec["side"],
            mats["rim_dark"], mats["aluminum"]
        )
        rim_obj = bpy.data.objects.new(f"Wheel_Rim_{corner}", rim_mesh)
        _smooth(rim_obj)
        _link(rim_obj, col_wheels, spin_ctrl)

        # 6. Lamborghini Shield Center Cap
        _build_center_cap(f"Wheel_CenterCap_{corner}", spec["width"], spec["side"], col_wheels, spin_ctrl, mats)

        # 7. Cross-Drilled Carbon-Ceramic Brake Rotor (spins with wheel)
        _build_brake_rotor(f"Brake_Rotor_{corner}", spec["is_front"], spec["side"], col_susp, spin_ctrl, mats)

        # 8. Massive Giallo Yellow Brake Caliper (mounted to steering knuckle — does NOT spin!)
        _build_brake_caliper(f"Brake_Caliper_{corner}", spec["is_front"], spec["side"], col_susp, spin_parent, mats)

        # 9. Articulated Suspension (Wishbones, Coilover Shock & Yellow Spring, Driveshaft, Knuckle)
        _build_articulated_suspension(corner, spec, col_susp, chassis_ctrl, hub_ctrl, steer_ctrl, mats)

        wheel_rig[corner] = {
            "hub": hub_ctrl,
            "steer": steer_ctrl,
            "spin": spin_ctrl,
            "spec": spec,
        }

    return wheel_rig
