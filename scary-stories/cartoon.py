"""Animated cartoon horror scenes drawn with PIL. Each visual loops every LOOP seconds."""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720
LOOP = 6.0
FONT_BOLD = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
TAU = 2 * math.pi

INK = (12, 10, 20)
SKY_TOP, SKY_BOT = (14, 16, 40), (52, 40, 78)
GLOW = (255, 214, 120)
EYE = (255, 236, 90)
RED_EYE = (255, 70, 60)

_cache = {}


def ph(t, k=1):
    return math.sin(TAU * k * t / LOOP)


def gradient(top, bot, w=W, h=H):
    key = ("g", top, bot, w, h)
    if key not in _cache:
        g = Image.new("RGB", (1, h))
        for y in range(h):
            f = y / (h - 1)
            g.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * f) for i in range(3)))
        _cache[key] = g.resize((w, h))
    return _cache[key].copy()


def vignette():
    if "vig" not in _cache:
        m = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(m)
        d.ellipse([-W * 0.15, -H * 0.25, W * 1.15, H * 1.25], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(120))
        black = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        black.putalpha(m.point(lambda v: int((255 - v) * 0.85)))
        _cache["vig"] = black
    return _cache["vig"]


def stars(d, t, n=70, seed=3, ymax=0.55):
    r = random.Random(seed)
    for i in range(n):
        x, y = r.random() * W, r.random() * H * ymax
        b = 120 + int(100 * (0.5 + 0.5 * ph(t + r.random() * 6, r.choice([1, 2]))))
        s = r.choice([1, 1, 2])
        d.ellipse([x - s, y - s, x + s, y + s], fill=(b, b, min(255, b + 30)))


def moon(d, x, y, r=48):
    d.ellipse([x - r - 18, y - r - 18, x + r + 18, y + r + 18], fill=(60, 58, 100))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(236, 232, 200))
    d.ellipse([x - r * 0.4, y - r * 0.5, x - r * 0.1, y - r * 0.2], fill=(214, 208, 176))
    d.ellipse([x + r * 0.2, y + r * 0.1, x + r * 0.55, y + r * 0.45], fill=(214, 208, 176))


