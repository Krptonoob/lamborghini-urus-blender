"""
Luxury Lamborghini Urus interior builder.
Constructs two-tone Nero Ade / Giallo Taurus leather cabin:
  - Dashboard with hexagonal air vents & Alcantara binnacle
  - Emissive hexagonal digital instrument cluster
  - Tamburo center console with dual LIS touchscreens & red flip-up start cover
  - Animated flat-bottom sport steering wheel with Lamborghini bull crest & paddle shifters
  - 4 bolstered Lamborghini sport seats with contrast trim & seat belts
  - Aluminum sport pedals, door cards, carpets, headliner, and rearview mirror
"""

import math
import bpy
import bmesh
from mathutils import Matrix, Vector


def _link(obj, col, parent):
    col.objects.link(obj)
    obj.parent = parent
    return obj


def _smooth(obj):
    for p in obj.data.polygons:
        p.use_smooth = True


def _subsurf(obj, levels=1):
    mod = obj.modifiers.new("Subsurf", "SUBSURF")
    mod.levels = levels
    mod.render_levels = levels
    return mod


def _make_box(name, loc, scale, rot_euler=(0, 0, 0), mat=None, col=None, parent=None, subsurf=0):
    bm = bmesh.new()
    m = (
        Matrix.Translation(loc)
        @ Matrix.Rotation(rot_euler[2], 4, "Z")
        @ Matrix.Rotation(rot_euler[1], 4, "Y")
        @ Matrix.Rotation(rot_euler[0], 4, "X")
        @ Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
    )
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    if mat:
        obj.data.materials.append(mat)
    if subsurf > 0:
        _subsurf(obj, levels=subsurf)
        _smooth(obj)
    return _link(obj, col, parent)


def _make_uv_screen(name, corners, mat, col, parent):
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    vs = [bm.verts.new(p) for p in corners]
    f = bm.faces.new(vs)
    for loop, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        loop[uv_layer].uv = uv
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    return _link(obj, col, parent)


def _build_sport_seat(name, cx, cy, cz, col, parent, mats, is_rear=False):
    """Builds a sculpted bolstered Lamborghini sport seat with Giallo contrast bolster & headrest."""
    bm_blk = bmesh.new()
    bm_yel = bmesh.new()

    scale_w = 0.92 if is_rear else 1.0
    # Seat base cushion
    bmesh.ops.create_cube(
        bm_blk, size=1.0,
        matrix=Matrix.Translation((cx, cy + 0.08, cz + 0.07)) @ Matrix.Diagonal((0.46 * scale_w, 0.50, 0.13, 1.0))
    )
    # Thigh side bolsters
    for s in (-1, 1):
        bmesh.ops.create_cube(
            bm_blk, size=1.0,
            matrix=Matrix.Translation((cx + s * 0.22 * scale_w, cy + 0.09, cz + 0.12))
            @ Matrix.Rotation(math.radians(-s * 16), 4, "Y")
            @ Matrix.Diagonal((0.10, 0.48, 0.15, 1.0))
        )
    # Reclined backrest shell
    recline = math.radians(17 if not is_rear else 20)
    bmesh.ops.create_cube(
        bm_blk, size=1.0,
        matrix=Matrix.Translation((cx, cy - 0.19, cz + 0.44))
        @ Matrix.Rotation(recline, 4, "X")
        @ Matrix.Diagonal((0.44 * scale_w, 0.13, 0.64, 1.0))
    )
    # Lateral torso bolsters
    for s in (-1, 1):
        bmesh.ops.create_cube(
            bm_blk, size=1.0,
            matrix=Matrix.Translation((cx + s * 0.22 * scale_w, cy - 0.14, cz + 0.44))
            @ Matrix.Rotation(recline, 4, "X")
            @ Matrix.Rotation(math.radians(-s * 22), 4, "Z")
            @ Matrix.Diagonal((0.11, 0.18, 0.60, 1.0))
        )
    # Sculpted integrated Lamborghini sport headrest
    bmesh.ops.create_cube(
        bm_blk, size=1.0,
        matrix=Matrix.Translation((cx, cy - 0.29, cz + 0.84))
        @ Matrix.Rotation(math.radians(8), 4, "X")
        @ Matrix.Diagonal((0.24 * scale_w, 0.11, 0.23, 1.0))
    )

    # Giallo Taurus contrast leather center strip & shoulder Y-insert
    bmesh.ops.create_cube(
        bm_yel, size=1.0,
        matrix=Matrix.Translation((cx, cy + 0.08, cz + 0.132)) @ Matrix.Diagonal((0.24 * scale_w, 0.42, 0.025, 1.0))
    )
    bmesh.ops.create_cube(
        bm_yel, size=1.0,
        matrix=Matrix.Translation((cx, cy - 0.13, cz + 0.46))
        @ Matrix.Rotation(recline, 4, "X")
        @ Matrix.Diagonal((0.22 * scale_w, 0.03, 0.50, 1.0))
    )
    bmesh.ops.create_cube(
        bm_yel, size=1.0,
        matrix=Matrix.Translation((cx, cy - 0.235, cz + 0.82))
        @ Matrix.Rotation(math.radians(8), 4, "X")
        @ Matrix.Diagonal((0.14 * scale_w, 0.025, 0.12, 1.0))
    )

    bmesh.ops.recalc_face_normals(bm_blk, faces=bm_blk.faces)
    m1 = bpy.data.meshes.new(name + "_Nero_Mesh")
    bm_blk.to_mesh(m1)
    bm_blk.free()
    o1 = bpy.data.objects.new(name + "_Leather", m1)
    o1.data.materials.append(mats["leather_black"])
    _subsurf(o1, levels=2)
    _smooth(o1)
    _link(o1, col, parent)

    bmesh.ops.recalc_face_normals(bm_yel, faces=bm_yel.faces)
    m2 = bpy.data.meshes.new(name + "_Giallo_Mesh")
    bm_yel.to_mesh(m2)
    bm_yel.free()
    o2 = bpy.data.objects.new(name + "_GialloAccent", m2)
    o2.data.materials.append(mats["leather_yellow"])
    _subsurf(o2, levels=1)
    _smooth(o2)
    _link(o2, col, parent)


