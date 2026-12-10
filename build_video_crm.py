#!/usr/bin/env python3
"""
Spot 3 — Transmission automatique au CRM HelloLead
Scène : formulaire Citroën validé -> données transférées numériquement ->
tableau de bord HelloLead, apparition d'un nouveau prospect + notification.
1920x1080, 30fps, 90 frames.
"""
import os
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1920, 1080
FPS = 30
DURATION = 3.0
FRAMES = int(FPS * DURATION)  # 90

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)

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
GREEN = (34, 197, 94)
# ---- Palette HelloLead (identité définie pour ce repo : indigo->violet + cyan) ----
HL_INDIGO = (99, 102, 241)
HL_VIOLET = (168, 85, 247)
HL_CYAN = (56, 189, 248)
HL_BG = (10, 13, 34)          # fond général du CRM
HL_SIDEBAR = (16, 22, 55)
HL_CARD = (20, 27, 64)        # cartes
HL_CARD2 = (23, 31, 73)       # cartes survol / toast
HL_BORDER = (35, 44, 85)
HL_TEXT = (233, 236, 250)
HL_TEXT2 = (152, 160, 200)
HL_TEXT3 = (107, 115, 153)

hero_base = Image.open("assets/hero_young_man.jpg").convert("RGB")
citroen_img = Image.open("assets/citroen_car_ad.jpg").convert("RGB")
c4_path = "assets/citroen_c4.jpg"

