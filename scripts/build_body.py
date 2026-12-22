"""
Precision automotive-surfacing builder for the Lamborghini Urus exterior (Polished QC Pass).
Constructs clean, multi-panel quad topology with:
  - Authentic Lamborghini Urus proportions & sleek wedge shark-nose
  - Wide OPEN hexagonal lower front intake mouth revealing full 3D honeycomb grille,
    protruding body-colored floating Y-blades, and protruding carbon-fiber front splitter
  - Swept-back angular headlights cleanly exposed on the front fender/nose corners
    with blazing white horizontal Y-shaped LED DRLs and dual dark projectors
  - Flush sculpted hood with twin power domes & surface-conforming carbon vents
  - Cleanly trimmed carbon-fiber hexagonal wheel-arch flares + dark wheelhouse liners
  - Full-width gloss-black rear taillight bridge, unmistakable crimson horizontal Y-LEDs,
    intense brake bars, properly oriented LAMBORGHINI script, wide carbon diffuser
    wrapping the quad 105mm chrome exhausts, and twin carbon rear spoilers
"""

import math
import bpy
import bmesh
from mathutils import Vector, Matrix

from urus_specs import (
    Y_FRONT_AXLE,
    Y_REAR_AXLE,
    ARCH_RADIUS_F,
    ARCH_RADIUS_R,
    ARCH_TOP_Z_F,
    ARCH_TOP_Z_R,
)


def _link_obj(obj, col, parent=None):
    col.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def _set_smooth(obj):
    for poly in obj.data.polygons:
        poly.use_smooth = True


def _add_subsurf(obj, levels=2):
    mod = obj.modifiers.new(name="Subsurf", type="SUBSURF")
    mod.levels = levels
    mod.render_levels = levels
    mod.boundary_smooth = "PRESERVE_CORNERS"
    return mod


def _add_mirror_x(obj, merge_dist=0.002):
    mod = obj.modifiers.new(name="MirrorX", type="MIRROR")
    mod.use_axis = (True, False, False)
    mod.use_clip = True
    mod.merge_threshold = merge_dist
    return mod


def _interp_curve(y, pts):
    if y <= pts[0][0]:
        return pts[0][1]
    if y >= pts[-1][0]:
        return pts[-1][1]
    for i in range(len(pts) - 1):
        y0, v0 = pts[i]
        y1, v1 = pts[i + 1]
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            s = t * t * (3.0 - 2.0 * t)
            return v0 + (v1 - v0) * s
    return pts[-1][1]


def urus_arch_z(y):
    df = abs(y - Y_FRONT_AXLE)
    if df < ARCH_RADIUS_F:
        flat_half = 0.195
        if df <= flat_half:
            return ARCH_TOP_Z_F
        t = (df - flat_half) / (ARCH_RADIUS_F - flat_half)
        return max(0.210, ARCH_TOP_Z_F - (ARCH_TOP_Z_F - 0.210) * (t ** 1.25))

    dr = abs(y - Y_REAR_AXLE)
    if dr < ARCH_RADIUS_R:
        flat_half = 0.205
        if dr <= flat_half:
            return ARCH_TOP_Z_R
        t = (dr - flat_half) / (ARCH_RADIUS_R - flat_half)
        return max(0.220, ARCH_TOP_Z_R - (ARCH_TOP_Z_R - 0.220) * (t ** 1.25))

    return None


# Master Lamborghini Urus longitudinal envelope curves (sleeker sculpted Italian shark-nose!)
WIDTH_MAX_CURVE = [
    (-2.54, 0.78),
    (-2.42, 0.90),
    (-2.15, 0.985),
    (-1.82, 1.032),
    (-1.50, 1.042),
    (-1.12, 1.022),
    (-0.60, 0.978),
    ( 0.20, 0.975),
    ( 0.85, 0.992),
    ( 1.25, 1.022),
    ( 1.50, 1.026),
    ( 1.92, 0.992),
    ( 2.22, 0.915),
    ( 2.40, 0.815),
    ( 2.52, 0.700),
]

Z_SILL_CURVE = [
    (-2.54, 0.44),    # Opens rear lower bumper cleanly for full-width carbon diffuser & quad exhausts!
    (-2.36, 0.265),
    (-1.95, 0.225),
    (-1.10, 0.210),
    ( 1.05, 0.205),
    ( 1.95, 0.205),
    ( 2.34, 0.208),
    ( 2.52, 0.220),
]

Z_BELT_CURVE = [
    (-2.54, 0.965),
    (-2.35, 1.045),
    (-2.05, 1.135),
    (-1.50, 1.165),
    (-0.70, 1.120),
    ( 0.15, 1.060),
    ( 0.85, 1.020),
    ( 1.50, 0.992),
    ( 2.02, 0.905),
    ( 2.30, 0.790),
    ( 2.45, 0.680),
    ( 2.52, 0.585),   # Sleek aggressive Lamborghini nose tip!
]

Z_CENTER_DECK_CURVE = [
    (-2.54, 0.945),
    (-2.38, 1.035),
    (-2.22, 1.125),
    (-1.95, 1.135),
    ( 0.90, 1.072),
    ( 1.50, 1.025),
    ( 2.02, 0.918),
    ( 2.32, 0.790),
    ( 2.47, 0.675),
    ( 2.54, 0.575),
]

Z_ROOF_CENTER_CURVE = [
    (-2.22, 1.125),
    (-1.74, 1.505),
    (-1.15, 1.595),
    (-0.42, 1.638),
    ( 0.12, 1.602),
    ( 0.90, 1.075),
]

X_ROOF_CURVE = [
    (-2.22, 0.765),
    (-1.74, 0.655),
    (-1.15, 0.670),
    (-0.42, 0.680),
    ( 0.12, 0.660),
    ( 0.90, 0.790),
]


def _build_main_body_shell(col, parent, mats):
    """
    Primary lower Lamborghini Urus body shell with OPEN front lower intake mouth
    (no flat yellow wall blocking the grille!) and OPEN rear diffuser bay!
    """
    ys = sorted(set([
        -2.54, -2.49, -2.42, -2.32, -2.18, -2.02,
        -1.96, -1.91, -1.83, -1.72, -1.61, -1.5015, -1.39, -1.28, -1.17, -1.09, -1.04,
        -0.90, -0.65, -0.35, -0.05, 0.25, 0.55, 0.82, 0.96,
        1.05, 1.11, 1.19, 1.30, 1.40, 1.5015, 1.60, 1.71, 1.82, 1.90, 1.96,
        2.08, 2.20, 2.32, 2.42, 2.48, 2.52,
    ]))

    bm = bmesh.new()
    grid = []

    for y in ys:
        w = _interp_curve(y, WIDTH_MAX_CURVE)
        z_sill = _interp_curve(y, Z_SILL_CURVE)
        z_belt = _interp_curve(y, Z_BELT_CURVE)
        z_deck = _interp_curve(y, Z_CENTER_DECK_CURVE)
        arch_z = urus_arch_z(y)

        door_zone = math.cos((y / 0.95) * math.pi * 0.5) ** 1.3 if (-0.95 < y < 0.95) else 0.0
        haunch_bulge = math.sin(((y + 2.05) / 1.10) * math.pi) ** 1.4 if (-2.05 < y < -0.95) else 0.0
        fender_bulge = math.sin(((y - 0.95) / 1.13) * math.pi) ** 1.4 if (0.95 < y < 2.08) else 0.0

        z_bot = max(z_sill, arch_z) if arch_z is not None else z_sill
        h_span = max(0.08, z_belt - z_bot)

        p0 = (w * 0.82, y, z_bot - 0.012 if arch_z is None else z_bot + 0.005)
        p1 = (w * 0.92, y, z_bot)
        p2 = (w * (0.978 - 0.025 * door_zone + 0.012 * (haunch_bulge + fender_bulge)), y, z_bot + h_span * 0.16)
        p3 = (w * (0.986 - 0.052 * door_zone + 0.018 * (haunch_bulge + fender_bulge)), y, z_bot + h_span * 0.44)
        p4 = (w * (1.005 - 0.012 * door_zone + 0.015 * haunch_bulge), y, z_bot + h_span * 0.74)
        p5 = (w * (0.980 + 0.010 * haunch_bulge), y, z_belt - 0.018)
        p6 = (w * 0.895, y, z_belt + 0.018)

        if y > 0.90:
            # Fender inner lip overlaps slightly under Body_Hood edge (zero dark void!)
            x_in = max(0.0, w * 0.65)
            z_in = z_deck - 0.004
            if y > 2.38:
                x_in = 0.0
                z_in = z_deck
        elif y < -2.18:
            x_in = 0.0
            z_in = z_deck
        else:
            x_in = _interp_curve(y, X_ROOF_CURVE) + 0.12
            z_in = z_belt + 0.032

        p7 = (x_in, y, z_in)
        grid.append([bm.verts.new(pt) for pt in (p0, p1, p2, p3, p4, p5, p6, p7)])

    for i in range(len(ys) - 1):
        for j in range(7):
            try:
                bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
            except ValueError:
                pass

    # ONLY cap the UPPER Front Nose Bridge (Z = 0.54..0.60)! Leave Z = 0.21..0.54 COMPLETELY OPEN for the massive Urus honeycomb mouth!
    front_row = grid[-1]
    fc_lo = bm.verts.new((0.0, 2.555, 0.535))
    fc_hi = bm.verts.new((0.0, 2.535, 0.585))
    try:
        bm.faces.new((front_row[5], fc_lo, fc_hi, front_row[6]))
        bm.faces.new((front_row[6], fc_hi, front_row[7]))
    except ValueError:
        pass

    # Rear Upper Tailgate Cap ONLY above diffuser line (Z = 0.44..0.945), recessed slightly so rear light bridge sits flush/proud!
    rear_row = grid[0]
    rear_center = [
        bm.verts.new((0.0, -2.515, 0.440)),
        bm.verts.new((0.0, -2.532, 0.550)),
        bm.verts.new((0.0, -2.536, 0.680)),
        bm.verts.new((0.0, -2.534, 0.805)),
        bm.verts.new((0.0, -2.525, 0.895)),
        bm.verts.new((0.0, -2.520, 0.945)),
    ]
    for j in range(5):
        try:
            bm.faces.new((rear_center[j], rear_row[j + 1], rear_row[j + 2], rear_center[j + 1]))
        except ValueError:
            pass

    crease_layer = bm.edges.layers.float.new("crease_edge")
    for i in range(len(ys) - 1):
        for j_crease, val in [(1, 0.65), (3, 0.40), (5, 0.58), (6, 0.45)]:
            e = bm.edges.get((grid[i][j_crease], grid[i + 1][j_crease]))
            if e:
                e[crease_layer] = val

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Body_LowerShell_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("Body_LowerShell", mesh)
    obj.data.materials.append(mats["paint"])
    _add_mirror_x(obj)
    _add_subsurf(obj, levels=2)
    _set_smooth(obj)
    return _link_obj(obj, col, parent)


