#!/usr/bin/env python3
"""
Resumable, chunked production deliverable renderer for the Lamborghini Urus Cinematic Commercial.
Supports:
  --stills                  : Renders 5 high-resolution 1920x1080 Cycles + OIDN + AgX stills
  --angles                  : Renders all 7 separate 1280x720 camera-angle showcases
  --animation               : Renders complete driving commercial frames across Scenes A-F (all 7 cuts)
  --encode                  : Encodes rendered frames into final 1280x720 24fps H.264 MP4 commercial
  --start-idx / --end-idx   : Optional batch slice for --animation (never hits command timeouts!)
  --skip-existing           : Automatically skips files already rendered on disk
"""

import argparse
import os
import subprocess
import sys
import time
import bpy

PROJECT_DIR = "/home/antigravity/lamborghini_urus"
BLEND_PATH = os.path.join(PROJECT_DIR, "lamborghini_urus_commercial.blend")
STILLS_DIR = os.path.join(PROJECT_DIR, "renders/stills")
ANGLES_DIR = os.path.join(PROJECT_DIR, "renders/angles")
FRAMES_DIR = os.path.join(PROJECT_DIR, "renders/frames")
VIDEO_PATH = os.path.join(PROJECT_DIR, "lamborghini_urus_commercial.mp4")

for d in (STILLS_DIR, ANGLES_DIR, FRAMES_DIR):
    os.makedirs(d, exist_ok=True)


def _setup_cycles(scene, res_x, res_y, samples, max_bounces=4, motion_blur=True, adaptive_thresh=0.03):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.use_persistent_data = True
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = adaptive_thresh
    scene.cycles.max_bounces = max_bounces
    scene.cycles.diffuse_bounces = min(2, max_bounces)
    scene.cycles.glossy_bounces = min(3, max_bounces)
    scene.cycles.transmission_bounces = min(4, max_bounces)
    scene.cycles.transparent_max_bounces = min(4, max_bounces)
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    scene.render.use_motion_blur = motion_blur
    scene.render.motion_blur_shutter = 0.45
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"
    scene.view_settings.exposure = 0.15


def render_stills(skip_existing=False, only_list=None):
    print("\n================ RENDERING HIGH-RES 1920x1080 STILLS ================", flush=True)
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    scene.timeline_markers.clear()
    _setup_cycles(scene, 1920, 1080, samples=24, max_bounces=4, motion_blur=True, adaptive_thresh=0.03)
    master = bpy.data.objects["URUS_MASTER_CTRL"]

    # Helper cameras for Wheel Detail & Luxury Interior Cockpit
    cd_w = bpy.data.cameras.new("Still_Wheel_CamData")
    cd_w.lens = 68.0
    cd_w.dof.use_dof = True
    cd_w.dof.aperture_fstop = 4.5
    cw = bpy.data.objects.new("Still_Wheel_Cam", cd_w)
    scene.collection.objects.link(cw)
    cw.parent = master
    cw.location = (-2.35, 2.15, 0.44)
    tgt_w = bpy.data.objects.new("Still_Wheel_Tgt", None)
    scene.collection.objects.link(tgt_w)
    tgt_w.parent = master
    tgt_w.location = (-0.855, 1.5015, 0.40)
    con_w = cw.constraints.new("TRACK_TO")
    con_w.target = tgt_w
    con_w.track_axis = "TRACK_NEGATIVE_Z"
    con_w.up_axis = "UP_Y"
    cd_w.dof.focus_object = tgt_w

    cd_i = bpy.data.cameras.new("Still_Interior_CamData")
    cd_i.lens = 22.0
    ci = bpy.data.objects.new("Still_Interior_Cam", cd_i)
    scene.collection.objects.link(ci)
    ci.parent = master
    ci.location = (0.14, -0.52, 1.18)
    tgt_i = bpy.data.objects.new("Still_Interior_Tgt", None)
    scene.collection.objects.link(tgt_i)
    tgt_i.parent = master
    tgt_i.location = (-0.15, 0.44, 0.96)
    con_i = ci.constraints.new("TRACK_TO")
    con_i.target = tgt_i
    con_i.track_axis = "TRACK_NEGATIVE_Z"
    con_i.up_axis = "UP_Y"

    jobs = [
        ("still_01_hero_front3q.png",          358, "CAM_07_FinalOrbit",  False),
        ("still_02_rear_braking.png",          275, "CAM_03_RearTrack",   True),
        ("still_03_side_action.png",            82, "CAM_02_LowSideAccel", True),
        ("still_04_wheel_caliper_detail.png",  358, "Still_Wheel_Cam",    False),
        ("still_05_luxury_interior_cockpit.png", 34, "Still_Interior_Cam", False),
    ]
    for fname, frm, cam_name, mb in jobs:
        if only_list and fname not in only_list:
            continue
        out = os.path.join(STILLS_DIR, fname)
        if skip_existing and os.path.exists(out):
            print(f"  [SKIP] {fname}", flush=True)
            continue
        scene.render.use_motion_blur = mb
        scene.frame_set(frm)
        scene.camera = bpy.data.objects[cam_name]
        scene.render.filepath = out
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"  [DONE] {fname} in {time.time()-t0:.1f}s", flush=True)


