#!/usr/bin/env python3
"""
Génération vidéo publicitaire 3s - Acquisition prospect Citroën
1920x1080, 30fps, 90 frames
"""
import os
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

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
    # cover resize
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

def paste_rounded(base, overlay, pos, radius):
    mask = rounded_rect_mask(overlay.size, radius)
    base.paste(overlay, pos, mask)

def ease_out_cubic(x):
    return 1 - pow(1 - x, 3)

def ease_in_out(x):
    return 0.5 - 0.5 * math.cos(math.pi * x)

def clamp(v, a, b):
    return max(a, min(b, v))

# Load assets
hero_path = "assets/hero_young_man.jpg"
citroen_path = "assets/citroen_car_ad.jpg"
feed_path = "assets/phone_feed_bg.jpg"

hero_base = Image.open(hero_path).convert("RGB")  # 1376x768
citroen_img = Image.open(citroen_path).convert("RGB")
feed_img = Image.open(feed_path).convert("RGB")

# Pre-render tall feed strip for scrolling (460 x 1800)
FEED_W, FEED_H = 460, 1800
def make_feed_strip():
    strip = Image.new("RGB", (FEED_W, FEED_H), (18, 18, 20))
    d = ImageDraw.Draw(strip)
    # top bar
    d.rectangle([0, 0, FEED_W, 90], fill=(0, 0, 0))
    d.text((20, 28), "Pour toi", font=font(28, True), fill=(255, 255, 255))
    d.text((160, 28), "Suivi", font=font(28), fill=(160, 160, 160))
    d.text((FEED_W-50, 28), "⌕", font=font(32), fill=(255, 255, 255))
    # posts
    posts = [
        ((255, 90, 120), "@marie.danse", "1,2 M", "Danse challenge"),
        ((80, 180, 255), "@chef.lucas", "856 K", "Recette express"),
        ((255, 200, 80), "@voyage.mia", "2,1 M", "Coucher de soleil"),
        ((120, 255, 160), "@chien.fou", "3,4 M", "Mon chien trop mignon"),
        ((200, 120, 255), "@skate.tom", "1,8 M", "Session skate"),
        ((255, 140, 60), "@amis.toujours", "4,2 M", "Meilleurs amis"),
    ]
    y = 110
    for i, (col, user, likes, caption) in enumerate(posts):
        # card bg
        d.rounded_rectangle([12, y, FEED_W-12, y+260], radius=18, fill=(32, 32, 36))
        # image area: gradient + feed crop piece
        # use feed_img crop for realism
        try:
            # crop different region per post
            sx = (i * 120) % 600
            piece = feed_img.crop((sx, 0, sx+400, 300)).resize((FEED_W-40, 170), Image.LANCZOS)
            strip.paste(piece, (20, y+10))
        except:
            d.rounded_rectangle([20, y+10, FEED_W-20, y+180], radius=12, fill=col)
        # user row
        d.ellipse([20, y+190, 52, y+222], fill=col)
        d.text((62, y+192), user, font=font(20, True), fill=(255, 255, 255))
        d.text((FEED_W-110, y+192), "♥ " + likes, font=font(18), fill=(200, 200, 200))
        d.text((20, y+228), caption, font=font(18), fill=(180, 180, 180))
        y += 280
    return strip

feed_strip = make_feed_strip()

