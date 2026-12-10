#!/usr/bin/env python3
"""
Spot 3 (v2) — Transmission automatique au CRM HelloLead
Identité basée sur la vraie interface crm.hellolead.pro/admin (capture fournie) :
thème clair, HelloLead noir, sidebar gris clair, accents bleu, toasts blancs.
1920x1080, 30fps, 90 frames.
"""
import os
import math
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

def rounded_rect_mask(size, radius):
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    d.rounded_rectangle([0, 0, size[0]-1, size[1]-1], radius=radius, fill=255)
    return mask

def vgradient(size, top, bottom):
    w, h = size
    base = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(base)
    for y in range(h):
        e = y / (h - 1)
        c = tuple(int(top[i] + (bottom[i]-top[i]) * e) for i in range(3))
        d.line([(0, y), (w, y)], fill=c)
    return base

def hgradient(size, left, right):
    w, h = size
    base = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(base)
    for x in range(w):
        e = x / (w - 1)
        c = tuple(int(left[i] + (right[i]-left[i]) * e) for i in range(3))
        d.line([(x, 0), (x, h)], fill=c)
    return base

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

CITROEN_RED = (218, 0, 36)
GREEN = (18, 140, 126)        # teal « LES NEWS » / pastilles MATIN
GREEN_OK = (16, 185, 129)
HL_BLUE = (45, 127, 240)      # bleu principal (liens, boutons)
HL_BLUE_DARK = (31, 95, 205)
HL_INK = (17, 24, 39)         # texte principal
HL_GRAY = (91, 100, 112)      # texte secondaire
HL_GRAY2 = (138, 147, 163)    # texte tertaire
HL_LINE = (229, 231, 235)     # bordures
HL_SIDEBAR = (245, 246, 248)  # sidebar gris très clair
HL_NAVY_TOP = (30, 44, 71)    # carte navy (haut)
HL_NAVY_BOT = (22, 34, 58)    # carte navy (bas)
HL_TEAL_TOP = (18, 140, 130)
HL_TEAL_BOT = (16, 116, 108)

c4_path = "assets/citroen_c4.jpg"

# =====================================================================
# PHASE A — Landing Citroën C4 validée (identique v1, vérifié)
# =====================================================================
def draw_chevron(d, cx, top, w, h, thickness, color):
    half = w // 2
    for i in range(2):
        y0 = top + i * int(h * 1.05)
        d.line([(cx - half, y0 + h), (cx, y0)], fill=color, width=thickness, joint="curve")
        d.line([(cx, y0), (cx + half, y0 + h)], fill=color, width=thickness, joint="curve")