def _hood_z(x, y):
    """Exact analytical height of the sculpted Urus hood surface so vents & creases conform cleanly."""
    w = _interp_curve(y, WIDTH_MAX_CURVE)
    x_edge = max(0.32, w * 0.725)
    u = min(1.0, abs(x) / max(1e-4, x_edge))
    z_c = _interp_curve(y, Z_CENTER_DECK_CURVE)
    z_e = _interp_curve(y, Z_BELT_CURVE) + 0.015
    l_env = math.sin(max(0.0, min(1.0, (y - 0.92) / 1.48)) * math.pi)
    z = z_c * (1.0 - u * u) + z_e * (u * u)
    center_ridge = 0.016 * l_env * max(0.0, 1.0 - u * 4.0)
    dome = 0.022 * l_env * math.exp(-((u - 0.54) / 0.24) ** 2)
    return z + center_ridge + dome + 0.008


def _build_sculpted_hood(col, parent, mats):
    """Separate flush-fitting sculpted Lamborghini Urus hood with twin power domes & conforming carbon vents."""
    bm = bmesh.new()
    ys = [0.90, 1.08, 1.28, 1.50, 1.72, 1.94, 2.14, 2.30, 2.43]
    us = [0.0, 0.12, 0.28, 0.48, 0.68, 0.86, 0.96, 1.0]
    grid = []
    for y in ys:
        w = _interp_curve(y, WIDTH_MAX_CURVE)
        x_edge = max(0.32, w * 0.725)
        row = []
        for u in us:
            x = u * x_edge
            z = _hood_z(x, y)
            if u > 0.98:
                z -= 0.007  # Crisp realistic 4mm chamfered panel shutline
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)

    for i in range(len(ys) - 1):
        for j in range(len(us) - 1):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))

    crease_layer = bm.edges.layers.float.new("crease_edge")
    for i in range(len(ys) - 1):
        for jc, cv in [(0, 0.48), (3, 0.35), (6, 0.65)]:
            e = bm.edges.get((grid[i][jc], grid[i + 1][jc]))
            if e:
                e[crease_layer] = cv

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new("Body_Hood_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("Body_Hood", mesh)
    obj.data.materials.append(mats["paint"])
    _add_mirror_x(obj)
    _add_subsurf(obj, levels=2)
    _set_smooth(obj)
    _link_obj(obj, col, parent)

    # Flush Surface-Conforming Twin Carbon Hood Aero Louvers (Urus Performante style!)
    bm_v = bmesh.new()
    # 2x3 sleek louvers sitting 2.5 mm proud of exact _hood_z(x, y)
    for row_i in range(3):
        y0 = 1.42 + row_i * 0.10
        y1 = y0 + 0.068
        x0 = 0.25 + row_i * 0.012
        x1 = 0.46 - row_i * 0.015
        pts = [
            (x0, y0, _hood_z(x0, y0) + 0.004),
            (x1, y0 + 0.015, _hood_z(x1, y0 + 0.015) + 0.004),
            (x1, y1 + 0.015, _hood_z(x1, y1 + 0.015) + 0.003),
            (x0, y1, _hood_z(x0, y1) + 0.003),
        ]
        vs = [bm_v.verts.new(p) for p in pts]
        f = bm_v.faces.new(vs)
        ret = bmesh.ops.extrude_face_region(bm_v, geom=[f])
        ev = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]
        bmesh.ops.translate(bm_v, verts=ev, vec=(0.0, 0.0, -0.008))
    bmesh.ops.recalc_face_normals(bm_v, faces=bm_v.faces)
    mv = bpy.data.meshes.new("Hood_Vents_Mesh")
    bm_v.to_mesh(mv)
    bm_v.free()
    ov = bpy.data.objects.new("Body_HoodVents_Carbon", mv)
    ov.data.materials.append(mats["carbon"])
    _add_mirror_x(ov)
    _link_obj(ov, col, parent)
    return obj


