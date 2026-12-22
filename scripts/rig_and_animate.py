"""
Functional Lamborghini Urus vehicle physics solver, animation rig automation,
dynamic lighting choreography, and 7-camera cinematic direction (Frames 1..360 @ 24 fps).

Solves:
  - Smooth C2 velocity profile v(t) across Scenes A-F (Start -> Accel -> High-Speed -> S-Bend Cornering -> Braking -> Hero Stop)
  - Exact per-wheel 3D arc-length integration -> spin angle = -integral(ds_i / R_tire) (works for forward AND reverse!)
  - Exact Ackermann inner/outer front-wheel steering + synchronous interior steering wheel rotation
  - Second-order spring-damper chassis physics (acceleration squat, braking nose-dive + settle rebound,
    lateral cornering roll, engine-start V8 vibration, road micro-compliance heave)
  - Dynamic emissive headlight/DRL/taillight/brake-light/dashboard screen keyframes
  - All 7 animated commercial cameras bound via Blender Timeline Camera Markers
"""

import math
import bpy
from mathutils import Vector, Matrix

from urus_specs import WHEELBASE, WHEEL_SPECS
from track_path import TRACK, S_MIN, S_MAX


FPS = 24
FRAME_START = 1
FRAME_END = 360
SUBSTEPS = 10  # 240 Hz physics integration


def _smoothstep(edge0, edge1, x):
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def _smootherstep(edge0, edge1, x):
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def raw_velocity_profile(frame_f: float) -> float:
    """
    Target velocity (m/s) as a smooth C2 function of continuous frame number (1..360):
      Scene A (1..48):    Stationary engine start (0 m/s)
      Scene B (49..116):  Aggressive launch acceleration (0 -> 28.5 m/s)
      Scene C (117..174): High-speed straight peak (28.5 -> 31.5 m/s) then trail-braking into S-bend (19.0 m/s)
      Scene D (175..248): Dynamic sweeping S-bend cornering (18.5..20.5 m/s)
      Scene E (249..306): Smooth progressive braking to a complete stop (20.5 -> 0.0 m/s)
      Scene F (307..360): Complete stationary stop at architectural overlook (0.0 m/s)
    """
    if frame_f <= 48.0 or frame_f >= 306.0:
        return 0.0

    # Launch acceleration (48 -> 122)
    if frame_f < 122.0:
        return 30.5 * _smootherstep(48.0, 122.0, frame_f)

    # High-speed cruise & pre-corner scrub (122 -> 175)
    if frame_f < 175.0:
        # Surge to 31.8 m/s around f=140, then smoothly trim to 19.2 m/s for S-bend entry
        bump = 1.6 * math.sin(math.pi * _smoothstep(122.0, 152.0, frame_f))
        drop = 11.3 * _smootherstep(145.0, 175.0, frame_f)
        return 30.5 + bump - drop

    # Cornering through S-bend (175 -> 248)
    if frame_f < 248.0:
        # Slight speed modulation through apexes (19.2 -> 17.8 -> 20.5 m/s)
        dip = -1.4 * math.sin(math.pi * _smoothstep(175.0, 220.0, frame_f))
        exit_surge = 1.5 * _smootherstep(220.0, 248.0, frame_f)
        return 19.2 + dip + exit_surge

    # Braking & stopping (248 -> 306)
    return 20.7 * (1.0 - _smootherstep(248.0, 306.0, frame_f))


