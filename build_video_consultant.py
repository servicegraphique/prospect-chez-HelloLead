#!/usr/bin/env python3
"""
Spot 4 — Traitement de la demande par un consultant HelloLead
4s, 16:9 Full HD. Montage : large bureau -> fiche lead CRM + appel -> gros plan
consultant en écoute. Aucun dialogue.
"""
import os
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1920, 1080
FPS = 30
DURATION = 4.0
FRAMES = int(FPS * DURATION)  # 120

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)

def mono(size):
    return ImageFont.truetype(FONT_MONO, size)

def load_cover(path, target_w, target_h):
    im = Image.open(path).convert("RGB")
    scale = max(target_w / im.width, target_h / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.LANCZOS)
    x = (nw - target_w) // 2
    y = (nh - target_h) // 2
    return im.crop((x, y, x + target_w, y + target_h))

def clamp(v, a, b):
    return max(a, min(b, v))

def lerp(a, b, e):
    return a + (b - a) * e

def ease_out_cubic(x):
    return 1 - pow(1 - x, 3)

def ease_in_out(x):
    return 0.5 - 0.5 * math.cos(math.pi * x)

def ease_out_back(x, s=1.6):
    x = clamp(x, 0, 1)
    return 1 + (s + 1) * pow(x - 1, 3) + s * pow(x - 1, 2)

def star_points(cx, cy, r_out, r_in, rot=-math.pi/2):
    pts = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        a = rot + i * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

HL_BLUE = (45, 127, 240)
HL_BLUE_DARK = (31, 95, 205)
HL_INK = (17, 24, 39)
HL_GRAY = (91, 100, 112)
HL_GRAY2 = (138, 147, 163)
HL_LINE = (229, 231, 235)
HL_PANEL = (248, 250, 253)
CITROEN_RED = (218, 0, 36)
GREEN_OK = (16, 185, 129)

wide_img = Image.open("assets/consultant_wide_matching.jpg").convert("RGB")
close_neutral = Image.open("assets/consultant_close_neutral.jpg").convert("RGB")
close_talk = Image.open("assets/consultant_close_talk.jpg").convert("RGB")
print("wide", wide_img.size, "close", close_neutral.size, "talk", close_talk.size)

# ---------------------------------------------------------------------
# Animation réaliste de la bouche (sans audio)
# ---------------------------------------------------------------------
mouth_mask = Image.new("L", close_neutral.size, 0)
_md = ImageDraw.Draw(mouth_mask)
_md.ellipse((895, 334, 1035, 390), fill=255)
mouth_mask = mouth_mask.filter(ImageFilter.GaussianBlur(10))

def smoothstep(a, b, x):
    s = clamp((x - a) / (b - a), 0, 1)
    return s * s * (3 - 2 * s)

def mouth_open_amount(t):
    """Envelope quasi-phonémique : ouverture/fermeture naturelle en gros plan."""
    on = smoothstep(2.46, 2.56, t) * (1 - smoothstep(3.46, 3.58, t))
    if on <= 0:
        return 0.0
    bumps = [
        (2.50, 0.035, 0.42),
        (2.60, 0.040, 0.76),
        (2.71, 0.035, 0.50),
        (2.83, 0.052, 0.96),
        (2.97, 0.045, 0.66),
        (3.12, 0.056, 0.88),
        (3.27, 0.045, 0.48),
        (3.42, 0.035, 0.22),
    ]
    raw = sum(height * math.exp(-((t - center) / width) ** 2) for center, width, height in bumps)
    jitter = 0.08 * math.sin(2 * math.pi * 9.5 * (t - 2.46))
    return clamp(math.tanh(max(0.0, raw + jitter) * 1.18), 0, 1) * on

def animated_close(t):
    a = mouth_open_amount(t)
    if a <= 0.015:
        return close_neutral
    alpha = mouth_mask.point(lambda p: int(p * a))
    return Image.composite(close_talk, close_neutral, alpha)

def ken_burns(base, zoom0, zoom1, pan0, pan1, t, t0, t1):
    p = ease_in_out(clamp((t - t0) / (t1 - t0), 0, 1))
    zoom = lerp(zoom0, zoom1, p)
    bw, bh = int(W * zoom), int(H * zoom)
    scale = max(bw / base.width, bh / base.height)
    nw, nh = int(base.width * scale), int(base.height * scale)
    resized = base.resize((nw, nh), Image.LANCZOS)
    cx = clamp(int(lerp(pan0[0], pan1[0], p) * nw), 0, nw - bw)
    cy = clamp(int(lerp(pan0[1], pan1[1], p) * nh), 0, nh - bh)
    return resized.crop((cx, cy, cx + bw, cy + bh)).resize((W, H), Image.LANCZOS)

