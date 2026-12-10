#!/usr/bin/env python3
"""
Spot 6 — Conclusion corporate HelloLead
3s, 16:9 Full HD. Pipeline publicité -> confirmation, convergence et coche verte,
logo HelloLead. Aucun dialogue.
"""
import os
import math
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1920, 1080
FPS = 30
DURATION = 3.0
FRAMES = int(FPS * DURATION)

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)

HL_BLUE = (45, 127, 240)
HL_BLUE_SOFT = (105, 174, 255)
HL_BLUE_GLOW = (67, 145, 255)
HL_GREEN = (16, 185, 129)
HL_GREEN_SOFT = (52, 211, 153)
HL_WHITE = (248, 250, 252)
HL_MUTE = (177, 190, 209)
HL_LINE = (103, 116, 139)
BG_TOP = (9, 14, 27)
BG_BOT = (23, 32, 54)

def clamp(v, a, b):
    return max(a, min(b, v))

def lerp(a, b, e):
    return a + (b - a) * e

def smoothstep(a, b, x):
    s = clamp((x - a) / (b - a), 0, 1)
    return s * s * (3 - 2 * s)

def ease_out_cubic(x):
    x = clamp(x, 0, 1)
    return 1 - pow(1 - x, 3)

def ease_in_out(x):
    x = clamp(x, 0, 1)
    return 0.5 - 0.5 * math.cos(math.pi * x)

def ease_out_back(x, s=1.55):
    x = clamp(x, 0, 1)
    return 1 + (s + 1) * pow(x - 1, 3) + s * pow(x - 1, 2)