def solve_vehicle_dynamics(target_stop_s: float = 232.0):
    """
    Integrates the complete vehicle physics simulation at 240 Hz (10 substeps/frame).
    Automatically normalizes velocity scale slightly so the vehicle stops at exact
    `target_stop_s = 232.0 m` (right in front of the Scene F Architectural Overlook!),
    and hits the S-bend (s = 115..196 m) squarely during Scene D!
    Returns per-frame state dict for frames 1..360.
    """
    dt = 1.0 / (FPS * SUBSTEPS)

    # First pass: compute raw total distance so we can hit target_stop_s exactly!
    s_raw = 0.0
    for f in range(FRAME_START, FRAME_END):
        for sub in range(SUBSTEPS):
            ff = f + (sub + 0.5) / SUBSTEPS
            s_raw += raw_velocity_profile(ff) * dt
    v_scale = target_stop_s / max(1e-6, s_raw)

    # Second-order damped spring-damper chassis states
    pitch = 0.0
    pitch_v = 0.0
    roll = 0.0
    roll_v = 0.0
    heave = 0.0
    heave_v = 0.0

    # Wheel cumulative spin angles & previous world hub positions
    wheel_spin = {c: 0.0 for c in WHEEL_SPECS}
    prev_wheel_world = {}

    s = 0.0
    v_prev = 0.0
    states = {}

    # Initialize wheel world positions at s=0
    p0, T0, R0, psi0, kap0 = TRACK.sample(0.0)
    for c, spec in WHEEL_SPECS.items():
        prev_wheel_world[c] = p0 + R0 * spec["x"] + T0 * spec["y"]

    for frame in range(FRAME_START, FRAME_END + 1):
        for sub in range(SUBSTEPS):
            ff = (frame - 1) + (sub + 0.5) / SUBSTEPS if frame > 1 else 1.0
            v = raw_velocity_profile(ff) * v_scale
            if frame == 1 and sub == 0:
                v = 0.0
            a_long = (v - v_prev) / dt
            v_prev = v

            # Advance arc-length position along track
            if frame > 1:
                s += v * dt

            pos, T, R, psi, kappa = TRACK.sample(s)

            # Exact Ackermann front-wheel steering angles
            # Formula verified: delta(side) = atan(L * kappa / (1 + side * kappa * W/2))
            steer_angles = {}
            for c, spec in WHEEL_SPECS.items():
                if spec["is_front"]:
                    half_track = abs(spec["x"])
                    denom = max(0.25, 1.0 + spec["side"] * kappa * half_track)
                    steer_angles[c] = math.atan((WHEELBASE * kappa) / denom)
                else:
                    steer_angles[c] = 0.0

            # Exact per-wheel arc-length rotation integration!
            for c, spec in WHEEL_SPECS.items():
                w_pos = pos + R * spec["x"] + T * spec["y"]
                d_vec = w_pos - prev_wheel_world[c]
                # Wheel heading direction (includes front steering angle!)
                ang_w = psi + steer_angles[c]
                T_w = Vector((-math.sin(ang_w), math.cos(ang_w), 0.0))
                ds_wheel = d_vec.dot(T_w)
                # Right-hand rule verified: rolling forward (+Y) = NEGATIVE rotation around local +X!
                wheel_spin[c] -= ds_wheel / spec["radius"]
                prev_wheel_world[c] = w_pos

            # Chassis spring-damper physics (natural frequencies ~1.8 Hz pitch/roll, damping zeta=0.65)
            # Longitudinal weight transfer: accel (+a_long) -> positive pitch (+nose up squat); braking (-a_long) -> negative pitch (nose dive)
            target_pitch = max(-0.042, min(0.036, +0.0022 * a_long))
            # Lateral centripetal acceleration: a_lat = v^2 * kappa (+ on left turn -> positive roll leaning right/outward!)
            a_lat = (v * v) * kappa
            target_roll = max(-0.046, min(0.046, +0.0024 * a_lat))

            # Subtle road-compliance micro-heave & high-speed downforce squat
            road_bump = 0.0045 * math.sin(s * 0.42) * min(1.0, abs(v) / 8.0)
            aero_squat = -0.012 * ((v / 32.0) ** 2)
            # Braking/accel vertical CG drop
            target_heave = aero_squat + road_bump - 0.0012 * abs(a_long)

            # Spring-damper integration
            wn_p, z_p = 11.5, 0.58
            pitch_a = (wn_p ** 2) * (target_pitch - pitch) - 2.0 * z_p * wn_p * pitch_v
            pitch_v += pitch_a * dt
            pitch += pitch_v * dt

            wn_r, z_r = 12.0, 0.62
            roll_a = (wn_r ** 2) * (target_roll - roll) - 2.0 * z_r * wn_r * roll_v
            roll_v += roll_a * dt
            roll += roll_v * dt

            wn_h, z_h = 14.0, 0.55
            heave_a = (wn_h ** 2) * (target_heave - heave) - 2.0 * z_h * wn_h * heave_v
            heave_v += heave_a * dt
            heave += heave_v * dt

        # Scene A Twin-Turbo V8 Startup Shudder (frames 17..36)
        eng_heave = 0.0
        eng_roll = 0.0
        if 17 <= frame <= 38:
            t_eng = (frame - 17.0) / FPS
            env = math.exp(-t_eng * 3.8) * math.sin(min(1.0, t_eng * 12.0) * math.pi * 0.5)
            eng_heave = 0.0045 * env * math.sin(2.0 * math.pi * 13.5 * t_eng)
            eng_roll  = 0.0075 * env * math.cos(2.0 * math.pi * 11.0 * t_eng)
        elif 39 <= frame <= 48:
            # Subtle V8 idle rumble
            t_id = frame / FPS
            eng_heave = 0.0010 * math.sin(2.0 * math.pi * 10.0 * t_id)

        # Record frame snapshot
        pos, T, R, psi, kappa = TRACK.sample(s)
        states[frame] = {
            "s": s,
            "v": v,
            "a_long": a_long,
            "pos": pos.copy(),
            "T": T.copy(),
            "R": R.copy(),
            "psi": psi,
            "kappa": kappa,
            "pitch": pitch,
            "roll": roll + eng_roll,
            "heave": heave + eng_heave,
            "steer": dict(steer_angles),
            "spin": dict(wheel_spin),
        }

    return states


