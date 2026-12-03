#!/usr/bin/env python3
"""Генерация анимации раскрытия крыльев + слоёв для живых обоев.
Берёт assets/bird_folded.jpg и assets/bird_spread.jpg.
Запуск: python3 tools/make_bird.py   (нужны pillow, numpy)
"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INC = os.path.join(ROOT, "config/includes.chroot")
PLY = os.path.join(INC, "usr/share/plymouth/themes/winge")
WALL = os.path.join(INC, "usr/share/plasma/wallpapers/org.winge.bird/contents/images")
SDDM = os.path.join(INC, "usr/share/sddm/themes/winge")
for d in (PLY, WALL, SDDM):
    os.makedirs(d, exist_ok=True)

spread = Image.open(os.path.join(ROOT, "assets/bird_spread.jpg")).convert("RGB")   # 1536x1024
folded = Image.open(os.path.join(ROOT, "assets/bird_folded.jpg")).convert("RGB")   # 1254x1254

# ---- рабочий холст (в координатах spread) -----------------------------------
CW, CH = 1600, 1100
OX, OY = 32, 40                 # куда кладём spread на холст
def on_canvas(img, dx, dy):
    c = Image.new("RGB", (CW, CH), (0, 0, 0)); c.paste(img, (dx, dy)); return c

# folded: совмещаем голову (head ≈ (630,425) в folded) с головой spread (≈(770,330))
FDX, FDY = OX + 140, OY - 95
folded_c = on_canvas(folded, FDX, FDY)

# ---- маски тела / крыльев ----------------------------------------------------
body_poly = [(700,250),(842,250),(885,380),(895,560),(985,740),(925,905),(782,952),
             (640,905),(560,740),(655,560),(668,380)]
def mask_poly(poly, blur=14):
    m = Image.new("L", spread.size, 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    return m.filter(ImageFilter.GaussianBlur(blur))
body_m = mask_poly(body_poly)
lum = np.asarray(spread.convert("L")).astype(np.float32) / 255.0
alpha_all = np.clip(lum * 3.0, 0, 1)
def to_rgba(rgb_img, alpha):
    rgb = np.asarray(rgb_img).astype(np.float32)
    a = np.clip(alpha, 0, 1)
    col = np.where(a[..., None] > 0.01, rgb / np.maximum(a[..., None], 0.01), 0)
    col = np.clip(col, 0, 255).astype(np.uint8)
    return Image.fromarray(np.dstack([col, (a * 255).astype(np.uint8)]), "RGBA")

bm = np.asarray(body_m).astype(np.float32) / 255.0
H, W = lum.shape
xx = np.arange(W)[None, :].repeat(H, 0)
left_side = np.clip((770 - xx) / 24.0 + 0.5, 0, 1)
body_rgba  = to_rgba(spread, alpha_all * bm)
wingL_rgba = to_rgba(spread, alpha_all * (1 - bm) * left_side)
wingR_rgba = to_rgba(spread, alpha_all * (1 - bm) * (1 - left_side))

PIV_L, PIV_R = (700.0, 345.0), (840.0, 345.0)

def xform(img, pivot, angle_deg, scale):
    """поворот (против часовой на экране) и масштаб вокруг pivot"""
    th = math.radians(angle_deg); c, s = math.cos(th), math.sin(th)
    px, py = pivot
    # x_src = (c*dx - s*dy)/scale + px ; y_src = (s*dx + c*dy)/scale + py
    a, b = c / scale, -s / scale
    d, e = s / scale, c / scale
    cc = px - (a * px + b * py)
    f = py - (d * px + e * py)
    return img.transform(img.size, Image.AFFINE, (a, b, cc, d, e, f), Image.BICUBIC)

def smooth(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def over(base, top): 
    base = base.convert("RGBA"); base.alpha_composite(top); return base

def spread_composite(open_p):
    """open_p: 0 = крылья опущены, 1 = раскрыты (может быть чуть >1 — «перелёт»)"""
    ang = 84.0 * (1.0 - open_p)
    sc = 0.50 + 0.50 * min(open_p, 1.0) + 0.04 * max(open_p - 1.0, 0)
    wl = xform(wingL_rgba, PIV_L,  ang, sc)
    wr = xform(wingR_rgba, PIV_R, -ang, sc)
    img = Image.new("RGBA", spread.size, (0, 0, 0, 255))
    img = over(img, wl); img = over(img, wr); img = over(img, body_rgba)
    return img.convert("RGB")

# ---- финальный размер кадра Plymouth -----------------------------------------
FW, FH = 640, 540
FINAL_S = 0.395
try:
    FONT = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Light.otf", 40)
except Exception:
    try:
        FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 38)
    except OSError:
        FONT = ImageFont.load_default()

def glow(img, k=0.45, r=26):
    g = img.filter(ImageFilter.GaussianBlur(r))
    return ImageChops.screen(img, g.point(lambda v: int(v * k)))

def render(t):
    """t ∈ [0,1] — весь ролик"""
    fade_in   = smooth(t / 0.16)
    open_t    = smooth((t - 0.16) / 0.52)           # раскрытие
    overshoot = math.sin(max(0, min(1, (open_t - 0.85) / 0.15)) * math.pi) * 0.05 if open_t > 0.85 else 0
    open_p    = open_t + overshoot * (1 if open_t < 1 else 0)
    grow      = smooth((t - 0.12) / 0.70)
    text_a    = smooth((t - 0.70) / 0.26)
    open_cross= smooth((t - 0.16) / 0.20)           # складка -> собранная композиция
    eyes      = smooth((t - 0.55) / 0.2)

    comp = spread_composite(open_p)
    comp_c = on_canvas(comp, OX, OY)
    img = Image.blend(folded_c, comp_c, open_cross)
    if t > 0.6:   # к концу — точно оригинал spread (взгляд)
        img = Image.blend(img, on_canvas(spread, OX, OY), smooth((t - 0.6) / 0.25))
    img = img.point(lambda v: int(v * fade_in))
    img = glow(img, 0.28 + 0.3 * (1 - abs(2 * open_t - 1)), 30)
    # масштаб: пташка растёт; центр масштабирования — центр тела
    s = FINAL_S * (0.52 + 0.48 * grow)
    cx, cy = OX + 770, OY + 520
    out = Image.new("RGB", (FW, FH), (0, 0, 0))
    scaled = img.resize((int(CW * s), int(CH * s)), Image.LANCZOS)
    ox = int(FW / 2 - cx * s); oy = int(238 - cy * s)
    out.paste(scaled, (ox, oy))
    # подпись
    if text_a > 0:
        txt = Image.new("L", (FW, FH), 0)
        d = ImageDraw.Draw(txt)
        label = "W i n g e   O S"
        w = d.textlength(label, font=FONT)
        d.text(((FW - w) / 2, 452 + (1 - text_a) * 14), label, font=FONT, fill=int(235 * text_a))
        tg = txt.filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.5))
        out = ImageChops.screen(out, Image.merge("RGB", [ImageChops.lighter(txt, tg)] * 3))
    return out

if __name__ == "__main__":
    N = 100
    import sys
    only = [int(a) for a in sys.argv[1:]]
    for i in range(N):
        if only and i not in only: continue
        f = render(i / (N - 1))
        f.save(os.path.join(PLY, f"frame-{i:03d}.png"), optimize=True)
    # слои для живых обоев
    for name, im in (("body", body_rgba), ("wing_left", wingL_rgba), ("wing_right", wingR_rgba)):
        im.save(os.path.join(WALL, name + ".png"), optimize=True)
    final = render(1.0)
    final.save(os.path.join(SDDM, "bird.png"))
    print("ok")