def fog(img, t, y0=0.6, alpha=70, seed=5):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    r = random.Random(seed)
    for i in range(9):
        bx = r.random() * W
        x = (bx + (t / LOOP) * W * r.choice([1, -1])) % (W + 400) - 200
        y = H * y0 + r.random() * H * (1 - y0) - 40
        w, h = 260 + r.random() * 260, 50 + r.random() * 50
        d.ellipse([x - w, y - h, x + w, y + h], fill=(190, 190, 220, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(28))
    img.alpha_composite(layer)


def eyes_pair(d, x, y, s=10, open_=1.0, col=EYE):
    h = max(1, s * open_)
    for dx in (-s * 1.6, s * 1.6):
        d.ellipse([x + dx - s - 6, y - h - 6, x + dx + s + 6, y + h + 6], fill=tuple(int(c * 0.35) for c in col))
        d.ellipse([x + dx - s, y - h, x + dx + s, y + h], fill=col)
        if open_ > 0.5:
            d.ellipse([x + dx - s * 0.3, y - h * 0.7, x + dx + s * 0.3, y + h * 0.7], fill=INK)


def blink(t, offset=0.0):
    p = ((t + offset) % LOOP) / LOOP
    return 0.08 if 0.46 < p < 0.5 or 0.9 < p < 0.93 else 1.0


def tree(d, x, base, h, col=INK):
    d.rectangle([x - 6, base - h * 0.35, x + 6, base], fill=col)
    for k in range(3):
        w = h * (0.32 - k * 0.07)
        top = base - h * (0.3 + k * 0.25) - h * 0.3
        d.polygon([(x, top), (x - w, top + h * 0.45), (x + w, top + h * 0.45)], fill=col)


def silhouette(d, x, y, s=1.0, col=INK):
    d.ellipse([x - 22 * s, y - 120 * s, x + 22 * s, y - 76 * s], fill=col)
    d.polygon([(x - 34 * s, y - 72 * s), (x + 34 * s, y - 72 * s), (x + 28 * s, y), (x - 28 * s, y)], fill=col)


def ground(d, y, col=(20, 18, 32)):
    d.rectangle([0, y, W, H], fill=col)


# ---------------- scenes -----------------

def s_house(img, d, t, o):
    stars(d, t); moon(d, 1040, 130)
    ground(d, 560)
    for x in (80, 200, 1150, 1240):
        tree(d, x, 570, 300)
    d.rectangle([420, 300, 860, 570], fill=(34, 30, 52))
    d.polygon([(390, 310), (640, 150), (890, 310)], fill=(26, 22, 40))
    d.rectangle([760, 180, 800, 260], fill=(26, 22, 40))
    flick = 0.85 + 0.15 * ph(t, 3)
    lit = tuple(int(c * flick) for c in GLOW)
    for i, (x, y) in enumerate([(470, 360), (700, 360), (470, 460)]):
        d.rectangle([x, y, x + 90, y + 70], fill=lit if i == 1 else (16, 14, 28))
        d.line([x + 45, y, x + 45, y + 70], fill=INK, width=4); d.line([x, y + 35, x + 90, y + 35], fill=INK, width=4)
    a = 0.5 + 0.5 * ph(t)
    if a > 0.3:
        silhouette(d, 745, 432, 0.55, col=tuple(int(c * (1 - a) + 10 * a) for c in lit))
    d.rectangle([600, 470, 660, 570], fill=(16, 14, 28))
    if o.get("door_number"):
        d.text((614, 480), o["door_number"], font=font(22), fill=(200, 190, 150))
    fog(img, t, 0.75)


def s_hallway(img, d, t, o):
    d.rectangle([0, 0, W, H], fill=(22, 20, 32))
    vx, vy = 640, 330
    d.polygon([(0, 0), (W, 0), (vx + 120, vy - 90), (vx - 120, vy - 90)], fill=(30, 28, 40))
    d.polygon([(0, H), (W, H), (vx + 120, vy + 90), (vx - 120, vy + 90)], fill=(40, 34, 40))
    d.polygon([(0, 0), (vx - 120, vy - 90), (vx - 120, vy + 90), (0, H)], fill=(48, 44, 62))
    d.polygon([(W, 0), (vx + 120, vy - 90), (vx + 120, vy + 90), (W, H)], fill=(44, 40, 58))
    d.rectangle([vx - 120, vy - 90, vx + 120, vy + 90], fill=(10, 8, 16))
    for k, f in enumerate([0.15, 0.45, 0.75]):
        x0 = f * (vx - 120)
        y0 = vy - 90 - (vy - 90) * (1 - f) * 0.9
        on = not (k == 1 and int(t * 12) % 7 in (2, 3, 5))
        c = (250, 240, 200) if on else (60, 60, 60)
        d.rectangle([vx - (vx - x0) * 0.35, y0 - 6 * (1 - f) - 4, vx + (vx - x0) * 0.35, y0 + 4], fill=c)
        for side in (-1, 1):
            dx = (vx - x0) * (1 - f * 0.3) * side
            d.rectangle([vx + dx - 30 * (1 - f) - 8, vy - 60 * (1 - f * 0.6), vx + dx + 30 * (1 - f) + 8, vy + 140 * (1 - f * 0.6)], fill=(28, 22, 30))
    a = 0.6 + 0.4 * ph(t)
    silhouette(d, vx, vy + 85, 1.25 * a, col=(4, 2, 8))
    eyes_pair(d, vx, vy - 40 * a + 5, 4, blink(t), RED_EYE)
    if o.get("door_number"):
        d.text((90, 300), o["door_number"], font=font(40), fill=(200, 190, 150))


def s_bedroom(img, d, t, o):
    d.rectangle([0, 0, W, H], fill=(30, 28, 52))
    d.rectangle([0, 520, W, H], fill=(38, 30, 40))
    d.rectangle([820, 120, 1080, 380], fill=(20, 24, 56))
    moon(d, 980, 200, 34)
    d.line([950, 120, 950, 380], fill=INK, width=8); d.line([820, 250, 1080, 250], fill=INK, width=8)
    d.rectangle([810, 110, 1090, 390], outline=INK, width=10)
    d.polygon([(820, 380), (1080, 380), (1180, 700), (720, 700)], fill=(50, 50, 90))
    d.rectangle([120, 160, 330, 560], fill=(8, 6, 14))
    a = 0.5 + 0.5 * ph(t)
    silhouette(d, 225, 540, 2.6, col=(int(8 + 30 * (1 - a)), int(6 + 26 * (1 - a)), int(14 + 40 * (1 - a))))
    eyes_pair(d, 225, 270, 5, blink(t) * a, RED_EYE) if a > 0.4 else None
    d.rectangle([380, 420, 760, 560], fill=(80, 60, 90))
    d.rectangle([380, 380, 470, 440], fill=(200, 196, 210))
    d.rectangle([470, 400, 760, 470], fill=(110, 80, 120))
    d.rectangle([370, 340, 392, 600], fill=(50, 34, 40)); d.rectangle([748, 400, 770, 600], fill=(50, 34, 40))


def s_forest(img, d, t, o):
    stars(d, t, 40); moon(d, 300, 120, 40)
    ground(d, 600, (14, 12, 22))
    for layer, (col, h, spd, n) in enumerate([((40, 36, 64), 300, 0.5, 9), ((26, 22, 44), 400, 1, 7), ((10, 8, 18), 560, 2, 5)]):
        r = random.Random(layer)
        span = W + 300
        for i in range(n):
            x = (i * span / n + r.random() * 60 - (t / LOOP) * span * spd / 2) % span - 150
            tree(d, x, 600 + layer * 40, h + r.random() * 60, col)
    eyes_pair(d, 860, 470, 5, blink(t, 1.5) * (1 if ph(t) > -0.3 else 0.08), EYE)
    fog(img, t, 0.55, 80)


def s_road(img, d, t, o):
    stars(d, t, 50)
    d.rectangle([0, 330, W, H], fill=(12, 12, 18))
    d.polygon([(600, 330), (680, 330), (1180, H), (100, H)], fill=(36, 34, 40))
    p = (t / LOOP * 4) % 1
    for k in range(6):
        f = ((k + p) / 6) ** 2
        y = 330 + f * (H - 330); h = 8 + 60 * f; w = 2 + 10 * f
        d.polygon([(640 - w, y), (640 + w, y), (640 + w * 1.2, y + h), (640 - w * 1.2, y + h)], fill=(220, 200, 90))
    for side in (-1, 1):
        for k in range(5):
            f = ((k + p) / 5) ** 2
            x = 640 + side * (60 + f * 900); y = 330 + f * (H - 330)
            tree(d, x, y + 10, 40 + 380 * f)
    beam = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(beam)
    bd.polygon([(400, H), (880, H), (700, 360), (580, 360)], fill=(255, 250, 200, 50))
    img.alpha_composite(beam.filter(ImageFilter.GaussianBlur(20)))
    if ph(t) > 0.6:
        silhouette(d, 700, 400, 0.4, col=(4, 2, 8))


def s_door(img, d, t, o):
    d.rectangle([0, 0, W, H], fill=(46, 40, 58))
    for x in range(0, W, 80):
        d.line([x, 0, x, 620], fill=(40, 34, 52), width=3)
    d.rectangle([0, 620, W, H], fill=(30, 24, 30))
    d.rectangle([470, 120, 810, 630], fill=(24, 18, 22))
    d.rectangle([490, 140, 790, 622], fill=(86, 54, 44))
    for y0 in (170, 400):
        d.rectangle([520, y0, 760, y0 + 190], outline=(66, 40, 32), width=6)
    d.ellipse([740, 380, 764, 404], fill=(200, 170, 90))
    num = o.get("door_number")
    if num:
        d.rounded_rectangle([590, 80, 690, 130], 8, fill=(200, 180, 110))
        f = font(34); tw = d.textlength(num, font=f)
        d.text((640 - tw / 2, 82), num, font=f, fill=INK)
    d.rectangle([490, 622, 790, 632], fill=GLOW)
    x = 510 + (0.5 + 0.5 * ph(t)) * 220
    d.rectangle([x, 622, x + 26, 632], fill=INK); d.rectangle([x + 40, 622, x + 66, 632], fill=INK)
    light = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(light)
    ld.polygon([(490, 632), (790, 632), (900, H), (380, H)], fill=(255, 214, 120, 60))
    img.alpha_composite(light.filter(ImageFilter.GaussianBlur(10)))


def s_desk(img, d, t, o):
    d.rectangle([0, 0, W, H], fill=(18, 16, 26))
    d.rectangle([0, 470, W, H], fill=(70, 46, 36))
    cone = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(cone)
    fl = 1 if int(t * 12) % 23 else 0.6
    cd.polygon([(300, 210), (390, 210), (760, 680), (60, 680)], fill=(255, 220, 140, int(70 * fl)))
    img.alpha_composite(cone.filter(ImageFilter.GaussianBlur(25)))
    d.polygon([(290, 210), (400, 210), (370, 150), (320, 150)], fill=(40, 90, 60))
    d.line([345, 210, 300, 470], fill=(60, 60, 60), width=8); d.ellipse([250, 455, 350, 485], fill=(50, 50, 50))
    d.polygon([(420, 520), (640, 500), (640, 640), (420, 660)], fill=(232, 222, 196))
    d.polygon([(640, 500), (860, 520), (860, 660), (640, 640)], fill=(222, 212, 186))
    p = (t % LOOP) / LOOP
    for i in range(6):
        y = 525 + i * 18
        full = 180
        L = max(0, min(full, (p * 7 - i) * full))
        if L > 0:
            d.line([665, y, 665 + L, y + 2], fill=(90, 20, 20), width=3)
        d.line([440, y + 2, 610, y], fill=(120, 110, 100), width=2)
    # laminated rules card / clipboard
    d.rounded_rectangle([900, 430, 1100, 560], 10, fill=(230, 230, 210))
    for i in range(5):
        d.line([920, 455 + i * 20, 1080 - (i % 2) * 40, 455 + i * 20], fill=(60, 60, 80), width=3)
    d.rectangle([1150, 380, 1240, 470], fill=(30, 30, 40)); d.rectangle([1158, 388, 1232, 450], fill=(40, 60, 70))


def s_clock(img, d, t, o):
    d.rectangle([0, 0, W, H], fill=(26, 22, 40))
    for x in range(0, W, 60):
        d.line([x, 0, x, H], fill=(30, 26, 46), width=20)
    cx, cy, r = 640, 300, 190
    d.ellipse([cx - r - 20, cy - r - 20, cx + r + 20, cy + r + 20], fill=(90, 60, 40))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(232, 224, 196))
    for i in range(12):
        a = TAU * i / 12
        d.line([cx + math.sin(a) * r * 0.82, cy - math.cos(a) * r * 0.82, cx + math.sin(a) * r * 0.95, cy - math.cos(a) * r * 0.95], fill=INK, width=6)
    hour, minute = 3, 10
    ah = TAU * (hour + minute / 60) / 12; am = TAU * minute / 60
    d.line([cx, cy, cx + math.sin(ah) * r * 0.5, cy - math.cos(ah) * r * 0.5], fill=INK, width=12)
    d.line([cx, cy, cx + math.sin(am) * r * 0.75, cy - math.cos(am) * r * 0.75], fill=INK, width=8)
    tick = math.floor(t * 2) / (LOOP * 2)
    asec = TAU * tick
    d.line([cx, cy, cx + math.sin(asec) * r * 0.85, cy - math.cos(asec) * r * 0.85], fill=(180, 30, 30), width=3)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=INK)
    sw = 0.35 * ph(t, 2)
    px, py = cx + math.sin(sw) * 170, cy + r + 20 + math.cos(sw) * 170
    d.line([cx, cy + r + 20, px, py], fill=(150, 110, 60), width=6)
    d.ellipse([px - 26, py - 26, px + 26, py + 26], fill=(200, 160, 80))


