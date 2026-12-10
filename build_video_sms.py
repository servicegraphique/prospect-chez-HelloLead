#!/usr/bin/env python3
"""
Spot 5 — Confirmation de la demande par SMS
4s, 16:9 Full HD. Fin d'appel consultant -> SMS instantané -> réponse OUI.
Aucun dialogue audible. Texte : « Une confirmation simple et sécurisée ».
"""
import os
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1920, 1080
FPS = 30
DURATION = 4.0
FRAMES = int(FPS * DURATION)

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)

def mono(size):
    return ImageFont.truetype(FONT_MONO, size)

HL_BLUE = (45, 127, 240)
HL_BLUE_DARK = (31, 95, 205)
HL_GREEN = (16, 185, 129)
HL_INK = (17, 24, 39)
HL_GRAY = (91, 100, 112)
HL_GRAY2 = (138, 147, 163)
HL_LINE = (229, 231, 235)

def clamp(v, a, b):
    return max(a, min(b, v))

def lerp(a, b, e):
    return a + (b - a) * e

def smoothstep(a, b, x):
    s = clamp((x - a) / (b - a), 0, 1)
    return s * s * (3 - 2 * s)

def ease_out_cubic(x):
    return 1 - pow(1 - clamp(x, 0, 1), 3)

def ease_in_out(x):
    x = clamp(x, 0, 1)
    return 0.5 - 0.5 * math.cos(math.pi * x)

def ease_out_back(x, s=1.8):
    x = clamp(x, 0, 1)
    return 1 + (s + 1) * pow(x - 1, 3) + s * pow(x - 1, 2)

def cover(path, target_w, target_h):
    im = Image.open(path).convert("RGB")
    scale = max(target_w / im.width, target_h / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.LANCZOS)
    x = (nw - target_w) // 2
    y = (nh - target_h) // 2
    return im.crop((x, y, x + target_w, y + target_h)), (nw, nh, x, y, scale)

def wrap_text(d, text, fnt, max_width):
    words = text.split()
    lines, line = [], ""
    for word in words:
        trial = (line + " " + word).strip()
        if d.textbbox((0, 0), trial, font=fnt)[2] <= max_width or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines

def draw_badge(d):
    d.rounded_rectangle([36, 36, 326, 84], radius=24, fill=(17, 24, 39, 220))
    d.text((56, 48), "●  PUBLICITÉ  •  4s", font=font(19, True), fill=(255, 255, 255))

# =====================================================================
# Phase A — fin d'appel consultante
# =====================================================================
close_neutral = Image.open("assets/consultant_close_neutral.jpg").convert("RGB")
close_talk = Image.open("assets/consultant_close_talk.jpg").convert("RGB")
mouth_mask = Image.new("L", close_neutral.size, 0)
_md = ImageDraw.Draw(mouth_mask)
_md.ellipse((895, 334, 1035, 390), fill=255)
mouth_mask = mouth_mask.filter(ImageFilter.GaussianBlur(10))

def mouth_open_amount(t):
    """Fin d'appel : la consultante conclut calmement, puis écoute."""
    on = smoothstep(0.10, 0.20, t) * (1 - smoothstep(0.92, 1.10, t))
    bumps = [
        (0.16, 0.055, 0.62),
        (0.31, 0.070, 0.92),
        (0.49, 0.074, 0.86),
        (0.68, 0.064, 0.68),
        (0.85, 0.045, 0.34),
    ]
    raw = sum(h * math.exp(-((t - c) / w) ** 2) for c, w, h in bumps)
    return clamp(math.tanh(raw * 1.22), 0, 1) * on

def animated_close(t):
    a = mouth_open_amount(t)
    if a <= 0.015:
        return close_neutral
    return Image.composite(close_talk, close_neutral, mouth_mask.point(lambda p: int(p * a)))

def frame_a(t):
    src = animated_close(t)
    p = ease_in_out(clamp(t / 1.10, 0, 1))
    zoom = 1.10 + 0.06 * p
    bw, bh = int(W * zoom), int(H * zoom)
    scale = max(bw / src.width, bh / src.height)
    nw, nh = int(src.width * scale), int(src.height * scale)
    resized = src.resize((nw, nh), Image.LANCZOS)
    bob = math.sin(t * 2.0) * 5
    cx = clamp(int(0.57 * (nw - bw)), 0, nw - bw)
    cy = clamp(int(0.14 * (nh - bh) + bob), 0, nh - bh)
    frame = resized.crop((cx, cy, cx + bw, cy + bh)).resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(frame, "RGBA")
    if t < 1.10:
        draw_badge(d)
    return frame

# =====================================================================
# Phase B/C — smartphone + SMS
# =====================================================================
phone_base, phone_map = cover("assets/prospect_phone_close2.jpg", W, H)
_, _, crop_x, crop_y, phone_scale = phone_map
# Coordonnées du panneau actif dans l'image source 1376x768
SRC_SCREEN = (559, 63, 819, 633)

