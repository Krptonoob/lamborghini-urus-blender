# Lamborghini Urus — Photorealistic Animated Commercial (Blender 4.2 Cycles)

A fully procedural, editable **Blender 4.2 Cycles** automotive production of a **Lamborghini Urus** featuring real-world dimensions, multi-panel automotive surfacing, a luxury Nero/Giallo cockpit, 23" forged Taigete wheels with carbon-ceramic brakes, articulated double-wishbone/coilover suspension, a 240 Hz vehicle physics & Ackermann steering rig, and a complete 6-scene animated driving commercial.

![Hero Front 3/4](renders/stills/still_01_hero_front3q.png)

---

## Driving Commercial Video & Storyboard

- **Final Commercial Video:** [`lamborghini_urus_commercial.mp4`](lamborghini_urus_commercial.mp4) (`1280×720`, 24 fps, H.264, 14.8s, Cycles + OpenImageDenoise + AgX Punchy + Motion Blur)
- **Editable Blender Scene:** [`lamborghini_urus_commercial.blend`](lamborghini_urus_commercial.blend) (191 objects across 9 organized collections)

![12-Panel Commercial Storyboard](renders/qc/final_mp4_storyboard.png)

### Six-Scene Commercial Sequence
1. **Scene A — Engine Start (`f1–48`):** Stationary at the launch pavilion; Y-shaped LED DRLs, headlights, taillights, and cockpit displays ignite; brake lights tap during gear selection with V8 startup chassis vibration.
2. **Scene B — Acceleration (`f49–116`):** Smooth launch acceleration with rear squat weight transfer, exact circumference-locked wheel rotation, low-angle side tracking, and 23" wheel/caliper close-up.
3. **Scene C — High-Speed Driving (`f117–174`):** Peak speed (~140 km/h) along the proving-ground straight with front approach and overhead drone tracking, motion parallax, and Cycles shutter blur.
4. **Scene D — Cornering (`f175–246`):** Sweeping right-then-left S-bend with visible Ackermann front-wheel steering (`9.86°` inner / `9.17°` outer), synchronized cabin steering wheel rotation, outward body roll (`±2.73°`), and FIA apex curbing.
5. **Scene E — Braking & Stopping (`f247–306`):** Blazing crimson brake lights and 3rd roof brake strip ignite; progressive braking nose-dive (`-2.47°`), smooth wheel deceleration, and damped suspension settle.
6. **Scene F — Final Hero Orbit (`f307–360`):** Stationary golden-hour commercial orbit at the architectural overlook.

---

## High-Resolution 1920×1080 Stills

| Rear 3/4 Braking | Low-Angle Side Action |
| :---: | :---: |
| ![Rear Braking](renders/stills/still_02_rear_braking.png) | ![Side Action](renders/stills/still_03_side_action.png) |

| 23" Forged Wheel & 10-Piston Ceramic Brake | Luxury Nero/Giallo Cockpit |
| :---: | :---: |
| ![Wheel Detail](renders/stills/still_04_wheel_caliper_detail.png) | ![Interior Cockpit](renders/stills/still_05_luxury_interior_cockpit.png) |

---

## Repository Structure

```text
├── lamborghini_urus_commercial.blend   # Complete editable Blender 4.2 project
├── lamborghini_urus_commercial.mp4     # Final 1280x720 24fps H.264 commercial video
├── scripts/
│   ├── urus_specs.py                   # Real-world Urus dimensions, wheelbase & wheel specs
│   ├── generate_textures.py            # Generates all 13 external PBR & cockpit UI maps
│   ├── materials.py                    # Giallo Auge metallic clearcoat, carbon, leather, glass, LEDs
│   ├── build_body.py                   # Sculpted multi-panel exterior, 3D honeycomb mouth, Y-LEDs
│   ├── build_interior.py               # Luxury cabin, digital CORSA cluster, dual LIS screens, seats
│   ├── build_wheels_suspension.py      # 23" forged twin-Y rims, 3D tread tires, ceramic brakes, wishbones
│   ├── track_path.py                   # Shared C2-continuous proving-ground track spline & curvature
│   ├── build_environment.py            # Asphalt road, FIA curbs, launch pavilion, mountains, Nishita sky
│   ├── rig_and_animate.py              # 240 Hz vehicle dynamics solver, Ackermann steering, 7 cameras
│   ├── assemble_project.py             # Master scene builder + automated mechanical QC verification
│   └── render_deliverables.py          # Resumable Cycles + OIDN renderer for stills, angles & MP4
├── textures/                           # 13 external PBR & automotive UI textures
└── renders/
    ├── stills/                         # 5 full-HD 1920x1080 Cycles hero stills
    ├── angles/                         # 7 separate 1280x720 animated camera-angle renders
    └── qc/final_mp4_storyboard.png     # 12-panel storyboard extracted from final MP4
```

## Rebuilding or Re-Rendering Locally

Requires **Blender 4.2 LTS** (with Cycles + OpenImageDenoise), **Python 3 + Pillow** (for texture generation), and **FFmpeg** (for MP4 encoding):

```bash
# 1. Regenerate external PBR & UI textures
python3 scripts/generate_textures.py

# 2. Rebuild lamborghini_urus_commercial.blend and run mechanical QC
blender --background --python scripts/assemble_project.py

# 3. Render 1080p stills, 7 camera angles, and/or full driving animation MP4
blender --background --python scripts/render_deliverables.py -- --stills --angles
blender --background --python scripts/render_deliverables.py -- --animation --encode --res 1280x720 --samples 24 --step 1
```