def crossfade(img_a, img_b, f):
    return Image.blend(img_a, img_b, f)

BADGE_FONT = font(19, True)
def draw_badge(draw):
    draw.rounded_rectangle([36, 36, 36+290, 36+48], radius=24, fill=(17, 24, 39, 215))
    draw.text((56, 48), "●  PUBLICITÉ  •  4s", font=BADGE_FONT, fill=(255, 255, 255))

# =====================================================================
# PHASE B — Écran CRM : fiche lead + appel
# =====================================================================
def crm_frame(t):
    page = Image.new("RGB", (W, H), HL_PANEL).convert("RGBA")
    d = ImageDraw.Draw(page, "RGBA")

    # ---- Chrome navigateur (slim) ----
    d.rectangle([0, 0, W, 40], fill=(16, 13, 10))
    d.rounded_rectangle([10, 6, 400, 40], radius=10, fill=(36, 31, 27))
    d.ellipse([24, 15, 36, 27], fill=(107, 124, 62))
    d.text((44, 12), "HelloLead – Thomas Martin", font=font(11), fill=(214, 208, 200))
    d.text((366, 12), "×", font=font(14), fill=(150, 143, 133))
    d.text((408, 10), "+", font=font(17), fill=(150, 143, 133))
    d.rectangle([0, 40, W, 88], fill=(36, 31, 27))
    d.text((20, 50), "←", font=font(17, True), fill=(150, 143, 133))
    d.text((56, 50), "→", font=font(17, True), fill=(150, 143, 133))
    d.text((94, 48), "⟳", font=font(17), fill=(214, 208, 200))
    d.rounded_rectangle([134, 46, 980, 82], radius=18, fill=(62, 56, 51))
    lx, ly = 152, 56
    d.rounded_rectangle([lx, ly+5, lx+15, ly+16], radius=2, fill=(216, 210, 203))
    d.arc([lx+2, ly-2, lx+13, ly+9], start=180, end=360, fill=(216, 210, 203), width=2)
    d.text((178, 54), "crm.hellolead.pro/admin/leads/5821", font=font(12), fill=(216, 210, 203))

    # ---- Topbar HelloLead ----
    d.rectangle([0, 88, W, 150], fill=(255, 255, 255))
    d.line([(0, 150), (W, 150)], fill=HL_LINE, width=1)
    d.text((64, 108), "HelloLead", font=font(21, True), fill=(17, 17, 17))
    for i in range(3):
        d.line([(330, 110+i*9), (350, 110+i*9)], fill=HL_GRAY, width=2)
    d.text((400, 113), "HelloLead", font=font(13), fill=HL_GRAY2)
    d.text((486, 113), " / Leads / ", font=font(13), fill=HL_GRAY2)
    d.text((576, 113), "Thomas Martin", font=font(13, True), fill=HL_BLUE)
    bx, by = 1656, 108
    d.arc([bx, by, bx+20, by+20], start=180, end=360, fill=HL_GRAY, width=2)
    d.rectangle([bx, by+10, bx+20, by+14], fill=HL_GRAY)
    d.line([(bx-2, by+19), (bx+22, by+19)], fill=HL_GRAY, width=2)
    d.ellipse([bx+12, by-4, bx+27, by+11], fill=(220, 38, 38))
    d.text((bx+19.5, by+3.5), "6", font=font(8, True), fill=(255, 255, 255), anchor="mm")
    d.ellipse([bx+46, by-4, bx+80, by+30], fill=HL_BLUE)
    d.text((bx+63, by+13), "SM", font=font(11, True), fill=(255, 255, 255), anchor="mm")

    # ================= CARTE GAUCHE — fiche lead =================
    LX0, LY0, LX1, LY1 = 70, 182, 690, 1008
    # ombre
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([LX0+4, LY0+8, LX1+4, LY1+8], radius=18, fill=(17, 24, 39, 55))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    page = Image.alpha_composite(page, sh)
    d = ImageDraw.Draw(page, "RGBA")
    d.rounded_rectangle([LX0, LY0, LX1, LY1], radius=18, fill=(255, 255, 255), outline=HL_LINE, width=1)

    # en-tête profil
    d.ellipse([LX0+36, LY0+40, LX0+128, LY0+132], fill=HL_BLUE)
    d.text((LX0+82, LY0+86), "TM", font=font(31, True), fill=(255, 255, 255), anchor="mm")
    d.text((LX0+150, LY0+42), "Thomas Martin", font=font(27, True), fill=HL_INK)
    d.text((LX0+150, LY0+78), "thomas.martin@mail.fr", font=font(12), fill=HL_GRAY2)
    # pill statut
    calling = t >= 1.32
    pill_txt = "●  En cours — en appel" if calling else "●  Nouveau — à rappeler"
    pill_col = GREEN_OK if calling else HL_BLUE
    ptxt = font(12, True)
    pw = d.textbbox((0, 0), pill_txt, font=ptxt)[2] + 28
    pill_fill = tuple(int(lerp(255, c, 0.16)) for c in pill_col)      # teinte claire pré-mélangée
    pill_text = tuple(int(lerp(c, 0, 0.22)) for c in pill_col)        # texte foncé
    d.rounded_rectangle([LX0+150, LY0+102, LX0+150+pw, LY0+128], radius=13, fill=pill_fill)
    d.text((LX0+164, LY0+105), pill_txt, font=ptxt, fill=pill_text)

    d.line([(LX0+30, LY0+160), (LX1-30, LY0+160)], fill=HL_LINE, width=1)

    # infos
    rows = [
        ("V É H I C U L E", "C4 Business Électrique · 156 ch"),
        ("B U D G E T", "27 900 €  ·  LOA 179 €/mois"),
        ("T É L É P H O N E", "06 42 17 89 03"),
        ("C O D E   P O S T A L", "75011 Paris"),
        ("S O U R C E", "Formulaire Citroën C4 · il y a 12 min"),
    ]
    iy = LY0 + 182
    for label, value in rows:
        d.text((LX0+32, iy), label, font=font(10, True), fill=HL_GRAY2)
        d.text((LX0+32, iy+20), value, font=font(16, True), fill=HL_INK)
        iy += 74

    d.line([(LX0+30, iy-6), (LX1-30, iy-6)], fill=HL_LINE, width=1)

    # historique
    d.text((LX0+32, iy+8), "H I S T O R I Q U E", font=font(10, True), fill=HL_GRAY2)
    tx = LX0 + 42
    d.line([(tx, iy+40), (tx, iy+118)], fill=HL_LINE, width=2)
    for j, (hh, txt) in enumerate([("09:41", "Formulaire validé — C4 Business Électrique"),
                                   ("09:41", "Lead créé, assigné à Sophie Marchand")]):
        yy = iy + 34 + j * 42
        d.ellipse([tx-6, yy, tx+6, yy+12], fill=HL_BLUE)
        d.text((tx+18, yy-3), hh, font=font(11, True), fill=HL_GRAY2)
        d.text((tx+64, yy-3), txt, font=font(11), fill=HL_GRAY)

    # ================= CARTE DROITE — appel =================
    RX0, RY0, RX1, RY1 = 730, 182, 1850, 1008
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([RX0+4, RY0+8, RX1+4, RY1+8], radius=18, fill=(17, 24, 39, 55))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    page = Image.alpha_composite(page, sh)
    d = ImageDraw.Draw(page, "RGBA")
    d.rounded_rectangle([RX0, RY0, RX1, RY1], radius=18, fill=(255, 255, 255), outline=HL_LINE, width=1)

    if not calling:
        # ---------- État « prêt à appeler » ----------
        d.text((RX0+40, RY0+34), "A P P E L   D U   P R O S P E C T", font=font(11, True), fill=HL_GRAY2)
        # gros bouton téléphone
        cyc, cxr = RY0+330, (RX0+RX1)//2
        pulse = 0.5 + 0.5 * math.sin(t * 5)
        d.ellipse([cxr-118-pulse*10, cyc-118-pulse*10, cxr+118+pulse*10, cyc+118+pulse*10],
                  outline=HL_BLUE + (int(60+80*pulse),), width=3)
        d.ellipse([cxr-104, cyc-104, cxr+104, cyc+104], fill=HL_BLUE)
        # combiné (arc + deux pastilles)
        d.arc([cxr-52, cyc-52, cxr+52, cyc+52], start=130, end=410, fill=(255, 255, 255), width=17)
        d.ellipse([cxr-66, cyc-12, cxr-18, cyc+34], fill=(255, 255, 255))
        d.ellipse([cxr+20, cyc-32, cxr+66, cyc+14], fill=(255, 255, 255))
        d.text((cxr, cyc+148), "Thomas Martin", font=font(29, True), fill=HL_INK, anchor="mm")
        d.text((cxr, cyc+188), "06 42 17 89 03", font=mono(23), fill=HL_GRAY, anchor="mm")
        # CTA
        bw, bh = 330, 58
        bx0, by0 = cxr-bw//2, cyc+226
        d.rounded_rectangle([bx0, by0, bx0+bw, by0+bh], radius=16, fill=HL_BLUE)
        msg = "Appeler le prospect"
        f = font(17, True)
        tb = d.textbbox((0, 0), msg, font=f)
        d.text((cxr-(tb[2]-tb[0])//2, by0+18), msg, font=f, fill=(255, 255, 255))
        # ripple du tap
        if 1.18 <= t <= 1.32:
            rt = (t - 1.18) / 0.14
            r = int(20 + rt * 130)
            a = int(230 * (1 - rt))
            d.ellipse([cxr-r, by0+bh//2-r, cxr+r, by0+bh//2+r], outline=(255, 255, 255, a), width=4)
    else:
        # ---------- État « appel en cours » ----------
        t_call = t - 1.32
        total = int(t_call * 15)
        time_str = f"{total//60:02d}:{total%60:02d}"
        dot_a = int(120 + 135 * (0.5 + 0.5*math.sin(t*9)))
        d.ellipse([RX0+40, RY0+36, RX0+56, RY0+52], fill=(220, 38, 38, dot_a))
        d.text((RX0+66, RY0+33), "A P P E L   E N   C O U R S", font=font(14, True), fill=(185, 28, 28))
        d.text((RX1-40, RY0+33), "Sophie M.  ·  Service client", font=font(12), fill=HL_GRAY2, anchor="ra")

        # timer
        d.text(((RX0+RX1)//2, RY0+128), time_str, font=mono(64), fill=HL_INK, anchor="mm")

        # waveforme animée
        n_bars = 46
        bar_w = 14
        gap = 9
        total_w = n_bars * (bar_w + gap) - gap
        wx = (RX0+RX1)//2 - total_w//2
        wy = RY0 + 268
        for i in range(n_bars):
            e = math.sin(i * 0.42 + t * 6.2) * 0.55 + math.sin(i * 0.11 - t * 3.1) * 0.45
            h_bar = int(14 + 46 * abs(e) + 6 * math.sin(t * 11 + i))
            x = wx + i * (bar_w + gap)
            c = HL_BLUE if i % 3 else HL_BLUE_DARK
            d.rounded_rectangle([x, wy - h_bar, x + bar_w, wy + h_bar], radius=7, fill=c)
        d.line([(RX0+60, wy+64), (RX1-60, wy+64)], fill=HL_LINE, width=1)
        d.text(((RX0+RX1)//2, wy+82), "En ligne avec Thomas Martin — C4 Business Électrique",
               font=font(13), fill=HL_GRAY, anchor="mm")

        # checklist « comprendre le besoin »
        d.text((RX0+44, wy+116), "C O M P R E N D R E   L E   B E S O I N", font=font(11, True), fill=HL_GRAY2)
        checks = [
            (1.55, "Budget 27 900 € — LOA 179 €/mois, sans apport"),
            (1.75, "Trajets domicile-travail — électrique privilégié"),
            (1.95, "Modèle favori : C4 Business Électrique"),
        ]
        cy0 = wy + 150
        for j, (tc, txt) in enumerate(checks):
            yy = cy0 + j * 56
            checked = t >= tc
            pop = ease_out_back(clamp((t - tc) / 0.22, 0, 1), s=2.0) if checked else 0
            box = [RX0+44, yy, RX0+76, yy+32]
            if checked:
                d.rounded_rectangle(box, radius=8, fill=GREEN_OK)
                sz = int(17 * clamp(pop, 0.5, 1.35))
                d.line([(RX0+52, yy+16), (RX0+60, yy+24), (RX0+71, yy+8)],
                       fill=(255, 255, 255), width=max(2, sz//6), joint="curve")
            else:
                d.rounded_rectangle(box, radius=8, outline=(203, 213, 225), width=2)
            col = HL_INK if checked else HL_GRAY2
            d.text((RX0+88, yy+6), txt, font=font(14, checked), fill=col)

        # pied : assignation
        d.text((RX0+44, RY1-46), "Assigné à Sophie Marchand  ·  Service GRAPHIQUE  ·  fiche #5821",
               font=font(11), fill=HL_GRAY2)

    return page.convert("RGB")

crm_base_cache = {}

# =====================================================================
# PHASES
# =====================================================================
WIDE_SRC = wide_img

def frame_a(t):
    return ken_burns(WIDE_SRC, 1.00, 1.16, (0.30, 0.30), (0.42, 0.34), t, 0.0, 1.10)

def frame_c(t):
    src = animated_close(t)
    # léger flottement (respiration / écoute)
    p = clamp((t - 2.15) / 1.30, 0, 1)
    zoom = 1.06 + 0.10 * ease_out_cubic(p)
    bw, bh = int(W * zoom), int(H * zoom)
    scale = max(bw / src.width, bh / src.height)
    nw, nh = int(src.width * scale), int(src.height * scale)
    resized = src.resize((nw, nh), Image.LANCZOS)
    bob = math.sin(t * 2.1) * 6 * (1 - p * 0.5)
    cx = clamp(int(0.60 * (nw - bw)), 0, nw - bw)
    cy = clamp(int(0.18 * (nh - bh) + bob), 0, nh - bh)
    return resized.crop((cx, cy, cx + bw, cy + bh)).resize((W, H), Image.LANCZOS)

for idx in range(FRAMES):
    t = idx / FPS

    # ---------- Phase A : large bureau ----------
    if t < 1.10:
        frame = frame_a(t)
        d = ImageDraw.Draw(frame, "RGBA")
        draw_badge(d)
    elif t < 1.22:  # fondu A -> B
        fa, fb = frame_a(1.10), crm_frame(t)
        frame = crossfade(fa, fb, ease_in_out((t - 1.10) / 0.12))
    elif t < 2.15:  # fiche CRM + appel
        frame = crm_frame(t)
    elif t < 2.27:  # fondu B -> C
        fa, fb = crm_frame(2.15), frame_c(t)
        frame = crossfade(fa, fb, ease_in_out((t - 2.15) / 0.12))
    else:           # gros plan consultant
        frame = frame_c(t)
        d = ImageDraw.Draw(frame, "RGBA")
        # anneau d'écoute sur l'oreillette (écoute attentive)
        if 2.55 <= t <= 3.45:
            rt = clamp((t - 2.55) / 0.9, 0, 1)
            r = int(16 + rt * 54)
            a = int(190 * (1 - rt))
            d.ellipse([1535-r, 345-r, 1535+r, 345+r], outline=(45, 127, 240, a), width=3)

    # ---------- Texte final ----------
    if t >= 2.95:
        fade = clamp((t - 2.95) / 0.45, 0, 1)
        frame = frame.convert("RGBA")
        veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        vd = ImageDraw.Draw(veil)
        for y in range(H):
            if y > H - 215:
                a = int(190 * (y-(H-215))/215 * fade)
                vd.line([(0, y), (W, y)], fill=(8, 12, 28, a))
        frame = Image.alpha_composite(frame, veil)
        # signature HelloLead
        d = ImageDraw.Draw(frame, "RGBA")
        alpha = int(255 * fade)
        f = font(27, True)
        tw = d.textbbox((0, 0), "HelloLead", font=f)[2]
        total = 40 + 14 + tw
        x = (W - total)//2
        y = H - 172
        d.rounded_rectangle([x, y, x+40, y+40], radius=10, fill=HL_BLUE + (alpha,))
        d.text((x+20, y+19), "H", font=font(23, True), fill=(255, 255, 255, alpha), anchor="mm")
        d.text((x+54, y+3), "HelloLead", font=f, fill=(255, 255, 255, alpha))
        # texte principal
        f_big = font(44, True)
        txt = "« Nos consultants prennent le relais »"
        bbox = d.textbbox((0, 0), txt, font=f_big)
        tw, th = bbox[2]-bbox[0], bbox[3]-bbox[1]
        px = (W - tw)//2 - 36
        py = H - 118
        rise = int((1-fade)*16)
        d.rounded_rectangle([px-8, py-14+rise, px+tw+44, py+th+22+rise], radius=24,
                            fill=(17, 24, 39, int(225*fade)))
        d.text((px+28, py+rise), txt, font=f_big, fill=(255, 255, 255, alpha))
        d.rounded_rectangle([px+28, py+th+12+rise, px+28+150, py+th+18+rise], radius=3,
                            fill=HL_BLUE + (alpha,))
        frame = frame.convert("RGB")

    frame.save(f"frames_consultant/frame_{idx:03d}.png")
    if idx % 20 == 0:
        print(f"frame {idx}/{FRAMES} t={t:.2f}s")

print("Frames consultant done")