def screen_rect():
    x0, y0, x1, y1 = SRC_SCREEN
    left = int(x0 * phone_scale) - crop_x
    top = int(y0 * phone_scale) - crop_y
    right = int(x1 * phone_scale) - crop_x
    bottom = int(y1 * phone_scale) - crop_y
    return left, top, right, bottom

def draw_status_bar(d, box, dark=False):
    left, top, right, bottom = box
    fg = (255, 255, 255) if dark else HL_INK
    d.text((left + 18, top + 10), "17:32", font=font(15, True), fill=fg)
    # signal
    sx = right - 84
    for i in range(4):
        hh = 5 + i * 4
        d.rounded_rectangle([sx + i * 7, top + 24 - hh, sx + i * 7 + 4, top + 24], radius=1, fill=fg)
    # wifi arc
    wx = right - 48
    d.arc([wx, top + 10, wx + 16, top + 26], 215, 325, fill=fg, width=2)
    d.arc([wx + 3, top + 13, wx + 13, top + 23], 215, 325, fill=fg, width=2)
    # battery
    bx = right - 24
    d.rounded_rectangle([bx, top + 12, bx + 18, top + 22], radius=3, outline=fg, width=2)
    d.rectangle([bx + 18, top + 15, bx + 21, top + 19], fill=fg)
    d.rectangle([bx + 3, top + 15, bx + 13, top + 19], fill=fg)