def s_eyes(img, d, t, o):
    d.rectangle([0, 0, W, H], fill=(4, 3, 8))
    r = random.Random(11)
    for i in range(7):
        x, y = 120 + r.random() * 1040, 120 + r.random() * 420
        s = 6 + r.random() * 10
        a = 0.5 + 0.5 * ph(t + r.random() * 6)
        if a > 0.35:
            eyes_pair(d, x + 6 * ph(t, 1), y, s, blink(t, r.random() * 6) * a, r.choice([EYE, EYE, RED_EYE]))
    eyes_pair(d, 640, 340, 30, blink(t, 2), RED_EYE)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse([480, 280, 800, 400], fill=(255, 40, 30, 40))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))


def s_town(img, d, t, o):
    stars(d, t, 40)
    d.rectangle([0, 560, W, H], fill=(30, 28, 36))
    d.rectangle([0, 540, W, 560], fill=(60, 56, 66))
    r = random.Random(4)
    x = 0
    while x < W:
        w = 150 + r.random() * 100; h = 180 + r.random() * 160
        d.rectangle([x, 540 - h, x + w - 6, 540], fill=(r.randint(30, 50), r.randint(28, 40), r.randint(50, 70)))
        d.rectangle([x + 10, 540 - h - 14, x + w - 16, 540 - h], fill=(24, 20, 34))
        for wy in range(int(540 - h + 30), 470, 70):
            for wx in range(int(x + 20), int(x + w - 40), 50):
                on = r.random() < 0.25
                d.rectangle([wx, wy, wx + 26, wy + 34], fill=GLOW if on else (16, 14, 24))
        d.rectangle([x + 20, 450, x + w - 30, 540], fill=(14, 12, 20))
        x += w
    for lx in (220, 640, 1060):
        d.rectangle([lx - 4, 380, lx + 4, 560], fill=INK)
        on = not (lx == 640 and int(t * 12) % 9 in (1, 4))
        if on:
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
            gd.polygon([(lx - 10, 385), (lx + 10, 385), (lx + 90, 560), (lx - 90, 560)], fill=(255, 220, 140, 45))
            img.alpha_composite(g.filter(ImageFilter.GaussianBlur(12)))
        d.ellipse([lx - 12, 372, lx + 12, 396], fill=GLOW if on else (60, 60, 60))
    silhouette(d, 900 + 40 * ph(t), 600, 0.8, col=(4, 2, 8))
    fog(img, t, 0.75, 50)