def render_angles(skip_existing=False):
    print("\n================ RENDERING ALL 7 SEPARATE CAMERA ANGLES ================", flush=True)
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    scene.timeline_markers.clear()
    _setup_cycles(scene, 1280, 720, samples=14, max_bounces=4, motion_blur=True, adaptive_thresh=0.04)

    angle_shots = [
        ("angle_01_front_track.png",       132, "CAM_01_FrontTrack"),
        ("angle_02_low_side_accel.png",     78, "CAM_02_LowSideAccel"),
        ("angle_03_rear_track.png",        274, "CAM_03_RearTrack"),
        ("angle_04_wheel_closeup.png",     105, "CAM_04_WheelCloseUp"),
        ("angle_05_front_3q_cornering.png", 228, "CAM_05_Front3QDrive"),
        ("angle_06_overhead_track.png",    156, "CAM_06_OverheadTrack"),
        ("angle_07_final_orbit.png",       355, "CAM_07_FinalOrbit"),
    ]
    for fname, frm, cam_name in angle_shots:
        out = os.path.join(ANGLES_DIR, fname)
        if skip_existing and os.path.exists(out):
            print(f"  [SKIP] {fname}", flush=True)
            continue
        t0 = time.time()
        scene.frame_set(frm)
        scene.camera = bpy.data.objects[cam_name]
        scene.render.filepath = out
        bpy.ops.render.render(write_still=True)
        print(f"  [DONE] {fname} ({cam_name} @ f={frm}) in {time.time()-t0:.1f}s", flush=True)


def render_animation_batch(res_x, res_y, samples, step, start_idx, end_idx, skip_existing=True):
    print(f"\n================ ANIMATION BATCH [{start_idx}..{end_idx}] ({res_x}x{res_y}, {samples} spp, step={step}) ================", flush=True)
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    _setup_cycles(scene, res_x, res_y, samples=samples, max_bounces=3, motion_blur=True, adaptive_thresh=0.05)

    frames = list(range(scene.frame_start, scene.frame_end + 1, step))
    hi = min(len(frames), end_idx) if end_idx is not None else len(frames)
    t_start = time.time()
    rendered_cnt = 0
    for idx in range(start_idx, hi):
        frm = frames[idx]
        out_path = os.path.join(FRAMES_DIR, f"frame_{idx:04d}.png")
        if skip_existing and os.path.exists(out_path):
            continue
        scene.frame_set(frm)
        active_cam = None
        best_mf = -1
        for mk in scene.timeline_markers:
            if mk.camera and mk.frame <= frm and mk.frame >= best_mf:
                best_mf = mk.frame
                active_cam = mk.camera
        if active_cam is not None:
            scene.camera = active_cam
        scene.render.filepath = out_path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        rendered_cnt += 1
        dt = time.time() - t0
        if rendered_cnt % 5 == 0 or idx == start_idx or idx == hi - 1:
            elapsed = time.time() - t_start
            rem = (elapsed / max(1, rendered_cnt)) * (hi - idx - 1)
            print(f"  [{idx+1:3d}/{len(frames)}] f={frm:3d} ({scene.camera.name}) {dt:.1f}s | batch elapsed {elapsed/60:.1f}m, eta {rem/60:.1f}m", flush=True)


def encode_video(step):
    in_fps = 24.0 / float(step)
    vf_chain = "scale=1280:720:flags=lanczos,unsharp=3:3:0.30:3:3:0.0"
    if step > 1:
        # Smooth optical-flow interpolation to 24fps with automatic scene-change detection at camera cuts!
        vf_chain = f"minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=fdiff,{vf_chain}"
    cmd = [
        "ffmpeg", "-y",
        "-framerate", str(in_fps),
        "-i", os.path.join(FRAMES_DIR, "frame_%04d.png"),
        "-vf", vf_chain,
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "17",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        VIDEO_PATH,
    ]
    print("Encoding final MP4:", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)
    print(f"Saved final driving commercial video: {VIDEO_PATH} ({os.path.getsize(VIDEO_PATH)//1024} KB)", flush=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--stills", action="store_true")
    parser.add_argument("--only-stills", default="")
    parser.add_argument("--angles", action="store_true")
    parser.add_argument("--animation", action="store_true")
    parser.add_argument("--encode", action="store_true")
    parser.add_argument("--skip-existing", action="store_true")
    parser.add_argument("--res", default="640x360")
    parser.add_argument("--samples", type=int, default=8)
    parser.add_argument("--step", type=int, default=3)
    parser.add_argument("--start-idx", type=int, default=0)
    parser.add_argument("--end-idx", type=int, default=None)
    args = parser.parse_args(argv)

    if args.stills:
        only_list = [x.strip() for x in args.only_stills.split(",") if x.strip()] if args.only_stills else None
        render_stills(skip_existing=args.skip_existing, only_list=only_list)
    if args.angles:
        render_angles(skip_existing=args.skip_existing)
    if args.animation:
        w, h = [int(x) for x in args.res.lower().split("x")]
        render_animation_batch(w, h, args.samples, args.step, args.start_idx, args.end_idx, skip_existing=args.skip_existing)
    if args.encode:
        encode_video(args.step)


if __name__ == "__main__":
    main()