def background(t):
    bg = Image.new("RGB", (W, H), BG_BOT)
    pix = bg.load()
    cx, cy = W // 2, 470
    max_d = math.hypot(cx, H)
    for y in range(H):
        vy = y / H
        br = int(BG_TOP[0] + (BG_BOT[0] - BG_TOP[0]) * vy)
        bgc = int(BG_TOP[1] + (BG_BOT[1] - BG_TOP[1]) * vy)
        bb = int(BG_TOP[2] + (BG_BOT[2] - BG_TOP[2]) * vy)
        for x in range(0, W, 3):
            d = math.hypot(x - cx, y - cy) / max_d
            glow = math.exp(-d * d * 3.0)
            # bleu froid au centre, très contenu
            r = int(br + 9 * glow)
            g = int(bgc + 20 * glow)
            b = int(bb + 37 * glow)
            for xx in range(x, min(x + 3, W)):
                pix[xx, y] = (r, g, b)
    out = bg.convert("RGBA")
    d = ImageDraw.Draw(out, "RGBA")
    # trame pointillée très discrète
    for yy in range(74, H, 58):
        for xx in range(74, W, 58):
            if (xx // 58 + yy // 58) % 3 == 0:
                d.ellipse([xx - 1, yy - 1, xx + 1, yy + 1], fill=(255, 255, 255, 13))
    # vignette douce
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    for y in range(H):
        edge = abs(y - H / 2) / (H / 2)
        vd.line([(0, y), (W, y)], fill=(0, 0, 0, int(46 * edge ** 1.8)))
    return Image.alpha_composite(out, vig)

# =====================================================================
# Icônes vectorielles des étapes
# =====================================================================
def draw_car(d, cx, cy, active):
    col = (248, 250, 252) if active else (190, 203, 222)
    red = (218, 0, 36) if active else (126, 52, 62)
    d.rounded_rectangle([cx - 34, cy + 2, cx + 34, cy + 18], radius=9, fill=red)
    d.polygon([(cx - 20, cy + 3), (cx - 10, cy - 13), (cx + 13, cy - 13), (cx + 24, cy + 3)], fill=red)
    d.polygon([(cx - 10, cy), (cx - 3, cy - 9), (cx + 10, cy - 9), (cx + 17, cy)], fill=(15, 23, 42, 175))
    d.ellipse([cx - 23, cy + 13, cx - 10, cy + 26], fill=(10, 15, 28), outline=col, width=2)
    d.ellipse([cx + 10, cy + 13, cx + 23, cy + 26], fill=(10, 15, 28), outline=col, width=2)

def draw_browser(d, cx, cy, active):
    line = (248, 250, 252) if active else (190, 203, 222)
    box = [cx - 32, cy - 21, cx + 32, cy + 24]
    d.rounded_rectangle(box, radius=7, outline=line, width=3)
    d.line([(box[0], cy - 8), (box[2], cy - 8)], fill=line, width=2)
    for i, x in enumerate([box[0] + 8, box[0] + 15, box[0] + 22]):
        d.ellipse([x - 1.7, cy - 15.5, x + 1.7, cy - 12.5], fill=line)
    d.line([(box[0] + 8, cy + 1), (box[0] + 25, cy + 1)], fill=line, width=2)
    d.line([(box[0] + 8, cy + 8), (box[0] + 19, cy + 8)], fill=line, width=2)
    d.rounded_rectangle([box[0] + 8, cy + 13, box[0] + 23, cy + 18], radius=2, fill=HL_BLUE if active else (74, 91, 117))

def draw_crm(d, cx, cy, active):
    line = (248, 250, 252) if active else (190, 203, 222)
    accent = HL_BLUE if active else (76, 96, 126)
    # cylindre base de données
    d.ellipse([cx - 26, cy - 23, cx + 26, cy - 8], outline=line, width=3)
    d.line([(cx - 26, cy - 15), (cx - 26, cy + 17)], fill=line, width=3)
    d.line([(cx + 26, cy - 15), (cx + 26, cy + 17)], fill=line, width=3)
    d.arc([cx - 26, cy + 5, cx + 26, cy + 29], start=0, end=180, fill=line, width=3)
    d.arc([cx - 26, cy - 11, cx + 26, cy + 10], start=0, end=180, fill=accent, width=2)
    # coche intégrée
    d.line([(cx - 8, cy + 3), (cx - 2, cy + 9), (cx + 13, cy - 7)], fill=HL_GREEN if active else (74, 105, 96), width=3, joint="curve")

def draw_headset(d, cx, cy, active):
    line = (248, 250, 252) if active else (190, 203, 222)
    accent = HL_BLUE_SOFT if active else (75, 96, 126)
    d.arc([cx - 27, cy - 25, cx + 27, cy + 29], start=205, end=335, fill=line, width=4)
    d.rounded_rectangle([cx - 31, cy - 2, cx - 17, cy + 17], radius=6, fill=accent)
    d.rounded_rectangle([cx + 17, cy - 2, cx + 31, cy + 17], radius=6, fill=accent)
    d.line([(cx + 29, cy + 13), (cx + 20, cy + 28), (cx + 7, cy + 28)], fill=line, width=3, joint="curve")
    d.ellipse([cx + 1, cy + 24, cx + 9, cy + 32], fill=line)

def draw_sms(d, cx, cy, active):
    accent = HL_BLUE if active else (75, 96, 126)
    line = (248, 250, 252) if active else (190, 203, 222)
    d.rounded_rectangle([cx - 31, cy - 24, cx + 31, cy + 17], radius=16, fill=accent)
    d.polygon([(cx - 12, cy + 14), (cx - 18, cy + 28), (cx + 6, cy + 16)], fill=accent)
    for dx in [-12, 0, 12]:
        d.ellipse([cx + dx - 2.4, cy - 6, cx + dx + 2.4, cy + 1], fill=line)

ICON_DRAWERS = [draw_car, draw_browser, draw_crm, draw_headset, draw_sms]
LABELS = ["PUBLICITÉ", "LANDING PAGE", "CRM", "CONSULTANT", "SMS"]
X_POS = [238, 600, 960, 1322, 1682]
NODE_Y = 408
CENTER = (960, 408)

def draw_node(base, d, i, t):
    appear = smoothstep(0.03 + i * 0.075, 0.28 + i * 0.075, t)
    if appear <= 0:
        return
    activate = smoothstep(0.30 + i * 0.145, 0.48 + i * 0.145, t)
    converge = ease_in_out((t - 0.72 - i * 0.024) / 0.36)
    alpha = int(255 * appear * (1 - smoothstep(0.82, 1.0, converge)))
    if alpha <= 0:
        return
    x = lerp(X_POS[i], CENTER[0], converge)
    y = lerp(NODE_Y, CENTER[1], converge) + (1 - appear) * (36 if i % 2 else -36)
    scale = (0.68 + 0.32 * appear) * (1 - 0.72 * smoothstep(0.55, 1.0, converge))
    r = int(52 * scale)
    # halo d'activation
    if activate > 0.05 and converge < 0.75:
        pulse = 0.5 + 0.5 * math.sin((t + i * 0.18) * 5.3)
        halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        hd = ImageDraw.Draw(halo)
        hd.ellipse([x - r - 24 - 8 * pulse, y - r - 24 - 8 * pulse, x + r + 24 + 8 * pulse, y + r + 24 + 8 * pulse],
                   fill=(45, 127, 240, int(38 + 32 * activate)))
        halo = halo.filter(ImageFilter.GaussianBlur(24))
        base.alpha_composite(halo)
        d = ImageDraw.Draw(base, "RGBA")
    # corps du nœud
    fill_col = (20, 31, 53, int(235 * appear))
    border_col = (93, 113, 143, int(210 * appear)) if activate < 0.55 else HL_BLUE_SOFT + (int(255 * appear),)
    d.ellipse([x - r, y - r, x + r, y + r], fill=fill_col, outline=border_col, width=max(2, int(3 * scale)))
    # anneau intérieur
    if activate > 0.05:
        ar = int(r * (0.78 + 0.06 * activate))
        d.ellipse([x - ar, y - ar, x + ar, y + ar], outline=(255, 255, 255, int(42 * activate)), width=1)
    # icône
    icon_active = activate > 0.38
    ICON_DRAWERS[i](d, x, y, icon_active)
    # label
    if converge < 0.65:
        label_alpha = int(235 * appear * (1 - smoothstep(0.35, 0.72, converge)))
        label = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(label, "RGBA")
        ld.text((x, y + r + int(25 * scale)), LABELS[i], font=font(max(13, int(17 * scale)), True),
                fill=(226, 232, 240, label_alpha), anchor="mm")
        base.alpha_composite(label)
        d = ImageDraw.Draw(base, "RGBA")

def draw_pipeline(base, d, t):
    # ligne de base
    y = NODE_Y
    fade = 1 - smoothstep(0.98, 1.20, t)
    if fade <= 0.01:
        return
    d.line([(X_POS[0], y), (X_POS[-1], y)], fill=HL_LINE + (int(105 * fade),), width=3)
    # progression lumineuse gauche -> droite
    progress = ease_in_out((t - 0.25) / 1.02)
    steps = 120
    for i in range(steps):
        p0, p1 = i / steps, (i + 1) / steps
        x0 = lerp(X_POS[0], X_POS[-1], p0)
        x1 = lerp(X_POS[0], X_POS[-1], p1)
        if x1 <= X_POS[0] + (X_POS[-1] - X_POS[0]) * progress:
            a = int((70 + 150 * p0) * fade)
            d.line([(x0, y), (x1, y)], fill=HL_BLUE_SOFT + (a,), width=3)
    # nœuds
    for i in range(5):
        draw_node(base, d, i, t)

def draw_particles(base, d, t):
    if t < 0.35 or t > 1.38:
        return d
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay, "RGBA")
    rng = random.Random(2026)
    for i in range(30):
        lane = i % 5
        phase = (t * 0.84 + rng.random() * 0.26 + lane * 0.055) % 1.0
        # trajectoire depuis le nœud vers le centre
        start_x = X_POS[lane]
        x = lerp(start_x, CENTER[0], ease_in_out(phase))
        y = lerp(NODE_Y, CENTER[1], ease_in_out(phase)) + math.sin(phase * math.pi) * (lane - 2) * 18
        a = int(180 * math.sin(phase * math.pi))
        od.ellipse([x - 2.4, y - 2.4, x + 2.4, y + 2.4], fill=(125, 211, 252, a))
    overlay = overlay.filter(ImageFilter.GaussianBlur(0.4))
    base.alpha_composite(overlay)
    return ImageDraw.Draw(base, "RGBA")