def s_phone(img, d, t, o):
    d.rectangle([0, 0, W, H], fill=(10, 10, 18))
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse([340, 40, 940, 700], fill=(120, 160, 255, 40))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
    d.rounded_rectangle([480, 40, 800, 690], 40, fill=(20, 20, 26))
    d.rounded_rectangle([496, 70, 784, 660], 24, fill=(236, 238, 244))
    d.rectangle([496, 70, 784, 130], fill=(210, 214, 226))
    d.ellipse([620, 82, 660, 122], fill=(120, 120, 140))
    p = (t % LOOP) / LOOP
    bubbles = [(0, 2), (1, 1), (0, 3), (1, 2), (0, 1)]
    y = 150
    for i, (me, lines) in enumerate(bubbles):
        if p * 6 < i:
            break
        h = 20 + lines * 22
        if me:
            d.rounded_rectangle([600, y, 770, y + h], 16, fill=(60, 120, 250))
            for k in range(lines):
                d.line([616, y + 20 + k * 22, 750 - (k % 2) * 30, y + 20 + k * 22], fill=(220, 230, 255), width=6)
        else:
            d.rounded_rectangle([510, y, 690, y + h], 16, fill=(200, 202, 212))
            for k in range(lines):
                d.line([526, y + 20 + k * 22, 670 - (k % 2) * 40, y + 20 + k * 22], fill=(90, 90, 100), width=6)
        y += h + 16
    if p * 6 >= len(bubbles):
        for k in range(3):
            dy = 4 * ph(t + k * 0.3, 6)
            d.ellipse([530 + k * 22, y + 10 + dy, 544 + k * 22, y + 24 + dy], fill=(120, 120, 130))


