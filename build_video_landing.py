#!/usr/bin/env python3
"""
Vidéo publicitaire 3s — Arrivée sur la Landing Page Citroën
Scène : le prospect clique sur une pub Citroën depuis son smartphone,
transition fluide vers la landing page C4, le formulaire commence à être rempli.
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

def ease_out_cubic(x):
    return 1 - pow(1 - x, 3)

def ease_in_out(x):
    return 0.5 - 0.5 * math.cos(math.pi * x)

def clamp(v, a, b):
    return max(a, min(b, v))

def lerp(a, b, e):
    return a + (b - a) * e

def vgradient(size, top, bottom):
    w, h = size
    base = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(base)
    for y in range(h):
        e = y / (h - 1)
        c = tuple(int(lerp(top[i], bottom[i], e)) for i in range(3))
        d.line([(0, y), (w, y)], fill=c)
    return base

CITROEN_RED = (218, 0, 36)
CITROEN_DARK = (15, 15, 17)
GRAY_TEXT = (110, 110, 118)
GRAY_LIGHT = (150, 150, 158)
PAGE_BG_TOP = (255, 255, 255)
PAGE_BG_BOT = (246, 245, 243)

hero_path = "assets/hero_young_man.jpg"
citroen_path = "assets/citroen_car_ad.jpg"
c4_path = "assets/citroen_c4.jpg"

hero_base = Image.open(hero_path).convert("RGB")
citroen_img = Image.open(citroen_path).convert("RGB")

# ============ AD SCREEN (identique au spot précédent) ============
AD_W, AD_H = 460, 760
def make_ad_screen():
    ad = Image.new("RGB", (AD_W, AD_H), (255, 255, 255))
    d = ImageDraw.Draw(ad)
    d.rectangle([0, 0, AD_W, 72], fill=(255, 255, 255))
    d.ellipse([16, 14, 56, 54], fill=(218, 0, 36))
    d.text((24, 22), "C", font=font(22, True), fill=(255, 255, 255))
    d.text((66, 12), "Citroën", font=font(22, True), fill=(20, 20, 20))
    d.text((66, 38), "Sponsorisé • Publicité", font=font(16), fill=(120, 120, 120))
    d.text((AD_W-90, 22), "···", font=font(28, True), fill=(80, 80, 80))
    car = load_cover(citroen_path, AD_W, 360)
    ad.paste(car, (0, 72))
    d.rectangle([0, 432, AD_W, 492], fill=CITROEN_RED)
    d.text((20, 442), "OFFRE EXCLUSIVE", font=font(20, True), fill=(255, 255, 255))
    d.text((AD_W-150, 442), "-30%*", font=font(24, True), fill=(255, 255, 255))
    d.text((20, 510), "Nouvelle Citroën C3", font=font(30, True), fill=(15, 15, 15))
    d.text((20, 548), "Dès 189 €/mois • Sans apport", font=font(20), fill=(80, 80, 80))
    d.text((20, 582), "★★★★★  4,8/5  •  12 400 avis", font=font(18), fill=(255, 170, 0))
    d.rounded_rectangle([20, 620, AD_W-20, 682], radius=16, fill=CITROEN_RED)
    txt = "Découvrir l'offre  →"
    f = font(24, True)
    bbox = d.textbbox((0, 0), txt, font=f)
    tw = bbox[2]-bbox[0]
    d.text(((AD_W-tw)//2, 636), txt, font=f, fill=(255, 255, 255))
    d.text((20, 700), "Voir plus • citroen.fr", font=font(16), fill=(140, 140, 140))
    d.text((20, 724), "*Offre valable jusqu'au 31/12", font=font(13), fill=(160, 160, 160))
    return ad

ad_screen = make_ad_screen()

# ============ LANDING PAGE STATIQUE (base) ============
LP_W, LP_H = W, H

def draw_chevron(d, cx, top, w, h, thickness, color):
    """Double chevron Citroën stylisé (pointe vers le haut)."""
    half = w // 2
    for i in range(2):
        y0 = top + i * int(h * 1.05)
        d.line([(cx - half, y0 + h), (cx, y0)], fill=color, width=thickness, joint="curve")
        d.line([(cx, y0), (cx + half, y0 + h)], fill=color, width=thickness, joint="curve")

def make_landing_base():
    page = vgradient((LP_W, LP_H), PAGE_BG_TOP, PAGE_BG_BOT).convert("RGBA")
    d = ImageDraw.Draw(page, "RGBA")

    # ---------- NAVBAR ----------
    d.rectangle([0, 0, LP_W, 76], fill=(255, 255, 255, 255))
    d.line([(0, 76), (LP_W, 76)], fill=(232, 231, 229, 255), width=1)
    # logo Citroën
    draw_chevron(d, 96, 24, 36, 9, 4, CITROEN_RED)
    d.text((126, 22), "CITROËN", font=font(25, True), fill=CITROEN_DARK)
    # nav links
    nx = 330
    for item in ["Véhicules", "Électrique", "Offres", "Essai"]:
        d.text((nx, 26), item, font=font(17), fill=(70, 70, 76))
        nx += d.textbbox((0, 0), item, font=font(17))[2] + 36
    # right: phone + CTA
    d.ellipse([1432, 17, 60+1432-46+46-52, 17], outline=(0,0,0,0))  # noop guard
    ph_x = 1430
    d.ellipse([ph_x, 18, ph_x+40, 58], fill=CITROEN_RED)
    d.text((ph_x+8, 24), "☎", font=font(22, True), fill=(255, 255, 255))
    d.text((ph_x+52, 26), "01 76 49 00 00", font=font(16), fill=CITROEN_DARK)
    d.rounded_rectangle([1652, 15, 1844, 61], radius=23, fill=CITROEN_DARK)
    tb = d.textbbox((0,0), "Configurer", font=font(17, True))
    d.text((1652 + (192-(tb[2]-tb[0]))//2, 25), "Configurer", font=font(17, True), fill=(255, 255, 255))

    # ---------- HERO LEFT : texte ----------
    # eyebrow
    ey = "O F F R E   D E   D É C E M B R E"
    d.text((72, 118), ey, font=font(14, True), fill=CITROEN_RED)
    # H1
    d.text((68, 146), "Nouvelle", font=font(62, True), fill=CITROEN_DARK)
    d.text((68, 222), "Citroën C4", font=font(62, True), fill=CITROEN_DARK)
    # subline
    d.text((72, 308), "Le confort d'une berline,", font=font(20), fill=GRAY_TEXT)
    d.text((72, 336), "le prix d'une compacte.", font=font(20), fill=GRAY_TEXT)
    # price block
    d.text((72, 400), "Dès 179 €/mois", font=font(52, True), fill=CITROEN_DARK)
    pw = d.textbbox((0,0), "Dès 179 €/mois", font=font(52, True))[2]
    d.text((72 + pw + 8, 402), "*", font=font(34, True), fill=CITROEN_RED)
    d.text((72, 466), "ou 27 900 €  •  sans apport  •  reprise jusqu'à 3 000 €", font=font(16), fill=GRAY_TEXT)
    # trust row
    d.text((72, 512), "★★★★★", font=font(20), fill=(255, 170, 0))
    stars_w = d.textbbox((0,0), "★★★★★", font=font(20))[2]
    d.text((72 + stars_w + 12, 514), "4,8/5 · 12 400 avis", font=font(16), fill=(60, 60, 66))
    # CTA buttons
    d.rounded_rectangle([72, 560, 356, 622], radius=14, fill=CITROEN_RED)
    t1 = "Configurer la C4  →"
    f1 = font(19, True)
    b1 = d.textbbox((0,0), t1, font=f1)
    d.text((72 + (284-(b1[2]-b1[0]))//2, 576), t1, font=f1, fill=(255, 255, 255))
    d.rounded_rectangle([376, 560, 640, 622], radius=14, outline=(60, 60, 66, 255), width=2, fill=(255, 255, 255, 0))
    t2 = "Essai gratuit"
    f2 = font(19, True)
    b2 = d.textbbox((0,0), t2, font=f2)
    d.text((376 + (264-(b2[2]-b2[0]))//2, 576), t2, font=f2, fill=CITROEN_DARK)
    # footnote
    d.text((72, 646), "*LOA 37 mois + 1er loyer majoré de 3 500 €. Reprise soumise à expertise.", font=font(12), fill=GRAY_LIGHT)
    d.text((72, 666), "Offre valable jusqu'au 31/12/2026 sur C4 Business. Voir conditions sur citroen.fr.", font=font(12), fill=GRAY_LIGHT)

    # ---------- HERO CENTER : voiture ----------
    card = (688, 138, 1588, 792)  # x0,y0,x1,y1
    # shadow
    sh = Image.new("RGBA", (LP_W, LP_H), (0,0,0,0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([card[0]+10, card[1]+16, card[2]+10, card[3]+16], radius=30, fill=(0, 0, 0, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    page = Image.alpha_composite(page, sh)
    d = ImageDraw.Draw(page, "RGBA")
    # car photo cover
    cw, ch = card[2]-card[0], card[3]-card[1]
    car = load_cover(c4_path, cw, ch).convert("RGBA")
    mask = rounded_rect_mask((cw, ch), 30)
    page.paste(car, (card[0], card[1]), mask)
    d = ImageDraw.Draw(page, "RGBA")
    # inner border
    d.rounded_rectangle([card[0], card[1], card[2], card[3]], radius=30, outline=(255, 255, 255, 40), width=2)
    # bottom gradient inside card + car name chip
    grad = Image.new("RGBA", (cw, ch), (0,0,0,0))
    gd = ImageDraw.Draw(grad)
    for y in range(ch):
        if y > ch - 150:
            a = int(200 * (y - (ch - 150)) / 150)
            gd.line([(0, y), (cw, y)], fill=(10, 10, 12, a))
    page.paste(grad, (card[0], card[1]), grad)
    d = ImageDraw.Draw(page, "RGBA")
    # name chip on card
    d.rounded_rectangle([card[0]+26, card[3]-64, card[0]+360, card[3]-22], radius=20, fill=(15, 15, 17, 210))
    d.text((card[0]+46, card[3]-56), "C4 Business · Électrique", font=font(17, True), fill=(255, 255, 255))
    # spec chips top-left of card
    for i, chip in enumerate(["156 ch", "CO₂ 0 g/km"]):
        cx0 = card[0] + 26 + i * 130
        d.rounded_rectangle([cx0, card[1]+22, cx0+112, card[1]+56], radius=16, fill=(15, 15, 17, 190))
        tb = d.textbbox((0,0), chip, font=font(15, True))
        d.text((cx0 + (112-(tb[2]-tb[0]))//2, card[1]+30), chip, font=font(15, True), fill=(255, 255, 255))

    # ---------- FORM CARD (droite) ----------
    fc = (1400, 150, 1852, 812)
    sh = Image.new("RGBA", (LP_W, LP_H), (0,0,0,0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([fc[0]+8, fc[1]+18, fc[2]+8, fc[3]+18], radius=26, fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(30))
    page = Image.alpha_composite(page, sh)
    d = ImageDraw.Draw(page, "RGBA")
    d.rounded_rectangle([fc[0], fc[1], fc[2], fc[3]], radius=26, fill=(255, 255, 255, 255))
    # red top accent
    d.rounded_rectangle([fc[0], fc[1], fc[2], fc[1]+8], radius=4, fill=CITROEN_RED)

    fx = fc[0] + 30
    fw = fc[2] - fc[0] - 60
    d.text((fx, fc[1]+30), "Être rappelé sous 24h", font=font(23, True), fill=CITROEN_DARK)
    d.text((fx, fc[1]+66), "Un conseiller Citroën vous rappelle", font=font(12), fill=GRAY_TEXT)
    d.text((fx, fc[1]+84), "pour configurer votre C4.", font=font(12), fill=GRAY_TEXT)

    # champs (géométrie utilisée aussi pour les valeurs dynamiques)
    FIELD_X = fx
    FIELD_W = fw
    FIELD_H = 42
    # Prénom
    y = fc[1] + 122
    d.text((fx, y), "PRÉNOM", font=font(11, True), fill=GRAY_LIGHT)
    # Nom
    y2 = y + FIELD_H + 50
    d.text((fx, y2), "TÉLÉPHONE", font=font(11, True), fill=GRAY_LIGHT)
    y3 = y2 + FIELD_H + 50
    d.text((fx, y3), "CODE POSTAL", font=font(11, True), fill=GRAY_LIGHT)

    for yy in (y + 16, y2 + 16, y3 + 16):
        d.rounded_rectangle([FIELD_X, yy, FIELD_X + FIELD_W, yy + FIELD_H], radius=10,
                            fill=(252, 252, 253, 255), outline=(225, 224, 222, 255), width=2)

    # checkbox RGPD
    cb_y = y3 + FIELD_H + 36
    d.rounded_rectangle([fx, cb_y, fx+22, cb_y+22], radius=6, fill=CITROEN_RED)
    d.line([(fx+5, cb_y+12), (fx+10, cb_y+17), (fx+18, cb_y+6)], fill=(255, 255, 255), width=3, joint="curve")
    d.text((fx+32, cb_y+4), "J'accepte d'être recontacté(e)", font=font(12), fill=(80, 80, 86))
    d.text((fx+32, cb_y+20), "par Citroën*", font=font(12), fill=(80, 80, 86))

    # bouton
    btn_y = cb_y + 52
    d.rounded_rectangle([fx, btn_y, fx+fw, btn_y+56], radius=12, fill=CITROEN_RED)
    t = "Je veux être rappelé(e)"
    f = font(18, True)
    tb = d.textbbox((0,0), t, font=f)
    d.text((fx + (fw-(tb[2]-tb[0]))//2, btn_y+17), t, font=f, fill=(255, 255, 255))

    d.text((fx, btn_y + 70), "Sans engagement · données confidentielles", font=font(10), fill=GRAY_LIGHT)
    # preuve sociale
    d.text((fx, btn_y + 96), "★★★★★", font=font(15), fill=(255, 170, 0))
    sw = d.textbbox((0,0), "★★★★★", font=font(15))[2]
    d.text((fx + sw + 8, btn_y + 97), "12 400 clients rappelés en 2026", font=font(12), fill=GRAY_TEXT)

    # ---------- TRUST BAR ----------
    bar_y = 880
    d.line([(0, bar_y), (LP_W, bar_y)], fill=(232, 231, 229, 255), width=1)
    items = [
        ("★", "4,8/5", "12 400 avis vérifiés"),
        ("24h", "Livrée en 4 semaines", "délai respecté ou offerte*"),
        ("5", "Garantie 5 ans", "sérénité incluse"),
        ("€", "Reprise jusqu'à 3 000 €", "toute la gamme C4"),
    ]
    slot = LP_W // 4
    for i, (glyph, l1, l2) in enumerate(items):
        cx0 = i * slot + 44
        cy0 = bar_y + 62
        d.ellipse([cx0, cy0-32, cx0+64, cy0+32], fill=(28, 28, 32, 255))
        tb = d.textbbox((0,0), glyph, font=font(22, True))
        d.text((cx0 + (64-(tb[2]-tb[0]))//2, cy0-16), glyph, font=font(22, True), fill=(255, 255, 255))
        d.text((cx0+80, cy0-20), l1, font=font(17, True), fill=CITROEN_DARK)
        d.text((cx0+80, cy0+4), l2, font=font(12), fill=GRAY_TEXT)
        if i:
            d.line([(i*slot, bar_y+28), (i*slot, bar_y+96)], fill=(232, 231, 229, 255), width=1)

    # mention discrète en bas à droite
    d.text((1600, 1052), "citroen.fr/c4", font=font(11), fill=GRAY_LIGHT)

    # géométrie des champs exposée pour les frames dynamiques
    geom = {
        "prenom_box": (FIELD_X, y + 16, FIELD_X + FIELD_W, y + 16 + FIELD_H),
        "tel_box": (FIELD_X, y2 + 16, FIELD_X + FIELD_W, y2 + 16 + FIELD_H),
        "cp_box": (FIELD_X, y3 + 16, FIELD_X + FIELD_W, y3 + 16 + FIELD_H),
        "button": (fx, btn_y, fx + fw, btn_y + 56),
        "prenom_label": (fx, y),
        "tel_label": (fx, y2),
    }
    return page.convert("RGB"), geom

landing_base, GEOM = make_landing_base()

# champs vides : on dessine des placeholders sur une copie "base vide"
landing_empty = landing_base.copy()

def draw_field_placeholder(draw, geom_key, placeholder):
    x0, y0, x1, y1 = GEOM[geom_key]
    draw.rounded_rectangle([x0+2, y0+2, x1-2, y1-2], radius=9, fill=(252, 252, 253, 255))
    tb = draw.textbbox((0,0), placeholder, font=font(16))
    draw.text((x0+16, y0 + (42-(tb[3]-tb[1]))//2 - 2), placeholder, font=font(16), fill=(178, 178, 186))

# (landing_empty = base vierge ; placeholders dessinés par frame)

# ============ PHASE A : scène du clic (identique à la fin du spot 1) ============
PHONE_X, PHONE_Y = 1240, 130
PHONE_W, PHONE_H = 500, 820
SCREEN_INSET = 18
SCREEN_X = PHONE_X + SCREEN_INSET
SCREEN_Y = PHONE_Y + SCREEN_INSET
SCREEN_W = PHONE_W - SCREEN_INSET*2
SCREEN_H = PHONE_H - SCREEN_INSET*2

def frame_phone(t, icon_alpha=1.0):
    progress = t / DURATION
    zoom = 1.0 + 0.10 * ease_in_out(progress)
    bw, bh = int(W * zoom), int(H * zoom)
    scale = max(bw / hero_base.width, bh / hero_base.height)
    nw, nh = int(hero_base.width * scale), int(hero_base.height * scale)
    hero_resized = hero_base.resize((nw, nh), Image.LANCZOS)
    cx = clamp((nw - bw)//2 - int(80 * progress), 0, nw - bw)
    cy = clamp((nh - bh)//2, 0, nh - bh)
    frame = hero_resized.crop((cx, cy, cx + bw, cy + bh)).resize((W, H), Image.LANCZOS)

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for x in range(W):
        if x > 1000:
            a = int(140 * (x - 1000) / 920)
            od.line([(x, 0), (x, H)], fill=(0, 0, 0, a))
    for y in range(H):
        if y > 780:
            a = int(180 * (y - 780) / 300)
            od.line([(0, y), (W, y)], fill=(0, 0, 0, a))
    frame = Image.alpha_composite(frame.convert("RGBA"), overlay).convert("RGB")

    draw = ImageDraw.Draw(frame, "RGBA")
    # icônes sociales flottantes (fondu sortant avant la transition)
    bob = math.sin(t * 3.0) * 8
    if icon_alpha <= 0.01:
        icon_alpha = 0.0
    ia = int(255 * icon_alpha)
    if icon_alpha > 0.01:
        tx, ty = 1130, 220 + bob
        draw.rounded_rectangle([tx, ty, tx+110, ty+110], radius=28, fill=(0, 0, 0, ia))
        draw.text((tx+28, ty+18), "♪", font=font(64, True), fill=(0, 240, 255, ia))
        draw.text((tx+36, ty+22), "♪", font=font(64, True), fill=(255, 0, 80, ia))
        ix, iy = 1760, 90 - bob*0.7
        draw.rounded_rectangle([ix, iy, ix+110, iy+110], radius=28, fill=(214, 41, 144, ia))
        draw.rounded_rectangle([ix+6, iy+6, ix+104, iy+104], radius=24, outline=(255, 255, 255, ia), width=6)
        draw.ellipse([ix+32, iy+32, ix+78, iy+78], outline=(255, 255, 255, ia), width=6)
        draw.ellipse([ix+82, iy+22, ix+94, iy+34], fill=(255, 255, 255, ia))
        fx, fy = 1760, 760 + bob*0.5
        draw.ellipse([fx, fy, fx+110, fy+110], fill=(24, 119, 242, ia))
        draw.text((fx+32, fy+12), "f", font=font(72, True), fill=(255, 255, 255, ia))

    # ombre téléphone
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([PHONE_X+18, PHONE_Y+28, PHONE_X+PHONE_W+18, PHONE_Y+PHONE_H+28], radius=64, fill=(0, 0, 0, 140))
    shadow = shadow.filter(ImageFilter.GaussianBlur(24))
    frame = Image.alpha_composite(frame.convert("RGBA"), shadow).convert("RGB")
    draw = ImageDraw.Draw(frame, "RGBA")

    # corps téléphone
    draw.rounded_rectangle([PHONE_X, PHONE_Y, PHONE_X+PHONE_W, PHONE_Y+PHONE_H], radius=64, fill=(12, 12, 14, 255), outline=(60, 60, 66, 255), width=3)
    draw.rounded_rectangle([PHONE_X-6, PHONE_Y+180, PHONE_X, PHONE_Y+280], radius=4, fill=(40, 40, 44, 255))
    draw.rounded_rectangle([PHONE_X-6, PHONE_Y+300, PHONE_X, PHONE_Y+380], radius=4, fill=(40, 40, 44, 255))

    # écran : pub Citroën (c'est elle qui est cliquée)
    screen = ad_screen.resize((SCREEN_W, SCREEN_H), Image.LANCZOS)
    mask = rounded_rect_mask((SCREEN_W, SCREEN_H), 48)
    frame.paste(screen, (SCREEN_X, SCREEN_Y), mask)
    draw = ImageDraw.Draw(frame, "RGBA")
    draw.rounded_rectangle([SCREEN_X+SCREEN_W//2-70, SCREEN_Y+8, SCREEN_X+SCREEN_W//2+70, SCREEN_Y+32], radius=12, fill=(0, 0, 0, 255))

    # ripple de tap sur le CTA (à partir de 0.28s)
    if t >= 0.28:
        cta_cx = SCREEN_X + SCREEN_W//2
        cta_cy = SCREEN_Y + int(651/760 * SCREEN_H)
        rt = clamp((t - 0.28) / 0.45, 0, 1)
        r = int(16 + rt * 110)
        alpha = int(230 * (1 - rt))
        if alpha > 0:
            draw.ellipse([cta_cx-r, cta_cy-r, cta_cx+r, cta_cy+r], outline=(255, 255, 255, alpha), width=5)
            draw.ellipse([cta_cx-12, cta_cy-12, cta_cx+12, cta_cy+12], fill=(255, 255, 255, alpha))
    return frame

# ============ Fondus / helpers ============
def white_fade(frame, alpha):
    """Voile clair (transition vers la page)."""
    white = Image.new("RGB", (W, H), (245, 244, 242))
    return Image.blend(frame, white, clamp(alpha, 0, 1))

def chevron_signature(draw, W_, base_y, alpha):
    """Signature CITROËN (pilule sombre + ^^ + wordmark)."""
    chev = "CITROËN"
    f_chev = font(28, True)
    cb = draw.textbbox((0, 0), chev, font=f_chev)
    cw = cb[2]-cb[0]
    cx0 = (W_-cw)//2
    draw.text(((W_-26)//2, base_y - 118), "^^", font=font(30, True), fill=(218, 0, 36, alpha))
    draw.rounded_rectangle([cx0-20, base_y - 82, cx0+cw+20, base_y - 30], radius=17, fill=(0, 0, 0, min(255, int(200*alpha/255))))
    draw.text((cx0, base_y - 74), chev, font=f_chev, fill=(255, 255, 255, alpha))

def sign_pill(draw, txt, W_, H_, fade):
    alpha = int(255 * fade)
    f_big = font(46, True)
    bbox = draw.textbbox((0, 0), txt, font=f_big)
    tw, th = bbox[2]-bbox[0], bbox[3]-bbox[1]
    px = (W_ - tw)//2 - 36
    py = H_ - 128
    rise = int((1-fade)*18)
    draw.rounded_rectangle([px-8, py-16+rise, px+tw+44, py+th+24+rise], radius=26, fill=(0, 0, 0, int(212*fade)))
    draw.text((px+28, py+rise), txt, font=f_big, fill=(255, 255, 255, alpha))
    draw.rounded_rectangle([px+28, py+th+14+rise, px+28+170, py+th+20+rise], radius=3, fill=(218, 0, 36, alpha))

# ============ RENDU FRAMES ============
os.makedirs("frames_landing", exist_ok=True)

PRENOM = "Thomas"
TEL = "06 42 17 89 03"

def field_text(draw, box, text, placeholder, total_chars, t_now, t_start, cps=16):
    """Dessine la valeur (ou le placeholder) dans un champ, avec caret."""
    x0, y0, x1, y1 = box
    f = font(17)
    if t_now < t_start:
        draw.text((x0+16, y0 + 12), placeholder, font=f, fill=(178, 178, 186))
        return
    n = clamp(int((t_now - t_start) * cps) + 1, 1, len(text))
    shown = text[:n]
    tb = draw.textbbox((0,0), shown, font=f)
    draw.text((x0+16, y0 + 12), shown, font=f, fill=(25, 25, 28))
    # caret si pas fini
    if n < len(text) and int(t_now * 2) % 2 == 0:
        caret_x = x0 + 16 + (tb[2]-tb[0]) + 3
        draw.line([(caret_x, y0+11), (caret_x, y0+31)], fill=CITROEN_RED, width=2)

def focus_ring(draw, box, color=CITROEN_RED, width=3):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle([x0, y0, x1, y1], radius=10, outline=color, width=width)

def draw_cursor(draw, x, y):
    pts = [(x, y), (x, y+30), (x+8, y+23), (x+14, y+35), (x+19, y+32), (x+13, y+20), (x+23, y+20)]
    draw.polygon(pts, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255))

def landing_frame(t, include_cursor=True):
    frame = landing_empty.copy()
    d = ImageDraw.Draw(frame, "RGBA")

    # timeline de frappe
    T_PRENOM, T_TEL = 1.42, 1.78
    # champ Prénom
    if t < T_PRENOM:
        d.text((GEOM["prenom_box"][0]+16, GEOM["prenom_box"][1] + 12), "Thomas", font=font(17), fill=(178, 178, 186))
    else:
        n = clamp(int((t - T_PRENOM) * 14) + 1, 1, len(PRENOM))
        d.text((GEOM["prenom_box"][0]+16, GEOM["prenom_box"][1] + 12), PRENOM[:n], font=font(17), fill=(25, 25, 28))
        if n < len(PRENOM) and int(t * 3) % 2 == 0:
            tw = d.textbbox((0,0), PRENOM[:n], font=font(17))[2]
            d.line([(GEOM["prenom_box"][0]+16+tw+3, GEOM["prenom_box"][1]+11),
                    (GEOM["prenom_box"][0]+16+tw+3, GEOM["prenom_box"][1]+31)], fill=CITROEN_RED, width=2)
    # champ Téléphone
    if t < T_TEL:
        d.text((GEOM["tel_box"][0]+16, GEOM["tel_box"][1] + 12), "06 00 00 00 00", font=font(17), fill=(178, 178, 186))
    else:
        n = clamp(int((t - T_TEL) * 22) + 1, 1, len(TEL))
        d.text((GEOM["tel_box"][0]+16, GEOM["tel_box"][1] + 12), TEL[:n], font=font(17), fill=(25, 25, 28))
        if n < len(TEL) and int(t * 3) % 2 == 0:
            tw = d.textbbox((0,0), TEL[:n], font=font(17))[2]
            d.line([(GEOM["tel_box"][0]+16+tw+3, GEOM["tel_box"][1]+11),
                    (GEOM["tel_box"][0]+16+tw+3, GEOM["tel_box"][1]+31)], fill=CITROEN_RED, width=2)
    d.text((GEOM["cp_box"][0]+16, GEOM["cp_box"][1] + 12), "75011", font=font(17), fill=(178, 178, 186))

    # focus ring sur le champ actif
    if 1.30 <= t < T_TEL:
        focus_ring(d, GEOM["prenom_box"])
    elif t >= T_TEL:
        focus_ring(d, GEOM["tel_box"])

    # léger pulse sur le bouton une fois la frappe lancée
    if t >= 2.15:
        pulse = (math.sin((t-2.15)*10) + 1) / 2
        x0, y0, x1, y1 = GEOM["button"]
        glow = Image.new("RGBA", (W, H), (0,0,0,0))
        gd = ImageDraw.Draw(glow)
        a = int(60 + 70*pulse)
        gd.rounded_rectangle([x0-6, y0-6, x1+6, y1+6], radius=17, outline=(218, 0, 36, a), width=6)
        glow = glow.filter(ImageFilter.GaussianBlur(7))
        frame = Image.alpha_composite(frame.convert("RGBA"), glow).convert("RGB")
        d = ImageDraw.Draw(frame, "RGBA")

    if include_cursor and t < 2.35:
        # trajectoire du curseur : centre -> Prénom -> Téléphone
        prenom_c = ((GEOM["prenom_box"][0]+GEOM["prenom_box"][2])//2, (GEOM["prenom_box"][1]+GEOM["prenom_box"][3])//2)
        tel_c = ((GEOM["tel_box"][0]+GEOM["tel_box"][2])//2, (GEOM["tel_box"][1]+GEOM["tel_box"][3])//2)
        home = (1560, 700)
        if t < 1.42:
            e = ease_in_out(clamp((t-1.18)/0.24, 0, 1))
            cx, cy = lerp(home[0], prenom_c[0], e), lerp(home[1], prenom_c[1], e)
        else:
            e = ease_in_out(clamp((t-1.72)/0.16, 0, 1))
            cx, cy = lerp(prenom_c[0], tel_c[0], e), lerp(prenom_c[1], tel_c[1], e)
        # petit bobbing naturel
        cy += math.sin(t*6)*3
        draw_cursor(d, int(cx), int(cy))

    return frame

badge_font = font(20, True)
def draw_badge(draw):
    draw.rounded_rectangle([36, 36, 36+300, 36+50], radius=25, fill=(0, 0, 0, 150))
    draw.text((56, 48), "●  PUBLICITÉ  •  3s", font=badge_font, fill=(255, 255, 255))

for idx in range(FRAMES):
    t = idx / FPS

    # ---------- Phase A : scène du clic ----------
    if t < 0.5:
        ia_fade = 1.0 - clamp((t - 0.30) / 0.20, 0, 1)
        frame = frame_phone(t, icon_alpha=ia_fade)
        draw = ImageDraw.Draw(frame, "RGBA")
        draw_badge(draw)

    # ---------- Phase B : transition fluide vers la page ----------
    elif t < 1.25:
        e = ease_in_out(clamp((t - 0.5) / 0.75, 0, 1))
        base = frame_phone(0.5, icon_alpha=0.0)  # scène figée au moment du clic
        # voile clair progressif
        frame = white_fade(base, e * 0.85)

        # fenêtre arrondie qui s'agrandit : contenu pub -> landing
        rx0 = lerp(SCREEN_X, 0, e)
        ry0 = lerp(SCREEN_Y, 0, e)
        rx1 = lerp(SCREEN_X + SCREEN_W, W, e)
        ry1 = lerp(SCREEN_Y + SCREEN_H, H, e)
        rw, rh = int(rx1 - rx0), int(ry1 - ry0)
        radius = int(lerp(48, 0, e))
        # contenu : ad -> landing
        ad_scaled = ad_screen.resize((rw, rh), Image.LANCZOS)
        land_scaled = landing_base.resize((rw, rh), Image.LANCZOS)
        WHITE = Image.new("RGB", (rw, rh), (250, 250, 250))
        tmp = Image.blend(ad_scaled, WHITE, ease_in_out(clamp(e / 0.33, 0, 1)))
        content = Image.blend(tmp, land_scaled, ease_in_out(clamp((e - 0.16) / 0.52, 0, 1)))
        cmask = rounded_rect_mask((rw, rh), max(1, radius))
        frame.paste(content, (int(rx0), int(ry0)), cmask)

    # ---------- Phase C : landing interactive ----------
    else:
        frame = landing_frame(t)

    # ---------- Texte final ----------
    if t >= 2.30:
        fade = clamp((t - 2.30) / 0.45, 0, 1)
        d = ImageDraw.Draw(frame, "RGBA")
        txt = "« Une page dédiée pour chaque offre »"
        # voile bas pour lisibilité
        veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        vd = ImageDraw.Draw(veil)
        for y in range(H):
            if y > H - 210:
                a = int(150 * (y-(H-210))/210 * fade)
                vd.line([(0, y), (W, y)], fill=(0, 0, 0, a))
        frame = Image.alpha_composite(frame.convert("RGBA"), veil).convert("RGB")
        d = ImageDraw.Draw(frame, "RGBA")
        chevron_signature(d, W, H-158, int(255*fade))
        sign_pill(d, txt, W, H, fade)

    frame.save(f"frames_landing/frame_{idx:03d}.png")
    if idx % 15 == 0:
        print(f"frame {idx}/{FRAMES} t={t:.2f}s")

print("Frames landing done")