def _create_track_curve_visual(col_rig):
    """Creates an editable Blender NURBS/Poly curve visualizing the exact driving path."""
    curve_data = bpy.data.curves.new("Track_DrivingPath_Curve", type="CURVE")
    curve_data.dimensions = "3D"
    spline = curve_data.splines.new("POLY")
    s_pts = [0.0 + i * 2.0 for i in range(125)]
    spline.points.add(len(s_pts) - 1)
    for i, s in enumerate(s_pts):
        p, _, _, _, _ = TRACK.sample(s)
        spline.points[i].co = (p.x, p.y, 0.02, 1.0)
    obj = bpy.data.objects.new("Track_DrivingPath", curve_data)
    obj.hide_render = True
    col_rig.objects.link(obj)
    return obj


def _keyframe_material_emission(mat, keyframes):
    """Keyframes Principled BSDF Emission Strength on a material across (frame, value) pairs."""
    bsdf = None
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            bsdf = n
            break
    if bsdf is None:
        return
    inp = bsdf.inputs["Emission Strength"]
    for f, val in keyframes:
        inp.default_value = val
        inp.keyframe_insert(data_path="default_value", frame=f)


def animate_vehicle_and_lights(master_ctrl, chassis_ctrl, wheel_rig, sw_pivot, headlight_spots, mats, col_rig):
    """
    Applies the complete solved physics trajectory to the vehicle rig, wheels,
    steering wheel, suspension, and dynamic exterior/interior lighting.
    Returns the solved per-frame states dict for camera direction & QC.
    """
    _create_track_curve_visual(col_rig)
    states = solve_vehicle_dynamics(target_stop_s=232.0)

    # Keyframe every frame for rock-solid sub-frame motion blur & zero spline overshoot!
    for f in range(FRAME_START, FRAME_END + 1):
        st = states[f]
        # 1. Master Vehicle Controller (exact road centerline X/Y, Z=0.000, heading yaw psi)
        master_ctrl.location = (st["pos"].x, st["pos"].y, 0.0)
        master_ctrl.rotation_euler = (0.0, 0.0, st["psi"])
        master_ctrl.keyframe_insert(data_path="location", frame=f)
        master_ctrl.keyframe_insert(data_path="rotation_euler", frame=f)

        # 2. Chassis Suspension Dynamics (pitch weight transfer, cornering roll, heave, V8 startup vibration)
        chassis_ctrl.location = (0.0, 0.0, st["heave"])
        chassis_ctrl.rotation_euler = (st["pitch"], st["roll"], 0.0)
        chassis_ctrl.keyframe_insert(data_path="location", frame=f)
        chassis_ctrl.keyframe_insert(data_path="rotation_euler", frame=f)

        # 3. Four Independent Wheels (Hub grounded at Z=radius, Front Ackermann Steering, Exact Arc-Length Spin)
        for c, rig in wheel_rig.items():
            # Wheel hub stays locked on road surface Z = radius!
            rig["hub"].location = (rig["spec"]["x"], rig["spec"]["y"], rig["spec"]["z"])
            rig["hub"].keyframe_insert(data_path="location", frame=f)

            # Front wheel steering
            if rig["steer"] is not None:
                rig["steer"].rotation_euler = (0.0, 0.0, st["steer"][c])
                rig["steer"].keyframe_insert(data_path="rotation_euler", frame=f)

            # Independent wheel spin around local X
            rig["spin"].rotation_euler = (st["spin"][c], 0.0, 0.0)
            rig["spin"].keyframe_insert(data_path="rotation_euler", frame=f)

        # 4. Interior Steering Wheel turns synchronously with front steering!
        avg_steer = 0.5 * (st["steer"]["FL"] + st["steer"]["FR"])
        sw_pivot.rotation_euler = (math.radians(-20.0), -avg_steer * 13.5, 0.0)
        sw_pivot.keyframe_insert(data_path="rotation_euler", frame=f)

    # 5. Dynamic Lighting & Cockpit Screen Choreography (Scene A Ignition + Scene E Braking!)
    _keyframe_material_emission(mats["led_drl"], [
        (1, 0.0), (10, 0.0), (16, 8.0), (24, 24.0), (360, 24.0)
    ])
    _keyframe_material_emission(mats["led_headlight"], [
        (1, 0.0), (14, 0.0), (26, 38.0), (360, 38.0)
    ])
    _keyframe_material_emission(mats["led_taillight"], [
        (1, 0.0), (12, 0.0), (22, 15.0), (360, 15.0)
    ])
    # Brake Lights & Center High-Mount Bar: ON during Scene A gear-select (f22..44) & BLAZING during Scene E braking (f248..308)!
    _keyframe_material_emission(mats["led_brake"], [
        (1, 0.2), (20, 0.2), (23, 42.0), (43, 42.0), (46, 0.3),
        (246, 0.3), (250, 52.0), (306, 52.0), (313, 0.3), (360, 0.3)
    ])
    # Digital Instrument Cluster & Dual LIS Infotainment Displays boot up in Scene A!
    for scr_key in ("screen_cluster", "screen_info_top", "screen_info_bot"):
        _keyframe_material_emission(mats[scr_key], [
            (1, 0.0), (13, 0.0), (24, 5.2), (360, 5.2)
        ])

    # Real Headlight Spot Light Beams keyframed ON in Scene A
    for sp_obj in headlight_spots:
        sp_obj.parent = chassis_ctrl
        for f, energy in [(1, 0.0), (14, 0.0), (28, 3200.0), (360, 3200.0)]:
            sp_obj.data.energy = energy
            sp_obj.data.keyframe_insert(data_path="energy", frame=f)

    return states