def s_figure(img, d, t, o):
    d.rectangle([0, 0, W, H], fill=(10, 10, 20))
    ground(d, 600, (18, 16, 26))
    ang = 0.35 * ph(t)
    beam = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(beam)
    ox, oy = 700, 420
    L = 700
    a1, a2 = -0.25 + ang, 0.25 + ang
    bd.polygon([(ox, oy), (ox + math.cos(a1) * L, oy + math.sin(a1) * L), (ox + math.cos(a2) * L, oy + math.sin(a2) * L)], fill=(255, 245, 190, 70))
    img.alpha_composite(beam.filter(ImageFilter.GaussianBlur(14)))
    # cartoon protagonist
    x, y = 560, 600
    d.rounded_rectangle([x - 60, y - 230, x + 60, y - 60], 30, fill=(60, 80, 140))
    d.rectangle([x - 50, y - 70, x - 12, y], fill=(40, 40, 60)); d.rectangle([x + 12, y - 70, x + 50, y], fill=(40, 40, 60))
    d.ellipse([x - 55, y - 340, x + 55, y - 230], fill=(236, 200, 170))
    d.pieslice([x - 58, y - 350, x + 58, y - 260], 180, 360, fill=(70, 46, 30))
    look = 6 * ph(t)
    for dx in (-20, 20):
        d.ellipse([x + dx - 9 + look, y - 300, x + dx + 9 + look, y - 280], fill="white")
        d.ellipse([x + dx - 4 + look * 1.4, y - 295, x + dx + 4 + look * 1.4, y - 285], fill=INK)
    d.arc([x - 16, y - 272, x + 16, y - 250], 200, 340, fill=INK, width=4)
    d.line([x + 50, y - 190, ox - 10, oy], fill=(60, 80, 140), width=24)
    d.rounded_rectangle([ox - 30, oy - 12, ox + 10, oy + 12], 4, fill=(90, 90, 100))
    if ph(t) > 0.7:
        eyes_pair(d, 1100, 360 + 80 * ang, 8, 1, EYE)