def draw_check(base, d, t):
    p = ease_out_cubic((t - 1.16) / 0.44)
    if p <= 0:
        return d
    cx, cy = CENTER[0], 342
    radius = 58 + 10 * ease_out_back(p, s=1.2) * (1 - smoothstep(0.78, 1.0, p))
    # halo vert discret (pré-composé avant collage)
    glow = (p * (1 - smoothstep(0.78, 1.0, p) * 0.35))
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo, "RGBA")
    hd.ellipse([cx - radius - 54, cy - radius - 54, cx + radius + 54, cy + radius + 54],
               fill=(16, 185, 129, int(54 * glow)))
    halo = halo.filter(ImageFilter.GaussianBlur(38))
    base.alpha_composite(halo)
    d = ImageDraw.Draw(base, "RGBA")
    # cercle et coche
    ring_overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring_overlay, "RGBA")
    rd.arc([cx - radius, cy - radius, cx + radius, cy + radius], -90, -90 + 360 * p,
           fill=HL_GREEN + (255,), width=13)
    cp = smoothstep(0.42, 1.0, p)
    if cp > 0:
        pts = [(cx - radius * 0.43, cy + radius * 0.03), (cx - radius * 0.12, cy + radius * 0.34),
               (cx + radius * 0.48, cy - radius * 0.32)]
        if cp < 0.43:
            q = cp / 0.43
            ex, ey = lerp(pts[0][0], pts[1][0], q), lerp(pts[0][1], pts[1][1], q)
            rd.line([pts[0], (ex, ey)], fill=HL_GREEN + (255,), width=12, joint="curve")
        else:
            rd.line(pts[:2], fill=HL_GREEN + (255,), width=12, joint="curve")
            q = (cp - 0.43) / 0.57
            ex, ey = lerp(pts[1][0], pts[2][0], q), lerp(pts[1][1], pts[2][1], q)
            rd.line([pts[1], (ex, ey)], fill=HL_GREEN + (255,), width=12, joint="curve")
    base.alpha_composite(ring_overlay)
    return ImageDraw.Draw(base, "RGBA")