# Pre-render Citroën ad screen (460 x 760)
AD_W, AD_H = 460, 760
def make_ad_screen():
    ad = Image.new("RGB", (AD_W, AD_H), (255, 255, 255))
    d = ImageDraw.Draw(ad)
    # header sponsorisé
    d.rectangle([0, 0, AD_W, 72], fill=(255, 255, 255))
    # avatar
    d.ellipse([16, 14, 56, 54], fill=(220, 20, 40))
    d.text((24, 22), "C", font=font(22, True), fill=(255, 255, 255))
    d.text((66, 12), "Citroën", font=font(22, True), fill=(20, 20, 20))
    d.text((66, 38), "Sponsorisé • Publicité", font=font(16), fill=(120, 120, 120))
    d.text((AD_W-90, 22), "···", font=font(28, True), fill=(80, 80, 80))
    # car image
    car = load_cover(citroen_path, AD_W, 360)
    ad.paste(car, (0, 72))
    # red banner offer
    d.rectangle([0, 432, AD_W, 492], fill=(218, 0, 36))
    d.text((20, 442), "OFFRE EXCLUSIVE", font=font(20, True), fill=(255, 255, 255))
    d.text((AD_W-150, 442), "-30%*", font=font(24, True), fill=(255, 255, 255))
    # title
    d.text((20, 510), "Nouvelle Citroën C3", font=font(30, True), fill=(15, 15, 15))
    d.text((20, 548), "Dès 189 €/mois • Sans apport", font=font(20), fill=(80, 80, 80))
    # stars
    d.text((20, 582), "★★★★★  4,8/5  •  12 400 avis", font=font(18), fill=(255, 170, 0))
    # CTA button
    d.rounded_rectangle([20, 620, AD_W-20, 682], radius=16, fill=(218, 0, 36))
    # center text
    txt = "Découvrir l'offre  →"
    f = font(24, True)
    # measure
    bbox = d.textbbox((0,0), txt, font=f)
    tw = bbox[2]-bbox[0]
    d.text(((AD_W-tw)//2, 636), txt, font=f, fill=(255,255,255))
    # bottom small
    d.text((20, 700), "Voir plus • citroen.fr", font=font(16), fill=(140,140,140))
    d.text((20, 724), "*Offre valable jusqu'au 31/12", font=font(13), fill=(160,160,160))
    return ad

ad_screen = make_ad_screen()

os.makedirs("frames", exist_ok=True)

# Phone geometry
PHONE_X, PHONE_Y = 1240, 130
PHONE_W, PHONE_H = 500, 820
SCREEN_INSET = 18
SCREEN_X = PHONE_X + SCREEN_INSET
SCREEN_Y = PHONE_Y + SCREEN_INSET
SCREEN_W = PHONE_W - SCREEN_INSET*2  # 464
SCREEN_H = PHONE_H - SCREEN_INSET*2  # 784

for idx in range(FRAMES):
    t = idx / FPS  # 0..2.966
    progress = t / DURATION

    # --- Background Ken Burns ---
    # zoom 1.0 -> 1.10, pan slightly
    zoom = 1.0 + 0.10 * ease_in_out(progress)
    # target size with zoom
    bw, bh = int(W * zoom), int(H * zoom)
    # resize hero to bw,bh cover
    scale = max(bw / hero_base.width, bh / hero_base.height)
    nw, nh = int(hero_base.width * scale), int(hero_base.height * scale)
    hero_resized = hero_base.resize((nw, nh), Image.LANCZOS)
    # crop center with slight left bias to keep man
    cx = (nw - bw)//2 - int(80 * progress)  # pan left a bit
    cy = (nh - bh)//2
    cx = clamp(cx, 0, nw-bw)
    cy = clamp(cy, 0, nh-bh)
    frame = hero_resized.crop((cx, cy, cx+bw, cy+bh)).resize((W, H), Image.LANCZOS)

    # subtle dark gradient on right for phone contrast + bottom for text
    overlay = Image.new("RGBA", (W, H), (0,0,0,0))
    od = ImageDraw.Draw(overlay)
    # right gradient
    for x in range(W):
        if x > 1000:
            a = int(140 * (x-1000)/920)
            od.line([(x,0),(x,H)], fill=(0,0,0,a))
    # bottom gradient
    for y in range(H):
        if y > 780:
            a = int(180 * (y-780)/300)
            od.line([(0,y),(W,y)], fill=(0,0,0,a))
    frame = Image.alpha_composite(frame.convert("RGBA"), overlay).convert("RGB")

    draw = ImageDraw.Draw(frame, "RGBA")

    # --- Floating social icons (behind phone, bobbing) ---
    bob = math.sin(t * 3.0) * 8
    # TikTok icon (left of phone)
    tx, ty = 1130, 220 + bob
    draw.rounded_rectangle([tx, ty, tx+110, ty+110], radius=28, fill=(0,0,0,255))
    draw.text((tx+28, ty+18), "♪", font=font(64, True), fill=(0, 240, 255))
    draw.text((tx+36, ty+22), "♪", font=font(64, True), fill=(255, 0, 80))
    # Instagram (top-right, above phone, fully visible)
    ix, iy = 1760, 90 - bob*0.7
    draw.rounded_rectangle([ix, iy, ix+110, iy+110], radius=28, fill=(214, 41, 144, 255))
    draw.rounded_rectangle([ix+6, iy+6, ix+104, iy+104], radius=24, outline=(255,255,255,255), width=6)
    draw.ellipse([ix+32, iy+32, ix+78, iy+78], outline=(255,255,255,255), width=6)
    draw.ellipse([ix+82, iy+22, ix+94, iy+34], fill=(255,255,255,255))
    # Facebook (bottom-right, fully visible)
    fx, fy = 1760, 760 + bob*0.5
    draw.ellipse([fx, fy, fx+110, fy+110], fill=(24, 119, 242, 255))
    draw.text((fx+32, fy+12), "f", font=font(72, True), fill=(255,255,255))

    # --- Phone shadow ---
    shadow = Image.new("RGBA", (W, H), (0,0,0,0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([PHONE_X+18, PHONE_Y+28, PHONE_X+PHONE_W+18, PHONE_Y+PHONE_H+28], radius=64, fill=(0,0,0,140))
    shadow = shadow.filter(ImageFilter.GaussianBlur(24))
    frame = Image.alpha_composite(frame.convert("RGBA"), shadow).convert("RGB")
    draw = ImageDraw.Draw(frame, "RGBA")

    # --- Phone body ---
    draw.rounded_rectangle([PHONE_X, PHONE_Y, PHONE_X+PHONE_W, PHONE_Y+PHONE_H], radius=64, fill=(12,12,14,255), outline=(60,60,66,255), width=3)
    # side buttons
    draw.rounded_rectangle([PHONE_X-6, PHONE_Y+180, PHONE_X, PHONE_Y+280], radius=4, fill=(40,40,44,255))
    draw.rounded_rectangle([PHONE_X-6, PHONE_Y+300, PHONE_X, PHONE_Y+380], radius=4, fill=(40,40,44,255))

    # --- Screen content ---
    # Create screen canvas
    screen = Image.new("RGB", (SCREEN_W, SCREEN_H), (0,0,0))

    # Feed scrolling phase
    if t < 0.9:
        scroll = int((t / 0.9) * 700)  # scroll up
        # crop feed strip
        # feed_strip is 460 wide, screen 464 - resize slightly
        feed_resized = feed_strip.resize((SCREEN_W, FEED_H), Image.LANCZOS)
        # ensure scroll within bounds
        scroll = clamp(scroll, 0, FEED_H - SCREEN_H)
        screen = feed_resized.crop((0, scroll, SCREEN_W, scroll+SCREEN_H))
    elif t < 1.6:
        # transition: feed + ad sliding up
        trans = (t - 0.9) / 0.7  # 0..1
        e = ease_out_cubic(trans)
        # feed at final scroll
        feed_resized = feed_strip.resize((SCREEN_W, FEED_H), Image.LANCZOS)
        feed_view = feed_resized.crop((0, 700, SCREEN_W, 700+SCREEN_H))
        # ad slides from bottom
        ad_resized = ad_screen.resize((SCREEN_W, SCREEN_H), Image.LANCZOS)
        # composite: ad over feed with y offset
        screen = feed_view.copy()
        ad_y = int((1 - e) * SCREEN_H)
        if ad_y < SCREEN_H:
            screen.paste(ad_resized.crop((0, 0, SCREEN_W, SCREEN_H-ad_y)), (0, ad_y))
        # if fully in, just ad
        if e > 0.99:
            screen = ad_resized
    else:
        # ad full
        screen = ad_screen.resize((SCREEN_W, SCREEN_H), Image.LANCZOS)
        # subtle pulse on CTA after 2.0s
        if t > 2.0:
            pulse = 1 + 0.02 * math.sin((t-2.0)*8)
            # we could scale CTA but keep simple: draw highlight ring later

    # paste screen with rounded corners
    mask = rounded_rect_mask((SCREEN_W, SCREEN_H), 48)
    frame.paste(screen, (SCREEN_X, SCREEN_Y), mask)
    draw = ImageDraw.Draw(frame, "RGBA")

    # notch
    draw.rounded_rectangle([SCREEN_X+SCREEN_W//2-70, SCREEN_Y+8, SCREEN_X+SCREEN_W//2+70, SCREEN_Y+32], radius=12, fill=(0,0,0,255))

    # --- Tap ripple at 2.0-2.6s on CTA ---
    if 2.0 <= t <= 2.7:
        # CTA center in screen coords: approx x center, y ~ 650/760 * SCREEN_H
        cta_cx = SCREEN_X + SCREEN_W//2
        cta_cy = SCREEN_Y + int(651/760 * SCREEN_H)
        rt = (t - 2.0) / 0.7  # 0..1
        r = int(20 + rt * 90)
        alpha = int(220 * (1 - rt))
        draw.ellipse([cta_cx-r, cta_cy-r, cta_cx+r, cta_cy+r], outline=(255,255,255,alpha), width=4)
        draw.ellipse([cta_cx-10, cta_cy-10, cta_cx+10, cta_cy+10], fill=(255,255,255,alpha))
        # finger hint circle
        draw.ellipse([cta_cx-28, cta_cy-28, cta_cx+28, cta_cy+28], outline=(218,0,36,alpha), width=3)

    # --- Top-left badge ---
    draw.rounded_rectangle([36, 36, 36+320, 36+52], radius=26, fill=(0,0,0,160))
    draw.text((56, 48), "●  PUBLICITÉ  •  3s", font=font(20, True), fill=(255,255,255))

    # --- Bottom text overlay « Tout commence sur Internet » ---
    if t >= 2.2:
        fade = clamp((t - 2.2) / 0.4, 0, 1)
        alpha = int(255 * fade)
        # pill background
        txt = "« Tout commence sur Internet »"
        f_big = font(56, True)
        bbox = draw.textbbox((0,0), txt, font=f_big)
        tw = bbox[2]-bbox[0]
        th = bbox[3]-bbox[1]
        px = (W - tw)//2 - 36
        py = H - 150
        # shadow pill
        draw.rounded_rectangle([px-8, py-18, px+tw+44, py+th+28], radius=28, fill=(0,0,0, int(170*fade)))
        # Citroën chevrons above text (with dark pill for readability)
        chev = "CITROËN"
        f_chev = font(28, True)
        cb = draw.textbbox((0,0), chev, font=f_chev)
        cw = cb[2]-cb[0]
        cx0 = (W-cw)//2
        draw.rounded_rectangle([cx0-18, py-64, cx0+cw+18, py-18], radius=18, fill=(0,0,0, int(150*fade)))
        draw.text((cx0, py-56), chev, font=f_chev, fill=(255,255,255,alpha))
        # chevron ^^ in white
        draw.text(((W-40)//2, py-92), "^^", font=font(28, True), fill=(255,255,255,alpha))
        # main text with slight rise
        rise = int((1-fade)*20)
        draw.text((px+28, py+rise), txt, font=f_big, fill=(255,255,255,alpha))
        # underline accent
        draw.rounded_rectangle([px+28, py+th+18+rise, px+28+180, py+th+24+rise], radius=3, fill=(218,0,36,alpha))

    # --- Vignette subtle ---
    # (skip heavy vignette for perf, add border darkening via overlay already)

    frame.save(f"frames/frame_{idx:03d}.png", optimize=False)
    if idx % 15 == 0:
        print(f"frame {idx}/{FRAMES} t={t:.2f}s")

print("Frames done")