def s_cabin(img, d, t, o):
    stars(d, t, 50); moon(d, 200, 110, 36)
    ground(d, 560, (16, 18, 24))
    for i, x in enumerate([60, 160, 1000, 1120, 1240]):
        tree(d, x, 580, 360 + 40 * (i % 2))
    d.rectangle([480, 380, 820, 570], fill=(80, 50, 36))
    for y in range(390, 570, 22):
        d.line([480, y, 820, y], fill=(60, 36, 26), width=4)
    d.polygon([(450, 390), (650, 260), (850, 390)], fill=(46, 30, 26))
    d.rectangle([730, 270, 770, 340], fill=(70, 60, 60))
    for k in range(4):
        p = ((t / LOOP * 2 + k / 4) % 1)
        r = 12 + 30 * p
        sm = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sm)
        sd.ellipse([750 - r + 30 * p, 250 - 200 * p - r, 750 + r + 30 * p, 250 - 200 * p + r], fill=(170, 170, 190, int(120 * (1 - p))))
        img.alpha_composite(sm.filter(ImageFilter.GaussianBlur(6)))
    d.rectangle([540, 440, 610, 500], fill=GLOW); d.rectangle([690, 450, 750, 570], fill=(40, 24, 20))
    eyes_pair(d, 1060, 470, 5, blink(t, 1), EYE); eyes_pair(d, 140, 500, 4, blink(t, 3.3), EYE)
    fog(img, t, 0.78, 50)


def s_campfire(img, d, t, o):
    stars(d, t, 60)
    ground(d, 520, (14, 14, 18))
    for i, x in enumerate(range(-40, W + 80, 110)):
        tree(d, x, 530, 260 + (i * 37) % 80)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    a = int(70 + 25 * ph(t, 5))
    gd.ellipse([340, 380, 940, 720], fill=(255, 140, 40, a))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(50)))
    d.polygon([(860, 600), (1000, 440), (1140, 600)], fill=(70, 110, 80))
    d.polygon([(1000, 440), (980, 600), (1020, 600)], fill=(30, 50, 36))
    d.line([560, 640, 720, 600], fill=(80, 50, 30), width=18); d.line([560, 600, 720, 640], fill=(80, 50, 30), width=18)
    for k, (col, sc) in enumerate([((255, 120, 30), 1.0), ((255, 200, 60), 0.6)]):
        pts = []
        for i in range(9):
            ang = math.pi + i * math.pi / 8
            r = (60 if i % 2 else 110) * sc * (1 + 0.15 * ph(t + i, 4 + k))
            pts.append((640 + math.cos(ang) * 60 * sc, 625 + math.sin(ang) * r))
        d.polygon(pts, fill=col)
    eyes_pair(d, 300, 470, 6, blink(t, 0.7), EYE); eyes_pair(d, 780, 440, 5, blink(t, 2.9), RED_EYE)


def s_car(img, d, t, o):
    d.rectangle([0, 0, W, H], fill=(6, 6, 12))
    d.polygon([(140, 80), (1140, 80), (1240, 430), (40, 430)], fill=(16, 18, 34))
    stars(d, t, 30, ymax=0.3)
    d.polygon([(590, 260), (690, 260), (1000, 430), (280, 430)], fill=(40, 38, 46))
    p = (t / LOOP * 4) % 1
    for k in range(4):
        f = ((k + p) / 4) ** 2
        y = 260 + f * 170
        d.rectangle([636 - 6 * f, y, 644 + 6 * f, y + 4 + 20 * f], fill=(220, 200, 90))
    d.rectangle([0, 430, W, H], fill=(22, 20, 26))
    d.ellipse([200, 470, 520, 790], outline=(50, 48, 56), width=30)
    d.rounded_rectangle([700, 470, 1000, 540], 10, fill=(30, 30, 38))
    for i in range(3):
        d.ellipse([730 + i * 90, 485, 770 + i * 90, 525], fill=(20, 60, 50))
    d.rounded_rectangle([520, 40, 760, 120], 14, fill=(30, 30, 38))
    d.rounded_rectangle([530, 50, 750, 110], 10, fill=(14, 14, 24))
    ap = blink(t, 1.2) if ph(t) > -0.2 else 0.05
    eyes_pair(d, 640, 80, 9, ap, RED_EYE)