# =====================================================================
# LANDING TERMINÉE (formulaire rempli, tel que vu à la fin du spot 2)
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
    # navbar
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
    # hero texte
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
    # voiture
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
    # formulaire rempli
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
    # coche verte à droite des champs remplis
    for k in ("prenom", "tel"):
        x0, yy0, x1, yy1 = boxes[k]
        ccx, ccy = x1-26, (yy0+yy1)//2
        d.ellipse([ccx-13, ccy-13, ccx+13, ccy+13], fill=GREEN)
        d.line([(ccx-6, ccy), (ccx-2, ccy+5), (ccx+7, ccy-6)], fill=(255, 255, 255), width=3, joint="curve")
    cb_y = y3 + FIELD_H + 36
    d.rounded_rectangle([fx, cb_y, fx+22, cb_y+22], radius=6, fill=CITROEN_RED)
    d.line([(fx+5, cb_y+12), (fx+10, cb_y+17), (fx+18, cb_y+6)], fill=(255, 255, 255), width=3, joint="curve")
    d.text((fx+32, cb_y+4), "J'accepte d'être recontacté(e)", font=font(12), fill=(80, 80, 86))
    d.text((fx+32, cb_y+20), "par Citroën*", font=font(12), fill=(80, 80, 86))
    btn_y = cb_y + 52
    # NB: bouton rouge -> vert lors du tap (dessiné dynamiquement)
    d.rounded_rectangle([fx, btn_y, fx+fw, btn_y+56], radius=12, fill=CITROEN_RED)
    t = "Je veux être rappelé(e)"
    f = font(18, True)
    tb = d.textbbox((0, 0), t, font=f)
    d.text((fx + (fw-(tb[2]-tb[0]))//2, btn_y+17), t, font=f, fill=(255, 255, 255))
    d.text((fx, btn_y + 70), "Sans engagement · données confidentielles", font=font(10), fill=(150, 150, 158))
    d.text((fx, btn_y + 96), "★★★★★", font=font(15), fill=(255, 170, 0))
    sw = d.textbbox((0, 0), "★★★★★", font=font(15))[2]
    d.text((fx + sw + 8, btn_y + 97), "12 400 clients rappelés en 2026", font=font(12), fill=(110, 110, 118))
    # trust bar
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
# HELLO LEAD — identité & icône
# =====================================================================
def make_hl_icon(size):
    """Icône HelloLead : carré arrondi dégradé indigo->violet, 'H' blanc."""
    s = size
    icon = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    grad = Image.new("RGBA", (s, s))
    gd = ImageDraw.Draw(grad)
    for yy in range(s):
        for xx in range(0, s, 1):
            e = (xx + yy) / (2 * s)
            c = tuple(int(lerp(HL_INDIGO[i], HL_VIOLET[i], e)) for i in range(3)) + (255,)
            gd.point((xx, yy), fill=c)
    gd  # noqa
    mask = Image.new("L", (s, s), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, s-1, s-1], radius=int(s*0.28), fill=255)
    icon.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(icon)
    d.text((s*0.5, s*0.5), "H", font=font(int(s*0.58), True), fill=(255, 255, 255), anchor="mm")
    return icon

HL_ICON_BIG = make_hl_icon(132)
HL_ICON_SMALL = make_hl_icon(64)
HL_ICON_TINY = make_hl_icon(40)

def draw_hl_wordmark(d, x, y, size, alpha=255):
    """« Hello » clair + « Lead » cyan."""
    f = font(size, True)
    d.text((x, y), "Hello", font=f, fill=(255, 255, 255, alpha))
    w1 = d.textbbox((0, 0), "Hello", font=f)[2]
    d.text((x + w1, y), "Lead", font=f, fill=(56, 189, 248, alpha))

def hl_logo_row(d, x, y, icon_size):
    icon = HL_ICON_SMALL if icon_size > 40 else HL_ICON_TINY
    d.rounded_rectangle([x, y, x + icon_size, y + icon_size], radius=0, fill=(0, 0, 0, 0))

# =====================================================================
# CRM HELLO LEAD — base statique (sans la nouvelle ligne / toast)
# =====================================================================
def make_hl_icon_fast(size):
    return HL_ICON_BIG.resize((size, size), Image.LANCZOS)

def make_crm_base():
    page = Image.new("RGB", (W, H), HL_BG).convert("RGBA")
    d = ImageDraw.Draw(page, "RGBA")

    # ---------- Sidebar ----------
    SB = 264
    d.rectangle([0, 0, SB, H], fill=HL_SIDEBAR)
    d.line([(SB, 0), (SB, H)], fill=HL_BORDER, width=1)
    # logo
    icon = make_hl_icon_fast(46)
    page.paste(icon, (28, 26), icon)
    draw_hl_wordmark(d, 84, 33, 25)
    # section label
    d.text((28, 108), "P I L O T A G E", font=font(11, True), fill=HL_TEXT3)

    nav = [
        ("grid", "Tableau de bord", True, None),
        ("person", "Prospects", False, "12"),
        ("funnel", "Pipeline", False, "48"),
        ("target", "Campagnes", False, None),
        ("check", "Tâches", False, None),
    ]
    ny = 134
    for kind, label, active, badge in nav:
        iy = ny
        if active:
            d.rounded_rectangle([14, iy, SB-14, iy+48], radius=12, fill=(28, 37, 82, 255))
            d.rounded_rectangle([14, iy, 18, iy+48], radius=2, fill=HL_CYAN)
        # icônes primitives
        icx, icy = 36, iy+24
        col = HL_CYAN if active else (150, 158, 205)
        if kind == "grid":
            d.rounded_rectangle([icx-9, icy-9, icx-2, icy-2], radius=2, outline=col, width=2)
            d.rounded_rectangle([icx+2, icy-9, icx+9, icy-2], radius=2, outline=col, width=2)
            d.rounded_rectangle([icx-9, icy+2, icx-2, icy+9], radius=2, outline=col, width=2)
            d.rounded_rectangle([icx+2, icy+2, icx+9, icy+9], radius=2, fill=col)
        elif kind == "person":
            d.ellipse([icx-5, icy-10, icx+5, icy], outline=col, width=2)
            d.arc([icx-10, icy+2, icx+10, icy+16], start=180, end=360, fill=col, width=2)
        elif kind == "funnel":
            d.polygon([(icx-9, icy-8), (icx+9, icy-8), (icx+3, icy+1), (icx+3, icy+8), (icx-3, icy+8), (icx-3, icy+1)], outline=col, fill=None)
        elif kind == "target":
            for r in (9, 5.5, 2):
                d.ellipse([icx-r, icy-r, icx+r, icy+r], outline=col, width=2)
        elif kind == "check":
            d.rounded_rectangle([icx-9, icy-9, icx+9, icy+9], radius=3, outline=col, width=2)
            d.line([(icx-5, icy), (icx-1.5, icy+4), (icx+6, icy-5)], fill=col, width=2)
        d.text((54, iy+13), label, font=font(16, active), fill=(255, 255, 255) if active else (178, 184, 220))
        if badge:
            bb = d.textbbox((0, 0), badge, font=font(12, True))
            bw = bb[2]-bb[0] + 16
            d.rounded_rectangle([SB-22-bw, iy+11, SB-22, iy+37], radius=13, fill=(218, 0, 36) if badge == "12" else (40, 49, 96))
            d.text((SB-22-bw + 8, iy+14), badge, font=font(12, True), fill=(255, 255, 255))
        ny += 56

    d.text((28, ny + 6), "A U T O M A T I S A T I O N S", font=font(11, True), fill=HL_TEXT3)
    for kind, label in [("flow", "Workflows"), ("zap", "Scoring IA")]:
        iy = ny + 30
        icx, icy = 36, iy+24
        col = (150, 158, 205)
        if kind == "flow":
            d.ellipse([icx-9, icy-8, icx-3, icy-2], fill=col)
            d.ellipse([icx+3, icy-1, icx+9, icy+5], fill=col)
            d.line([(icx-6, icy+6), (icx+6, icy-4)], fill=col, width=2)
        else:
            d.polygon([(icx+2, icy-10), (icx-6, icy+1), (icx, icy+1), (icx-2, icy+10), (icx+6, icy-1), (icx, icy-1)], fill=col)
        d.text((54, iy+13), label, font=font(16), fill=(178, 184, 220))
        ny = iy + 56

    # user card bas
    uy = H - 92
    d.line([(20, uy), (SB-20, uy)], fill=HL_BORDER, width=1)
    d.ellipse([28, uy+16, 76, uy+64], fill=(54, 65, 140))
    d.text((38, uy+25), "SM", font=font(17, True), fill=(255, 255, 255))
    d.text((88, uy+20), "Sophie Marchand", font=font(15, True), fill=HL_TEXT)
    d.text((88, uy+41), "Account manager", font=font(12), fill=HL_TEXT2)

    # ---------- Topbar ----------
    d.rectangle([SB, 0, W, 68], fill=HL_SIDEBAR)
    d.line([(SB, 68), (W, 68)], fill=HL_BORDER, width=1)
    d.text((300, 25), "HelloLead", font=font(14), fill=HL_TEXT3)
    d.text((386, 25), " /  Sales  /  ", font=font(14), fill=HL_TEXT3)
    d.text((478, 25), "Tableau de bord", font=font(14, True), fill=HL_TEXT)
    # search pill
    sx, sy, sw_, sh_ = 1050, 13, 330, 42
    d.rounded_rectangle([sx, sy, sx+sw_, sy+sh_], radius=21, fill=(24, 31, 70), outline=HL_BORDER, width=1)
    d.ellipse([sx+14, sy+12, sx+30, sy+28], outline=HL_TEXT2, width=2)
    d.line([(sx+28, sy+26), (sx+35, sy+33)], fill=HL_TEXT2, width=2)
    d.text((sx+46, sy+13), "Rechercher un prospect…", font=font(13), fill=HL_TEXT3)
    # bell (cloche dessinée)
    bx, by = 1424, 21
    d.pieslice([bx, by+4, bx+26, by+28], start=180, end=360, fill=HL_TEXT2)
    d.rectangle([bx, by+14, bx+26, by+17], fill=HL_TEXT2)
    d.line([(bx-3, by+23), (bx+29, by+23)], fill=HL_TEXT2, width=3)
    d.ellipse([bx+9, by+27, bx+17, by+33], fill=HL_TEXT2)
    d.ellipse([bx+17, by-3, bx+31, by+11], fill=CITROEN_RED)
    d.text((bx+20, by-3), "2", font=font(9, True), fill=(255, 255, 255))
    d.text((1468, 25), "jeu. 10 déc. 2026  ·  09:41", font=font(13), fill=HL_TEXT2)

    # ---------- Contenu ----------
    CX = SB + 34
    d.text((CX, 92), "Tableau de bord", font=font(29, True), fill=HL_TEXT)
    d.text((CX, 130), "jeudi 10 décembre 2026 · activité du jour", font=font(14), fill=HL_TEXT2)
    # bouton + Nouveau prospect (dégradé)
    btn_x, btn_y, btn_w, btn_h = 1640, 92, 210, 44
    bgrad = Image.new("RGBA", (btn_w, btn_h))
    bgd = ImageDraw.Draw(bgrad)
    for xx in range(btn_w):
        e = xx / btn_w
        c = tuple(int(lerp(HL_INDIGO[i], HL_VIOLET[i], e)) for i in range(3)) + (255,)
        bgd.line([(xx, 0), (xx, btn_h)], fill=c)
    bmask = rounded_rect_mask((btn_w, btn_h), 12)
    page.paste(bgrad, (btn_x, btn_y), bmask)
    d = ImageDraw.Draw(page, "RGBA")
    d.text((btn_x+22, btn_y+12), "+  Nouveau prospect", font=font(15, True), fill=(255, 255, 255))

    # ---------- KPI cards ----------
    kpis = [
        ("NOUVEAUX PROSPECTS (AUJ.)", "12", "+2 vs hier", True),
        ("PROSPECTS TRAVAILLÉS", "86", "+18 % sem.", True),
        ("TAUX DE RÉPONSE", "94 %", "+6 pts", True),
        ("CA POTENTIEL", "412 k€", "pipeline Q4", False),
    ]
    kw, gap = 383, 16
    kx = CX
    ky = 168
    for i, (label, value, delta, positive) in enumerate(kpis):
        d.rounded_rectangle([kx, ky, kx+kw, ky+112], radius=16, fill=HL_CARD, outline=HL_BORDER, width=1)
        d.text((kx+22, ky+14), label, font=font(10, True), fill=HL_TEXT2)
        d.text((kx+22, ky+38), value, font=font(33, True), fill=HL_TEXT)
        dw = d.textbbox((0, 0), delta, font=font(11, True))[2] + 18
        dc = (110, 231, 183) if positive else (176, 184, 224)
        d.rounded_rectangle([kx+22, ky+80, kx+22+dw, ky+100], radius=9, fill=(52, 211, 153, 42) if positive else (40, 49, 96, 255))
        d.text((kx+31, ky+81), delta, font=font(11, True), fill=dc)
        kx += kw + gap

    # ---------- Table prospects ----------
    TX0, TY0, TX1, TY1 = CX, 300, W-34, 1000
    d.rounded_rectangle([TX0, TY0, TX1, TY1], radius=20, fill=HL_CARD, outline=HL_BORDER, width=1)
    d.text((TX0+26, TY0+22), "Derniers prospects reçus", font=font(19, True), fill=HL_TEXT)
    voir = "Tout voir →"
    d.text((TX1-26 - d.textbbox((0,0), voir, font=font(13, True))[2], TY0+26), voir, font=font(13, True), fill=HL_CYAN)
    # en-têtes colonnes
    hy = TY0 + 74
    d.text((TX0+96, hy), "PROSPECT", font=font(10, True), fill=HL_TEXT3)
    d.text((TX0+400, hy), "SOURCE", font=font(10, True), fill=HL_TEXT3)
    d.text((TX0+712, hy), "INTÉRÊT", font=font(10, True), fill=HL_TEXT3)
    d.text((TX0+1010, hy), "BUDGET", font=font(10, True), fill=HL_TEXT3)
    d.text((TX0+1170, hy), "STATUT", font=font(10, True), fill=HL_TEXT3)
    d.text((TX1-26 - d.textbbox((0,0), "REÇU", font=font(10, True))[2], hy), "REÇU", font=font(10, True), fill=HL_TEXT3)
    d.line([(TX0+22, hy+24), (TX1-22, hy+24)], fill=HL_BORDER, width=1)

    return page.convert("RGB"), {"tx0": TX0, "ty0": TY0, "tx1": TX1, "ty1": TY1, "hy": hy}

crm_base, TGEOM = make_crm_base()

# ---------- Lignes du tableau (dessinées par frame pour l'animation) ----------
ROWS_STATIC = [
    ("Mélanie Perrin", "melanie.p@mail.fr", "Facebook Ads", (244, 114, 182), "C3 Électrique", "18 400 €", ("Nouveau", HL_CYAN), "il y a 6 min", "MP"),
    ("Karim Belkacem", "k.belkacem@mail.fr", "Google Ads", (251, 191, 36), "AMI Ami", "7 990 €", ("Contacté", (251, 191, 36)), "il y a 18 min", "KB"),
    ("Julie Roche", "julie.roche@mail.fr", "Formulaire Citroën C4", CITROEN_RED, "C4 X Hybrid", "32 500 €", ("RDV planifié", (52, 211, 153)), "il y a 34 min", "JR"),
    ("Yanis Hamdani", "yanis.h@mail.fr", "Instagram", (168, 85, 247), "C3 Aircross", "15 200 €", ("Contacté", (251, 191, 36)), "il y a 1 h", "YH"),
]
ROW_NEW = ("Thomas Martin", "thomas.martin@mail.fr", "Formulaire Citroën C4", CITROEN_RED,
           "C4 Business Électrique", "27 900 €", ("Nouveau", HL_CYAN), "À l'instant", "TM")

ROW_Y0 = 428
ROW_H = 88

def draw_row(d, row, y, new=False, alpha=255):
    name, email, source, srccol, interest, budget, (status, stcol), received, initials = row
    tx0, tx1 = TGEOM["tx0"], TGEOM["tx1"]
    if new:
        # halo de nouveauté
        d.rounded_rectangle([tx0+14, y+2, tx1-14, y+ROW_H-6], radius=14, fill=(56, 189, 248, int(34*alpha/255)))
        d.rounded_rectangle([tx0+14, y+2, tx0+19, y+ROW_H-6], radius=3, fill=HL_CYAN + (alpha,))
    # avatar
    ax = tx0 + 26
    ay = y + 12
    d.ellipse([ax, ay, ax+44, ay+44], fill=srccol + (alpha,) if len(srccol) == 3 else srccol)
    tb = d.textbbox((0, 0), initials, font=font(15, True))
    d.text((ax + (44-(tb[2]-tb[0]))//2, ay+11), initials, font=font(15, True), fill=(255, 255, 255, alpha))
    d.text((tx0+82, y+13), name, font=font(16, True), fill=HL_TEXT + (alpha,))
    d.text((tx0+82, y+36), email, font=font(11), fill=HL_TEXT3 + (alpha,))
    # source
    d.ellipse([tx0+396, y+34, tx0+404, y+42], fill=srccol + (alpha,) if len(srccol) == 3 else srccol)
    d.text((tx0+410, y+28), source, font=font(12), fill=(199, 203, 232, alpha))
    # intérêt
    d.text((tx0+712, y+28), interest, font=font(12, True), fill=HL_TEXT + (alpha,))
    # budget
    d.text((tx0+1010, y+26), budget, font=font(15, True), fill=HL_TEXT + (alpha,))
    # statut pill
    sb = d.textbbox((0, 0), status, font=font(11, True))
    sw_ = sb[2]-sb[0] + 34
    d.rounded_rectangle([tx0+1170, y+27, tx0+1170+sw_, y+51], radius=12,
                        fill=stcol + (42,))
    d.ellipse([tx0+1180, y+36, tx0+1188, y+44], fill=stcol + (alpha,))
    d.text((tx0+1194, y+29), status, font=font(11, True), fill=stcol + (alpha,))
    # reçu
    d.text((tx1-26 - d.textbbox((0,0), received, font=font(12))[2], y+30), received, font=font(12), fill=HL_TEXT2 + (alpha,))
    d.line([(tx0+22, y+ROW_H-4), (tx1-22, y+ROW_H-4)], fill=HL_BORDER, width=1)

def neon(size, radius, color, alpha=255):
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(img)
    dd.rounded_rectangle([0, 0, size[0]-1, size[1]-1], radius=radius, outline=color + (alpha,) if len(color) == 3 else color, width=3)
    return img

def radial_glow(size, center, radius, color, max_alpha):
    """Halo radial doux (pré-rendu)."""
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(img)
    cx, cy = center
    for r in range(radius, 0, -6):
        a = int(max_alpha * (1 - r / radius) ** 2)
        dd.ellipse([cx-r, cy-r, cx+r, cy+r], fill=color + (a,))
    return img.filter(ImageFilter.GaussianBlur(30))

# pré-rendus halos (coûteux, donc calculés une fois)
GLOW_RED = radial_glow((W, H), (330, 610), 240, CITROEN_RED, 120)
GLOW_CYAN = radial_glow((W, H), (1590, 400), 260, HL_CYAN, 110)
GLOW_INDIGO = radial_glow((W, H), (960, 330), 420, HL_INDIGO, 70)

def bezier(p0, p1, p2, p3, n=160):
    pts = []
    for i in range(n + 1):
        t = i / n
        mt = 1 - t
        x = mt**3*p0[0] + 3*mt*mt*t*p1[0] + 3*mt*t*t*p2[0] + t**3*p3[0]
        y = mt**3*p0[1] + 3*mt*mt*t*p1[1] + 3*mt*t*t*p2[1] + t**3*p3[1]
        pts.append((x, y))
    return pts

PATH_PTS = bezier((392, 640), (760, 300), (1150, 780), (1560, 400))
PATH_LEN = sum(math.dist(PATH_PTS[i], PATH_PTS[i+1]) for i in range(len(PATH_PTS)-1))

def path_point(u):
    """Point paramétré par distance normalisée u∈[0,1]."""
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
    c0, c1, c2 = CITROEN_RED, HL_INDIGO, HL_CYAN
    n = len(PATH_PTS) - 1
    for i in range(n):
        t = i / n
        if t < 0.5:
            e = t / 0.5
            col = tuple(int(lerp(c0[k], c1[k], e)) for k in range(3))
        else:
            e = (t - 0.5) / 0.5
            col = tuple(int(lerp(c1[k], c2[k], e)) for k in range(3))
        ld.line([PATH_PTS[i], PATH_PTS[i+1]], fill=col + (255,), width=7)
    glow = layer.filter(ImageFilter.GaussianBlur(14))
    return layer, glow

PATH_LAYER, PATH_GLOW = gradient_path_layer()

BADGE_FONT = font(20, True)
def draw_badge(draw):
    draw.rounded_rectangle([36, 36, 36+300, 36+50], radius=25, fill=(0, 0, 0, 150))
    draw.text((56, 48), "●  PUBLICITÉ  •  3s", font=BADGE_FONT, fill=(255, 255, 255))

def sign_pill_hl(draw, txt, W_, H_, fade):
    alpha = int(255 * fade)
    f_big = font(42, True)
    bbox = draw.textbbox((0, 0), txt, font=f_big)
    tw, th = bbox[2]-bbox[0], bbox[3]-bbox[1]
    px = (W_ - tw)//2 - 36
    py = H_ - 118
    rise = int((1-fade)*18)
    draw.rounded_rectangle([px-8, py-16+rise, px+tw+44, py+th+24+rise], radius=26, fill=(10, 13, 34, int(215*fade)))
    draw.text((px+28, py+rise), txt, font=f_big, fill=(255, 255, 255, alpha))
    draw.rounded_rectangle([px+28, py+th+14+rise, px+28+170, py+th+20+rise], radius=3, fill=HL_CYAN + (alpha,))

def hl_signature(frame, fade):
    draw = ImageDraw.Draw(frame, "RGBA")
    alpha = int(255 * fade)
    icon = HL_ICON_TINY
    iw = icon.width
    f = font(30, True)
    w_hello = draw.textbbox((0, 0), "Hello", font=f)[2]
    w_lead = draw.textbbox((0, 0), "Lead", font=f)[2]
    total = iw + 16 + w_hello + w_lead
    x = (W - total)//2
    y = H - 178
    icon2 = icon.copy()
    icon2.putalpha(Image.eval(icon2.getchannel("A"), lambda a: int(a * fade)))
    frame.paste(icon2, (x, y), icon2)
    draw_hl_wordmark(draw, x + iw + 16, y + 3, 30, alpha)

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
    pw, ph = int(tw + 46 * scale), int(34 * scale)
    x = int(center[0] - pw/2)
    y = int(center[1] - ph/2)
    draw.rounded_rectangle([x, y, x+pw, y+ph], radius=ph//2,
                           fill=(16, 22, 55, int(238*alpha/255)),
                           outline=HL_CYAN + (int(alpha*0.9),), width=2)
    draw.ellipse([x+12*scale, y+ph/2-4, x+12*scale+8, y+ph/2+4], fill=HL_CYAN + (alpha,))
    draw.text((x+28*scale, y + (ph - th)//2 - 1), text, font=f, fill=(233, 236, 250, alpha))

# =====================================================================
# FRAMES
# =====================================================================
os.makedirs("frames_crm", exist_ok=True)

BTN = LGEOM["button"]
BTN_C = ((BTN[0]+BTN[2])//2, (BTN[1]+BTN[3])//2)

for idx in range(FRAMES):
    t = idx / FPS

    # ---------- Phase A : validation du formulaire ----------
    if t < 0.55:
        zp = ease_in_out(clamp((t - 0.12) / 0.43, 0, 1))
        zoom = 1.0 + 0.62 * zp
        anchor = lerp(960, 1330, zp)
        cw, ch = int(W / zoom), int(H / zoom)
        cx = clamp(int(anchor - cw/2), 0, W - cw)
        cy = clamp(int(lerp(540, 470, zp) - ch/2), 0, H - ch)
        frame = landing_done.crop((cx, cy, cx+cw, cy+ch)).resize((W, H), Image.LANCZOS)
        d = ImageDraw.Draw(frame, "RGBA")
        # succès post-tap : bouton vert + coche
        if t >= 0.42:
            # bouton vert (recouvre le bouton rouge)
            bx0 = int((BTN[0]-cx)*zoom); by0 = int((BTN[1]-cy)*zoom)
            bx1 = int((BTN[2]-cx)*zoom); by1 = int((BTN[3]-cy)*zoom)
            d.rounded_rectangle([bx0, by0, bx1, by1], radius=int(14*zoom), fill=(22, 163, 74))
            msg = "✓  Demande envoyée"
            f = font(int(19*zoom), True)
            tb = d.textbbox((0, 0), msg, font=f)
            d.text(((bx0+bx1)//2 - (tb[2]-tb[0])//2, (by0+by1)//2 - (tb[3]-tb[1])//2 - 2),
                   msg, font=f, fill=(255, 255, 255))
        # ripple du tap
        if 0.26 <= t <= 0.42:
            rt = (t - 0.26) / 0.26
            r = int((10 + rt * 120) * zoom)
            alpha = int(230 * (1 - rt))
            ccx = int((BTN_C[0]-cx)*zoom); ccy = int((BTN_C[1]-cy)*zoom)
            d.ellipse([ccx-r, ccy-r, ccx+r, ccy+r], outline=(255, 255, 255, alpha), width=max(2, int(4*zoom)))
            d.ellipse([ccx-9, ccy-9, ccx+9, ccy+9], fill=(255, 255, 255, alpha))
        # fondu vers le fond sombre en fin de phase
        if t >= 0.50:
            fade = (t - 0.50) / 0.05
            dark = Image.new("RGB", (W, H), HL_BG)
            frame = Image.blend(frame, dark, clamp(fade, 0, 1))

    # ---------- Phase B : pipeline de données ----------
    elif t < 1.50:
        # fond digital
        frame = vgradient((W, H), (7, 9, 26), (14, 18, 44)).convert("RGBA")
        frame = Image.alpha_composite(frame, GLOW_RED)
        frame = Image.alpha_composite(frame, GLOW_INDIGO)
        frame = Image.alpha_composite(frame, GLOW_CYAN)
        d = ImageDraw.Draw(frame, "RGBA")
        # grille de points
        for gx in range(46, W, 46):
            for gy in range(46, H, 46):
                d.point((gx, gy), fill=(255, 255, 255, 14))
        # chemin lumineux
        frame = Image.alpha_composite(frame, PATH_GLOW)
        frame = Image.alpha_composite(frame, PATH_LAYER)
        d = ImageDraw.Draw(frame, "RGBA")

        # progression globale de la phase
        p = clamp((t - 0.55) / 0.90, 0, 1)

        # ---- nœud source (formulaire Citroën)
        src_pulse = 1.0 + 0.05 * math.sin(t * 6) * (1 - p)
        node_r = int(88 * src_pulse)
        nx_, ny_ = 300, 612
        d.ellipse([nx_-node_r-14, ny_-node_r-14, nx_+node_r+14, ny_+node_r+14], outline=(218, 0, 36, 70), width=2)
        d.ellipse([nx_-node_r, ny_-node_r, nx_+node_r, ny_+node_r], fill=(22, 14, 26, 255), outline=CITROEN_RED, width=3)
        # icône formulaire (document)
        dw, dh = 58, 72
        d.rounded_rectangle([nx_-dw//2, ny_-dh//2, nx_+dw//2, ny_+dh//2], radius=7, fill=(255, 255, 255, 255))
        d.rounded_rectangle([nx_-dw//2, ny_-dh//2, nx_+dw//2, ny_-dh//2+14], radius=7, fill=CITROEN_RED)
        for i in range(3):
            ly = ny_ - 8 + i * 13
            d.line([(nx_-16, ly), (nx_+16, ly)], fill=(120, 120, 130), width=3)
        d.text((nx_, ny_ + node_r + 30), "FORMULAIRE CITROËN", font=font(19, True), fill=(255, 255, 255), anchor="mm")
        d.text((nx_, ny_ + node_r + 58), "citroen.fr/c4 · validé à 09:41", font=font(12), fill=(152, 160, 200), anchor="mm")

        # ---- nœud destination (HelloLead CRM)
        dst_hits = sum(1 for i in range(len(CHIPS)) if p > (0.18 + i*0.16) + 0.62)
        dst_pulse = 1.0 + 0.08 * math.sin(t * 9) * clamp(dst_hits / 2, 0, 1)
        dr = int(96 * dst_pulse)
        dx_, dy_ = 1590, 402
        d.ellipse([dx_-dr-16, dy_-dr-16, dx_+dr+16, dy_+dr+16], outline=HL_CYAN + (70,), width=2)
        d.ellipse([dx_-dr, dy_-dr, dx_+dr, dy_+dr], fill=(13, 20, 48, 255), outline=HL_INDIGO, width=3)
        icon = make_hl_icon_fast(96)
        frame.paste(icon, (dx_-48, dy_-48), icon)
        d = ImageDraw.Draw(frame, "RGBA")
        d.text((dx_, dy_ + dr + 30), "HELLO LEAD", font=font(19, True), fill=(255, 255, 255), anchor="mm")
        d.text((dx_, dy_ + dr + 58), "CRM · pipeline commercial", font=font(12), fill=(152, 160, 200), anchor="mm")
        if dst_hits:
            # compteur flottant
            ft = clamp((p - 0.80) / 0.2, 0, 1)
            float_y = int(dy_ - 130 - 40 * ease_out_cubic(ft))
            alpha = int(255 * (1 - abs(ft - 0.5) * 1.2))
            d.text((dx_, float_y), f"+{dst_hits}", font=font(40, True), fill=HL_CYAN + (alpha,), anchor="mm")

        # ---- chips de données le long du chemin
        for i, chip in enumerate(CHIPS):
            start = 0.10 + i * 0.13
            dur = 0.52
            cp = clamp((p - start) / dur, 0, 1)
            if cp <= 0 or cp >= 1:
                continue
            e = ease_in_out(cp)
            pos = path_point(e)
            fade = clamp(cp / 0.08, 0, 1) * clamp((1 - cp) / 0.12, 0, 1)
            bob = math.sin((t + i * 0.7) * 5) * 5
            draw_chip(d, (pos[0], pos[1] + bob), chip, scale=0.94 + 0.12 * math.sin(cp * math.pi), alpha=int(255*fade))

        # points de flux (particules)
        for j in range(26):
            u = (p * 1.6 + j / 26) % 1.0
            pos = path_point(u)
            tw = 0.5 + 0.5 * math.sin(t * 8 + j * 1.7)
            r = int(1.5 + 2.0 * tw)
            a = int(120 * tw)
            d.ellipse([pos[0]-r, pos[1]-r, pos[0]+r, pos[1]+r], fill=(190, 230, 255, a))

        dd = ImageDraw.Draw(frame, "RGBA")
        draw_badge(dd)
        frame = frame.convert("RGB")

    # ---------- Phase C : réception dans le CRM ----------
    else:
        # révélation du CRM : zoom léger + fondu depuis le fond
        reveal = ease_out_cubic(clamp((t - 1.50) / 0.28, 0, 1))
        bg = vgradient((W, H), (7, 9, 26), (14, 18, 44)).convert("RGBA")
        zoom = lerp(1.055, 1.0, reveal)
        nw, nh = int(W * zoom), int(H * zoom)
        big = crm_base.resize((nw, nh), Image.LANCZOS)
        ox, oy = (nw - W)//2, (nh - H)//2
        frame = big.crop((ox, oy, ox + W, oy + H)).convert("RGBA")
        frame = Image.blend(bg.convert("RGB"), frame.convert("RGB"), reveal).convert("RGBA")
        d = ImageDraw.Draw(frame, "RGBA")

        # ---- insertion de la nouvelle ligne (Thomas Martin)
        insert_p = 0.0 if t < 1.68 else ease_out_back(clamp((t - 1.68) / 0.38, 0, 1), s=1.35)
        rows_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        rd = ImageDraw.Draw(rows_layer)
        for i, row in enumerate(ROWS_STATIC):
            y = ROW_Y0 + ROW_H * i + ROW_H * insert_p
            draw_row(rd, row, y)
        if insert_p > 0:
            new_y = ROW_Y0 - ROW_H + ROW_H * insert_p
            alpha = int(255 * clamp(insert_p * 1.6, 0, 1))
            pulse = 0.65 + 0.35 * math.sin(t * 7)
            row_col = tuple(int(lerp(HL_CYAN[k], (255, 255, 255)[k], 0.15*pulse)) for k in range(3))
            draw_row(rd, ROW_NEW, new_y, new=True, alpha=alpha)
        # clip : rien au-dessus de la ligne de séparation du tableau
        rd.rectangle([0, 0, W, TGEOM["hy"] + 25], fill=(0, 0, 0, 0))
        frame = Image.alpha_composite(frame, rows_layer)
        d = ImageDraw.Draw(frame, "RGBA")

        # ---- KPI 12 -> 13 (pop)
        if t >= 1.80:
            pop = ease_out_back(clamp((t - 1.80) / 0.30, 0, 1), s=2.2)
            kx, ky = TGEOM["tx0"], 168
            # recouvre l'ancienne valeur avec la couleur de fond de la carte
            d.rectangle([kx+22, ky+36, kx+150, ky+76], fill=HL_CARD)
            size = int(33 * clamp(pop, 0.6, 1.35))
            d.text((kx+22, ky+38), "13", font=font(size, True), fill=HL_CYAN)
            # badge Prospects 12 -> 13
            d.rounded_rectangle([264-22-34, 134+56+11, 264-22, 134+56+37], radius=13, fill=(218, 0, 36))
            d.text((264-22-26, 134+56+14), "13", font=font(12, True), fill=(255, 255, 255))

        # ---- toast « Nouveau prospect reçu »
        if t >= 1.60:
            tp = clamp((t - 1.60) / 0.30, 0, 1)
            e = ease_out_back(tp, s=1.7)
            tw_, th_ = 470, 104
            tx = int(lerp(W + 40, W - tw_ - 26, e))
            ty = H - 128
            d.rounded_rectangle([tx, ty, tx+tw_, ty+th_], radius=16, fill=HL_CARD2, outline=HL_INDIGO, width=2)
            icon = HL_ICON_TINY
            frame.paste(icon, (tx+16, ty+18), icon)
            d = ImageDraw.Draw(frame, "RGBA")
            d.text((tx+70, ty+13), "Nouveau prospect reçu", font=font(17, True), fill=HL_TEXT)
            d.text((tx+70, ty+38), "Thomas Martin · C4 Business Électrique", font=font(12), fill=(199, 203, 232))
            d.text((tx+70, ty+57), "via Formulaire Citroën · maintenant", font=font(11), fill=HL_TEXT2)
            # barre de progression
            pb_w = int((tw_ - 32) * clamp(1 - (t - 1.95) / 1.2, 0.15, 1))
            d.rounded_rectangle([tx+16, ty+th_-10, tx+16+pb_w, ty+th_-6], radius=2, fill=HL_CYAN)
            d.text((tx+tw_-24, ty+10), "×", font=font(18, True), fill=HL_TEXT3)


    # ---------- Texte final ----------
    if t >= 2.32:
        fade = clamp((t - 2.32) / 0.40, 0, 1)
        frame = frame.convert("RGBA")
        veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        vd = ImageDraw.Draw(veil)
        for y in range(H):
            if y > H - 195:
                a = int(150 * (y-(H-195))/195 * fade)
                vd.line([(0, y), (W, y)], fill=(5, 7, 20, a))
        frame = Image.alpha_composite(frame, veil)
        d = ImageDraw.Draw(frame, "RGBA")
        hl_signature(frame, fade)
        sign_pill_hl(d, "« Les demandes arrivent dans notre CRM »", W, H, fade)
        frame = frame.convert("RGB")

    frame = frame.convert("RGB") if frame.mode != "RGB" else frame
    frame.save(f"frames_crm/frame_{idx:03d}.png")
    if idx % 15 == 0:
        print(f"frame {idx}/{FRAMES} t={t:.2f}s")

print("Frames CRM done")