def _build_steering_wheel(col, parent, mats):
    """
    Constructs a separate rotatable Lamborghini flat-bottom steering wheel assembly
    centered on its steering column axis so it turns synchronously with front wheels!
    Returns the steering wheel pivot Empty.
    """
    pivot = bpy.data.objects.new("Interior_SteeringWheel_Pivot", None)
    pivot.empty_display_type = "ARROWS"
    pivot.empty_display_size = 0.10
    # LHD driver position: X = -0.38, Y = +0.29, Z = 1.045, tilted 20 deg toward driver
    pivot.location = (-0.38, 0.29, 1.045)
    pivot.rotation_euler = (math.radians(-20), 0.0, 0.0)
    _link(pivot, col, parent)

    # Steering wheel rim (torus flattened at bottom = flat-bottom Lamborghini sport wheel!)
    bm = bmesh.new()
    segs_maj = 40
    segs_min = 12
    R = 0.175
    r = 0.018
    rings = []
    for i in range(segs_maj):
        ang = 2 * math.pi * i / segs_maj
        cx = R * math.cos(ang)
        cz = R * math.sin(ang)
        # Flatten bottom arc for motorsport flat-bottom profile
        if cz < -0.145:
            cz = -0.145
        radial = Vector((cx, 0.0, cz)).normalized()
        y_ax = Vector((0.0, 1.0, 0.0))
        ring = []
        for j in range(segs_min):
            b = 2 * math.pi * j / segs_min
            pt = Vector((cx, 0.0, cz)) + (radial * math.cos(b) + y_ax * math.sin(b)) * r
            ring.append(bm.verts.new(pt))
        rings.append(ring)
    for i in range(segs_maj):
        inext = (i + 1) % segs_maj
        for j in range(segs_min):
            jnext = (j + 1) % segs_min
            bm.faces.new((rings[i][j], rings[inext][j], rings[inext][jnext], rings[i][jnext]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m_rim = bpy.data.meshes.new("SteeringWheel_Rim_Mesh")
    bm.to_mesh(m_rim)
    bm.free()
    o_rim = bpy.data.objects.new("Interior_SteeringWheel_Rim", m_rim)
    o_rim.data.materials.append(mats["leather_black"])
    _smooth(o_rim)
    _link(o_rim, col, pivot)

    # Yellow 12-o'clock top centering marker
    _make_box("Interior_SteeringWheel_12Marker", (0.0, 0.0, 0.175), (0.024, 0.042, 0.040),
              mat=mats["leather_yellow"], col=col, parent=pivot, subsurf=1)
    # Center airbag hub (hexagonal Lamborghini boss)
    _make_box("Interior_SteeringWheel_Hub", (0.0, 0.01, -0.01), (0.125, 0.055, 0.115),
              mat=mats["leather_black"], col=col, parent=pivot, subsurf=2)
    # 3 brushed aluminum spokes
    _make_box("Interior_SteeringWheel_SpokeL", (-0.10, 0.01, -0.01), (0.14, 0.025, 0.032),
              mat=mats["aluminum"], col=col, parent=pivot, subsurf=1)
    _make_box("Interior_SteeringWheel_SpokeR", (0.10, 0.01, -0.01), (0.14, 0.025, 0.032),
              mat=mats["aluminum"], col=col, parent=pivot, subsurf=1)
    _make_box("Interior_SteeringWheel_SpokeB", (0.0, 0.01, -0.095), (0.042, 0.025, 0.11),
              mat=mats["aluminum"], col=col, parent=pivot, subsurf=1)
    # Center Lamborghini shield emblem facing driver (-Y)
    _make_uv_screen(
        "Interior_SteeringWheel_Badge",
        [(-0.022, -0.020, -0.034), (0.022, -0.020, -0.034),
         (0.022, -0.020,  0.016), (-0.022, -0.020, 0.016)],
        mats["shield"], col, pivot
    )
    # Fixed aluminum paddle shifters behind wheel (attached to steering column)
    for side_lbl, sx in [("L", -0.135), ("R", 0.135)]:
        _make_box(
            f"Interior_PaddleShifter_{side_lbl}",
            (-0.38 + sx, 0.36, 1.07), (0.038, 0.014, 0.145),
            rot_euler=(math.radians(-18), 0.0, math.radians(-10 if sx < 0 else 10)),
            mat=mats["aluminum"], col=col, parent=parent, subsurf=1
        )
    # Steering column housing
    _make_box("Interior_SteeringColumn", (-0.38, 0.45, 1.01), (0.12, 0.32, 0.12),
              rot_euler=(math.radians(-20), 0.0, 0.0), mat=mats["satin_black"], col=col, parent=parent, subsurf=1)

    return pivot


def build_urus_interior(col_int, chassis_parent, mats):
    """Builds the complete luxury Lamborghini Urus cabin and returns the steering wheel pivot."""
    # 1. Cabin Tub Floor, Rear Bulkhead, & Dark Alcantara Headliner (prevents seeing outside through gaps)
    _make_box("Interior_FloorCarpet", (0.0, -0.45, 0.34), (1.54, 2.30, 0.06),
              mat=mats["alcantara"], col=col_int, parent=chassis_parent)
    _make_box("Interior_FirewallBulkhead", (0.0, 0.85, 0.72), (1.58, 0.08, 0.72),
              mat=mats["satin_black"], col=col_int, parent=chassis_parent)
    _make_box("Interior_CargoShelf", (0.0, -1.78, 0.94), (1.42, 0.78, 0.06),
              mat=mats["alcantara"], col=col_int, parent=chassis_parent)
    _make_box("Interior_Headliner", (0.0, -0.78, 1.54), (1.22, 1.65, 0.04),
              mat=mats["alcantara"], col=col_int, parent=chassis_parent)

    # 2. Sculpted Two-Tone Leather Dashboard & Upper Alcantara Binnacle
    _make_box("Interior_Dash_Main", (0.0, 0.64, 0.94), (1.58, 0.48, 0.24),
              mat=mats["leather_black"], col=col_int, parent=chassis_parent, subsurf=2)
    _make_box("Interior_Dash_GialloTrim", (0.0, 0.56, 0.99), (1.54, 0.14, 0.045),
              mat=mats["leather_yellow"], col=col_int, parent=chassis_parent, subsurf=1)
    _make_box("Interior_Dash_InstrumentHood", (-0.38, 0.57, 1.155), (0.48, 0.26, 0.09),
              mat=mats["alcantara"], col=col_int, parent=chassis_parent, subsurf=2)

    # 4 Iconic Hexagonal Lamborghini Air Vents across dashboard
    for vx, vy, vz in [(-0.68, 0.44, 0.98), (-0.11, 0.44, 1.03), (0.11, 0.44, 1.03), (0.68, 0.44, 0.98)]:
        bm_v = bmesh.new()
        m_v = Matrix.Translation((vx, vy, vz)) @ Matrix.Rotation(math.radians(90), 4, "X")
        bmesh.ops.create_cone(bm_v, cap_ends=True, segments=6, radius1=0.055, radius2=0.055, depth=0.04, matrix=m_v)
        mv = bpy.data.meshes.new("Dash_HexVent_Mesh")
        bm_v.to_mesh(mv)
        bm_v.free()
        ov = bpy.data.objects.new(f"Interior_HexVent_{vx:+.2f}", mv)
        ov.data.materials.append(mats["aluminum"])
        _link(ov, col_int, chassis_parent)

    # 3. Emissive Hexagonal Digital Instrument Cluster (faces driver -Y, 100% unobstructed!)
    _make_uv_screen(
        "Interior_DigitalCluster_Screen",
        [(-0.56, 0.480, 0.990), (-0.20, 0.480, 0.990),
         (-0.20, 0.515, 1.118), (-0.56, 0.515, 1.118)],
        mats["screen_cluster"], col_int, chassis_parent
    )

    # 4. Iconic Tamburo Center Console + Dual LIS Infotainment Touchscreens + Red Start Flap
    _make_box("Interior_CenterConsole_Bridge", (0.0, -0.04, 0.64), (0.34, 1.14, 0.32),
              mat=mats["leather_black"], col=col_int, parent=chassis_parent, subsurf=2)
    _make_box("Interior_CenterConsole_CarbonTrim", (0.0, 0.08, 0.805), (0.28, 0.58, 0.022),
              mat=mats["carbon"], col=col_int, parent=chassis_parent, subsurf=1)
    # Upper LIS Navigation Touchscreen (proud of dash bezel)
    _make_uv_screen(
        "Interior_Infotainment_Upper",
        [(-0.130, 0.405, 0.905), (0.130, 0.405, 0.905),
         ( 0.130, 0.430, 1.020), (-0.130, 0.430, 1.020)],
        mats["screen_info_top"], col_int, chassis_parent
    )
    # Lower LIS Climate Touchscreen (cleanly above Tamburo console)
    _make_uv_screen(
        "Interior_Infotainment_Lower",
        [(-0.120, 0.320, 0.815), (0.120, 0.320, 0.815),
         ( 0.120, 0.398, 0.895), (-0.120, 0.398, 0.895)],
        mats["screen_info_bot"], col_int, chassis_parent
    )
    # Iconic Red Flip-Up Jet Fighter Start/Stop Cover + ANIMA Selector Levers
    _make_box("Interior_StartButton_RedFlap", (0.0, 0.15, 0.828), (0.042, 0.056, 0.022),
              mat=mats["red_accent"], col=col_int, parent=chassis_parent, subsurf=1)
    _make_box("Interior_ANIMA_LeverL", (-0.095, 0.13, 0.835), (0.032, 0.085, 0.036),
              mat=mats["aluminum"], col=col_int, parent=chassis_parent, subsurf=1)
    _make_box("Interior_ANIMA_LeverR", (0.095, 0.13, 0.835), (0.032, 0.085, 0.036),
              mat=mats["aluminum"], col=col_int, parent=chassis_parent, subsurf=1)
    # Leather center armrest
    _make_box("Interior_CenterArmrest", (0.0, -0.34, 0.830), (0.28, 0.44, 0.075),
              mat=mats["leather_black"], col=col_int, parent=chassis_parent, subsurf=2)

    # Subtle Warm Luxury Cabin Ambient Dome Light (illuminates Nero/Giallo leather & steering wheel!)
    ld_cab = bpy.data.lights.new("Light_Cabin_AmbientDome", type="AREA")
    ld_cab.shape = "RECTANGLE"
    ld_cab.size = 0.65
    ld_cab.size_y = 0.90
    ld_cab.energy = 32.0
    ld_cab.color = (1.0, 0.93, 0.82)
    lo_cab = bpy.data.objects.new("Light_Cabin_AmbientDome", ld_cab)
    lo_cab.location = (0.0, 0.02, 1.46)
    lo_cab.visible_camera = False
    lo_cab.visible_glossy = False
    lo_cab.visible_transmission = False
    _link(lo_cab, col_int, chassis_parent)

    # 5. Four Luxury Sport Seats (Driver FL, Passenger FR, Rear RL, Rear RR)
    _build_sport_seat("Interior_Seat_Driver",    -0.41, -0.26, 0.44, col_int, chassis_parent, mats, is_rear=False)
    _build_sport_seat("Interior_Seat_Passenger", +0.41, -0.26, 0.44, col_int, chassis_parent, mats, is_rear=False)
    _build_sport_seat("Interior_Seat_RearL",     -0.40, -1.12, 0.48, col_int, chassis_parent, mats, is_rear=True)
    _build_sport_seat("Interior_Seat_RearR",     +0.40, -1.12, 0.48, col_int, chassis_parent, mats, is_rear=True)

    # Seat belts (diagonal Giallo Taurus motorsport belts!)
    for lbl, sx, sy in [("FL", -0.66, -0.28), ("FR", 0.66, -0.28), ("RL", -0.64, -1.14), ("RR", 0.64, -1.14)]:
        _make_box(
            f"Interior_SeatBelt_{lbl}",
            (sx * 0.72, sy - 0.12, 0.92), (0.042, 0.012, 0.68),
            rot_euler=(math.radians(18), math.radians(-24 if sx < 0 else 24), 0.0),
            mat=mats["leather_yellow"], col=col_int, parent=chassis_parent
        )

    # 6. Brushed Aluminum Sport Pedals (Driver Footwell)
    _make_box("Interior_Pedal_Accelerator", (-0.26, 0.66, 0.48), (0.055, 0.018, 0.16),
              rot_euler=(math.radians(-30), 0, 0), mat=mats["aluminum"], col=col_int, parent=chassis_parent)
    _make_box("Interior_Pedal_Brake", (-0.40, 0.64, 0.50), (0.095, 0.018, 0.085),
              rot_euler=(math.radians(-25), 0, 0), mat=mats["aluminum"], col=col_int, parent=chassis_parent)
    _make_box("Interior_Pedal_Footrest", (-0.58, 0.67, 0.48), (0.075, 0.018, 0.19),
              rot_euler=(math.radians(-35), 0, 0), mat=mats["aluminum"], col=col_int, parent=chassis_parent)

    # 7. Interior Door Cards + Rearview Mirror
    for s_lbl, sx in [("L", -0.82), ("R", 0.82)]:
        _make_box(f"Interior_DoorCard_{s_lbl}", (sx, -0.22, 0.72), (0.08, 1.95, 0.56),
                  mat=mats["leather_black"], col=col_int, parent=chassis_parent, subsurf=1)
        _make_box(f"Interior_DoorTrim_{s_lbl}", (sx * 0.96, -0.22, 0.86), (0.04, 1.85, 0.055),
                  mat=mats["carbon"], col=col_int, parent=chassis_parent)
    _make_box("Interior_RearviewMirror", (0.0, 0.24, 1.46), (0.24, 0.035, 0.062),
              mat=mats["gloss_black"], col=col_int, parent=chassis_parent, subsurf=1)

    # 8. Rotatable Steering Wheel Assembly
    sw_pivot = _build_steering_wheel(col_int, chassis_parent, mats)
    return sw_pivot