def s_basement(img, d, t, o):
    d.rectangle([0, 0, W, H], fill=(14, 12, 18))
    sw = 0.3 * ph(t)
    bx, by = 640 + math.sin(sw) * 220, 40 + math.cos(sw) * 220
    light = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(light)
    ld.ellipse([bx - 420, by - 200, bx + 420, by + 560], fill=(255, 220, 150, 70))
    img.alpha_composite(light.filter(ImageFilter.GaussianBlur(60)))
    for i in range(8):
        y = 280 + i * 55; x0 = 140 + i * 50
        d.rectangle([x0, y, x0 + 380, y + 20], fill=(90, 66, 48)); d.rectangle([x0, y + 20, x0 + 380, y + 55], fill=(40, 30, 26))
    d.line([140, 270, 520, 720], fill=(60, 44, 34), width=12)
    d.line([640, 0, bx, by], fill=(30, 30, 30), width=3)
    d.ellipse([bx - 18, by - 10, bx + 18, by + 30], fill=GLOW)
    d.rectangle([900, 320, 1180, 720], fill=(6, 4, 10))
    eyes_pair(d, 1040, 460, 6, blink(t, 2.2), RED_EYE)


def s_motel(img, d, t, o):
    stars(d, t, 50)
    d.rectangle([0, 560, W, H], fill=(30, 28, 34))
    d.rectangle([80, 330, 1200, 560], fill=(70, 56, 70))
    d.rectangle([60, 300, 1220, 340], fill=(40, 30, 44))
    num = o.get("door_number")
    for i in range(7):
        x = 120 + i * 150
        d.rectangle([x, 400, x + 70, 560], fill=(110, 40, 40))
        d.rectangle([x + 90, 420, x + 140, 480], fill=GLOW if i in (2, 5) else (24, 22, 34))
        label = num if (num and i == 4) else str(10 + i)
        d.text((x + 20, 372), label, font=font(22), fill=(230, 220, 180))
    d.rectangle([1050, 120, 1066, 300], fill=INK)
    on = int(t * 12) % 11 not in (3, 4, 8)
    d.rounded_rectangle([930, 120, 1190, 210], 12, fill=(30, 20, 30))
    d.text((960, 135), "MOTEL", font=font(48), fill=(255, 80, 120) if on else (70, 40, 50))
    d.text((960, 190), "VACANCY", font=font(14), fill=(120, 255, 160) if on else (40, 60, 50))
    a = 0.5 + 0.5 * ph(t)
    if a > 0.3:
        silhouette(d, 790 - 40, 560, 1.2 * (0.8 + 0.2 * a), col=(4, 2, 8))


def s_graveyard(img, d, t, o):
    stars(d, t); moon(d, 980, 140, 56)
    ground(d, 520, (20, 24, 26))
    for x in (60, 1220):
        tree(d, x, 540, 400)
    r = random.Random(9)
    for i in range(7):
        x = 120 + i * 160 + r.random() * 30; y = 520 + r.random() * 120; h = 80 + r.random() * 60
        d.rounded_rectangle([x, y - h, x + 70, y], 30, fill=(90, 90, 104))
        d.line([x + 20, y - h + 40, x + 50, y - h + 40], fill=(60, 60, 74), width=5)
    d.rectangle([590, 330, 610, 500], fill=(90, 90, 104)); d.rectangle([550, 370, 650, 390], fill=(90, 90, 104))
    a = max(0, ph(t))
    gh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gh)
    gx, gy = 840, 400 + 20 * ph(t, 2)
    gd.ellipse([gx - 50, gy - 120, gx + 50, gy - 20], fill=(230, 240, 255, int(180 * a)))
    gd.polygon([(gx - 50, gy - 70), (gx + 50, gy - 70), (gx + 70, gy + 90), (gx - 70, gy + 90)], fill=(230, 240, 255, int(150 * a)))
    gd.ellipse([gx - 25, gy - 85, gx - 7, gy - 60], fill=(10, 10, 20, int(220 * a))); gd.ellipse([gx + 7, gy - 85, gx + 25, gy - 60], fill=(10, 10, 20, int(220 * a)))
    img.alpha_composite(gh.filter(ImageFilter.GaussianBlur(3)))
    fog(img, t, 0.65, 90)