def _build_greenhouse_and_glass(col, parent, mats):
    """Coupe-SUV Urus greenhouse: gloss-black fastback roof, panoramic glass, sculpted pillars, flush windows."""
    # 1. Roof shell
    bm_r = bmesh.new()
    ys_r = [-1.74, -1.50, -1.18, -0.82, -0.42, -0.12, 0.12]
    us_r = [0.0, 0.35, 0.70, 0.92, 1.0]
    g_r = []
    for y in ys_r:
        xr = _interp_curve(y, X_ROOF_CURVE)
        zr = _interp_curve(y, Z_ROOF_CENTER_CURVE)
        g_r.append([bm_r.verts.new((u * xr, y, zr - 0.042 * (u ** 2.1))) for u in us_r])
    for i in range(len(ys_r) - 1):
        for j in range(len(us_r) - 1):
            bm_r.faces.new((g_r[i][j], g_r[i + 1][j], g_r[i + 1][j + 1], g_r[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm_r, faces=bm_r.faces)
    mr = bpy.data.meshes.new("Body_Roof_Mesh")
    bm_r.to_mesh(mr)
    bm_r.free()
    obj_roof = bpy.data.objects.new("Body_Roof_GlossBlack", mr)
    obj_roof.data.materials.append(mats["gloss_black"])
    _add_mirror_x(obj_roof)
    _add_subsurf(obj_roof, levels=2)
    _set_smooth(obj_roof)
    _link_obj(obj_roof, col, parent)

    # Panoramic Sunroof Glass panel
    bm_sr = bmesh.new()
    ys_sr = [-1.32, -0.85, -0.42, 0.02]
    us_sr = [0.0, 0.5, 1.0]
    g_sr = []
    for y in ys_sr:
        xr = _interp_curve(y, X_ROOF_CURVE) * 0.78
        zr = _interp_curve(y, Z_ROOF_CENTER_CURVE) + 0.004
        g_sr.append([bm_sr.verts.new((u * xr, y, zr - 0.028 * (u ** 2))) for u in us_sr])
    for i in range(len(ys_sr) - 1):
        for j in range(len(us_sr) - 1):
            bm_sr.faces.new((g_sr[i][j], g_sr[i + 1][j], g_sr[i + 1][j + 1], g_sr[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm_sr, faces=bm_sr.faces)
    msr = bpy.data.meshes.new("Glass_Sunroof_Mesh")
    bm_sr.to_mesh(msr)
    bm_sr.free()
    obj_sr = bpy.data.objects.new("Glass_PanoramicSunroof", msr)
    obj_sr.data.materials.append(mats["glass"])
    _add_mirror_x(obj_sr)
    _add_subsurf(obj_sr, levels=1)
    _set_smooth(obj_sr)
    _link_obj(obj_sr, col, parent)

    # 2. Steeply Raked Windshield
    bm_ws = bmesh.new()
    ys_ws = [0.12, 0.34, 0.60, 0.90]
    us_ws = [0.0, 0.35, 0.70, 1.0]
    g_ws = []
    for y in ys_ws:
        t = (y - 0.12) / (0.90 - 0.12)
        xr = _interp_curve(y, X_ROOF_CURVE) * 0.98
        zc = 1.602 * (1.0 - t) + 1.085 * t + 0.022 * math.sin(t * math.pi)
        g_ws.append([bm_ws.verts.new((u * xr, y - 0.065 * (u ** 2.2), zc - 0.036 * (u ** 2.0))) for u in us_ws])
    for i in range(len(ys_ws) - 1):
        for j in range(len(us_ws) - 1):
            bm_ws.faces.new((g_ws[i][j], g_ws[i + 1][j], g_ws[i + 1][j + 1], g_ws[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm_ws, faces=bm_ws.faces)
    mws = bpy.data.meshes.new("Glass_Windshield_Mesh")
    bm_ws.to_mesh(mws)
    bm_ws.free()
    obj_ws = bpy.data.objects.new("Glass_Windshield", mws)
    obj_ws.data.materials.append(mats["glass"])
    _add_mirror_x(obj_ws)
    _add_subsurf(obj_ws, levels=2)
    _set_smooth(obj_ws)
    _link_obj(obj_ws, col, parent)

    # 3. Steeply Sloped Fastback Rear Glass
    bm_rg = bmesh.new()
    ys_rg = [-2.20, -2.04, -1.88, -1.72]
    us_rg = [0.0, 0.45, 0.85, 1.0]
    g_rg = []
    for y in ys_rg:
        t = (y - (-2.20)) / (-1.72 - (-2.20))
        xr = _interp_curve(y, X_ROOF_CURVE) * 0.90
        zc = 1.135 * (1.0 - t) + 1.505 * t + 0.015 * math.sin(t * math.pi)
        g_rg.append([bm_rg.verts.new((u * xr, y + 0.045 * (u ** 2.0), zc - 0.030 * (u ** 2.0))) for u in us_rg])
    for i in range(len(ys_rg) - 1):
        for j in range(len(us_rg) - 1):
            bm_rg.faces.new((g_rg[i][j], g_rg[i + 1][j], g_rg[i + 1][j + 1], g_rg[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm_rg, faces=bm_rg.faces)
    mrg = bpy.data.meshes.new("Glass_Rear_Mesh")
    bm_rg.to_mesh(mrg)
    bm_rg.free()
    obj_rg = bpy.data.objects.new("Glass_RearWindow", mrg)
    obj_rg.data.materials.append(mats["glass"])
    _add_mirror_x(obj_rg)
    _add_subsurf(obj_rg, levels=2)
    _set_smooth(obj_rg)
    _link_obj(obj_rg, col, parent)

    # 4. Side Window Glass
    bm_sw = bmesh.new()
    ys_sw = [-1.72, -1.42, -1.05, -0.60, -0.18, 0.16, 0.52, 0.80]
    g_sw = []
    for y in ys_sw:
        z_top = _interp_curve(y, Z_ROOF_CENTER_CURVE) - 0.055
        x_top = _interp_curve(y, X_ROOF_CURVE) - 0.008
        z_bot = _interp_curve(y, Z_BELT_CURVE) + 0.022
        x_bot = _interp_curve(y, WIDTH_MAX_CURVE) * 0.885
        g_sw.append([
            bm_sw.verts.new((x_bot, y, z_bot)),
            bm_sw.verts.new((0.5 * (x_top + x_bot) + 0.022, y, 0.5 * (z_top + z_bot))),
            bm_sw.verts.new((x_top, y, z_top)),
        ])
    for i in range(len(ys_sw) - 1):
        for j in range(2):
            bm_sw.faces.new((g_sw[i][j], g_sw[i + 1][j], g_sw[i + 1][j + 1], g_sw[i][j + 1]))
    bmesh.ops.recalc_face_normals(bm_sw, faces=bm_sw.faces)
    msw = bpy.data.meshes.new("Glass_SideWindows_Mesh")
    bm_sw.to_mesh(msw)
    bm_sw.free()
    obj_sw = bpy.data.objects.new("Glass_SideWindows", msw)
    obj_sw.data.materials.append(mats["glass"])
    _add_mirror_x(obj_sw)
    _add_subsurf(obj_sw, levels=1)
    _set_smooth(obj_sw)
    _link_obj(obj_sw, col, parent)

    # 5. Smooth Sculpted Body-Colored A-Pillar, Cantrail & Iconic C-Pillar Sail
    bm_p = bmesh.new()
    rail_ys = [-1.78, -1.52, -1.15, -0.70, -0.25, 0.05, 0.22, 0.45, 0.68, 0.86]
    prev_ring = None
    for y in rail_ys:
        xr = _interp_curve(y, X_ROOF_CURVE)
        zr = _interp_curve(y, Z_ROOF_CENTER_CURVE) - 0.040
        if y > 0.10:
            t = (y - 0.10) / (0.86 - 0.10)
            xr = 0.660 * (1 - t) + 0.855 * t
            zr = 1.560 * (1 - t) + 1.055 * t + 0.015 * math.sin(t * math.pi)
        r_pts = [
            (xr - 0.032, y, zr + 0.024),
            (xr + 0.028, y, zr + 0.014),
            (xr + 0.030, y, zr - 0.040),
            (xr - 0.028, y, zr - 0.034),
        ]
        ring = [bm_p.verts.new(p) for p in r_pts]
        if prev_ring:
            for k in range(4):
                kn = (k + 1) % 4
                bm_p.faces.new((prev_ring[k], ring[k], ring[kn], prev_ring[kn]))
        prev_ring = ring

    c_bot = [(0.895, -1.48, 1.175), (0.875, -1.76, 1.165), (0.825, -2.06, 1.145), (0.750, -2.22, 1.125)]
    c_top = [(0.680, -1.46, 1.515), (0.668, -1.64, 1.485), (0.660, -1.78, 1.445), (0.695, -2.02, 1.285)]
    vb = [bm_p.verts.new(p) for p in c_bot]
    vt = [bm_p.verts.new(p) for p in c_top]
    vb_in = [bm_p.verts.new((p[0] - 0.055, p[1], p[2] - 0.01)) for p in c_bot]
    vt_in = [bm_p.verts.new((p[0] - 0.055, p[1], p[2] - 0.01)) for p in c_top]
    for i in range(3):
        bm_p.faces.new((vb[i], vb[i + 1], vt[i + 1], vt[i]))
        bm_p.faces.new((vt_in[i], vt_in[i + 1], vb_in[i + 1], vb_in[i]))
        bm_p.faces.new((vt[i], vt[i + 1], vt_in[i + 1], vt_in[i]))
    bm_p.faces.new((vb[0], vt[0], vt_in[0], vb_in[0]))
    bm_p.faces.new((vt[3], vb[3], vb_in[3], vt_in[3]))

    bmesh.ops.recalc_face_normals(bm_p, faces=bm_p.faces)
    mp = bpy.data.meshes.new("Body_Pillars_Mesh")
    bm_p.to_mesh(mp)
    bm_p.free()
    obj_p = bpy.data.objects.new("Body_Pillars_AC", mp)
    obj_p.data.materials.append(mats["paint"])
    _add_mirror_x(obj_p)
    _add_subsurf(obj_p, levels=2)
    _set_smooth(obj_p)
    _link_obj(obj_p, col, parent)

    # Gloss-Black B-Pillar, C-Window Divider & Beltline Window Seals
    bm_bp = bmesh.new()
    for y_pil, width_y in [(-0.26, 0.075), (-1.18, 0.055)]:
        z_t = _interp_curve(y_pil, Z_ROOF_CENTER_CURVE) - 0.050
        x_t = _interp_curve(y_pil, X_ROOF_CURVE) - 0.002
        z_b = _interp_curve(y_pil, Z_BELT_CURVE) + 0.020
        x_b = _interp_curve(y_pil, WIDTH_MAX_CURVE) * 0.892
        z_m = 0.5 * (z_t + z_b)
        x_m = 0.5 * (x_t + x_b) + 0.025
        pts = [
            (x_b + 0.004, y_pil - width_y * 0.5, z_b),
            (x_b + 0.004, y_pil + width_y * 0.5, z_b),
            (x_m + 0.004, y_pil + width_y * 0.45, z_m),
            (x_m + 0.004, y_pil - width_y * 0.45, z_m),
            (x_t + 0.004, y_pil + width_y * 0.40, z_t),
            (x_t + 0.004, y_pil - width_y * 0.40, z_t),
        ]
        vs = [bm_bp.verts.new(p) for p in pts]
        bm_bp.faces.new((vs[0], vs[1], vs[2], vs[3]))
        bm_bp.faces.new((vs[3], vs[2], vs[4], vs[5]))

    seal_ys = [-1.62, -1.25, -0.75, -0.25, 0.25, 0.78]
    prev_s = None
    for y in seal_ys:
        zb = _interp_curve(y, Z_BELT_CURVE) + 0.018
        xb = _interp_curve(y, WIDTH_MAX_CURVE) * 0.898
        r = [
            bm_bp.verts.new((xb + 0.012, y, zb - 0.012)),
            bm_bp.verts.new((xb + 0.012, y, zb + 0.014)),
            bm_bp.verts.new((xb - 0.012, y, zb + 0.014)),
            bm_bp.verts.new((xb - 0.012, y, zb - 0.012)),
        ]
        if prev_s:
            for k in range(4):
                kn = (k + 1) % 4
                bm_bp.faces.new((prev_s[k], r[k], r[kn], prev_s[kn]))
        prev_s = r

    bmesh.ops.recalc_face_normals(bm_bp, faces=bm_bp.faces)
    mbp = bpy.data.meshes.new("Trim_Pillars_Seals_Mesh")
    bm_bp.to_mesh(mbp)
    bm_bp.free()
    obj_bp = bpy.data.objects.new("Trim_B_Pillars_WindowSeals", mbp)
    obj_bp.data.materials.append(mats["gloss_black"])
    _add_mirror_x(obj_bp)
    _set_smooth(obj_bp)
    _link_obj(obj_bp, col, parent)


def _front_y(x):
    """Smooth curved front bumper nose contour Y(x) for X in [0, 0.90]."""
    return 2.565 - 0.220 * ((abs(x) / 0.90) ** 1.85)


def _build_front_fascia(col, parent, mats):
    """
    Signature OPEN Lamborghini Urus aggressive front fascia:
      - Deep matte-black radiator/intercooler intake cavity behind open mouth
      - Gloss-black hexagonal outer grille frame surrounding the entire lower mouth
      - Real 3D hexagonal honeycomb mesh lattice across center + side intakes
      - Iconic PROTRUDING body-colored floating Y-blades splitting the side air intakes
      - Aggressive protruding carbon-fiber front splitter with vertical endplate winglets
      - UNOBSTRUCTED swept-back razor headlights cleanly mounted on the upper front corners
        with blazing glowing white horizontal Y-shaped LED DRLs & dual dark projectors!
    """
    # 1. Deep Recessed Matte-Black Radiator Cavity Backing (behind the open mouth)
    bm_cav = bmesh.new()
    xs_c = [0.0, 0.35, 0.65, 0.84]
    prev_b = None
    for x in xs_c:
        yb = _front_y(x) - 0.14
        yf = _front_y(x) - 0.01
        col_v = [
            bm_cav.verts.new((x, yb, 0.215)),
            bm_cav.verts.new((x, yb, 0.560)),
            bm_cav.verts.new((x, yf, 0.560)),
            bm_cav.verts.new((x, yf, 0.215)),
        ]
        if prev_b:
            # Back wall, top roof of intake, bottom floor of intake
            bm_cav.faces.new((prev_b[0], col_v[0], col_v[1], prev_b[1]))
            bm_cav.faces.new((prev_b[1], col_v[1], col_v[2], prev_b[2]))
            bm_cav.faces.new((prev_b[3], col_v[3], col_v[0], prev_b[0]))
        prev_b = col_v
    # Side wall closing outer intake edge at X=0.84
    bm_cav.faces.new((prev_b[0], prev_b[3], prev_b[2], prev_b[1]))
    bmesh.ops.recalc_face_normals(bm_cav, faces=bm_cav.faces)
    mc = bpy.data.meshes.new("Front_IntakeCavity_Mesh")
    bm_cav.to_mesh(mc)
    bm_cav.free()
    oc = bpy.data.objects.new("Front_IntakeCavity", mc)
    oc.data.materials.append(mats["satin_black"])
    _add_mirror_x(oc)
    _link_obj(oc, col, parent)

    # 2. Gloss-Black Hexagonal Intake Surround Frame (proud at the mouth edge!)
    bm_fr = bmesh.new()
    def _add_prism(bm_t, p_a, p_b, thick_z=0.026, depth_y=0.060):
        va, vb = Vector(p_a), Vector(p_b)
        pts = [
            va + Vector((0, 0, thick_z * 0.5)),
            vb + Vector((0, 0, thick_z * 0.5)),
            vb + Vector((0, 0, -thick_z * 0.5)),
            va + Vector((0, 0, -thick_z * 0.5)),
            va + Vector((0, -depth_y, thick_z * 0.45)),
            vb + Vector((0, -depth_y, thick_z * 0.45)),
            vb + Vector((0, -depth_y, -thick_z * 0.45)),
            va + Vector((0, -depth_y, -thick_z * 0.45)),
        ]
        vs = [bm_t.verts.new(p) for p in pts]
        bm_t.faces.new((vs[0], vs[1], vs[2], vs[3]))
        bm_t.faces.new((vs[4], vs[5], vs[1], vs[0]))
        bm_t.faces.new((vs[3], vs[2], vs[6], vs[7]))
        bm_t.faces.new((vs[0], vs[3], vs[7], vs[4]))
        bm_t.faces.new((vs[1], vs[5], vs[6], vs[2]))

    # Gloss-black upper eyebrow + angled hexagonal vertical side frame
    _add_prism(bm_fr, (0.00, _front_y(0.00) + 0.006, 0.555), (0.42, _front_y(0.42) + 0.006, 0.552), 0.028, 0.08)
    _add_prism(bm_fr, (0.42, _front_y(0.42) + 0.006, 0.552), (0.84, _front_y(0.84) + 0.006, 0.525), 0.026, 0.08)
    _add_prism(bm_fr, (0.84, _front_y(0.84) + 0.006, 0.525), (0.85, _front_y(0.85) + 0.006, 0.225), 0.032, 0.08)
    bmesh.ops.recalc_face_normals(bm_fr, faces=bm_fr.faces)
    mfr = bpy.data.meshes.new("Front_GrilleFrame_Mesh")
    bm_fr.to_mesh(mfr)
    bm_fr.free()
    ofr = bpy.data.objects.new("Front_GrilleFrame_GlossBlack", mfr)
    ofr.data.materials.append(mats["gloss_black"])
    _add_mirror_x(ofr)
    _link_obj(ofr, col, parent)

    # 3. Real 3D Hexagonal Honeycomb Grille Mesh Lattice (clearly visible across entire mouth!)
    bm_hc = bmesh.new()
    hex_r = 0.024
    dx = hex_r * 1.5
    dz = hex_r * math.sqrt(3.0)
    bar_t = 0.0042
    depth = 0.028
    for ix in range(0, 24):
        cx = 0.02 + ix * dx
        if cx > 0.81:
            break
        cy = _front_y(cx) - 0.015
        z_off = (dz * 0.5) if (ix % 2 == 1) else 0.0
        for iz in range(0, 9):
            cz = 0.240 + iz * dz + z_off
            if cz > 0.525:
                continue
            for k in range(6):
                a0 = math.radians(60 * k)
                a1 = math.radians(60 * (k + 1))
                p0 = Vector((cx + hex_r * math.cos(a0), cy, cz + hex_r * math.sin(a0)))
                p1 = Vector((cx + hex_r * math.cos(a1), cy, cz + hex_r * math.sin(a1)))
                n_dir = Vector((math.cos(0.5 * (a0 + a1)), 0.0, math.sin(0.5 * (a0 + a1)))).normalized()
                v0 = bm_hc.verts.new(p0 + n_dir * bar_t)
                v1 = bm_hc.verts.new(p1 + n_dir * bar_t)
                v2 = bm_hc.verts.new(p1 - n_dir * bar_t)
                v3 = bm_hc.verts.new(p0 - n_dir * bar_t)
                v4 = bm_hc.verts.new(p0 + n_dir * bar_t - Vector((0, depth, 0)))
                v5 = bm_hc.verts.new(p1 + n_dir * bar_t - Vector((0, depth, 0)))
                bm_hc.faces.new((v0, v1, v2, v3))
                bm_hc.faces.new((v0, v1, v5, v4))

    bmesh.ops.recalc_face_normals(bm_hc, faces=bm_hc.faces)
    mhc = bpy.data.meshes.new("Front_HoneycombGrille_Mesh")
    bm_hc.to_mesh(mhc)
    bm_hc.free()
    ohc = bpy.data.objects.new("Front_HoneycombGrille", mhc)
    ohc.data.materials.append(mats["grille"])
    _add_mirror_x(ohc)
    _link_obj(ohc, col, parent)

    # 4. Iconic Body-Colored Floating Y-Blades & Central Hexagonal Intake Struts (Proud of Honeycomb!)
    bm_yb = bmesh.new()
    # Horizontal floating Y-wing splitting side air intake + aggressive Y-prongs!
    _add_prism(bm_yb, (0.34, _front_y(0.34) + 0.018, 0.390), (0.64, _front_y(0.64) + 0.018, 0.390), 0.036, 0.085)
    _add_prism(bm_yb, (0.63, _front_y(0.63) + 0.018, 0.390), (0.85, _front_y(0.85) + 0.018, 0.515), 0.032, 0.075)
    _add_prism(bm_yb, (0.63, _front_y(0.63) + 0.018, 0.390), (0.85, _front_y(0.85) + 0.018, 0.255), 0.032, 0.075)
    # Angled hexagonal central mouth cheek pillar (X=0.33 bottom -> X=0.41 top)
    _add_prism(bm_yb, (0.33, _front_y(0.33) + 0.018, 0.225), (0.41, _front_y(0.41) + 0.018, 0.555), 0.044, 0.085)
    # Center radar/horizontal bar across center lower grille
    _add_prism(bm_yb, (0.00, _front_y(0.00) + 0.012, 0.390), (0.36, _front_y(0.36) + 0.012, 0.390), 0.022, 0.055)
    # Sculpted upper yellow bumper nose bridge spanning above mouth
    _add_prism(bm_yb, (0.00, _front_y(0.00) + 0.010, 0.578), (0.44, _front_y(0.44) + 0.008, 0.578), 0.048, 0.110)

    bmesh.ops.recalc_face_normals(bm_yb, faces=bm_yb.faces)
    myb = bpy.data.meshes.new("Front_Y_Blades_Mesh")
    bm_yb.to_mesh(myb)
    bm_yb.free()
    oyb = bpy.data.objects.new("Front_Y_Blades", myb)
    oyb.data.materials.append(mats["paint"])
    _add_mirror_x(oyb)
    _add_subsurf(oyb, levels=1)
    _set_smooth(oyb)
    _link_obj(oyb, col, parent)

    # 5. Aggressive Protruding Carbon-Fiber Front Splitter + Upward Side Winglets
    bm_sp = bmesh.new()
    sp_xs = [0.0, 0.28, 0.56, 0.80, 0.94]
    prev_sp = None
    for x in sp_xs:
        yf = _front_y(x) + 0.045
        yb = yf - 0.17
        zb = 0.188
        zt = 0.226 if x < 0.88 else 0.248
        ring = [
            bm_sp.verts.new((x, yf, zb)),
            bm_sp.verts.new((x, yf, zt)),
            bm_sp.verts.new((x, yb, zt + 0.008)),
            bm_sp.verts.new((x, yb, zb)),
        ]
        if prev_sp:
            for k in range(4):
                kn = (k + 1) % 4
                bm_sp.faces.new((prev_sp[k], ring[k], ring[kn], prev_sp[kn]))
        prev_sp = ring
    bm_sp.faces.new((prev_sp[0], prev_sp[1], prev_sp[2], prev_sp[3]))
    bmesh.ops.recalc_face_normals(bm_sp, faces=bm_sp.faces)
    msp = bpy.data.meshes.new("Front_Splitter_Carbon_Mesh")
    bm_sp.to_mesh(msp)
    bm_sp.free()
    osp = bpy.data.objects.new("Front_Splitter_Carbon", msp)
    osp.data.materials.append(mats["carbon"])
    _add_mirror_x(osp)
    _add_subsurf(osp, levels=1)
    _set_smooth(osp)
    _link_obj(osp, col, parent)

    # 6. UNOBSTRUCTED Razor-Sharp Swept-Back Lamborghini Urus Headlights!
    # Positioned proudly flush along the sculpted upper front corner (X: 0.42 -> 0.93, Y: 2.52 -> 2.13, Z: 0.65 -> 0.86)
    hl_outer = [
        (0.41, 2.515, 0.655),
        (0.66, 2.435, 0.695),
        (0.93, 2.165, 0.815),
        (0.89, 2.135, 0.885),
        (0.62, 2.385, 0.785),
        (0.41, 2.490, 0.720),
    ]
    bm_hl_h = bmesh.new()
    vf = [bm_hl_h.verts.new(p) for p in hl_outer]
    vb = [bm_hl_h.verts.new((p[0] - 0.04, p[1] - 0.12, p[2] - 0.01)) for p in hl_outer]
    bm_hl_h.faces.new(vb)
    # Recessed black inner backing plane just behind outer lens so headlight interior is jet-black!
    vm = [bm_hl_h.verts.new((p[0] - 0.012, p[1] - 0.032, p[2] - 0.003)) for p in hl_outer]
    bm_hl_h.faces.new(vm)
    for k in range(len(hl_outer)):
        kn = (k + 1) % len(hl_outer)
        bm_hl_h.faces.new((vf[k], vf[kn], vb[kn], vb[k]))
    bmesh.ops.recalc_face_normals(bm_hl_h, faces=bm_hl_h.faces)
    mhh = bpy.data.meshes.new("Headlight_Housing_Mesh")
    bm_hl_h.to_mesh(mhh)
    bm_hl_h.free()
    ohh = bpy.data.objects.new("Headlight_Housing", mhh)
    ohh.data.materials.append(mats["gloss_black"])
    _add_mirror_x(ohh)
    _set_smooth(ohh)
    _link_obj(ohh, col, parent)

    # Crystal-clear flush outer glass cover
    bm_hl_l = bmesh.new()
    vl = [bm_hl_l.verts.new((p[0] + 0.008, p[1] + 0.010, p[2] + 0.004)) for p in hl_outer]
    bm_hl_l.faces.new(vl)
    bmesh.ops.recalc_face_normals(bm_hl_l, faces=bm_hl_l.faces)
    mhl = bpy.data.meshes.new("Headlight_Lens_Mesh")
    bm_hl_l.to_mesh(mhl)
    bm_hl_l.free()
    ohl = bpy.data.objects.new("Headlight_GlassLens", mhl)
    ohl.data.materials.append(mats["headlight_glass"])
    _add_mirror_x(ohl)
    _set_smooth(ohl)
    _link_obj(ohl, col, parent)

    # Blazing Glowing White Horizontal Y-Shaped LED DRL Light-Guide (Unmistakable Lamborghini signature!)
    bm_drl = bmesh.new()
    def _add_led_tube(bm_t, p1, p2, rad=0.011):
        v1, v2 = Vector(p1), Vector(p2)
        d = v2 - v1
        if d.length < 1e-5:
            return
        z_ax = d.normalized()
        up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.9 else Vector((1, 0, 0))
        x_ax = up.cross(z_ax).normalized()
        y_ax = z_ax.cross(x_ax).normalized()
        r1, r2 = [], []
        segs = 10
        for s in range(segs):
            ang = 2 * math.pi * s / segs
            off = (x_ax * math.cos(ang) + y_ax * math.sin(ang)) * rad
            r1.append(bm_t.verts.new(v1 + off))
            r2.append(bm_t.verts.new(v2 + off))
        for s in range(segs):
            sn = (s + 1) % segs
            bm_t.faces.new((r1[s], r2[s], r2[sn], r1[sn]))
        bm_t.faces.new(r1[::-1])
        bm_t.faces.new(r2)

    p_inner = (0.435, 2.505, 0.688)
    p_fork  = (0.715, 2.385, 0.752)
    p_top   = (0.895, 2.160, 0.862)
    p_bot   = (0.915, 2.185, 0.802)
    _add_led_tube(bm_drl, p_inner, p_fork, rad=0.0115)
    _add_led_tube(bm_drl, p_fork, p_top, rad=0.0105)
    _add_led_tube(bm_drl, p_fork, p_bot, rad=0.0105)
    bmesh.ops.recalc_face_normals(bm_drl, faces=bm_drl.faces)
    mdrl = bpy.data.meshes.new("Headlight_Y_DRL_Mesh")
    bm_drl.to_mesh(mdrl)
    bm_drl.free()
    odrl = bpy.data.objects.new("Headlight_LED_Y_DRL", mdrl)
    odrl.data.materials.append(mats["led_drl"])
    _add_mirror_x(odrl)
    _set_smooth(odrl)
    _link_obj(odrl, col, parent)

    # Dual Bright LED Projector Optics inside the dark headlight housing
    bm_pr = bmesh.new()
    for px, py, pz in [(0.56, 2.435, 0.722), (0.74, 2.315, 0.785)]:
        m_loc = Matrix.Translation((px, py, pz)) @ Matrix.Rotation(math.radians(90), 4, "X")
        bmesh.ops.create_cone(
            bm_pr, cap_ends=True, cap_tris=False, segments=18,
            radius1=0.025, radius2=0.020, depth=0.026, matrix=m_loc
        )
    bmesh.ops.recalc_face_normals(bm_pr, faces=bm_pr.faces)
    mpr = bpy.data.meshes.new("Headlight_Projectors_Mesh")
    bm_pr.to_mesh(mpr)
    bm_pr.free()
    opr = bpy.data.objects.new("Headlight_LED_Projectors", mpr)
    opr.data.materials.append(mats["led_headlight"])
    _add_mirror_x(opr)
    _set_smooth(opr)
    _link_obj(opr, col, parent)


def _build_wheel_arches_and_side_details(col, parent, mats):
    """
    Constructs:
      - Cleanly trimmed Carbon-Fiber Hexagonal Wheel Arch Flares (strictly Z >= 0.210 — zero dangling bottom flaps!)
      - Deep Recessed Matte-Black Inner Wheelhouse Liners
      - Carbon-Fiber Rocker Side Skirts
      - Front Fender Air Extractor Gill + Door Handles + Panel Gaps + Aerodynamic Wing Mirrors
    """
    # 1. Cleanly Trimmed Carbon-Fiber Hexagonal Wheel Arch Flares
    bm_af = bmesh.new()
    for y_c, r_arch, z_top, flat_h in [
        (Y_FRONT_AXLE, ARCH_RADIUS_F, ARCH_TOP_Z_F, 0.195),
        (Y_REAR_AXLE,  ARCH_RADIUS_R, ARCH_TOP_Z_R, 0.205),
    ]:
        n_pts = 28
        prev_ring = None
        for k in range(n_pts + 1):
            t = -1.0 + 2.0 * (k / float(n_pts))
            dy = t * (r_arch + 0.008)
            y = y_c + dy
            ad = abs(dy)
            if ad <= flat_h:
                z_in = z_top
            else:
                u = min(1.0, (ad - flat_h) / (r_arch + 0.008 - flat_h))
                z_in = max(0.210, z_top - (z_top - 0.210) * (u ** 1.25))

            ang = math.atan2(z_in - 0.39, dy)
            y_out = y + 0.044 * math.cos(ang)
            # Clamp cleanly to rocker sill height Z >= 0.210 (NO dangling flaps!)
            z_out = max(0.210, z_in + 0.044 * math.sin(ang))
            w_body = _interp_curve(y, WIDTH_MAX_CURVE)
            x_outer = w_body + 0.015
            x_inner = w_body - 0.050

            ring = [
                bm_af.verts.new((x_inner, y, z_in)),
                bm_af.verts.new((x_outer, y, z_in)),
                bm_af.verts.new((x_outer - 0.008, y_out, z_out)),
                bm_af.verts.new((x_inner + 0.015, y_out, z_out)),
            ]
            if prev_ring:
                for m in range(4):
                    mn = (m + 1) % 4
                    bm_af.faces.new((prev_ring[m], ring[m], ring[mn], prev_ring[mn]))
            prev_ring = ring

    bmesh.ops.recalc_face_normals(bm_af, faces=bm_af.faces)
    maf = bpy.data.meshes.new("WheelArch_Flares_Carbon_Mesh")
    bm_af.to_mesh(maf)
    bm_af.free()
    oaf = bpy.data.objects.new("WheelArch_Flares_Carbon", maf)
    oaf.data.materials.append(mats["carbon"])
    _add_mirror_x(oaf)
    _add_subsurf(oaf, levels=1)
    _set_smooth(oaf)
    _link_obj(oaf, col, parent)

    # 2. Deep Recessed Inner Wheelhouse Liner Drums
    bm_wl = bmesh.new()
    for y_c, r_w in [(Y_FRONT_AXLE, 0.455), (Y_REAR_AXLE, 0.462)]:
        segs = 24
        x_in, x_out = 0.56, 0.96
        prev = None
        for s in range(segs + 1):
            ang = math.radians(-12 + 204 * (s / float(segs)))
            wy = y_c + r_w * math.cos(ang)
            wz = 0.385 + r_w * math.sin(ang)
            v_in = bm_wl.verts.new((x_in, wy, wz))
            v_out = bm_wl.verts.new((x_out, wy, wz))
            if prev:
                bm_wl.faces.new((prev[0], v_in, v_out, prev[1]))
            prev = (v_in, v_out)
        vc = bm_wl.verts.new((x_in, y_c, 0.42))
        ring_in = [
            bm_wl.verts.new((x_in, y_c + r_w * math.cos(math.radians(-12 + 204 * (s / float(segs)))),
                             0.385 + r_w * math.sin(math.radians(-12 + 204 * (s / float(segs))))))
            for s in range(segs + 1)
        ]
        for s in range(segs):
            bm_wl.faces.new((vc, ring_in[s], ring_in[s + 1]))

    bmesh.ops.recalc_face_normals(bm_wl, faces=bm_wl.faces)
    mwl = bpy.data.meshes.new("WheelWell_Liners_Mesh")
    bm_wl.to_mesh(mwl)
    bm_wl.free()
    owl = bpy.data.objects.new("WheelWell_Liners", mwl)
    owl.data.materials.append(mats["satin_black"])
    _add_mirror_x(owl)
    _set_smooth(owl)
    _link_obj(owl, col, parent)

    # 3. Carbon-Fiber Rocker Side Skirts
    bm_sk = bmesh.new()
    sk_ys = [-1.05, -0.60, 0.0, 0.60, 1.05]
    prev_sk = None
    for y in sk_ys:
        w = _interp_curve(y, WIDTH_MAX_CURVE)
        ring = [
            bm_sk.verts.new((w * 0.80, y, 0.195)),
            bm_sk.verts.new((w * 0.995, y, 0.198)),
            bm_sk.verts.new((w * 0.985, y, 0.258)),
            bm_sk.verts.new((w * 0.84, y, 0.250)),
        ]
        if prev_sk:
            for k in range(4):
                kn = (k + 1) % 4
                bm_sk.faces.new((prev_sk[k], ring[k], ring[kn], prev_sk[kn]))
        prev_sk = ring
    bmesh.ops.recalc_face_normals(bm_sk, faces=bm_sk.faces)
    msk = bpy.data.meshes.new("Side_Skirts_Carbon_Mesh")
    bm_sk.to_mesh(msk)
    bm_sk.free()
    osk = bpy.data.objects.new("Side_Skirts_Carbon", msk)
    osk.data.materials.append(mats["carbon"])
    _add_mirror_x(osk)
    _add_subsurf(osk, levels=1)
    _set_smooth(osk)
    _link_obj(osk, col, parent)

    # 4. Front Fender Air Extractor Gill
    bm_fg = bmesh.new()
    pts_fg = [(1.002, 0.98, 0.72), (0.994, 0.76, 0.75), (0.988, 0.72, 0.88), (1.004, 0.95, 0.86)]
    vf = [bm_fg.verts.new(p) for p in pts_fg]
    vb = [bm_fg.verts.new((p[0] - 0.028, p[1], p[2])) for p in pts_fg]
    bm_fg.faces.new(vf)
    for k in range(4):
        kn = (k + 1) % 4
        bm_fg.faces.new((vf[k], vf[kn], vb[kn], vb[k]))
    bmesh.ops.recalc_face_normals(bm_fg, faces=bm_fg.faces)
    mfg = bpy.data.meshes.new("Side_FenderVent_Mesh")
    bm_fg.to_mesh(mfg)
    bm_fg.free()
    ofg = bpy.data.objects.new("Side_FenderVent_Black", mfg)
    ofg.data.materials.append(mats["gloss_black"])
    _add_mirror_x(ofg)
    _link_obj(ofg, col, parent)

    # 5. Door Handles & Recessed Door Panel Gap Lines
    bm_dh = bmesh.new()
    for hy, hz in [(0.02, 0.955), (-0.86, 0.990)]:
        w = _interp_curve(hy, WIDTH_MAX_CURVE) * 0.985
        m_h = Matrix.Translation((w + 0.012, hy, hz)) @ Matrix.Diagonal((0.022, 0.165, 0.032, 1.0))
        bmesh.ops.create_cube(bm_dh, size=1.0, matrix=m_h)
    bmesh.ops.recalc_face_normals(bm_dh, faces=bm_dh.faces)
    mdh = bpy.data.meshes.new("Door_Handles_Mesh")
    bm_dh.to_mesh(mdh)
    bm_dh.free()
    odh = bpy.data.objects.new("Door_Handles", mdh)
    odh.data.materials.append(mats["paint"])
    _add_mirror_x(odh)
    _add_subsurf(odh, levels=2)
    _set_smooth(odh)
    _link_obj(odh, col, parent)

    bm_pg = bmesh.new()
    for y_gap, z_lo, z_hi in [(0.86, 0.26, 1.00), (-0.24, 0.26, 1.08), (-1.04, 0.62, 1.13)]:
        w = _interp_curve(y_gap, WIDTH_MAX_CURVE)
        segs = 8
        for s in range(segs):
            t0, t1 = s / float(segs), (s + 1) / float(segs)
            z0 = z_lo + (z_hi - z_lo) * t0
            z1 = z_lo + (z_hi - z_lo) * t1
            x0 = w * (0.988 - 0.035 * math.sin(t0 * math.pi)) + 0.003
            x1 = w * (0.988 - 0.035 * math.sin(t1 * math.pi)) + 0.003
            bm_pg.faces.new((
                bm_pg.verts.new((x0, y_gap - 0.0025, z0)),
                bm_pg.verts.new((x0, y_gap + 0.0025, z0)),
                bm_pg.verts.new((x1, y_gap + 0.0025, z1)),
                bm_pg.verts.new((x1, y_gap - 0.0025, z1)),
            ))
    bmesh.ops.recalc_face_normals(bm_pg, faces=bm_pg.faces)
    mpg = bpy.data.meshes.new("Trim_PanelGaps_Mesh")
    bm_pg.to_mesh(mpg)
    bm_pg.free()
    opg = bpy.data.objects.new("Trim_PanelGaps", mpg)
    opg.data.materials.append(mats["rubber"])
    _add_mirror_x(opg)
    _link_obj(opg, col, parent)

    # 6. Aerodynamic Wing Mirrors + Amber LED Indicator
    bm_mr = bmesh.new()
    m_stalk = (
        Matrix.Translation((0.98, 0.53, 1.06))
        @ Matrix.Rotation(math.radians(-35), 4, "Y")
        @ Matrix.Diagonal((0.14, 0.055, 0.028, 1.0))
    )
    bmesh.ops.create_cube(bm_mr, size=1.0, matrix=m_stalk)
    m_cap = (
        Matrix.Translation((1.09, 0.49, 1.125))
        @ Matrix.Rotation(math.radians(-14), 4, "Z")
        @ Matrix.Diagonal((0.20, 0.125, 0.088, 1.0))
    )
    bmesh.ops.create_cube(bm_mr, size=1.0, matrix=m_cap)
    bmesh.ops.recalc_face_normals(bm_mr, faces=bm_mr.faces)
    mmr = bpy.data.meshes.new("Side_Mirrors_Mesh")
    bm_mr.to_mesh(mmr)
    bm_mr.free()
    omr = bpy.data.objects.new("Side_Mirrors_Carbon", mmr)
    omr.data.materials.append(mats["carbon"])
    _add_mirror_x(omr)
    _add_subsurf(omr, levels=2)
    _set_smooth(omr)
    _link_obj(omr, col, parent)

    bm_mi = bmesh.new()
    m_ind = (
        Matrix.Translation((1.105, 0.552, 1.122))
        @ Matrix.Rotation(math.radians(-14), 4, "Z")
        @ Matrix.Diagonal((0.15, 0.012, 0.012, 1.0))
    )
    bmesh.ops.create_cube(bm_mi, size=1.0, matrix=m_ind)
    mmi = bpy.data.meshes.new("Side_Mirror_Indicator_Mesh")
    bm_mi.to_mesh(mmi)
    bm_mi.free()
    omi = bpy.data.objects.new("Side_Mirror_LED_Indicator", mmi)
    omi.data.materials.append(mats["led_indicator"])
    _add_mirror_x(omi)
    _link_obj(omi, col, parent)


def _rear_y(x):
    """Smooth rear tailgate/fascia outer contour Y(x) for X in [0, 0.92] sitting cleanly proud of bumper."""
    return -2.578 + 0.088 * ((abs(x) / 0.92) ** 2.0)


def _build_rear_fascia(col, parent, mats):
    """
    Signature Lamborghini Urus Rear Fascia (QC-Polished):
      - Full-width gloss-black rear bridge clearly proud across X = ±0.90
      - Unmistakable crimson horizontal Y-shaped LED Taillights & intense Brake Bars
      - Properly oriented left-to-right metallic LAMBORGHINI deck script
      - Sculpted matte-black rear bumper side aero vents
      - Full-width carbon-fiber 6-fin rear diffuser valance seamlessly framing quad 105mm chrome exhausts
      - Twin carbon spoilers + neatly tucked 3rd LED brake light bar
    """
    # 1. Twin-Blade Carbon Roof Spoiler
    bm_rs = bmesh.new()
    sp_xs = [0.0, 0.25, 0.52, 0.67]
    prev = None
    for x in sp_xs:
        z_drop = 0.038 * ((x / 0.67) ** 1.8)
        y_sweep = 0.06 * ((x / 0.67) ** 1.5)
        ring = [
            bm_rs.verts.new((x, -1.70 + y_sweep, 1.505 - z_drop)),
            bm_rs.verts.new((x, -1.94 + y_sweep, 1.515 - z_drop)),
            bm_rs.verts.new((x, -1.93 + y_sweep, 1.545 - z_drop)),
            bm_rs.verts.new((x, -1.70 + y_sweep, 1.535 - z_drop)),
        ]
        if prev:
            for k in range(4):
                kn = (k + 1) % 4
                bm_rs.faces.new((prev[k], ring[k], ring[kn], prev[kn]))
        prev = ring
    bm_rs.faces.new((prev[0], prev[1], prev[2], prev[3]))
    bmesh.ops.recalc_face_normals(bm_rs, faces=bm_rs.faces)
    mrs = bpy.data.meshes.new("Rear_RoofSpoiler_Mesh")
    bm_rs.to_mesh(mrs)
    bm_rs.free()
    ors = bpy.data.objects.new("Rear_RoofSpoiler_Carbon", mrs)
    ors.data.materials.append(mats["carbon"])
    _add_mirror_x(ors)
    _add_subsurf(ors, levels=1)
    _set_smooth(ors)
    _link_obj(ors, col, parent)

    # Center High-Mount 3rd LED Brake Light neatly tucked into trailing edge of roof spoiler
    bm_3b = bmesh.new()
    m_3b = Matrix.Translation((0.0, -1.942, 1.524)) @ Matrix.Diagonal((0.46, 0.016, 0.012, 1.0))
    bmesh.ops.create_cube(bm_3b, size=1.0, matrix=m_3b)
    m3b = bpy.data.meshes.new("Rear_ThirdBrakeLight_Mesh")
    bm_3b.to_mesh(m3b)
    bm_3b.free()
    o3b = bpy.data.objects.new("Rear_LED_ThirdBrakeLight", m3b)
    o3b.data.materials.append(mats["led_brake"])
    _link_obj(o3b, col, parent)

    # 2. Rear Tailgate Carbon Ducktail Lip Spoiler
    bm_dl = bmesh.new()
    dl_xs = [0.0, 0.35, 0.68, 0.80]
    prev = None
    for x in dl_xs:
        y_c = -2.23 + 0.08 * ((x / 0.80) ** 1.8)
        z_c = 1.138 - 0.020 * ((x / 0.80) ** 2.0)
        ring = [
            bm_dl.verts.new((x, y_c + 0.04, z_c - 0.010)),
            bm_dl.verts.new((x, y_c - 0.065, z_c + 0.014)),
            bm_dl.verts.new((x, y_c - 0.055, z_c + 0.028)),
            bm_dl.verts.new((x, y_c + 0.04, z_c + 0.010)),
        ]
        if prev:
            for k in range(4):
                kn = (k + 1) % 4
                bm_dl.faces.new((prev[k], ring[k], ring[kn], prev[kn]))
        prev = ring
    bmesh.ops.recalc_face_normals(bm_dl, faces=bm_dl.faces)
    mdl = bpy.data.meshes.new("Rear_LipSpoiler_Mesh")
    bm_dl.to_mesh(mdl)
    bm_dl.free()
    odl = bpy.data.objects.new("Rear_LipSpoiler_Carbon", mdl)
    odl.data.materials.append(mats["carbon"])
    _add_mirror_x(odl)
    _add_subsurf(odl, levels=1)
    _set_smooth(odl)
    _link_obj(odl, col, parent)

    # 3. Full-Width Gloss-Black Rear Light Bridge Panel (Clearly proud across ENTIRE tail X=0..0.92!)
    bm_rb = bmesh.new()
    rb_xs = [0.0, 0.25, 0.50, 0.72, 0.86, 0.92]
    prev = None
    for x in rb_xs:
        y_b = _rear_y(x) - 0.012
        z_lo = 0.845 + 0.032 * (x / 0.92)
        z_hi = 0.968 + 0.024 * (x / 0.92)
        ring = [
            bm_rb.verts.new((x, y_b, z_lo)),
            bm_rb.verts.new((x, y_b, z_hi)),
            bm_rb.verts.new((x, y_b + 0.085, z_hi)),
            bm_rb.verts.new((x, y_b + 0.085, z_lo)),
        ]
        if prev:
            for k in range(4):
                kn = (k + 1) % 4
                bm_rb.faces.new((prev[k], ring[k], ring[kn], prev[kn]))
        prev = ring
    bm_rb.faces.new((prev[0], prev[1], prev[2], prev[3]))
    bmesh.ops.recalc_face_normals(bm_rb, faces=bm_rb.faces)
    mrb = bpy.data.meshes.new("Rear_LightBridge_Mesh")
    bm_rb.to_mesh(mrb)
    bm_rb.free()
    orb = bpy.data.objects.new("Rear_LightBridge_Black", mrb)
    orb.data.materials.append(mats["gloss_black"])
    _add_mirror_x(orb)
    _set_smooth(orb)
    _link_obj(orb, col, parent)

    # 4. Unmistakable Crimson Horizontal Y-Shaped LED Taillights + Intense Brake LED Bars (Fully Exposed!)
    def _add_rear_tube(bm_t, p1, p2, rad=0.010):
        v1, v2 = Vector(p1), Vector(p2)
        d = v2 - v1
        if d.length < 1e-5:
            return
        z_ax = d.normalized()
        up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.9 else Vector((1, 0, 0))
        x_ax = up.cross(z_ax).normalized()
        y_ax = z_ax.cross(x_ax).normalized()
        r1, r2 = [], []
        segs = 10
        for s in range(segs):
            ang = 2 * math.pi * s / segs
            off = (x_ax * math.cos(ang) + y_ax * math.sin(ang)) * rad
            r1.append(bm_t.verts.new(v1 + off))
            r2.append(bm_t.verts.new(v2 + off))
        for s in range(segs):
            sn = (s + 1) % segs
            bm_t.faces.new((r1[s], r2[s], r2[sn], r1[sn]))
        bm_t.faces.new(r1[::-1])
        bm_t.faces.new(r2)

    bm_tl = bmesh.new()
    p_in  = (0.42, _rear_y(0.42) - 0.016, 0.916)
    p_fk  = (0.70, _rear_y(0.70) - 0.016, 0.926)
    p_up  = (0.89, _rear_y(0.89) - 0.016, 0.968)
    p_dn  = (0.89, _rear_y(0.89) - 0.016, 0.892)
    _add_rear_tube(bm_tl, p_in, p_fk, rad=0.0115)
    _add_rear_tube(bm_tl, p_fk, p_up, rad=0.0105)
    _add_rear_tube(bm_tl, p_fk, p_dn, rad=0.0105)
    bmesh.ops.recalc_face_normals(bm_tl, faces=bm_tl.faces)
    mtl = bpy.data.meshes.new("Rear_Taillight_Y_Mesh")
    bm_tl.to_mesh(mtl)
    bm_tl.free()
    otl = bpy.data.objects.new("Rear_LED_Taillight_Y", mtl)
    otl.data.materials.append(mats["led_taillight"])
    _add_mirror_x(otl)
    _set_smooth(otl)
    _link_obj(otl, col, parent)

    bm_bl = bmesh.new()
    _add_rear_tube(bm_bl, (0.43, _rear_y(0.43) - 0.018, 0.946), (0.79, _rear_y(0.79) - 0.018, 0.962), rad=0.012)
    _add_rear_tube(bm_bl, (0.43, _rear_y(0.43) - 0.018, 0.888), (0.79, _rear_y(0.79) - 0.018, 0.896), rad=0.012)
    bmesh.ops.recalc_face_normals(bm_bl, faces=bm_bl.faces)
    mbl = bpy.data.meshes.new("Rear_BrakeLight_LED_Mesh")
    bm_bl.to_mesh(mbl)
    bm_bl.free()
    obl = bpy.data.objects.new("Rear_LED_BrakeLights", mbl)
    obl.data.materials.append(mats["led_brake"])
    _add_mirror_x(obl)
    _set_smooth(obl)
    _link_obj(obl, col, parent)

    # Smoked outer taillight lens covers
    bm_tll = bmesh.new()
    pts_tl = [
        (0.40, _rear_y(0.40) - 0.024, 0.865),
        (0.90, _rear_y(0.90) - 0.024, 0.880),
        (0.90, _rear_y(0.90) - 0.024, 0.985),
        (0.40, _rear_y(0.40) - 0.024, 0.972),
    ]
    bm_tll.faces.new([bm_tll.verts.new(p) for p in pts_tl])
    bmesh.ops.recalc_face_normals(bm_tll, faces=bm_tll.faces)
    mtll = bpy.data.meshes.new("Rear_Taillight_Lens_Mesh")
    bm_tll.to_mesh(mtll)
    bm_tll.free()
    otll = bpy.data.objects.new("Rear_Taillight_GlassLens", mtll)
    otll.data.materials.append(mats["taillight_glass"])
    _add_mirror_x(otll)
    _link_obj(otll, col, parent)

    # Sculpted Dark Rear Bumper Vertical Side Aero Extractor Vents (iconic Urus rear detail!)
    bm_rv = bmesh.new()
    pts_rv = [
        (0.76, _rear_y(0.76) - 0.008, 0.52),
        (0.88, _rear_y(0.88) - 0.006, 0.54),
        (0.86, _rear_y(0.86) - 0.006, 0.78),
        (0.74, _rear_y(0.74) - 0.008, 0.76),
    ]
    vrv = [bm_rv.verts.new(p) for p in pts_rv]
    vrb = [bm_rv.verts.new((p[0], p[1] + 0.05, p[2])) for p in pts_rv]
    bm_rv.faces.new(vrv)
    for k in range(4):
        kn = (k + 1) % 4
        bm_rv.faces.new((vrv[k], vrv[kn], vrb[kn], vrb[k]))
    bmesh.ops.recalc_face_normals(bm_rv, faces=bm_rv.faces)
    mrv = bpy.data.meshes.new("Rear_SideVents_Mesh")
    bm_rv.to_mesh(mrv)
    bm_rv.free()
    orv = bpy.data.objects.new("Rear_Bumper_SideVents", mrv)
    orv.data.materials.append(mats["gloss_black"])
    _add_mirror_x(orv)
    _link_obj(orv, col, parent)

    # 5. Full-Width Carbon-Fiber Rear Lower Valance & 6-Fin Diffuser (Wraps cleanly around all 4 Quad Exhausts!)
    bm_df = bmesh.new()
    df_xs = [0.0, 0.28, 0.54, 0.78, 0.90]
    prev = None
    for x in df_xs:
        y_b = _rear_y(x) + 0.005
        z_hi = 0.465 if x < 0.82 else 0.435
        ring = [
            bm_df.verts.new((x, y_b + 0.22, 0.235)),
            bm_df.verts.new((x, y_b - 0.015, 0.260)),
            bm_df.verts.new((x, y_b - 0.010, z_hi)),
            bm_df.verts.new((x, y_b + 0.14, z_hi + 0.015)),
        ]
        if prev:
            for k in range(4):
                kn = (k + 1) % 4
                bm_df.faces.new((prev[k], ring[k], ring[kn], prev[kn]))
        prev = ring
    bm_df.faces.new((prev[0], prev[1], prev[2], prev[3]))
    # 6 aggressive vertical carbon diffuser fins (3 mirrored)
    for fx in (0.11, 0.25, 0.39):
        y_f = _rear_y(fx) + 0.005
        m_fin = Matrix.Translation((fx, y_f + 0.02, 0.325)) @ Matrix.Diagonal((0.018, 0.20, 0.175, 1.0))
        bmesh.ops.create_cube(bm_df, size=1.0, matrix=m_fin)
    bmesh.ops.recalc_face_normals(bm_df, faces=bm_df.faces)
    mdf = bpy.data.meshes.new("Rear_Diffuser_Carbon_Mesh")
    bm_df.to_mesh(mdf)
    bm_df.free()
    odf = bpy.data.objects.new("Rear_Diffuser_Carbon", mdf)
    odf.data.materials.append(mats["carbon"])
    _add_mirror_x(odf)
    _set_smooth(odf)
    _link_obj(odf, col, parent)

    # 6. Quad 105mm Brushed-Chrome Exhaust Tips emerging cleanly out of Carbon Diffuser Valance!
    bm_ex = bmesh.new()
    bm_ex_in = bmesh.new()
    for ex_x in (0.565, 0.690):
        ex_y = _rear_y(ex_x) - 0.020
        segs = 24
        r_out, r_in, d_len = 0.052, 0.044, 0.14
        v_fo, v_bo, v_fi, v_bi = [], [], [], []
        for s in range(segs):
            ang = 2 * math.pi * s / segs
            ca, sa = math.cos(ang), math.sin(ang)
            v_fo.append(bm_ex.verts.new((ex_x + r_out * ca, ex_y - d_len * 0.5, 0.335 + r_out * sa)))
            v_bo.append(bm_ex.verts.new((ex_x + r_out * ca, ex_y + d_len * 0.5, 0.335 + r_out * sa)))
            v_fi.append(bm_ex.verts.new((ex_x + r_in * ca,  ex_y - d_len * 0.5, 0.335 + r_in * sa)))
            v_bi.append(bm_ex.verts.new((ex_x + r_in * ca,  ex_y + d_len * 0.5, 0.335 + r_in * sa)))
        for s in range(segs):
            sn = (s + 1) % segs
            bm_ex.faces.new((v_fo[s], v_fo[sn], v_bo[sn], v_bo[s]))
            bm_ex.faces.new((v_fo[s], v_fi[s], v_fi[sn], v_fo[sn]))
            bm_ex.faces.new((v_fi[s], v_bi[s], v_bi[sn], v_fi[sn]))
        bmesh.ops.create_cone(
            bm_ex_in, cap_ends=True, segments=18, radius1=0.043, radius2=0.043, depth=0.04,
            matrix=Matrix.Translation((ex_x, ex_y + 0.03, 0.335)) @ Matrix.Rotation(math.radians(90), 4, "X")
        )
    bmesh.ops.recalc_face_normals(bm_ex, faces=bm_ex.faces)
    mex = bpy.data.meshes.new("Rear_Exhaust_Quad_Mesh")
    bm_ex.to_mesh(mex)
    bm_ex.free()
    oex = bpy.data.objects.new("Rear_Exhaust_Quad", mex)
    oex.data.materials.append(mats["chrome"])
    _add_mirror_x(oex)
    _set_smooth(oex)
    _link_obj(oex, col, parent)

    bmesh.ops.recalc_face_normals(bm_ex_in, faces=bm_ex_in.faces)
    mexi = bpy.data.meshes.new("Rear_Exhaust_Core_Mesh")
    bm_ex_in.to_mesh(mexi)
    bm_ex_in.free()
    oexi = bpy.data.objects.new("Rear_Exhaust_Core", mexi)
    oexi.data.materials.append(mats["satin_black"])
    _add_mirror_x(oexi)
    _link_obj(oexi, col, parent)

    # 7. Front Lamborghini Shield Crest & Properly Oriented Rear Deck LAMBORGHINI Metallic Script!
    def _make_uv_badge(name, verts_3d, uvs, mat):
        bm = bmesh.new()
        uv_layer = bm.loops.layers.uv.new("UVMap")
        vs = [bm.verts.new(p) for p in verts_3d]
        f = bm.faces.new(vs)
        for loop, uv in zip(f.loops, uvs):
            loop[uv_layer].uv = uv
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mesh = bpy.data.meshes.new(name + "_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        obj.data.materials.append(mat)
        return _link_obj(obj, col, parent)

    # Front nose shield crest cleanly proud on upper nose (viewed from +Y looking -Y: left is +X, right is -X!)
    _make_uv_badge(
        "Badge_Front_LamborghiniShield",
        [
            ( 0.044, 2.556, 0.628),
            (-0.044, 2.556, 0.628),
            (-0.044, 2.498, 0.722),
            ( 0.044, 2.498, 0.722),
        ],
        [(0, 0), (1, 0), (1, 1), (0, 1)],
        mats["shield"],
    )

    # Rear light bridge LAMBORGHINI script (viewed from -Y looking +Y: left is -X, right is +X, bottom is lower Z, top is higher Z!)
    _make_uv_badge(
        "Badge_Rear_LamborghiniScript",
        [
            (-0.26, _rear_y(0.0) - 0.017, 0.882),
            ( 0.26, _rear_y(0.0) - 0.017, 0.882),
            ( 0.26, _rear_y(0.0) - 0.017, 0.940),
            (-0.26, _rear_y(0.0) - 0.017, 0.940),
        ],
        [(0, 0), (1, 0), (1, 1), (0, 1)],
        mats["script"],
    )

    # Rear European-style black Lamborghini showroom plate
    bm_lp = bmesh.new()
    m_lp = Matrix.Translation((0.0, _rear_y(0.0) + 0.016, 0.615)) @ Matrix.Diagonal((0.52, 0.014, 0.115, 1.0))
    bmesh.ops.create_cube(bm_lp, size=1.0, matrix=m_lp)
    mlp = bpy.data.meshes.new("Rear_LicensePlate_Mesh")
    bm_lp.to_mesh(mlp)
    bm_lp.free()
    olp = bpy.data.objects.new("Rear_LicensePlate", mlp)
    olp.data.materials.append(mats["gloss_black"])
    _link_obj(olp, col, parent)

    # 8. Flat Aerodynamic Underbody Floorpan & Windshield Wipers
    bm_ub = bmesh.new()
    pts_ub = [
        (0.0, -2.42, 0.230), (0.60, -2.42, 0.230),
        (0.60, -1.96, 0.210), (0.82, -1.04, 0.205),
        (0.82,  1.04, 0.205), (0.60,  1.96, 0.205),
        (0.60,  2.42, 0.205), (0.0,   2.42, 0.205),
    ]
    bm_ub.faces.new([bm_ub.verts.new(p) for p in pts_ub])
    bmesh.ops.recalc_face_normals(bm_ub, faces=bm_ub.faces)
    mub = bpy.data.meshes.new("Underbody_Floorpan_Mesh")
    bm_ub.to_mesh(mub)
    bm_ub.free()
    oub = bpy.data.objects.new("Underbody_Floorpan", mub)
    oub.data.materials.append(mats["rubber"])
    _add_mirror_x(oub)
    _link_obj(oub, col, parent)

    bm_wp = bmesh.new()
    for sx, bx in [(-0.18, 0.56), (0.28, 0.48)]:
        m_w = (
            Matrix.Translation((sx, 0.895, 1.095))
            @ Matrix.Rotation(math.radians(8), 4, "Z")
            @ Matrix.Diagonal((bx, 0.018, 0.014, 1.0))
        )
        bmesh.ops.create_cube(bm_wp, size=1.0, matrix=m_w)
    mwp = bpy.data.meshes.new("Windshield_Wipers_Mesh")
    bm_wp.to_mesh(mwp)
    bm_wp.free()
    owp = bpy.data.objects.new("Windshield_Wipers", mwp)
    owp.data.materials.append(mats["satin_black"])
    _link_obj(owp, col, parent)


def build_urus_body(col_body, chassis_parent, mats):
    _build_main_body_shell(col_body, chassis_parent, mats)
    _build_sculpted_hood(col_body, chassis_parent, mats)
    _build_greenhouse_and_glass(col_body, chassis_parent, mats)
    _build_front_fascia(col_body, chassis_parent, mats)
    _build_wheel_arches_and_side_details(col_body, chassis_parent, mats)
    _build_rear_fascia(col_body, chassis_parent, mats)