def make_landing_done():
    page = vgradient((W, H), (255, 255, 255), (246, 245, 243)).convert("RGBA")
    d = ImageDraw.Draw(page, "RGBA")
    d.rectangle([0, 0, W, 76], fill=(255, 255, 255, 255))
    d.line([(0, 76), (W, 76)], fill=(232, 231, 229, 255), width=1)
    draw_chevron(d, 96, 24, 36, 9, 4, CITROEN_RED)
    d.text((126, 22), "CITROËN", font=font(25, True), fill=(15, 15, 17))
    nx = 330
    for item in ["Véhicules", "Électrique", "Offres", "Essai"]:
        d.text((nx, 26), item, font=font(17), fill=(70, 70, 76))
        nx += d.textbbox((0, 0), item, font=font(17))[2] + 36
    ph_x = 1430
    d.ellipse([ph_x, 18, ph_x+40, 58], fill=CITROEN_RED)
    d.text((ph_x+9, 23), "☎", font=font(21, True), fill=(255, 255, 255))
    d.text((ph_x+52, 26), "01 76 49 00 00", font=font(16), fill=(15, 15, 17))
    d.rounded_rectangle([1652, 15, 1844, 61], radius=23, fill=(15, 15, 17))
    tb = d.textbbox((0, 0), "Configurer", font=font(17, True))
    d.text((1652 + (192-(tb[2]-tb[0]))//2, 25), "Configurer", font=font(17, True), fill=(255, 255, 255))
    d.text((72, 118), "O F F R E   D E   D É C E M B R E", font=font(14, True), fill=CITROEN_RED)
    d.text((68, 146), "Nouvelle", font=font(62, True), fill=(15, 15, 17))
    d.text((68, 222), "Citroën C4", font=font(62, True), fill=(15, 15, 17))
    d.text((72, 308), "Le confort d'une berline,", font=font(20), fill=(110, 110, 118))
    d.text((72, 336), "le prix d'une compacte.", font=font(20), fill=(110, 110, 118))
    d.text((72, 400), "Dès 179 €/mois", font=font(52, True), fill=(15, 15, 17))
    pw = d.textbbox((0, 0), "Dès 179 €/mois", font=font(52, True))[2]
    d.text((72 + pw + 8, 402), "*", font=font(34, True), fill=CITROEN_RED)
    d.text((72, 466), "ou 27 900 €  •  sans apport  •  reprise jusqu'à 3 000 €", font=font(16), fill=(110, 110, 118))
    d.text((72, 512), "★★★★★", font=font(20), fill=(255, 170, 0))
    sw = d.textbbox((0, 0), "★★★★★", font=font(20))[2]
    d.text((72 + sw + 12, 514), "4,8/5 · 12 400 avis", font=font(16), fill=(60, 60, 66))
    d.rounded_rectangle([72, 560, 356, 622], radius=14, fill=CITROEN_RED)
    t1 = "Configurer la C4  →"
    f1 = font(19, True)
    b1 = d.textbbox((0, 0), t1, font=f1)
    d.text((72 + (284-(b1[2]-b1[0]))//2, 576), t1, font=f1, fill=(255, 255, 255))
    d.rounded_rectangle([376, 560, 640, 622], radius=14, outline=(60, 60, 66, 255), width=2)
    t2 = "Essai gratuit"
    b2 = d.textbbox((0, 0), t2, font=font(19, True))
    d.text((376 + (264-(b2[2]-b2[0]))//2, 576), t2, font=font(19, True), fill=(15, 15, 17))
    d.text((72, 646), "*LOA 37 mois + 1er loyer majoré de 3 500 €. Reprise soumise à expertise.", font=font(12), fill=(150, 150, 158))
    d.text((72, 666), "Offre valable jusqu'au 31/12/2026 sur C4 Business. Voir conditions sur citroen.fr.", font=font(12), fill=(150, 150, 158))
    card = (688, 138, 1588, 792)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([card[0]+10, card[1]+16, card[2]+10, card[3]+16], radius=30, fill=(0, 0, 0, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    page = Image.alpha_composite(page, sh)
    cw, ch = card[2]-card[0], card[3]-card[1]
    car = load_cover(c4_path, cw, ch).convert("RGBA")
    mask = rounded_rect_mask((cw, ch), 30)
    page.paste(car, (card[0], card[1]), mask)
    d = ImageDraw.Draw(page, "RGBA")
    d.rounded_rectangle([card[0], card[1], card[2], card[3]], radius=30, outline=(255, 255, 255, 40), width=2)
    grad = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(ch):
        if y > ch - 150:
            a = int(200 * (y - (ch - 150)) / 150)
            gd.line([(0, y), (cw, y)], fill=(10, 10, 12, a))
    page.paste(grad, (card[0], card[1]), grad)
    d = ImageDraw.Draw(page, "RGBA")
    d.rounded_rectangle([card[0]+26, card[3]-64, card[0]+360, card[3]-22], radius=20, fill=(15, 15, 17, 210))
    d.text((card[0]+46, card[3]-56), "C4 Business · Électrique", font=font(17, True), fill=(255, 255, 255))
    for i, chip in enumerate(["156 ch", "CO₂ 0 g/km"]):
        cx0 = card[0] + 26 + i * 130
        d.rounded_rectangle([cx0, card[1]+22, cx0+112, card[1]+56], radius=16, fill=(15, 15, 17, 190))
        tb = d.textbbox((0, 0), chip, font=font(15, True))
        d.text((cx0 + (112-(tb[2]-tb[0]))//2, card[1]+30), chip, font=font(15, True), fill=(255, 255, 255))
    fc = (1400, 150, 1852, 812)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([fc[0]+8, fc[1]+18, fc[2]+8, fc[3]+18], radius=26, fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(30))
    page = Image.alpha_composite(page, sh)
    d = ImageDraw.Draw(page, "RGBA")
    d.rounded_rectangle([fc[0], fc[1], fc[2], fc[3]], radius=26, fill=(255, 255, 255, 255))
    d.rounded_rectangle([fc[0], fc[1], fc[2], fc[1]+8], radius=4, fill=CITROEN_RED)
    fx = fc[0] + 30
    fw = fc[2] - fc[0] - 60
    d.text((fx, fc[1]+30), "Être rappelé sous 24h", font=font(23, True), fill=(15, 15, 17))
    d.text((fx, fc[1]+66), "Un conseiller Citroën vous rappelle", font=font(12), fill=(110, 110, 118))
    d.text((fx, fc[1]+84), "pour configurer votre C4.", font=font(12), fill=(110, 110, 118))
    FIELD_H = 42
    y = fc[1] + 122
    y2 = y + FIELD_H + 50
    y3 = y2 + FIELD_H + 50
    for lbl, yy in (("PRÉNOM", y), ("TÉLÉPHONE", y2), ("CODE POSTAL", y3)):
        d.text((fx, yy), lbl, font=font(11, True), fill=(150, 150, 158))
    boxes = {"prenom": (fx, y+16, fx+fw, y+16+FIELD_H),
             "tel":    (fx, y2+16, fx+fw, y2+16+FIELD_H),
             "cp":     (fx, y3+16, fx+fw, y3+16+FIELD_H)}
    for k, (x0, yy0, x1, yy1) in boxes.items():
        d.rounded_rectangle([x0, yy0, x1, yy1], radius=10, fill=(252, 252, 253, 255),
                            outline=(225, 224, 222, 255), width=2)
    d.text((boxes["prenom"][0]+16, boxes["prenom"][1]+12), "Thomas", font=font(17), fill=(25, 25, 28))
    d.text((boxes["tel"][0]+16, boxes["tel"][1]+12), "06 42 17 89 03", font=font(17), fill=(25, 25, 28))
    d.text((boxes["cp"][0]+16, boxes["cp"][1]+12), "75011", font=font(17), fill=(25, 25, 28))
    for k in ("prenom", "tel"):
        x0, yy0, x1, yy1 = boxes[k]
        ccx, ccy = x1-26, (yy0+yy1)//2
        d.ellipse([ccx-13, ccy-13, ccx+13, ccy+13], fill=GREEN_OK)
        d.line([(ccx-6, ccy), (ccx-2, ccy+5), (ccx+7, ccy-6)], fill=(255, 255, 255), width=3, joint="curve")
    cb_y = y3 + FIELD_H + 36
    d.rounded_rectangle([fx, cb_y, fx+22, cb_y+22], radius=6, fill=CITROEN_RED)
    d.line([(fx+5, cb_y+12), (fx+10, cb_y+17), (fx+18, cb_y+6)], fill=(255, 255, 255), width=3, joint="curve")
    d.text((fx+32, cb_y+4), "J'accepte d'être recontacté(e)", font=font(12), fill=(80, 80, 86))
    d.text((fx+32, cb_y+20), "par Citroën*", font=font(12), fill=(80, 80, 86))
    btn_y = cb_y + 52
    d.rounded_rectangle([fx, btn_y, fx+fw, btn_y+56], radius=12, fill=CITROEN_RED)
    t = "Je veux être rappelé(e)"
    f = font(18, True)
    tb = d.textbbox((0, 0), t, font=f)
    d.text((fx + (fw-(tb[2]-tb[0]))//2, btn_y+17), t, font=f, fill=(255, 255, 255))
    d.text((fx, btn_y + 70), "Sans engagement · données confidentielles", font=font(10), fill=(150, 150, 158))
    d.text((fx, btn_y + 96), "★★★★★", font=font(15), fill=(255, 170, 0))
    sw = d.textbbox((0, 0), "★★★★★", font=font(15))[2]
    d.text((fx + sw + 8, btn_y + 97), "12 400 clients rappelés en 2026", font=font(12), fill=(110, 110, 118))
    bar_y = 880
    d.line([(0, bar_y), (W, bar_y)], fill=(232, 231, 229, 255), width=1)
    items = [("★", "4,8/5", "12 400 avis vérifiés"), ("24h", "Livrée en 4 semaines", "délai respecté ou offerte*"),
             ("5", "Garantie 5 ans", "sérénité incluse"), ("€", "Reprise jusqu'à 3 000 €", "toute la gamme C4")]
    slot = W // 4
    for i, (glyph, l1, l2) in enumerate(items):
        cx0 = i * slot + 44
        cy0 = bar_y + 62
        d.ellipse([cx0, cy0-32, cx0+64, cy0+32], fill=(28, 28, 32, 255))
        tb = d.textbbox((0, 0), glyph, font=font(22, True))
        d.text((cx0 + (64-(tb[2]-tb[0]))//2, cy0-16), glyph, font=font(22, True), fill=(255, 255, 255))
        d.text((cx0+80, cy0-20), l1, font=font(17, True), fill=(15, 15, 17))
        d.text((cx0+80, cy0+4), l2, font=font(12), fill=(110, 110, 118))
        if i:
            d.line([(i*slot, bar_y+28), (i*slot, bar_y+96)], fill=(232, 231, 229, 255), width=1)
    d.text((1600, 1052), "citroen.fr/c4", font=font(11), fill=(150, 150, 158))
    geom = {"button": (fx, btn_y, fx + fw, btn_y + 56), "form_center": (1626, 470)}
    return page.convert("RGB"), geom

landing_done, LGEOM = make_landing_done()

# =====================================================================
# HELLO LEAD — icône H (dégradé indigo -> bleu HelloLead)
# =====================================================================
HL_ICONTOP = (99, 102, 241)
HL_ICONBOT = (45, 127, 240)

def make_hl_icon(size):
    s = size
    icon = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    grad = hgradient((s, s), HL_ICONTOP, HL_ICONBOT).convert("RGBA")
    mask = Image.new("L", (s, s), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, s-1, s-1], radius=int(s*0.24), fill=255)
    icon.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(icon)
    d.text((s/2, s/2 + 1), "H", font=font(int(s*0.60), True), fill=(255, 255, 255), anchor="mm")
    return icon

HL_ICON_BIG = make_hl_icon(160)
HL_ICON_MED = make_hl_icon(80)
HL_ICON_SMALL = make_hl_icon(46)

def draw_hl_wordmark(d, x, y, size, ink=(17, 24, 39)):
    d.text((x, y), "HelloLead", font=font(size, True), fill=ink)

# =====================================================================
# PHASE C — CRM HelloLead (fidèle à crm.hellolead.pro/admin, capturé)
# =====================================================================
def star_points(cx, cy, r_out, r_in, rot=-math.pi/2):
    pts = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        a = rot + i * math.pi / 5
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def draw_flag(d, x, y, w, h, kind):
    r = max(2, h // 6)
    clip = Image.new("L", (w, h), 0)
    cd = ImageDraw.Draw(clip)
    cd.rounded_rectangle([0, 0, w-1, h-1], radius=r, fill=255)
    flag = Image.new("RGB", (w, h))
    fd = ImageDraw.Draw(flag)
    if kind == "fr":
        fd.rectangle([0, 0, w//3, h], fill=(0, 85, 164))
        fd.rectangle([w//3, 0, 2*w//3, h], fill=(255, 255, 255))
        fd.rectangle([2*w//3, 0, w, h], fill=(239, 65, 53))
    elif kind == "mg":
        fd.rectangle([0, 0, w, h//2], fill=(248, 51, 29))
        fd.rectangle([0, h//2, w, h], fill=(0, 126, 58))
        fd.rectangle([0, 0, w//3, h], fill=(255, 255, 255))
    elif kind == "ma":
        fd.rectangle([0, 0, w, h], fill=(193, 39, 45))
        cx, cy, rr = w/2, h/2, h*0.22
        fd.polygon(star_points(cx, cy, rr, rr*0.382), outline=(0, 98, 51), width=1)
    # paste avec coins arrondis (on dessine directement via un masque)
    d._image.paste(flag, (x, y), clip)

def clock(base_h, base_m, base_s, t):
    total = base_h*3600 + base_m*60 + base_s + int(t)
    return f"{(total//3600)%24:02d}:{(total//60)%60:02d}:{total%60:02d}"

def make_crm_base(t=0.0):
    page = Image.new("RGB", (W, H), (255, 255, 255)).convert("RGBA")
    d = ImageDraw.Draw(page, "RGBA")

    # ---------- Chrome navigateur (dark, comme la capture) ----------
    d.rectangle([0, 0, W, 44], fill=(16, 13, 10))     # barre d'onglets
    # onglet actif
    d.rounded_rectangle([10, 8, 420, 52], radius=12, fill=(36, 31, 27))
    d.ellipse([26, 20, 40, 34], fill=(107, 124, 62))   # favicon olive (capture)
    d.ellipse([29, 23, 37, 31], outline=(220, 224, 210), width=1)
    d.text((48, 17), "HelloLead – Administration", font=font(12), fill=(214, 208, 200))
    d.text((392, 17), "×", font=font(16), fill=(150, 143, 133))
    d.text((438, 16), "+", font=font(20), fill=(150, 143, 133))
    # barre d'outils
    d.rectangle([0, 44, W, 96], fill=(36, 31, 27))
    d.text((22, 58), "←", font=font(20, True), fill=(150, 143, 133))
    d.text((62, 58), "→", font=font(20, True), fill=(150, 143, 133))
    d.text((104, 56), "⟳", font=font(20), fill=(214, 208, 200))
    # pill URL
    d.rounded_rectangle([146, 50, 1112, 90], radius=20, fill=(62, 56, 51))
    # cadenas
    lx, ly = 166, 62
    d.rounded_rectangle([lx, ly+5, lx+17, ly+17], radius=2.5, fill=(216, 210, 203))
    d.arc([lx+2, ly-2, lx+15, ly+10], start=180, end=360, fill=(216, 210, 203), width=2)
    d.text((192, 60), "crm.hellolead.pro/admin", font=font(14), fill=(216, 210, 203))
    # icônes droite : étoile, téléchargement, avatar, menu
    sx = 1150
    d.polygon(star_points(sx, 70, 11, 4.6), outline=(214, 208, 200), width=1)
    d.line([(sx+52, 55), (sx+52, 76)], fill=(214, 208, 200), width=2)
    d.polygon([(sx+44, 68), (sx+52, 78), (sx+60, 68)], fill=(214, 208, 200))
    d.ellipse([sx+82, 52, sx+118, 88], fill=(234, 88, 12))
    d.text((sx+94, 57), "E", font=font(16, True), fill=(255, 255, 255))
    d.text((sx+136, 66), "⋮", font=font(18, True), fill=(214, 208, 200))

    CONTENT_TOP = 96
    # ---------- Topbar blanche HelloLead ----------
    d.rectangle([0, CONTENT_TOP, W, CONTENT_TOP+68], fill=(255, 255, 255))
    d.line([(0, CONTENT_TOP+68), (W, CONTENT_TOP+68)], fill=HL_LINE, width=1)
    d.text((66, CONTENT_TOP+21), "HelloLead", font=font(23, True), fill=(17, 17, 17))
    # hamburger
    for i in range(3):
        d.line([(345, CONTENT_TOP+22+i*9), (367, CONTENT_TOP+22+i*9)], fill=(91, 100, 112), width=2)
    # chips fuseaux horaires (drapeaux + heure qui défile)
    chips = [("fr", "PARIS", clock(10, 39, 42, t)), ("mg", "MADAGASCAR", clock(12, 39, 42, t)), ("ma", "MAROC", clock(9, 39, 42, t))]
    cx = 392
    for kind, city, tm in chips:
        chip_w = 128 if kind != "mg" else 178
        d.rounded_rectangle([cx, CONTENT_TOP+17, cx+chip_w, CONTENT_TOP+51], radius=17, fill=(238, 240, 243))
        draw_flag(d, cx+8, CONTENT_TOP+23, 24, 16, kind)
        d.text((cx+38, CONTENT_TOP+13), city, font=font(8, True), fill=HL_GRAY2)
        d.text((cx+38, CONTENT_TOP+25), tm, font=mono(14), fill=HL_INK)
        cx += chip_w + 10
    # cloche + badge 5 (-> 6 après l'arrivée du lead)
    bx, by = 1378, CONTENT_TOP+17
    d.arc([bx, by+2, bx+22, by+22], start=180, end=360, fill=HL_GRAY, width=2)
    d.rectangle([bx, by+11, bx+22, by+16], fill=HL_GRAY)
    d.line([(bx-2, by+21), (bx+24, by+21)], fill=HL_GRAY, width=2)
    d.ellipse([bx+8, by+24, bx+14, by+29], fill=HL_GRAY)
    badge_n = "6" if t >= 1.78 else "5"
    d.ellipse([bx+13, by-4, bx+29, by+12], fill=(220, 38, 38))
    tb = d.textbbox((0, 0), badge_n, font=font(9, True))
    d.text((bx+21-(tb[2]-tb[0])//2, by+0), badge_n, font=font(9, True), fill=(255, 255, 255))
    # icônes grille / document / lune
    gx = 1432
    for dx in (0, 11):
        for dy in (0, 11):
            d.rounded_rectangle([gx+dx, CONTENT_TOP+24+dy, gx+dx+8, CONTENT_TOP+32+dy], radius=2, outline=HL_GRAY, width=1)
    d.rounded_rectangle([gx+36, CONTENT_TOP+20, gx+50, CONTENT_TOP+40], radius=2, outline=HL_GRAY, width=2)
    d.line([(gx+39, CONTENT_TOP+28), (gx+47, CONTENT_TOP+28)], fill=HL_GRAY, width=1)
    d.line([(gx+39, CONTENT_TOP+33), (gx+47, CONTENT_TOP+33)], fill=HL_GRAY, width=1)
    d.pieslice([gx+68, CONTENT_TOP+21, gx+90, CONTENT_TOP+43], start=40, end=320, fill=HL_GRAY)
    d.ellipse([gx+73, CONTENT_TOP+19, gx+91, CONTENT_TOP+37], fill=(255, 255, 255))
    # avatar SG + nom
    d.ellipse([gx+104, CONTENT_TOP+13, gx+142, CONTENT_TOP+51], fill=HL_BLUE)
    d.text((gx+120, CONTENT_TOP+27), "SG", font=font(13, True), fill=(255, 255, 255), anchor="mm")
    d.text((gx+152, CONTENT_TOP+24), "Service GRAPHIQUE", font=font(14, True), fill=(17, 24, 39))

    # ---------- Sidebar claire ----------
    SB_W = 252
    d.rectangle([0, CONTENT_TOP+68, SB_W, H], fill=HL_SIDEBAR)
    d.line([(SB_W, CONTENT_TOP+68), (SB_W, H)], fill=HL_LINE, width=1)
    items = [("Gestion des sociétés", False), ("Gestion Clients", True), ("Service Qualité", False),
             ("Modération", True), ("Catégories", True), ("Fiche acheteur", True),
             ("Hellodata", False), ("Leads", True), ("Déconnexion", False)]
    iy = CONTENT_TOP + 110
    for label, chev in items:
        highlight = (label == "Leads" and t >= 1.78)
        if highlight:
            d.rounded_rectangle([12, iy-6, SB_W-12, iy+34], radius=8, fill=(45, 127, 240, 26))
        d.text((30, iy), label, font=font(14), fill=(55, 61, 72))
        if chev:
            d.text((SB_W-40, iy-3), "›", font=font(22), fill=(120, 128, 142))
        if label == "Leads" and t >= 1.78:
            d.rounded_rectangle([SB_W-46, iy, SB_W-14, iy+20], radius=10, fill=HL_BLUE)
            d.text((SB_W-41, iy+2), "+1", font=font(10, True), fill=(255, 255, 255))
        iy += 46

    # ---------- Fil d'Ariane ----------
    d.text((W-270, CONTENT_TOP+88), "HelloLead", font=font(13), fill=HL_BLUE)
    d.text((W-182, CONTENT_TOP+88), " / Accueil", font=font(13, True), fill=HL_BLUE)

    # ---------- Carte bienvenue ----------
    wx0, wy0, wx1, wy1 = 284, CONTENT_TOP+116, W-28, CONTENT_TOP+272
    d.rounded_rectangle([wx0, wy0, wx1, wy1], radius=13, fill=(255, 255, 255), outline=HL_LINE, width=1)
    d.ellipse([wx0+28, wy0+26, wx0+124, wy0+122], fill=HL_BLUE)
    d.text((wx0+76, wy0+74), "SG", font=font(33, True), fill=(255, 255, 255), anchor="mm")
    d.text((wx0+146, wy0+22), "B I E N V E N U E", font=font(11, True), fill=HL_GRAY2)
    d.text((wx0+146, wy0+42), "Hello Service !", font=font(27, True), fill=HL_INK)
    # soleil + texte
    sx_, sy_ = wx0+152, wy0+104
    d.ellipse([sx_, sy_, sx_+16, sy_+16], fill=(234, 179, 8))
    for k in range(8):
        a = k * math.pi/4
        d.line([(sx_+8+math.cos(a)*12, sy_+8+math.sin(a)*12),
                (sx_+8+math.cos(a)*17, sy_+8+math.sin(a)*17)], fill=(234, 179, 8), width=2)
    d.text((wx0+184, wy0+99), "Bonne journée", font=font(13), fill=HL_GRAY)
    # calendrier
    cal_x = wx0+330
    d.rounded_rectangle([cal_x, wy0+97, cal_x+17, wy0+113], radius=2, outline=HL_GRAY, width=2)
    d.line([(cal_x, wy0+103), (cal_x+17, wy0+103)], fill=HL_GRAY, width=2)
    d.line([(cal_x+5, wy0+93), (cal_x+5, wy0+100)], fill=HL_GRAY, width=2)
    d.line([(cal_x+12, wy0+93), (cal_x+12, wy0+100)], fill=HL_GRAY, width=2)
    d.text((cal_x+25, wy0+99), "Jeudi 10/12/2026", font=font(13), fill=HL_GRAY)
    # pastille « Connecté à 08:33:42 »
    pill_w = 208
    d.rounded_rectangle([wx1-pill_w-28, wy0+56, wx1-28, wy0+96], radius=20, fill=HL_BLUE)
    d.ellipse([wx1-pill_w-12, wy0+67, wx1-pill_w+8, wy0+87], outline=(255, 255, 255), width=2)
    d.line([(wx1-pill_w-2, wy0+72), (wx1-pill_w-2, wy0+77), (wx1-pill_w+2, wy0+80)], fill=(255, 255, 255), width=2)
    d.text((wx1-pill_w+14, wy0+67), "Connecté à 08:33:42", font=font(12, True), fill=(255, 255, 255))

    # ---------- Rangée de cartes ----------
    card_y = CONTENT_TOP+292
    card_h = 244
    card_w = 470
    gap = 45
    xs = [284, 284+card_w+gap, 284+2*(card_w+gap)]
    # --- carte navy : NOUVEAUX LEADS (compteur animé en phase dynamique)
    nav = vgradient((card_w, card_h), HL_NAVY_TOP, HL_NAVY_BOT).convert("RGBA")
    nav_mask = rounded_rect_mask((card_w, card_h), 12)
    page.paste(nav, (xs[0], card_y), nav_mask)
    d = ImageDraw.Draw(page, "RGBA")
    if t < 1.80:
        d.text((xs[0]+28, card_y+18), "0", font=font(46, True), fill=(255, 255, 255))
    d.text((xs[0]+28, card_y+66), "N O U V E A U X   L E A D S", font=font(13, True), fill=(255, 255, 255))
    # icône utilisateur + fiche (contour clair)
    icx, icy = xs[0]+card_w-96, card_y+118
    d.ellipse([icx-26, icy-46, icx+26, icy+6], outline=(126, 147, 190), width=3)
    d.arc([icx-46, icy+8, icx+46, icy+72], start=180, end=360, fill=(126, 147, 190), width=3)
    # barre basse
    d.rounded_rectangle([xs[0], card_y+card_h-52, xs[0]+card_w, card_y+card_h], radius=12, fill=(14, 23, 40))
    d.rectangle([xs[0], card_y+card_h-52, xs[0]+card_w, card_y+card_h-26], fill=(14, 23, 40))
    ct = "Consulter  →"
    tb = d.textbbox((0, 0), ct, font=font(16, True))
    pulse_a = 255 if t < 1.8 else int(170 + 85 * (0.5 + 0.5*math.sin(t*8)))
    d.text((xs[0]+(card_w-(tb[2]-tb[0]))//2, card_y+card_h-40), ct, font=font(16, True), fill=(255, 255, 255, pulse_a))

    # --- carte teal : LES NEWS
    teal = vgradient((card_w, card_h), HL_TEAL_TOP, HL_TEAL_BOT).convert("RGBA")
    page.paste(teal, (xs[1], card_y), rounded_rect_mask((card_w, card_h), 12))
    d = ImageDraw.Draw(page, "RGBA")
    d.text((xs[1]+26, card_y+18), "L E S   N E W S", font=font(15, True), fill=(255, 255, 255))
    # icône journal
    nx0, ny0 = xs[1]+card_w-108, card_y+60
    d.rounded_rectangle([nx0, ny0, nx0+66, ny0+52], radius=4, outline=(94, 234, 212), width=3)
    d.line([(nx0+12, ny0+12), (nx0+34, ny0+12)], fill=(94, 234, 212), width=3)
    d.line([(nx0+12, ny0+22), (nx0+54, ny0+22)], fill=(94, 234, 212), width=2)
    d.line([(nx0+12, ny0+31), (nx0+54, ny0+31)], fill=(94, 234, 212), width=2)
    d.line([(nx0+12, ny0+40), (nx0+54, ny0+40)], fill=(94, 234, 212), width=2)
    d.rounded_rectangle([xs[1], card_y+card_h-52, xs[1]+card_w, card_y+card_h], radius=12, fill=(13, 96, 89))
    d.rectangle([xs[1], card_y+card_h-52, xs[1]+card_w, card_y+card_h-26], fill=(13, 96, 89))
    ct = "Consulter  →"
    tb = d.textbbox((0, 0), ct, font=font(16, True))
    d.text((xs[1]+(card_w-(tb[2]-tb[0]))//2, card_y+card_h-40), ct, font=font(16, True), fill=(255, 255, 255))

    # --- carte claire : Votre connexion
    lx, rx = xs[2], xs[2]+card_w
    d.rounded_rectangle([lx, card_y, rx, card_y+card_h], radius=12, fill=(240, 242, 245))
    d.text((lx+26, card_y+16), "Votre connexion", font=font(15, True), fill=(58, 65, 80))
    # icône activité
    ax0 = lx+26
    d.line([(ax0, card_y+44), (ax0+9, card_y+44), (ax0+14, card_y+32), (ax0+21, card_y+52), (ax0+28, card_y+44), (ax0+38, card_y+44)],
           fill=(18, 140, 130), width=2, joint="curve")
    # box grise
    d.rounded_rectangle([lx+22, card_y+58, rx-22, card_y+132], radius=9, fill=(226, 230, 236))
    d.text((lx+40, card_y+66), "08h33", font=font(30, True), fill=(31, 36, 48))
    d.text((lx+40, card_y+101), "Première connexion ce matin", font=font(11), fill=HL_GRAY2)
    # 7 derniers jours + toggles
    d.text((lx+26, card_y+146), "7 DERNIERS JOURS", font=font(9, True), fill=HL_GRAY2)
    d.rounded_rectangle([lx+card_w-150, card_y+142, lx+card_w-92, card_y+162], radius=10, fill=GREEN)
    d.text((lx+card_w-134, card_y+146), "MATIN", font=font(8, True), fill=(255, 255, 255))
    d.rounded_rectangle([lx+card_w-86, card_y+142, lx+card_w-6, card_y+162], radius=10, fill=(201, 206, 214))
    d.text((lx+card_w-70, card_y+146), "APRÈS-MIDI", font=font(8, True), fill=(91, 100, 112))
    # lignes jours
    for j, (day, tag, active) in enumerate([("10/12/2026", "08:33", True), ("09/12/2026", "15:49", False)]):
        ry = card_y + 172 + j*26
        d.text((lx+26, ry), day, font=font(11), fill=HL_GRAY)
        if active:
            d.rounded_rectangle([lx+card_w-96, ry-3, lx+card_w-40, ry+15], radius=9, fill=GREEN)
            d.text((lx+card_w-84, ry), tag, font=font(9, True), fill=(255, 255, 255))
        else:
            d.text((lx+card_w-86, ry), "—", font=font(11), fill=HL_GRAY2)
            d.rounded_rectangle([lx+card_w-56, ry-3, lx+card_w+2-20, ry+15], radius=9, fill=(201, 206, 214))
            d.text((lx+card_w-46, ry), tag, font=font(9, True), fill=(91, 100, 112))

    # ---------- Heures des agences ----------
    hy0 = card_y + card_h + 26
    d.rounded_rectangle([284, hy0, W-28, H-24], radius=13, fill=(255, 255, 255), outline=HL_LINE, width=1)
    # globe
    gx_, gy_ = 306, hy0+26
    d.ellipse([gx_, gy_, gx_+18, gy_+18], outline=HL_INK, width=2)
    d.ellipse([gx_+5, gy_, gx_+13, gy_+18], outline=HL_INK, width=1)
    d.line([(gx_, gy_+9), (gx_+18, gy_+9)], fill=HL_INK, width=1)
    d.text((gx_+28, gy_+1), "Heures des agences", font=font(14, True), fill=HL_INK)
    col_w = (W-28-284) // 3
    agency = [("fr", "Paris", clock(10, 39, 42, t)), ("mg", "Madagascar", clock(12, 39, 42, t)), ("ma", "Maroc", clock(9, 39, 42, t))]
    for i, (kind, city, tm) in enumerate(agency):
        cx_ = 284 + i*col_w + col_w//2 - 92
        draw_flag(d, cx_, hy0+56, 92, 58, kind)
        d.text((cx_+46, hy0+124), city, font=font(12, True), fill=HL_GRAY, anchor="mm")
        d.text((cx_+46, hy0+156), tm, font=mono(25), fill=HL_INK, anchor="mm")
    return page.convert("RGB")

crm_base = make_crm_base()

# =====================================================================
# HELPERS PHASES B / effets
# =====================================================================
def radial_glow(size, center, radius, color, max_alpha):
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(img)
    cx, cy = center
    for r in range(radius, 0, -6):
        a = int(max_alpha * (1 - r / radius) ** 2)
        dd.ellipse([cx-r, cy-r, cx+r, cy+r], fill=color + (a,))
    return img.filter(ImageFilter.GaussianBlur(30))

GLOW_RED = radial_glow((W, H), (300, 620), 230, CITROEN_RED, 70)
GLOW_BLUE = radial_glow((W, H), (1610, 400), 250, HL_BLUE, 80)

def bezier(p0, p1, p2, p3, n=160):
    pts = []
    for i in range(n + 1):
        tt = i / n
        mt = 1 - tt
        x = mt**3*p0[0] + 3*mt*mt*tt*p1[0] + 3*mt*tt*tt*p2[0] + tt**3*p3[0]
        y = mt**3*p0[1] + 3*mt*mt*tt*p1[1] + 3*mt*tt*tt*p2[1] + tt**3*p3[1]
        pts.append((x, y))
    return pts

PATH_PTS = bezier((388, 632), (760, 290), (1140, 780), (1576, 402))
PATH_LEN = sum(math.dist(PATH_PTS[i], PATH_PTS[i+1]) for i in range(len(PATH_PTS)-1))

def path_point(u):
    target = u * PATH_LEN
    acc = 0
    for i in range(len(PATH_PTS)-1):
        seg = math.dist(PATH_PTS[i], PATH_PTS[i+1])
        if acc + seg >= target:
            e = (target - acc) / seg if seg else 0
            return lerp(PATH_PTS[i][0], PATH_PTS[i+1][0], e), lerp(PATH_PTS[i][1], PATH_PTS[i+1][1], e)
        acc += seg
    return PATH_PTS[-1]

def gradient_path_layer():
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    c0, c1 = CITROEN_RED, HL_BLUE
    n = len(PATH_PTS) - 1
    for i in range(n):
        t = i / n
        col = tuple(int(lerp(c0[k], c1[k], t)) for k in range(3))
        ld.line([PATH_PTS[i], PATH_PTS[i+1]], fill=col + (255,), width=7)
    glow = layer.filter(ImageFilter.GaussianBlur(13))
    # adoucir le halo sur fond clair
    glow.putalpha(Image.eval(glow.getchannel("A"), lambda a: int(a * 0.55)))
    return layer, glow

PATH_LAYER, PATH_GLOW = gradient_path_layer()

BADGE_FONT = font(19, True)
def draw_badge_dark(draw):
    draw.rounded_rectangle([36, 36, 36+290, 36+48], radius=24, fill=(17, 24, 39, 225))
    draw.text((56, 48), "●  PUBLICITÉ  •  3s", font=BADGE_FONT, fill=(255, 255, 255))

def sign_text_hl(frame, txt, fade):
    d = ImageDraw.Draw(frame, "RGBA")
    alpha = int(255 * fade)
    # voile navy bas
    # (géré par l'appelant)
    f_big = font(40, True)
    bbox = d.textbbox((0, 0), txt, font=f_big)
    tw, th = bbox[2]-bbox[0], bbox[3]-bbox[1]
    px = (W - tw)//2 - 36
    py = H - 112
    rise = int((1-fade)*16)
    d.rounded_rectangle([px-8, py-14+rise, px+tw+44, py+th+22+rise], radius=24,
                        fill=(17, 24, 39, int(228*fade)))
    d.text((px+28, py+rise), txt, font=f_big, fill=(255, 255, 255, alpha))
    d.rounded_rectangle([px+28, py+th+12+rise, px+28+150, py+th+18+rise], radius=3,
                        fill=HL_BLUE + (alpha,))

def hl_signature_light(frame, fade):
    """Mot-symbole HelloLead en blanc sur le voile sombre."""
    draw = ImageDraw.Draw(frame, "RGBA")
    alpha = int(255 * fade)
    icon = HL_ICON_SMALL.copy()
    icon.putalpha(Image.eval(icon.getchannel("A"), lambda a: int(a * fade)))
    f = font(27, True)
    tw = draw.textbbox((0, 0), "HelloLead", font=f)[2]
    x = (W - (icon.width + 14 + tw))//2
    y = H - 168
    frame.paste(icon, (x, y), icon)
    draw.text((x + icon.width + 14, y + 4), "HelloLead", font=f, fill=(255, 255, 255, alpha))

CHIPS = [
    "Prénom · Thomas",
    "Téléphone · 06 42 17 89 03",
    "Code postal · 75011",
    "Intérêt · C4 Électrique",
    "Source · Citroën C4",
]

def draw_chip(draw, center, text, scale=1.0, alpha=255):
    f = font(14, True)
    tb = draw.textbbox((0, 0), text, font=f)
    tw, th = tb[2]-tb[0], tb[3]-tb[1]
    pw, ph = int(tw + 46 * scale), int(36 * scale)
    x = int(center[0] - pw/2)
    y = int(center[1] - ph/2)
    draw.rounded_rectangle([x, y, x+pw, y+ph], radius=ph//2,
                           fill=(255, 255, 255, int(246*alpha/255)),
                           outline=HL_BLUE + (int(alpha*0.95),), width=2)
    draw.ellipse([x+13*scale, y+ph/2-4, x+13*scale+8, y+ph/2+4], fill=HL_BLUE + (alpha,))
    draw.text((x+29*scale, y + (ph - th)//2 - 1), text, font=f, fill=(31, 36, 48, alpha))

# =====================================================================
# FRAMES
# =====================================================================
os.makedirs("frames_crm", exist_ok=True)

BTN = LGEOM["button"]
BTN_C = ((BTN[0]+BTN[2])//2, (BTN[1]+BTN[3])//2)

for idx in range(FRAMES):
    t = idx / FPS

    # ---------- Phase A : validation du formulaire ----------
    if t < 0.52:
        zp = ease_in_out(clamp((t - 0.12) / 0.40, 0, 1))
        zoom = 1.0 + 0.62 * zp
        anchor = lerp(960, 1330, zp)
        cw, ch = int(W / zoom), int(H / zoom)
        cx = clamp(int(anchor - cw/2), 0, W - cw)
        cy = clamp(int(lerp(540, 470, zp) - ch/2), 0, H - ch)
        frame = landing_done.crop((cx, cy, cx+cw, cy+ch)).resize((W, H), Image.LANCZOS)
        d = ImageDraw.Draw(frame, "RGBA")
        if t >= 0.40:
            bx0 = int((BTN[0]-cx)*zoom); by0 = int((BTN[1]-cy)*zoom)
            bx1 = int((BTN[2]-cx)*zoom); by1 = int((BTN[3]-cy)*zoom)
            d.rounded_rectangle([bx0, by0, bx1, by1], radius=int(14*zoom), fill=(22, 163, 74))
            msg = "✓  Demande envoyée"
            f = font(int(19*zoom), True)
            tb = d.textbbox((0, 0), msg, font=f)
            d.text(((bx0+bx1)//2 - (tb[2]-tb[0])//2, (by0+by1)//2 - (tb[3]-tb[1])//2 - 2),
                   msg, font=f, fill=(255, 255, 255))
        if 0.26 <= t <= 0.40:
            rt = (t - 0.26) / 0.16
            r = int((10 + rt * 130) * zoom)
            alpha = int(230 * (1 - rt))
            ccx = int((BTN_C[0]-cx)*zoom); ccy = int((BTN_C[1]-cy)*zoom)
            d.ellipse([ccx-r, ccy-r, ccx+r, ccy+r], outline=(255, 255, 255, alpha), width=max(2, int(4*zoom)))
            d.ellipse([ccx-9, ccy-9, ccx+9, ccy+9], fill=(255, 255, 255, alpha))
        if t >= 0.47:
            fade = (t - 0.47) / 0.05
            white = Image.new("RGB", (W, H), (248, 250, 253))
            frame = Image.blend(frame, white, clamp(fade, 0, 1))

    # ---------- Phase B : transfert des données (fond clair) ----------
    elif t < 1.48:
        frame = vgradient((W, H), (248, 250, 253), (233, 238, 247)).convert("RGBA")
        frame = Image.alpha_composite(frame, GLOW_RED)
        frame = Image.alpha_composite(frame, GLOW_BLUE)
        d = ImageDraw.Draw(frame, "RGBA")
        # grille de points
        for gx in range(44, W, 44):
            for gy in range(44, H, 44):
                d.point((gx, gy), fill=(148, 163, 184, 60))
        frame = Image.alpha_composite(frame, PATH_GLOW)
        frame = Image.alpha_composite(frame, PATH_LAYER)
        d = ImageDraw.Draw(frame, "RGBA")

        p = clamp((t - 0.52) / 0.92, 0, 1)

        # nœud source
        src_pulse = 1.0 + 0.05 * math.sin(t * 6) * (1 - p*0.5)
        node_r = int(86 * src_pulse)
        nx_, ny_ = 296, 608
        d.ellipse([nx_-node_r-12, ny_-node_r-12, nx_+node_r+12, ny_+node_r+12], outline=(218, 0, 36, 90), width=2)
        d.ellipse([nx_-node_r, ny_-node_r, nx_+node_r, ny_+node_r], fill=(255, 255, 255), outline=CITROEN_RED, width=3)
        dw, dh = 56, 70
        d.rounded_rectangle([nx_-dw//2, ny_-dh//2, nx_+dw//2, ny_+dh//2], radius=6, fill=(255, 255, 255), outline=CITROEN_RED, width=3)
        d.rounded_rectangle([nx_-dw//2, ny_-dh//2, nx_+dw//2, ny_-dh//2+13], radius=6, fill=CITROEN_RED)
        for i in range(3):
            ly = ny_ - 6 + i * 12
            d.line([(nx_-15, ly), (nx_+15, ly)], fill=(110, 110, 118), width=3)
        d.text((nx_, ny_ + node_r + 28), "FORMULAIRE CITROËN", font=font(18, True), fill=HL_INK, anchor="mm")
        d.text((nx_, ny_ + node_r + 54), "citroen.fr/c4 · validé à 09:41", font=font(12), fill=HL_GRAY2, anchor="mm")

        # nœud destination
        dst_hits = sum(1 for i in range(len(CHIPS)) if p > (0.10 + i*0.13) + 0.52)
        dst_pulse = 1.0 + 0.07 * math.sin(t * 9) * clamp(dst_hits / 2, 0, 1)
        dr = int(94 * dst_pulse)
        dx_, dy_ = 1590, 402
        d.ellipse([dx_-dr-14, dy_-dr-14, dx_+dr+14, dy_+dr+14], outline=HL_BLUE + (90,), width=2)
        d.ellipse([dx_-dr, dy_-dr, dx_+dr, dy_+dr], fill=(255, 255, 255), outline=HL_BLUE, width=3)
        icon = HL_ICON_MED.resize((88, 88), Image.LANCZOS)
        frame.paste(icon, (dx_-44, dy_-44), icon)
        d = ImageDraw.Draw(frame, "RGBA")
        d.text((dx_, dy_ + dr + 28), "HELLO LEAD", font=font(18, True), fill=HL_INK, anchor="mm")
        d.text((dx_, dy_ + dr + 54), "CRM · crm.hellolead.pro", font=font(12), fill=HL_GRAY2, anchor="mm")
        if dst_hits:
            ft = clamp((p - 0.78) / 0.22, 0, 1)
            float_y = int(dy_ - 128 - 44 * ease_out_cubic(ft))
            alpha = int(255 * (1 - abs(ft - 0.5) * 1.15))
            d.text((dx_, float_y), f"+{dst_hits}", font=font(38, True), fill=HL_BLUE + (alpha,), anchor="mm")

        # chips
        for i, chip in enumerate(CHIPS):
            start = 0.09 + i * 0.125
            dur = 0.52
            cp = clamp((p - start) / dur, 0, 1)
            if cp <= 0 or cp >= 1:
                continue
            e = ease_in_out(cp)
            pos = path_point(e)
            fade = clamp(cp / 0.08, 0, 1) * clamp((1 - cp) / 0.12, 0, 1)
            bob = math.sin((t + i * 0.7) * 5) * 5
            draw_chip(d, (pos[0], pos[1] + bob), chip, scale=0.94 + 0.12 * math.sin(cp * math.pi), alpha=int(255*fade))

        # particules le long du chemin
        for j in range(22):
            u = (p * 1.7 + j / 22) % 1.0
            pos = path_point(u)
            tw = 0.5 + 0.5 * math.sin(t * 8 + j * 1.7)
            r = int(1.5 + 2.2 * tw)
            a = int(140 * tw)
            d.ellipse([pos[0]-r, pos[1]-r, pos[0]+r, pos[1]+r], fill=(45, 127, 240, a))

        draw_badge_dark(d)
        frame = frame.convert("RGB")

    # ---------- Phase C : révélation du CRM réel ----------
    else:
        reveal = ease_out_cubic(clamp((t - 1.48) / 0.26, 0, 1))
        crm_dyn = make_crm_base(t)  # horloges vivantes + badges animés
        zoom = lerp(1.05, 1.0, reveal)
        nw, nh = int(W * zoom), int(H * zoom)
        big = crm_dyn.resize((nw, nh), Image.LANCZOS)
        ox, oy = (nw - W)//2, (nh - H)//2
        frame = big.crop((ox, oy, ox + W, oy + H)).convert("RGBA")
        white_in = Image.new("RGB", (W, H), (248, 250, 253))
        frame = Image.blend(white_in, frame.convert("RGB"), reveal).convert("RGBA")
        d = ImageDraw.Draw(frame, "RGBA")

        # halo d'arrivée sur la carte navy (nouveau lead)
        if t >= 1.80:
            pulse = 0.5 + 0.5 * math.sin(t * 8)
            card_y = 96 + 292
            halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            hd = ImageDraw.Draw(halo)
            hd.rounded_rectangle([284-6, card_y-6, 284+470+6, card_y+244+6], radius=18,
                                 outline=HL_BLUE + (int(120 + 120*pulse),), width=4)
            halo = halo.filter(ImageFilter.GaussianBlur(10))
            frame = Image.alpha_composite(frame, halo)
            d = ImageDraw.Draw(frame, "RGBA")
            # pop du compteur 0 -> 1
            pop = ease_out_back(clamp((t - 1.80) / 0.30, 0, 1), s=2.4)
            sz = int(46 * clamp(pop, 0.55, 1.15))
            d.text((284+28, card_y+18), "1", font=font(sz, True), fill=(147, 197, 253))

        # toast « Nouveau lead reçu » (entrée puis auto-fermeture avant le texte final)
        if t >= 1.68:
            if t < 2.26:
                tp = clamp((t - 1.68) / 0.30, 0, 1)
                e = ease_out_back(tp, s=1.5)
                alpha = 1.0
            else:
                tp = clamp((t - 2.26) / 0.18, 0, 1)
                e = 1.0 - ease_in_out(tp)
                alpha = 1.0 - tp
            tw_, th_ = 486, 118
            rest_x = W - tw_ - 34
            tx = int(lerp(W + 40, rest_x, clamp(e, -0.05, 1.0)))
            ty = H - 152
            # ombre + carte dans un calque dédié pour gérer l'alpha
            toast = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            sd = ImageDraw.Draw(toast)
            sd.rounded_rectangle([tx+4, ty+6, tx+tw_+4, ty+th_+6], radius=14, fill=(17, 24, 39, 70))
            toast = toast.filter(ImageFilter.GaussianBlur(12))
            td = ImageDraw.Draw(toast)
            td.rounded_rectangle([tx, ty, tx+tw_, ty+th_], radius=14, fill=(255, 255, 255, 255), outline=HL_LINE, width=1)
            td.rounded_rectangle([tx, ty, tx+5, ty+th_], radius=2, fill=HL_BLUE)
            ix, iy_ = tx+34, ty+38
            td.ellipse([ix-11, iy_-18, ix+7, iy_], outline=HL_BLUE, width=2)
            td.arc([ix-18, iy_+2, ix+14, iy_+22], start=180, end=360, fill=HL_BLUE, width=2)
            td.line([(ix+13, iy_-8), (ix+25, iy_-8)], fill=HL_BLUE, width=3)
            td.line([(ix+19, iy_-14), (ix+19, iy_-2)], fill=HL_BLUE, width=3)
            td.text((tx+66, ty+13), "Nouveau lead reçu", font=font(16, True), fill=HL_INK)
            td.text((tx+66, ty+37), "Thomas Martin · C4 Business Électrique", font=font(12), fill=(55, 61, 72))
            td.text((tx+66, ty+55), "via Formulaire Citroën · maintenant", font=font(11), fill=HL_GRAY2)
            td.text((tx+66, ty+79), "Ouvrir la fiche  →", font=font(12, True), fill=HL_BLUE)
            td.text((tx+tw_-22, ty+8), "×", font=font(17, True), fill=(156, 163, 175))
            if alpha < 1.0:
                toast.putalpha(Image.eval(toast.getchannel("A"), lambda a: int(a * alpha)))
            frame = Image.alpha_composite(frame, toast)

    # ---------- Texte final ----------
    if t >= 2.32:
        fade = clamp((t - 2.32) / 0.40, 0, 1)
        frame = frame.convert("RGBA")
        veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        vd = ImageDraw.Draw(veil)
        for y in range(H):
            if y > H - 215:
                a = int(185 * (y-(H-215))/215 * fade)
                vd.line([(0, y), (W, y)], fill=(8, 12, 28, a))
        frame = Image.alpha_composite(frame, veil)
        hl_signature_light(frame, fade)
        sign_text_hl(frame, "« Les demandes arrivent dans notre CRM »", fade)

    frame = frame.convert("RGB") if frame.mode != "RGB" else frame
    frame.save(f"frames_crm/frame_{idx:03d}.png")
    if idx % 15 == 0:
        print(f"frame {idx}/{FRAMES} t={t:.2f}s")

print("Frames CRM v2 done")