def rounded_mask(size, box, radius, feather=1.5):
    mask = Image.new("L", size, 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle(box, radius=radius, fill=255)
    if feather:
        mask = mask.filter(ImageFilter.GaussianBlur(feather))
    return mask

def draw_hellolead_mark(d, x, y, alpha=255):
    d.rounded_rectangle([x, y, x + 34, y + 34], radius=9, fill=HL_BLUE + (alpha,))
    d.text((x + 17, y + 17), "H", font=font(20, True), fill=(255, 255, 255, alpha), anchor="mm")

def draw_lock_ui(t, box):
    left, top, right, bottom = box
    sw, sh = right - left, bottom - top
    ui = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ui, "RGBA")
    # fond lockscreen : nuit bleu corporate
    for y in range(top, bottom):
        p = (y - top) / max(1, sh)
        col = (6 + int(12 * p), 16 + int(22 * p), 34 + int(34 * p), 255)
        d.line([(left, y), (right, y)], fill=col)
    draw_status_bar(d, box, dark=True)
    d.text(((left + right) // 2, top + 88), "17:32", font=font(72, True), fill=(255, 255, 255), anchor="mm")
    d.text(((left + right) // 2, top + 142), "mardi 10 décembre", font=font(16), fill=(210, 222, 238), anchor="mm")
    # notification SMS
    p = ease_out_cubic((t - 1.25) / 0.24)
    if p > 0:
        banner_h = 158
        banner_y = int(top + 188 - (1 - p) * (banner_h + 70))
        x0, x1 = left + 15, right - 15
        shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow)
        sd.rounded_rectangle([x0 + 3, banner_y + 7, x1 + 3, banner_y + banner_h + 7], radius=24, fill=(0, 0, 0, 95))
        shadow = shadow.filter(ImageFilter.GaussianBlur(12))
        ui = Image.alpha_composite(ui, shadow)
        d = ImageDraw.Draw(ui, "RGBA")
        d.rounded_rectangle([x0, banner_y, x1, banner_y + banner_h], radius=24, fill=(248, 250, 253, 246), outline=(255, 255, 255, 160), width=1)
        draw_hellolead_mark(d, x0 + 16, banner_y + 18, 255)
        d.text((x0 + 62, banner_y + 17), "HELLO LEAD", font=font(12, True), fill=HL_GRAY)
        d.text((x1 - 16, banner_y + 16), "maintenant", font=font(11), fill=HL_GRAY2, anchor="ra")
        body = "Votre demande C4 Business Électrique est bien reçue."
        for i, line in enumerate(wrap_text(d, body, font(15, True), x1 - x0 - 32)):
            d.text((x0 + 16, banner_y + 58 + i * 22), line, font=font(15, True), fill=HL_INK)
        d.text((x0 + 16, banner_y + 108), "Répondez OUI pour confirmer.", font=font(15, True), fill=HL_BLUE)
    # tap ripple à l'ouverture
    if 2.02 <= t <= 2.18:
        rt = (t - 2.02) / 0.16
        cx, cy = (left + right) // 2, int(top + 260)
        r = int(12 + rt * 58)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255, int(210 * (1 - rt))), width=4)
    return ui

def draw_messages_ui(t, box):
    left, top, right, bottom = box
    sw, sh = right - left, bottom - top
    ui = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ui, "RGBA")
    d.rounded_rectangle(box, radius=32, fill=(246, 248, 251, 255))
    draw_status_bar(d, box, dark=False)
    # header
    hy = top + 34
    d.line([(left, hy + 66), (right, hy + 66)], fill=HL_LINE, width=1)
    d.text((left + 18, hy + 22), "‹", font=font(34), fill=HL_BLUE, anchor="mm")
    draw_hellolead_mark(d, left + 44, hy + 18, 255)
    d.text((left + 88, hy + 16), "HelloLead", font=font(17, True), fill=HL_INK)
    d.text((left + 88, hy + 39), "SMS vérifié  •  réponse rapide", font=font(11), fill=HL_GRAY2)
    d.ellipse([right - 30, hy + 19, right - 12, hy + 37], fill=HL_GREEN)
    # fil de discussion
    bubble_in_y = hy + 92
    pop = max(0.0, ease_out_back((t - 2.18) / 0.24, s=1.35)) if t >= 2.18 else 0.0
    if pop > 0:
        msg = "Bonjour Thomas, votre demande C4 Business Électrique est bien reçue. Répondez OUI pour confirmer."
        max_w = int(sw * 0.72)
        lines = wrap_text(d, msg, font(13), max_w - 28)
        bubble_h = 24 + len(lines) * 20 + 14
        x0, y0 = left + 16, bubble_in_y
        x1 = x0 + max_w
        scale = 0.72 + 0.28 * min(1.0, pop)
        # pop par hauteur (évite toute distorsion du texte)
        d.rounded_rectangle([x0, y0, x1, y0 + int(bubble_h * scale)], radius=18, fill=(255, 255, 255), outline=HL_LINE, width=1)
        for i, line in enumerate(lines):
            d.text((x0 + 14, y0 + 12 + i * 20), line, font=font(13), fill=HL_INK)
        d.text((x0 + 2, y0 + int(bubble_h * scale) + 4), "reçu à 17:32", font=font(10), fill=HL_GRAY2)
    # saisie progressive de OUI
    typed = 0
    if t >= 2.42:
        typed = 1
    if t >= 2.52:
        typed = 2
    if t >= 2.62:
        typed = 3
    input_y = bottom - 60
    d.line([(left, input_y - 12), (right, input_y - 12)], fill=HL_LINE, width=1)
    d.rounded_rectangle([left + 14, input_y, right - 58, input_y + 38], radius=19, fill=(255, 255, 255), outline=HL_LINE, width=1)
    shown = "" if t >= 2.82 else ["", "O", "OU", "OUI"][typed]
    d.text((left + 28, input_y + 10), shown, font=font(15, True), fill=HL_INK if shown else HL_GRAY2)
    if not shown:
        d.text((left + 28, input_y + 10), "Message envoyé ✓" if t >= 2.82 else "Répondre…", font=font(14), fill=HL_GRAY2)
    send_active = typed == 3 and t < 2.82
    sx = right - 43
    d.ellipse([sx - 20, input_y - 1, sx + 20, input_y + 39], fill=HL_BLUE if send_active else (209, 217, 226))
    d.polygon([(sx - 7, input_y + 8), (sx + 13, input_y + 19), (sx - 7, input_y + 30), (sx - 2, input_y + 20)], fill=(255, 255, 255))
    if send_active and t < 2.78:
        pulse = 0.5 + 0.5 * math.sin((t - 2.62) * 18)
        d.ellipse([sx - 20 - pulse * 5, input_y - 1 - pulse * 5, sx + 20 + pulse * 5, input_y + 39 + pulse * 5], outline=HL_BLUE + (int(110 + 90 * pulse),), width=2)
    # envoi : bulle OUI à droite
    if t >= 2.82:
        p = ease_out_back((t - 2.82) / 0.24, s=1.7)
        bw, bh = 96, 50
        bx1 = right - 16
        by0 = bubble_in_y + 148
        bx0 = bx1 - int(bw * clamp(p, 0.4, 1.25))
        d.rounded_rectangle([bx0, by0, bx1, by0 + bh], radius=20, fill=HL_BLUE)
        d.text(((bx0 + bx1) // 2, by0 + 25), "OUI", font=font(21, True), fill=(255, 255, 255), anchor="mm")
        d.text((bx1 - 2, by0 + bh + 4), "Livré ✓✓" if t < 3.08 else "Confirmé ✓✓", font=font(10), fill=HL_GRAY2, anchor="ra")
    # confirmation
    if t >= 3.08:
        p = ease_out_back((t - 3.08) / 0.26, s=1.55)
        toast_w, toast_h = 226, 46
        tx = (left + right - toast_w) // 2
        ty = input_y - 128 - int((1 - clamp(p, 0, 1.1)) * 18)
        d.rounded_rectangle([tx, ty, tx + toast_w, ty + toast_h], radius=23, fill=(16, 185, 129, 242))
        d.ellipse([tx + 13, ty + 12, tx + 34, ty + 33], fill=(255, 255, 255, 230))
        d.line([(tx + 19, ty + 23), (tx + 24, ty + 28), (tx + 30, ty + 18)], fill=HL_GREEN, width=2, joint="curve")
        d.text((tx + 45, ty + 13), "Demande confirmée", font=font(13, True), fill=(255, 255, 255))
    return ui

def draw_phone_ui(t, box):
    left, top, right, bottom = box
    sw, sh = right - left, bottom - top
    if t < 2.17:
        return draw_lock_ui(t, box)
    # transition rapide notification -> messagerie
    if t < 2.28:
        p = ease_in_out((t - 2.17) / 0.11)
        return Image.blend(draw_lock_ui(2.17, box), draw_messages_ui(t, box), p)
    return draw_messages_ui(t, box)

def make_phone_frame(t):
    base = phone_base.copy().convert("RGBA")
    box = screen_rect()
    ui = draw_phone_ui(t, box)
    mask = rounded_mask((W, H), box, radius=32, feather=1.8)
    # ne colle l'UI que dans le cadre écran
    screen = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    screen.paste(ui, (0, 0), mask)
    # reflet subtil de la vitre
    reflection = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(reflection)
    rd.polygon([(box[0] + 25, box[1]), (box[0] + 135, box[1]), (box[0] + 55, box[3]), (box[0] - 55, box[3])], fill=(255, 255, 255, 22))
    screen = Image.alpha_composite(screen, Image.composite(reflection, Image.new("RGBA", (W, H), (0, 0, 0, 0)), mask))
    out = Image.alpha_composite(base, screen)
    return out.convert("RGB")

def frame_b(t):
    frame = make_phone_frame(t)
    # léger zoom avant vers le smartphone
    zoom = 1.035 + 0.025 * ease_in_out(clamp((t - 1.1) / 2.4, 0, 1))
    if zoom > 1.001:
        bw, bh = int(W * zoom), int(H * zoom)
        frame = frame.resize((bw, bh), Image.LANCZOS).crop(((bw - W) // 2, (bh - H) // 2, (bw + W) // 2, (bh + H) // 2))
    return frame

# =====================================================================
# Texte final
# =====================================================================
def add_final_text(frame, t):
    if t < 3.00:
        return frame
    fade = clamp((t - 3.00) / 0.42, 0, 1)
    frame = frame.convert("RGBA")
    veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(veil)
    for y in range(H):
        if y > H - 225:
            a = int(205 * (y - (H - 225)) / 225 * fade)
            vd.line([(0, y), (W, y)], fill=(8, 12, 28, a))
    frame = Image.alpha_composite(frame, veil)
    d = ImageDraw.Draw(frame, "RGBA")
    alpha = int(255 * fade)
    rise = int((1 - fade) * 18)
    # signature HelloLead
    f = font(25, True)
    tw = d.textbbox((0, 0), "HelloLead", font=f)[2]
    total = 38 + 13 + tw
    x = (W - total) // 2
    y = H - 176 + rise
    d.rounded_rectangle([x, y, x + 38, y + 38], radius=10, fill=HL_BLUE + (alpha,))
    d.text((x + 19, y + 19), "H", font=font(22, True), fill=(255, 255, 255, alpha), anchor="mm")
    d.text((x + 51, y + 2), "HelloLead", font=f, fill=(255, 255, 255, alpha))
    # texte
    txt = "« Une confirmation simple et sécurisée »"
    f_big = font(41, True)
    bbox = d.textbbox((0, 0), txt, font=f_big)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    px = (W - tw) // 2 - 34
    py = H - 119 + rise
    d.rounded_rectangle([px - 8, py - 13, px + tw + 44, py + th + 21], radius=24, fill=(17, 24, 39, int(228 * fade)))
    d.text((px + 28, py), txt, font=f_big, fill=(255, 255, 255, alpha))
    d.rounded_rectangle([px + 28, py + th + 12, px + 178, py + th + 17], radius=3, fill=HL_BLUE + (alpha,))
    return frame.convert("RGB")

# =====================================================================
os.makedirs("frames_sms", exist_ok=True)
for idx in range(FRAMES):
    t = idx / FPS
    if t < 1.10:
        frame = frame_a(t)
    elif t < 1.22:
        frame = Image.blend(frame_a(1.10), frame_b(t), ease_in_out((t - 1.10) / 0.12))
    else:
        frame = frame_b(t)
    frame = add_final_text(frame, t)
    frame.save(f"frames_sms/frame_{idx:03d}.png")
    if idx % 20 == 0:
        print(f"frame {idx}/{FRAMES} t={t:.2f}s")

print("Frames SMS done")