def s_lake(img, d, t, o):
    stars(d, t, 70, ymax=0.45); moon(d, 900, 120, 46)
    d.rectangle([0, 330, W, H], fill=(16, 22, 44))
    for i, x in enumerate(range(-20, W + 60, 70)):
        tree(d, x, 340, 120 + (i * 29) % 60, (10, 10, 20))
    for k in range(10):
        y = 360 + k * 22
        w = 60 - k * 3 + 10 * ph(t + k * 0.4, 2)
        d.line([900 - w, y, 900 + w, y], fill=(200, 200, 170), width=3)
    d.polygon([(0, 560), (520, 500), (520, 530), (0, 610)], fill=(70, 50, 40))
    for x in range(40, 520, 80):
        d.rectangle([x, 520 - x * 0.1, x + 10, 640], fill=(50, 36, 30))
    rise = max(0, ph(t))
    hy = 470 - 50 * rise
    d.ellipse([700, hy, 760, hy + 70], fill=(10, 12, 20))
    d.rectangle([690, 470, 770, 520], fill=(16, 22, 44))
    for k in range(3):
        rr = 40 + k * 18 + 8 * ph(t, 2)
        d.ellipse([730 - rr, 478 - rr * 0.15, 730 + rr, 478 + rr * 0.15], outline=(80, 90, 130), width=2)
    if rise > 0.5:
        eyes_pair(d, 730, hy + 26, 4, 1, EYE)


def s_attic(img, d, t, o):
    d.rectangle([0, 0, W, H], fill=(36, 28, 30))
    d.polygon([(0, 0), (640, 0), (0, 520)], fill=(26, 20, 22)); d.polygon([(W, 0), (640, 0), (W, 520)], fill=(26, 20, 22))
    for k in range(6):
        d.line([640, 0, k * 256, 720], fill=(46, 34, 32), width=6)
    d.rectangle([0, 600, W, H], fill=(54, 40, 34))
    d.ellipse([560, 120, 720, 280], fill=(30, 34, 70)); moon(d, 610, 170, 22)
    d.line([640, 120, 640, 280], fill=INK, width=8); d.line([560, 200, 720, 200], fill=INK, width=8)
    light = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(light)
    ld.polygon([(570, 200), (710, 200), (900, 700), (380, 700)], fill=(170, 180, 255, 35))
    img.alpha_composite(light.filter(ImageFilter.GaussianBlur(20)))
    for (x, y, w, h) in [(80, 500, 180, 120), (200, 440, 140, 100), (1000, 480, 200, 140), (1060, 400, 120, 90)]:
        d.rectangle([x, y, x + w, y + h], fill=(120, 90, 60)); d.line([x, y + 20, x + w, y + 20], fill=(90, 66, 44), width=4)
    rock = 0.18 * ph(t, 1)
    cx, cy = 640, 600
    def rot(px, py):
        return (cx + (px - cx) * math.cos(rock) - (py - cy) * math.sin(rock), cy + (px - cx) * math.sin(rock) + (py - cy) * math.cos(rock))
    d.polygon([rot(560, 420), rot(600, 420), rot(610, 560), rot(570, 560)], fill=(70, 44, 30))
    d.polygon([rot(570, 540), rot(720, 540), rot(720, 560), rot(570, 560)], fill=(70, 44, 30))
    d.line([rot(580, 560), rot(590, 640)], fill=(70, 44, 30), width=10); d.line([rot(710, 560), rot(700, 640)], fill=(70, 44, 30), width=10)
    d.arc([500, 600, 780, 680], 10, 170, fill=(70, 44, 30), width=10)


SCENES = {k[2:]: v for k, v in globals().items() if k.startswith("s_")}


def font(size):
    key = ("f", size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(FONT_BOLD, size)
    return _cache[key]


def render(visual, t, opts=None):
    opts = opts or {}
    img = gradient(SKY_TOP, SKY_BOT).convert("RGBA")
    d = ImageDraw.Draw(img)
    SCENES.get(visual, s_eyes)(img, d, t, opts)
    img.alpha_composite(vignette())
    return img.convert("RGB")