def draw_logo_and_copy(base, d, t):
    # filet lumineux
    line_p = ease_in_out((t - 1.78) / 0.42)
    if line_p > 0:
        half = int(210 * line_p)
        line_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ld = ImageDraw.Draw(line_layer, "RGBA")
        ld.rounded_rectangle([W // 2 - half, 626, W // 2 + half, 631], radius=3, fill=HL_BLUE + (int(235 * line_p),))
        base.alpha_composite(line_layer)
        d = ImageDraw.Draw(base, "RGBA")

    # Logo HelloLead : mot-symbole blanc, halo bleu
    p = ease_out_cubic((t - 1.56) / 0.45)
    if p > 0:
        f = font(108, True)
        text = "HelloLead"
        bbox = d.textbbox((0, 0), text, font=f)
        tw = bbox[2] - bbox[0]
        x = (W - tw) // 2 - bbox[0]
        rise = int((1 - p) * 34)
        y = 464 + rise
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        gd.text((x, y), text, font=f, fill=HL_BLUE_GLOW + (int(155 * p),))
        glow = glow.filter(ImageFilter.GaussianBlur(24))
        base.alpha_composite(glow)
        crisp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        cd = ImageDraw.Draw(crisp)
        cd.text((x, y), text, font=f, fill=(255, 255, 255, int(255 * p)))
        base.alpha_composite(crisp)

    # Texte final
    copy_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(copy_layer, "RGBA")
    p1 = ease_out_cubic((t - 1.91) / 0.32)
    if p1 > 0:
        text = "« De la publicité à la confirmation. »"
        f = font(37, True)
        bbox = cd.textbbox((0, 0), text, font=f)
        cd.text(((W - (bbox[2] - bbox[0])) // 2, 658 + int((1 - p1) * 16)), text, font=f,
                fill=HL_WHITE + (int(255 * p1),))
    p2 = ease_out_cubic((t - 2.05) / 0.34)
    if p2 > 0:
        text = "HelloLead transforme les opportunités en contacts qualifiés."
        f = font(23)
        bbox = cd.textbbox((0, 0), text, font=f)
        cd.text(((W - (bbox[2] - bbox[0])) // 2, 728 + int((1 - p2) * 16)), text, font=f,
                fill=HL_MUTE + (int(255 * p2),))
    base.alpha_composite(copy_layer)

def render_frame(t):
    base = background(t)
    d = ImageDraw.Draw(base, "RGBA")
    draw_pipeline(base, d, t)
    d = draw_check(base, d, t)
    draw_logo_and_copy(base, d, t)
    return base.convert("RGB")

os.makedirs("frames_conclusion", exist_ok=True)
for idx in range(FRAMES):
    t = idx / FPS
    frame = render_frame(t)
    frame.save(f"frames_conclusion/frame_{idx:03d}.png")
    if idx % 15 == 0:
        print(f"frame {idx}/{FRAMES} t={t:.2f}s")

print("Frames conclusion done")
