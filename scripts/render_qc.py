#!/usr/bin/env python3
"""
Fast QC Verification Pass (Post-Polish): verifies front fascia, Y-DRLs, honeycomb grille,
rear Y-taillights, LAMBORGHINI script, wide carbon diffuser, final hero framing, and interior cockpit!
"""

import os
import time
import bpy

BLEND_PATH = "/home/antigravity/lamborghini_urus/lamborghini_urus_commercial.blend"
QC_DIR = "/home/antigravity/lamborghini_urus/renders/qc"
os.makedirs(QC_DIR, exist_ok=True)


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene
    # Clear timeline camera markers in-memory (does not modify .blend!) so each explicit camera renders accurately
    scene.timeline_markers.clear()

    scene.render.resolution_x = 960
    scene.render.resolution_y = 540
    scene.cycles.samples = 20
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.035
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 4
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.render.use_motion_blur = True

    shots = [
        ("qc_v2_front3q.png",   34,  "CAM_01_FrontTrack"),
        ("qc_v2_rear.png",      275, "CAM_03_RearTrack"),
        ("qc_v2_hero.png",      358, "CAM_07_FinalOrbit"),
    ]

    for fname, frm, cam_name in shots:
        t0 = time.time()
        scene.frame_set(frm)
        scene.camera = bpy.data.objects[cam_name]
        scene.render.filepath = os.path.join(QC_DIR, fname)
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {fname} in {time.time() - t0:.2f}s")

    # Dedicated Interior Cockpit Shot (frame 34: Digital Cluster + Dual LIS Touchscreens ON!)
    scene.frame_set(34)
    cam_int_d = bpy.data.cameras.new("QC_Interior_CamData")
    cam_int_d.lens = 22.0
    cam_int = bpy.data.objects.new("QC_Interior_Cam", cam_int_d)
    bpy.context.scene.collection.objects.link(cam_int)
    master = bpy.data.objects["URUS_MASTER_CTRL"]
    cam_int.parent = master
    cam_int.location = (0.14, -0.52, 1.18)
    tgt = bpy.data.objects.new("QC_Int_Tgt", None)
    tgt.parent = master
    tgt.location = (-0.16, 0.45, 0.96)
    bpy.context.scene.collection.objects.link(tgt)
    con = cam_int.constraints.new("TRACK_TO")
    con.target = tgt
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    scene.camera = cam_int
    scene.render.filepath = os.path.join(QC_DIR, "qc_v2_interior.png")
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"Rendered qc_v2_interior.png in {time.time() - t0:.2f}s")


if __name__ == "__main__":
    main()
