#!/usr/bin/env python3
"""
Generate high-resolution external PBR & UI textures for the Lamborghini Urus project.
Outputs all textures into /home/antigravity/lamborghini_urus/textures/.
"""

import math
import os
import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

TEX_DIR = "/home/antigravity/lamborghini_urus/textures"
os.makedirs(TEX_DIR, exist_ok=True)


def get_font(size: int, bold: bool = True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def make_lamborghini_shield():
    size = 1024
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Shield outer polygon (classic curved heraldic crest)
    pts_outer = []
    # Top edge slight arch
    for i in range(21):
        t = i / 20.0
        x = 180 + t * (844 - 180)
        y = 110 - 24 * math.sin(t * math.pi)
        pts_outer.append((x, y))
    # Right side curving to bottom point
    for i in range(1, 31):
        t = i / 30.0
        x = 844 - (844 - 512) * (t ** 1.85)
        y = 110 + (940 - 110) * (t ** 0.92)
        pts_outer.append((x, y))
    # Left side curving back up
    for i in range(1, 30):
        t = i / 30.0
        u = 1.0 - t
        x = 180 + (512 - 180) * (u ** 1.85)
        y = 110 + (940 - 110) * (u ** 0.92)
        pts_outer.append((x, y))

    # Gold border
    draw.polygon(pts_outer, fill=(214, 173, 72, 255))

    # Inner black shield (scaled 90% around center)
    cx, cy = 512, 480
    pts_inner = [((x - cx) * 0.89 + cx, (y - cy) * 0.89 + cy) for (x, y) in pts_outer]
    draw.polygon(pts_inner, fill=(14, 14, 16, 255))

    # Subtle gold inner hairline
    pts_line = [((x - cx) * 0.93 + cx, (y - cy) * 0.93 + cy) for (x, y) in pts_outer]
    draw.line(pts_line + [pts_line[0]], fill=(242, 210, 118, 255), width=6)

    # "LAMBORGHINI" header text
    font = get_font(54, bold=True)
    text = "LAMBORGHINI"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    draw.text(((size - tw) / 2, 168), text, fill=(232, 194, 92, 255), font=font)

    # Gold charging bull silhouette (stylized sculptural crest geometry)
    bull_body = [
        (330, 560), (370, 470), (455, 425), (545, 400), (630, 410),
        (690, 445), (710, 485), (675, 515), (635, 505), (605, 545),
        (635, 625), (670, 710), (635, 735), (585, 645), (545, 575),
        (485, 580), (440, 640), (400, 725), (360, 720), (390, 625),
        (355, 600), (305, 645), (275, 625), (315, 565)
    ]
    draw.polygon(bull_body, fill=(224, 184, 78, 255))

    # Bull head & horns
    bull_head = [
        (625, 415), (685, 385), (735, 415), (748, 458), (705, 488), (660, 468)
    ]
    draw.polygon(bull_head, fill=(238, 200, 96, 255))
    # Forward sweeping horns
    horn_1 = [(675, 392), (725, 330), (762, 318), (735, 355), (702, 404)]
    horn_2 = [(655, 398), (695, 345), (726, 335), (705, 368), (680, 410)]
    draw.polygon(horn_1, fill=(248, 220, 128, 255))
    draw.polygon(horn_2, fill=(220, 180, 82, 255))

    # Whipped tail
    draw.line([(335, 545), (285, 485), (295, 430), (345, 400)], fill=(230, 190, 85, 255), width=16)

    # Muscle highlights on bull
    draw.polygon([(465, 445), (575, 425), (615, 465), (520, 490)], fill=(248, 216, 118, 255))

    img.save(os.path.join(TEX_DIR, "lamborghini_shield.png"))


def make_badges():
    # Rear deck LAMBORGHINI script
    img = Image.new("RGBA", (2048, 384), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = get_font(165, bold=True)
    text = "L A M B O R G H I N I"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((2048 - tw) / 2, (384 - th) / 2 - 12), text, fill=(235, 238, 242, 255), font=font)
    img.save(os.path.join(TEX_DIR, "lamborghini_script.png"))

    # URUS badge
    img2 = Image.new("RGBA", (1024, 320), (0, 0, 0, 0))
    draw2 = ImageDraw.Draw(img2)
    font2 = get_font(180, bold=True)
    text2 = "U R U S"
    bbox2 = draw2.textbbox((0, 0), text2, font=font2)
    tw2, th2 = bbox2[2] - bbox2[0], bbox2[3] - bbox2[1]
    draw2.text(((1024 - tw2) / 2, (320 - th2) / 2 - 10), text2, fill=(235, 238, 242, 255), font=font2)
    img2.save(os.path.join(TEX_DIR, "urus_badge.png"))

    # Brake caliper script (black text on Giallo yellow)
    img3 = Image.new("RGBA", (1024, 256), (235, 178, 8, 255))
    draw3 = ImageDraw.Draw(img3)
    font3 = get_font(96, bold=True)
    text3 = "LAMBORGHINI"
    bbox3 = draw3.textbbox((0, 0), text3, font=font3)
    tw3, th3 = bbox3[2] - bbox3[0], bbox3[3] - bbox3[1]
    draw3.text(((1024 - tw3) / 2, (256 - th3) / 2 - 8), text3, fill=(14, 14, 16, 255), font=font3)
    img3.save(os.path.join(TEX_DIR, "caliper_logo.png"))


def draw_hexagon(draw, cx, cy, r, outline=None, fill=None, width=4):
    pts = []
    for k in range(6):
        ang = math.radians(60 * k - 30)
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    if fill:
        draw.polygon(pts, fill=fill)
    if outline:
        draw.line(pts + [pts[0]], fill=outline, width=width)


def make_dashboard_cluster():
    w, h = 2048, 768
    img = Image.new("RGB", (w, h), (8, 10, 14))
    draw = ImageDraw.Draw(img)

    # Subtle hexagonal tech grid background
    for gx in range(0, w + 80, 64):
        for gy in range(0, h + 80, 56):
            ox = gx + (32 if (gy // 56) % 2 else 0)
            draw_hexagon(draw, ox, gy, 24, outline=(18, 22, 28), width=1)

    # Top glowing amber/yellow header line
    draw.line([(120, 72), (w - 120, 72)], fill=(255, 190, 20), width=5)

    # Central Lamborghini hexagonal tachometer
    cx, cy = w // 2, h // 2 + 25
    draw_hexagon(draw, cx, cy, 290, outline=(45, 52, 62), fill=(12, 15, 20), width=6)
    draw_hexagon(draw, cx, cy, 265, outline=(255, 185, 15), width=4)

    # RPM arc segments
    for i in range(44):
        ang_deg = 150 + i * (240 / 43.0)
        ang = math.radians(ang_deg)
        r_in, r_out = 195, 245
        p1 = (cx + r_in * math.cos(ang), cy + r_in * math.sin(ang))
        p2 = (cx + r_out * math.cos(ang), cy + r_out * math.sin(ang))
        if i < 30:
            col = (255, 200, 30) if i < 24 else (255, 120, 15)
        elif i < 36:
            col = (255, 45, 25)
        else:
            col = (60, 20, 22)
        draw.line([p1, p2], fill=col, width=10)

    # RPM numbers 0..8
    f_num = get_font(34, bold=True)
    for n in range(9):
        ang = math.radians(150 + n * (240 / 8.0))
        tx = cx + 162 * math.cos(ang) - 10
        ty = cy + 162 * math.sin(ang) - 18
        col = (255, 60, 40) if n >= 7 else (235, 240, 245)
        draw.text((tx, ty), str(n), fill=col, font=f_num)

    # Digital speed & gear
    f_gear = get_font(120, bold=True)
    draw.text((cx - 42, cy - 88), "3", fill=(255, 205, 35), font=f_gear)
    f_spd = get_font(72, bold=True)
    draw.text((cx - 88, cy + 48), "118", fill=(248, 250, 255), font=f_spd)
    f_unit = get_font(26, bold=False)
    draw.text((cx - 42, cy + 128), "km/h", fill=(155, 165, 180), font=f_unit)

    # CORSA mode badge
    draw.rounded_rectangle([cx - 110, 92, cx + 110, 148], radius=10, fill=(220, 30, 20), outline=(255, 120, 60), width=3)
    f_mode = get_font(36, bold=True)
    draw.text((cx - 68, 102), "CORSA", fill=(255, 255, 255), font=f_mode)

    # Left telemetry panel
    lx, ly = 380, h // 2 + 25
    draw_hexagon(draw, lx, ly, 210, outline=(60, 72, 88), fill=(12, 16, 22), width=5)
    f_lbl = get_font(28, bold=True)
    draw.text((lx - 115, ly - 115), "TURBO BOOST", fill=(255, 190, 25), font=f_lbl)
    draw.text((lx - 90, ly - 55), "1.45 bar", fill=(240, 245, 255), font=get_font(44, bold=True))
    draw.rectangle([lx - 125, ly + 15, lx + 125, ly + 42], fill=(28, 34, 42))
    draw.rectangle([lx - 125, ly + 15, lx + 70, ly + 42], fill=(255, 185, 20))
    draw.text((lx - 110, ly + 72), "OIL TEMP  94°C", fill=(170, 185, 200), font=get_font(26, bold=False))

    # Right telemetry panel (Navigation + torque split)
    rx, ry = w - 380, h // 2 + 25
    draw_hexagon(draw, rx, ry, 210, outline=(60, 72, 88), fill=(12, 16, 22), width=5)
    draw.text((rx - 120, ry - 115), "AWD TORQUE", fill=(255, 190, 25), font=f_lbl)
    # 4 wheel torque bars
    for wx, wy, pct in [(rx - 65, ry - 45, 0.45), (rx + 35, ry - 45, 0.55), (rx - 65, ry + 45, 0.75), (rx + 35, ry + 45, 0.85)]:
        draw.rectangle([wx, wy, wx + 32, wy + 55], outline=(100, 115, 135), width=2)
        bh = int(51 * pct)
        draw.rectangle([wx + 2, wy + 53 - bh, wx + 30, wy + 53], fill=(255, 190, 20))
    draw.text((rx - 90, ry + 115), "V8 BI-TURBO", fill=(200, 210, 225), font=get_font(26, bold=True))

    img.save(os.path.join(TEX_DIR, "dashboard_cluster.png"))


def make_infotainment():
    # Upper screen: dark sat-nav + Lamborghini telemetry
    w, h = 1024, 512
    img = Image.new("RGB", (w, h), (10, 13, 18))
    draw = ImageDraw.Draw(img)
    # Map grid lines
    for i in range(0, w, 64):
        draw.line([(i, 0), (i, h)], fill=(20, 26, 36), width=2)
    for j in range(0, h, 64):
        draw.line([(0, j), (w, j)], fill=(20, 26, 36), width=2)
    # Curved route highlight
    route = [(180, 460), (260, 360), (390, 290), (540, 250), (650, 170), (790, 90)]
    draw.line(route, fill=(255, 185, 20), width=14)
    draw.ellipse([374, 274, 406, 306], fill=(255, 255, 255), outline=(255, 140, 10), width=5)
    # Sidebar
    draw.rectangle([0, 0, 150, h], fill=(16, 20, 28))
    draw.line([(150, 0), (150, h)], fill=(255, 185, 20), width=3)
    f = get_font(28, bold=True)
    for idx, lbl in enumerate(["NAV", "CAR", "MEDIA", "TEL", "SET"]):
        y = 50 + idx * 88
        col = (255, 195, 25) if idx == 0 else (160, 175, 190)
        draw.text((28, y), lbl, fill=col, font=f)
    draw.text((200, 32), "SANT'AGATA CIRCUIT  •  4.2 KM", fill=(235, 240, 248), font=get_font(32, bold=True))
    img.save(os.path.join(TEX_DIR, "infotainment_upper.png"))

    # Lower screen: climate & chassis control
    img2 = Image.new("RGB", (w, h), (11, 13, 18))
    draw2 = ImageDraw.Draw(img2)
    draw2.rounded_rectangle([40, 40, 470, 472], radius=24, fill=(18, 22, 30), outline=(255, 185, 20), width=4)
    draw2.rounded_rectangle([554, 40, 984, 472], radius=24, fill=(18, 22, 30), outline=(255, 185, 20), width=4)
    f_temp = get_font(104, bold=True)
    draw2.text((115, 170), "21.0°", fill=(245, 248, 255), font=f_temp)
    draw2.text((628, 170), "21.5°", fill=(245, 248, 255), font=f_temp)
    f_sm = get_font(34, bold=True)
    draw2.text((155, 92), "DRIVER", fill=(255, 185, 20), font=f_sm)
    draw2.text((645, 92), "PASSENGER", fill=(255, 185, 20), font=f_sm)
    draw2.text((140, 360), "AUTO • A/C MAX", fill=(155, 170, 190), font=get_font(28, bold=False))
    draw2.text((650, 360), "SEAT COOLING", fill=(155, 170, 190), font=get_font(28, bold=False))
    img2.save(os.path.join(TEX_DIR, "infotainment_lower.png"))


def make_carbon_weave():
    size = 512
    albedo = Image.new("RGB", (size, size), (16, 17, 20))
    bump = Image.new("L", (size, size), 128)
    pa = albedo.load()
    pb = bump.load()
    cell = 16  # 2x2 twill repeat = 4 cells = 64px
    for y in range(size):
        cy = (y // cell) % 4
        fy = (y % cell) / float(cell)
        for x in range(size):
            cx = (x // cell) % 4
            fx = (x % cell) / float(cell)
            phase = (cx + cy) % 4
            is_warp = phase < 2
            if is_warp:
                # horizontal fiber highlight
                prof = math.sin(fx * math.pi)
                shade = int(20 + 28 * prof)
                bval = int(105 + 115 * prof)
            else:
                # vertical fiber highlight
                prof = math.sin(fy * math.pi)
                shade = int(12 + 20 * prof)
                bval = int(85 + 95 * prof)
            pa[x, y] = (shade, shade + 1, shade + 2)
            pb[x, y] = bval
    albedo.save(os.path.join(TEX_DIR, "carbon_weave_albedo.png"))
    bump.save(os.path.join(TEX_DIR, "carbon_weave_bump.png"))


def make_asphalt_textures():
    size = 1024
    rng = random.Random(42)
    alb = Image.new("RGB", (size, size), (28, 30, 33))
    rgh = Image.new("L", (size, size), 175)
    bmp = Image.new("L", (size, size), 128)

    pa, pr, pb = alb.load(), rgh.load(), bmp.load()
    for y in range(size):
        # Subtle longitudinal wear bands
        u = y / float(size)
        for x in range(size):
            v = x / float(size)
            wear = 0.5 + 0.5 * math.sin(v * math.pi * 2.0)
            n = rng.randint(-14, 14)
            speck = rng.randint(14, 34) if rng.random() < 0.04 else 0
            base = max(14, min(75, 29 + n + speck))
            pa[x, y] = (base, base + 1, base + 2)
            pr[x, y] = max(95, min(235, int(175 - 24 * wear + rng.randint(-18, 18))))
            pb[x, y] = max(0, min(255, 128 + n * 4 + speck * 2))

    # Slight smoothing on albedo/roughness so aggregate looks natural
    alb = alb.filter(ImageFilter.GaussianBlur(radius=0.6))
    rgh = rgh.filter(ImageFilter.GaussianBlur(radius=0.8))
    alb.save(os.path.join(TEX_DIR, "asphalt_albedo.png"))
    rgh.save(os.path.join(TEX_DIR, "asphalt_roughness.png"))
    bmp.save(os.path.join(TEX_DIR, "asphalt_bump.png"))


def make_tire_sidewall():
    size = 1024
    cx, cy = size // 2, size // 2
    img = Image.new("L", (size, size), 128)
    draw = ImageDraw.Draw(img)

    # Concentric sidewall ribs
    for r, val, w in [(485, 185, 6), (465, 105, 4), (430, 165, 5), (340, 175, 5), (315, 110, 4)]:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=val, width=w)

    # Radial serration ticks around middle band
    for deg in range(0, 360, 2):
        ang = math.radians(deg)
        p1 = (cx + 432 * math.cos(ang), cy + 432 * math.sin(ang))
        p2 = (cx + 462 * math.cos(ang), cy + 462 * math.sin(ang))
        draw.line([p1, p2], fill=165, width=2)

    # Molded sidewall text around the circle (PIRELLI / P ZERO / 285/35 ZR23)
    font = get_font(34, bold=True)
    labels = [
        ("P I R E L L I", 0),
        ("P   Z E R O", 90),
        ("285/35 ZR23", 180),
        ("LAMBORGHINI", 270),
    ]
    for text, base_deg in labels:
        # Render text into a small strip and place characters radially
        n = len(text)
        step = 3.2
        start = base_deg - (n - 1) * step / 2.0
        for idx, ch in enumerate(text):
            if ch == " ":
                continue
            ang_deg = start + idx * step
            ch_img = Image.new("L", (64, 64), 0)
            cd = ImageDraw.Draw(ch_img)
            cd.text((16, 12), ch, fill=245, font=font)
            rot = ch_img.rotate(-ang_deg - 90, resample=Image.BICUBIC, expand=True)
            rad = 385
            px = int(cx + rad * math.cos(math.radians(ang_deg)) - rot.width / 2)
            py = int(cy + rad * math.sin(math.radians(ang_deg)) - rot.height / 2)
            # Composite bright bump onto 128 base
            img.paste(235, (px, py), rot)

    img = img.filter(ImageFilter.GaussianBlur(radius=0.5))
    img.save(os.path.join(TEX_DIR, "tire_sidewall_bump.png"))


if __name__ == "__main__":
    print("Generating Lamborghini Urus textures...")
    make_lamborghini_shield()
    make_badges()
    make_dashboard_cluster()
    make_infotainment()
    make_carbon_weave()
    make_asphalt_textures()
    make_tire_sidewall()
    print("Done! Saved textures to:", TEX_DIR)
    for fn in sorted(os.listdir(TEX_DIR)):
        fp = os.path.join(TEX_DIR, fn)
        print(f"  {fn:30s} {os.path.getsize(fp)//1024:5d} KB")