def _make_camera(name, focal_mm, fstop, col_cam):
    cd = bpy.data.cameras.new(name + "_Data")
    cd.lens = focal_mm
    cd.sensor_width = 36.0
    cd.clip_start = 0.1
    cd.clip_end = 1200.0
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    co = bpy.data.objects.new(name, cd)
    col_cam.objects.link(co)
    return co


def _bind_track_camera(cam_obj, target_obj):
    con = cam_obj.constraints.new("TRACK_TO")
    con.target = target_obj
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    cam_obj.data.dof.focus_object = target_obj


def build_cinematic_cameras(col_cam, col_rig, master_ctrl, states):
    """
    Constructs all 7 animated cinematic cameras requested for the commercial:
      1. CAM_01_FrontTrack       (Scene A Engine Start + Scene C Front Approach)
      2. CAM_02_LowSideAccel     (Scene B Low-Angle Side Tracking during Acceleration)
      3. CAM_03_RearTrack        (Scene E Rear Tracking during Braking & Stopping)
      4. CAM_04_WheelCloseUp     (Scene B/C Tight Close-Up of Rotating 23" Forged Wheel & Caliper)
      5. CAM_05_Front3QDrive     (Scene D Front Three-Quarter Driving & S-Bend Cornering!)
      6. CAM_06_OverheadTrack    (Scene C Overhead Drone High-Speed Tracking)
      7. CAM_07_FinalOrbit       (Scene F Smooth Commercial Hero Orbit around Stationary Urus)
    Also creates Blender Timeline Camera Markers so the complete commercial auto-edits across all 7 shots!
    """
    # Dedicated Look-At Targets parented to master_ctrl
    tgt_center = bpy.data.objects.new("CAM_Target_Center", None)
    tgt_center.location = (0.0, 0.15, 0.88)
    col_rig.objects.link(tgt_center)
    tgt_center.parent = master_ctrl

    tgt_front = bpy.data.objects.new("CAM_Target_FrontNose", None)
    tgt_front.location = (0.0, 1.45, 0.78)
    col_rig.objects.link(tgt_front)
    tgt_front.parent = master_ctrl

    tgt_rear = bpy.data.objects.new("CAM_Target_RearTail", None)
    tgt_rear.location = (0.0, -1.65, 0.85)
    col_rig.objects.link(tgt_rear)
    tgt_rear.parent = master_ctrl

    tgt_wheel_fr = bpy.data.objects.new("CAM_Target_WheelFR", None)
    tgt_wheel_fr.location = (WHEEL_SPECS["FR"]["x"], WHEEL_SPECS["FR"]["y"], 0.42)
    col_rig.objects.link(tgt_wheel_fr)
    tgt_wheel_fr.parent = master_ctrl

    cams = {}

    # 1. CAM_01_FrontTrack — Front low 3/4 approach (used in Scene A Ignition f1..48 & Scene C Approach f117..144)
    cam1 = _make_camera("CAM_01_FrontTrack", focal_mm=46.0, fstop=4.5, col_cam=col_cam)
    _bind_track_camera(cam1, tgt_center)
    for f in range(FRAME_START, FRAME_END + 1):
        st = states[f]
        if f <= 48:
            # Subtle dramatic push-in & arc from front-right during Engine Start (shows full front fascia + Y-DRLs!)
            u = (f - 1.0) / 47.0
            fwd = 7.4 - 1.2 * u
            lat = 2.8 - 0.8 * u
            z_c = 1.04 - 0.14 * u
        else:
            # Dynamic front tracking ahead of the charging Urus!
            u = max(0.0, min(1.0, (f - 117.0) / 30.0))
            fwd = 8.0 - 1.2 * u
            lat = -2.0 + 1.0 * u
            z_c = 0.88 + 0.12 * u
        cpos = st["pos"] + st["T"] * fwd + st["R"] * lat + Vector((0, 0, z_c))
        cam1.location = cpos
        cam1.keyframe_insert(data_path="location", frame=f)
    cams["CAM_01_FrontTrack"] = cam1

    # 2. CAM_02_LowSideAccel — Low-angle side tracking hugging the asphalt during Scene B Acceleration (f49..92)
    cam2 = _make_camera("CAM_02_LowSideAccel", focal_mm=36.0, fstop=4.5, col_cam=col_cam)
    _bind_track_camera(cam2, tgt_center)
    for f in range(FRAME_START, FRAME_END + 1):
        st = states[f]
        u = max(0.0, min(1.0, (f - 49.0) / 45.0))
        fwd = -1.6 + 3.2 * u
        lat = 5.4 - 0.4 * math.sin(u * math.pi)
        z_c = 0.64 + 0.22 * u
        cpos = st["pos"] + st["T"] * fwd + st["R"] * lat + Vector((0, 0, z_c))
        cam2.location = cpos
        cam2.keyframe_insert(data_path="location", frame=f)
    cams["CAM_02_LowSideAccel"] = cam2

    # 3. CAM_04_WheelCloseUp — Tight dramatic close-up of the rotating 23" Front-Right Wheel, Caliper & Suspension (f93..116)
    cam4 = _make_camera("CAM_04_WheelCloseUp", focal_mm=65.0, fstop=4.0, col_cam=col_cam)
    _bind_track_camera(cam4, tgt_wheel_fr)
    for f in range(FRAME_START, FRAME_END + 1):
        st = states[f]
        u = max(0.0, min(1.0, (f - 93.0) / 24.0))
        fwd = WHEEL_SPECS["FR"]["y"] + 0.95 - 0.45 * u
        lat = WHEEL_SPECS["FR"]["x"] + 1.55
        z_c = 0.46 + 0.06 * u
        cpos = st["pos"] + st["T"] * fwd + st["R"] * lat + Vector((0, 0, z_c))
        cam4.location = cpos
        cam4.keyframe_insert(data_path="location", frame=f)
    cams["CAM_04_WheelCloseUp"] = cam4

    # 4. CAM_06_OverheadTrack — Sweeping high-angle drone tracking shot during Scene C High-Speed Straight (f145..174)
    cam6 = _make_camera("CAM_06_OverheadTrack", focal_mm=38.0, fstop=5.6, col_cam=col_cam)
    _bind_track_camera(cam6, tgt_center)
    for f in range(FRAME_START, FRAME_END + 1):
        st = states[f]
        u = max(0.0, min(1.0, (f - 145.0) / 30.0))
        fwd = -3.8 + 4.5 * u
        lat = -2.8 + 4.8 * u
        z_c = 7.4 - 1.4 * u
        cpos = st["pos"] + st["T"] * fwd + st["R"] * lat + Vector((0, 0, z_c))
        cam6.location = cpos
        cam6.keyframe_insert(data_path="location", frame=f)
    cams["CAM_06_OverheadTrack"] = cam6

    # 5. CAM_05_Front3QDrive — Dynamic Front Three-Quarter Driving Shot through Scene D S-Bend Cornering (f175..246)
    cam5 = _make_camera("CAM_05_Front3QDrive", focal_mm=44.0, fstop=5.0, col_cam=col_cam)
    _bind_track_camera(cam5, tgt_center)
    for f in range(FRAME_START, FRAME_END + 1):
        st = states[f]
        u = max(0.0, min(1.0, (f - 175.0) / 72.0))
        fwd = 6.2 - 0.4 * math.sin(u * math.pi)
        lat = 3.5 - 6.8 * _smoothstep(0.32, 0.72, u)
        z_c = 1.08 + 0.16 * math.sin(u * math.pi)
        cpos = st["pos"] + st["T"] * fwd + st["R"] * lat + Vector((0, 0, z_c))
        cam5.location = cpos
        cam5.keyframe_insert(data_path="location", frame=f)
    cams["CAM_05_Front3QDrive"] = cam5

    # 6. CAM_03_RearTrack — Dramatic Low Rear Three-Quarter Tracking Shot during Scene E Braking & Stopping (f247..306)
    cam3 = _make_camera("CAM_03_RearTrack", focal_mm=44.0, fstop=4.5, col_cam=col_cam)
    _bind_track_camera(cam3, tgt_rear)
    for f in range(FRAME_START, FRAME_END + 1):
        st = states[f]
        u = max(0.0, min(1.0, (f - 247.0) / 60.0))
        fwd = -7.0 + 1.4 * u
        lat = -2.3 + 0.8 * u
        z_c = 1.02 - 0.16 * u
        cpos = st["pos"] + st["T"] * fwd + st["R"] * lat + Vector((0, 0, z_c))
        cam3.location = cpos
        cam3.keyframe_insert(data_path="location", frame=f)
    cams["CAM_03_RearTrack"] = cam3

    # 7. CAM_07_FinalOrbit — Silky Smooth Commercial Hero Orbit around Stationary Urus in Scene F (f307..360)
    cam7 = _make_camera("CAM_07_FinalOrbit", focal_mm=46.0, fstop=4.0, col_cam=col_cam)
    _bind_track_camera(cam7, tgt_center)
    for f in range(FRAME_START, FRAME_END + 1):
        st = states[f]
        u = max(0.0, min(1.0, (f - 307.0) / 53.0))
        ang = math.radians(-142.0 + 106.0 * _smootherstep(0.0, 1.0, u))
        radius = 7.4 - 0.5 * u
        fwd = radius * math.cos(ang)
        lat = radius * math.sin(ang)
        z_c = 1.28 - 0.24 * _smoothstep(0.0, 1.0, u)
        cpos = st["pos"] + st["T"] * fwd + st["R"] * lat + Vector((0, 0, z_c))
        cam7.location = cpos
        cam7.keyframe_insert(data_path="location", frame=f)
    cams["CAM_07_FinalOrbit"] = cam7

    # Bind Seamless Timeline Camera Markers across the 6 Commercial Scenes!
    scene = bpy.context.scene
    scene.timeline_markers.clear()
    cuts = [
        (1,   "CUT_01_SceneA_EngineStart",  cam1),
        (49,  "CUT_02_SceneB_SideAccel",    cam2),
        (93,  "CUT_03_SceneB_WheelCloseUp", cam4),
        (117, "CUT_04_SceneC_FrontApproach", cam1),
        (145, "CUT_05_SceneC_Overhead",     cam6),
        (175, "CUT_06_SceneD_Cornering3Q",  cam5),
        (247, "CUT_07_SceneE_RearBraking",  cam3),
        (307, "CUT_08_SceneF_FinalOrbit",   cam7),
    ]
    for frame_cut, m_name, cam_obj in cuts:
        mk = scene.timeline_markers.new(m_name, frame=frame_cut)
        mk.camera = cam_obj

    scene.camera = cam1
    return cams
