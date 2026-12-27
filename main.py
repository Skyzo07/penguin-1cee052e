#!/usr/bin/env python3
"""One Image: The Penguin on the Night Shift at the Tiny Lighthouse.

Draws a warm, funny night scene with PIL at 2x and downscales to
1024x1024: a penguin keeper (nearly as tall as his tiny lighthouse)
has just lit the lamp, mug of cocoa in flipper, guiding sleepy boats.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2  # supersample factor
W = H = 1024 * S


def sc(v):
    return v * S


def font(size, bold=True):
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    ]
    for n in names:
        if os.path.exists(n):
            return ImageFont.truetype(n, sc(size))
    return ImageFont.load_default()


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(img, top, mid, bot, horizon):
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        if t < horizon:
            c = lerp(top, mid, t / horizon)
        else:
            c = lerp(mid, bot, (t - horizon) / (1 - horizon))
        d.line([(0, y), (W, y)], fill=c)


def glow(base, cx, cy, r, color, alpha=160):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([sc(cx - r), sc(cy - r), sc(cx + r), sc(cy + r)],
              fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(sc(r * 0.55)))
    base.alpha_composite(layer)


def star(d, x, y, r, color):
    d.line([(sc(x - r), sc(y)), (sc(x + r), sc(y))], fill=color, width=sc(2))
    d.line([(sc(x), sc(y - r)), (sc(x), sc(y + r))], fill=color, width=sc(2))
    d.ellipse([sc(x - 2), sc(y - 2), sc(x + 2), sc(y + 2)], fill=color)


def boat(d, x, y, s, hull, sail, flip=1, zzz=True):
    """A sleepy little sailboat. s = scale, flip = facing."""
    # hull
    pts = [(x - 62 * s, y), (x + 62 * s, y), (x + 42 * s, y + 34 * s),
           (x - 40 * s, y + 34 * s)]
    d.polygon([(sc(a), sc(b)) for a, b in pts], fill=hull)
    d.line([(sc(x - 62 * s), sc(y)), (sc(x + 62 * s), sc(y))],
           fill=(255, 240, 210), width=sc(max(2, int(5 * s))))
    # mast + sail (droopy, sleepy)
    d.line([(sc(x), sc(y)), (sc(x), sc(y - 105 * s))],
           fill=(90, 60, 40), width=sc(max(2, int(5 * s))))
    sail_pts = [(x, y - 102 * s), (x, y - 8 * s),
                (x + flip * 58 * s, y - 14 * s)]
    d.polygon([(sc(a), sc(b)) for a, b in sail_pts], fill=sail)
    # closed eye on hull + rosy cheek
    ex = x + flip * 26 * s
    d.arc([sc(ex - 11 * s), sc(y + 2 * s), sc(ex + 11 * s), sc(y + 18 * s)],
          start=15, end=165, fill=(40, 34, 50), width=sc(max(2, int(4 * s))))
    d.ellipse([sc(ex - 34 * s), sc(y + 8 * s), sc(ex - 16 * s),
               sc(y + 20 * s)], fill=(255, 150, 150))
    # tiny lantern at stern
    lx = x - flip * 52 * s
    d.ellipse([sc(lx - 7 * s), sc(y - 26 * s), sc(lx + 7 * s),
               sc(y - 10 * s)], fill=(255, 205, 90),
              outline=(90, 60, 40), width=sc(2))
    if zzz:
        f = font(int(30 * s) + 8)
        d.text((sc(x + flip * 40 * s), sc(y - 130 * s)), "z",
               font=f, fill=(190, 215, 255))
        d.text((sc(x + flip * 62 * s), sc(y - 158 * s)), "Z",
               font=font(int(40 * s) + 10), fill=(210, 230, 255))


def main():
    random.seed(7)
    img = Image.new("RGBA", (W, H), (10, 16, 48, 255))
    gradient(img, (8, 12, 44), (28, 52, 102), (10, 42, 74), 0.72)
    d = ImageDraw.Draw(img, "RGBA")

    # stars
    for _ in range(170):
        x, y = random.uniform(0, 1024), random.uniform(0, 640)
        r = random.uniform(1, 3.2)
        a = random.randint(90, 255)
        d.ellipse([sc(x - r), sc(y - r), sc(x + r), sc(y + r)],
                  fill=(255, 248, 220, a))
    for x, y, r in [(120, 110, 12), (880, 90, 14), (700, 190, 10),
                    (300, 70, 9), (960, 300, 10), (60, 330, 9)]:
        star(d, x, y, r, (255, 240, 190, 230))

    # sleepy crescent moon, top right
    glow(img, 872, 138, 120, (255, 230, 160), 70)
    d = ImageDraw.Draw(img, "RGBA")
    moon = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(moon)
    md.ellipse([sc(800), sc(66), sc(944), sc(210)], fill=(255, 238, 180, 255))
    md.ellipse([sc(852), sc(44), sc(978), sc(190)], fill=(0, 0, 0, 0))
    # punch the bite out via alpha mask
    bite = Image.new("L", (W, H), 255)
    ImageDraw.Draw(bite).ellipse([sc(852), sc(44), sc(978), sc(190)], fill=0)
    from PIL import ImageChops
    moon.putalpha(ImageChops.darker(moon.getchannel("A"), bite))
    img.alpha_composite(moon)
    d = ImageDraw.Draw(img, "RGBA")
    # closed eye + smile on the crescent
    d.arc([sc(822), sc(120), sc(856), sc(148)], 15, 165,
          fill=(120, 90, 40), width=sc(5))
    d.arc([sc(826), sc(150), sc(856), sc(178)], 20, 140,
          fill=(120, 90, 40), width=sc(4))
    d.ellipse([sc(812), sc(146), sc(838), sc(162)], fill=(255, 170, 150))

    # distant hills
    d.polygon([(sc(x), sc(y)) for x, y in
               [(0, 700), (180, 620), (360, 690), (560, 630), (760, 695),
                (1024, 640), (1024, 760), (0, 760)]],
              fill=(16, 38, 74, 200))

    # sea
    sea_y = 742
    d.rectangle([0, sc(sea_y), W, H], fill=(12, 58, 96))
    for _ in range(90):
        x, y = random.uniform(0, 1024), random.uniform(sea_y + 14, 1006)
        ln = random.uniform(14, 52)
        a = random.randint(40, 130)
        d.line([(sc(x), sc(y)), (sc(x + ln), sc(y))],
               fill=(140, 205, 240, a), width=sc(3))

    # sleepy boats (drawn before beam so beam washes over them)
    boat(d, 150, 848, 0.92, (196, 84, 70), (255, 244, 214), flip=1)
    boat(d, 884, 884, 0.78, (70, 130, 170), (255, 228, 196), flip=-1)
    boat(d, 742, 788, 0.52, (120, 90, 170), (240, 240, 255), flip=-1)

    # rocky island, centre-left
    island = [(238, 820), (300, 742), (392, 706), (520, 700), (612, 738),
              (664, 820), (620, 862), (300, 862)]
    d.polygon([(sc(x), sc(y)) for x, y in island], fill=(52, 62, 92))
    d.polygon([(sc(x), sc(y)) for x, y in
               [(300, 742), (392, 706), (520, 700), (560, 730),
                (470, 748), (350, 756)]], fill=(238, 246, 255))
    for x, y, r in [(330, 800, 26), (580, 812, 30), (452, 828, 22)]:
        d.ellipse([sc(x - r), sc(y - r // 2), sc(x + r), sc(y + r // 2)],
                  fill=(66, 78, 112))
    # foam ring
    for x in range(250, 680, 34):
        d.arc([sc(x), sc(848), sc(x + 44), sc(878)], 0, 180,
              fill=(200, 232, 250, 190), width=sc(4))

    # ---- tiny lighthouse (left of penguin) ----
    lx, base_y = 392, 716          # centre x, base y
    top_y = 392                    # top of tower
    half_bot, half_top = 62, 44
    stripes = [(250, 248, 240), (214, 64, 62)] * 3
    n = 6
    for i in range(n):
        y0 = base_y - (base_y - top_y) * i / n
        y1 = base_y - (base_y - top_y) * (i + 1) / n
        h0 = half_bot + (half_top - half_bot) * i / n
        h1 = half_bot + (half_top - half_bot) * (i + 1) / n
        d.polygon([(sc(lx - h0), sc(y0)), (sc(lx + h0), sc(y0)),
                   (sc(lx + h1), sc(y1)), (sc(lx - h1), sc(y1))],
                  fill=stripes[i])
    # shading edge
    d.polygon([(sc(lx + 34), sc(base_y)), (sc(lx + half_bot), sc(base_y)),
               (sc(lx + half_top), sc(top_y)), (sc(lx + 26), sc(top_y))],
              fill=(30, 30, 70, 34))
    # door + warm window
    d.rounded_rectangle([sc(lx - 20), sc(base_y - 74), sc(lx + 20),
                         sc(base_y)], radius=sc(18), fill=(96, 58, 40))
    d.ellipse([sc(lx + 8), sc(base_y - 40), sc(lx + 16), sc(base_y - 32)],
              fill=(255, 205, 90))
    d.rounded_rectangle([sc(lx - 18), sc(532), sc(lx + 18), sc(584)],
                        radius=sc(12), fill=(255, 214, 110),
                        outline=(96, 58, 40), width=sc(4))
    d.line([(sc(lx), sc(532)), (sc(lx), sc(584))], fill=(96, 58, 40),
           width=sc(3))
    # gallery + railing
    d.rectangle([sc(lx - 64), sc(top_y - 14), sc(lx + 64), sc(top_y + 4)],
                fill=(44, 48, 78))
    for x in range(lx - 60, lx + 62, 15):
        d.line([(sc(x), sc(top_y - 44)), (sc(x), sc(top_y - 14))],
               fill=(44, 48, 78), width=sc(4))
    d.line([(sc(lx - 62), sc(top_y - 44)), (sc(lx + 62), sc(top_y - 44))],
           fill=(44, 48, 78), width=sc(4))

    # lamp room (oversized = the gag: lamp nearly penguin-head sized)
    lamp_cx, lamp_cy = lx, top_y - 96
    glow(img, lamp_cx, lamp_cy, 210, (255, 196, 84), 150)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([sc(lx - 46), sc(top_y - 150), sc(lx + 46),
                         sc(top_y - 44)], radius=sc(10),
                        fill=(255, 224, 130), outline=(44, 48, 78),
                        width=sc(6))
    for x in (lx - 23, lx, lx + 23):
        d.line([(sc(x), sc(top_y - 150)), (sc(x), sc(top_y - 44))],
               fill=(44, 48, 78), width=sc(4))
    # the bulb itself: a smiling sun-face lamp
    d.ellipse([sc(lamp_cx - 26), sc(lamp_cy - 26), sc(lamp_cx + 26),
               sc(lamp_cy + 26)], fill=(255, 246, 200))
    d.arc([sc(lamp_cx - 16), sc(lamp_cy - 12), sc(lamp_cx - 2),
           sc(lamp_cy + 2)], 15, 165, fill=(150, 100, 30), width=sc(4))
    d.arc([sc(lamp_cx + 2), sc(lamp_cy - 12), sc(lamp_cx + 16),
           sc(lamp_cy + 2)], 15, 165, fill=(150, 100, 30), width=sc(4))
    d.arc([sc(lamp_cx - 10), sc(lamp_cy + 2), sc(lamp_cx + 10),
           sc(lamp_cy + 18)], 20, 160, fill=(150, 100, 30), width=sc(4))
    # roof + sleeping gull
    d.polygon([(sc(lx - 58), sc(top_y - 150)), (sc(lx + 58), sc(top_y - 150)),
               (sc(lx), sc(top_y - 208))], fill=(214, 64, 62))
    d.ellipse([sc(lx - 8), sc(top_y - 216), sc(lx + 8), sc(top_y - 200)],
              fill=(255, 205, 90))
    gx, gy = lx + 34, top_y - 158
    d.ellipse([sc(gx - 24), sc(gy - 14), sc(gx + 24), sc(gy + 12)],
              fill=(245, 248, 252))
    d.ellipse([sc(gx + 12), sc(gy - 24), sc(gx + 36), sc(gy - 2)],
              fill=(245, 248, 252))
    d.polygon([(sc(gx + 34), sc(gy - 14)), (sc(gx + 48), sc(gy - 9)),
               (sc(gx + 34), sc(gy - 5))], fill=(255, 160, 60))
    d.arc([sc(gx + 18), sc(gy - 18), sc(gx + 30), sc(gy - 8)], 15, 165,
          fill=(60, 60, 80), width=sc(3))
    d.text((sc(gx + 40), sc(gy - 58)), "z", font=font(30),
           fill=(190, 215, 255))

    # light beams to the sleepy boats (soft, warm)
    beam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(beam)
    bd.polygon([(sc(lamp_cx), sc(lamp_cy)), (sc(60), sc(760)),
                (sc(240), sc(920))], fill=(255, 214, 110, 88))
    bd.polygon([(sc(lamp_cx), sc(lamp_cy)), (sc(790), sc(730)),
                (sc(970), sc(910))], fill=(255, 214, 110, 80))
    beam = beam.filter(ImageFilter.GaussianBlur(sc(16)))
    img.alpha_composite(beam)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- the penguin keeper (right of lighthouse, nearly its height) ----
    px, py = 600, 724              # feet centre / ground
    body_w, body_h = 196, 300
    top = py - body_h
    # feet
    for fx in (px - 52, px + 52):
        d.ellipse([sc(fx - 44), sc(py - 16), sc(fx + 44), sc(py + 14)],
                  fill=(255, 150, 50))
    # body
    d.ellipse([sc(px - body_w // 2), sc(top), sc(px + body_w // 2),
               sc(py)], fill=(34, 40, 66))
    # belly
    d.ellipse([sc(px - 66), sc(top + 96), sc(px + 66), sc(py - 8)],
              fill=(252, 250, 244))
    # face patch
    d.ellipse([sc(px - 62), sc(top + 26), sc(px + 62), sc(top + 128)],
              fill=(252, 250, 244))
    # sleepy-but-proud eyes (half lids, looking up at lamp = left)
    for ex in (px - 30, px + 30):
        d.ellipse([sc(ex - 13), sc(top + 58), sc(ex + 13), sc(top + 88)],
                  fill=(30, 30, 46))
        d.ellipse([sc(ex - 8), sc(top + 62), sc(ex + 1), sc(top + 71)],
                  fill=(255, 255, 255))
        d.rectangle([sc(ex - 14), sc(top + 54), sc(ex + 14), sc(top + 66)],
                    fill=(252, 250, 244))
        d.arc([sc(ex - 14), sc(top + 56), sc(ex + 14), sc(top + 76)],
              180, 360, fill=(30, 30, 46), width=sc(4))
    # beak, small satisfied smile
    d.polygon([(sc(px - 17), sc(top + 92)), (sc(px + 17), sc(top + 92)),
               (sc(px), sc(top + 114))], fill=(255, 150, 50))
    d.arc([sc(px - 14), sc(top + 104), sc(px + 14), sc(top + 124)],
          20, 160, fill=(180, 90, 30), width=sc(4))
    # cheeks
    for cx in (px - 52, px + 52):
        d.ellipse([sc(cx - 16), sc(top + 92), sc(cx + 16), sc(top + 110)],
                  fill=(255, 165, 155))
    # yellow keeper's sou'wester hat
    d.ellipse([sc(px - 92), sc(top - 6), sc(px + 92), sc(top + 34)],
              fill=(255, 196, 44))
    d.pieslice([sc(px - 62), sc(top - 62), sc(px + 62), sc(top + 40)],
               180, 360, fill=(255, 208, 70))
    d.rectangle([sc(px - 62), sc(top - 14), sc(px + 62), sc(top + 2)],
                fill=(214, 64, 62))
    # red scarf, tail blowing
    d.rounded_rectangle([sc(px - 70), sc(top + 122), sc(px + 70),
                         sc(top + 152)], radius=sc(14), fill=(214, 64, 62))
    d.polygon([(sc(px + 58), sc(top + 140)), (sc(px + 128), sc(top + 118)),
               (sc(px + 134), sc(top + 152)), (sc(px + 62), sc(top + 162))],
              fill=(196, 52, 52))
    for i in range(3):
        d.line([(sc(px + 128 + i * 3), sc(top + 152)),
                (sc(px + 132 + i * 3), sc(top + 168))],
               fill=(255, 220, 120), width=sc(4))
    # left flipper raised, just lit / polishing the lamp with a cloth
    d.polygon([(sc(px - 78), sc(top + 150)), (sc(px - 168), sc(top + 44)),
               (sc(px - 138), sc(top + 22)), (sc(px - 52), sc(top + 116))],
              fill=(34, 40, 66))
    d.ellipse([sc(px - 176), sc(top + 14), sc(px - 132), sc(top + 50)],
              fill=(255, 240, 200))  # polishing cloth
    for sx, sy, sr in [(px - 196, top - 6, 11), (px - 118, top - 14, 9),
                       (px - 160, top - 34, 8)]:
        star(d, sx, sy, sr, (255, 240, 180))  # lamp just polished: sparkle!
    # right flipper holding a steaming mug of cocoa
    d.polygon([(sc(px + 78), sc(top + 150)), (sc(px + 150), sc(top + 208)),
               (sc(px + 122), sc(top + 232)), (sc(px + 54), sc(top + 182))],
              fill=(34, 40, 66))
    mx, my = px + 138, top + 196
    d.rounded_rectangle([sc(mx - 30), sc(my), sc(mx + 30), sc(my + 48)],
                        radius=sc(8), fill=(70, 160, 200))
    d.arc([sc(mx + 22), sc(my + 6), sc(mx + 52), sc(my + 40)], 270, 90,
          fill=(70, 160, 200), width=sc(8))
    d.ellipse([sc(mx - 30), sc(my - 8), sc(mx + 30), sc(my + 10)],
              fill=(122, 74, 44))
    d.ellipse([sc(mx - 12), sc(my - 16), sc(mx + 12), sc(my - 2)],
              fill=(255, 252, 248))  # marshmallow
    for sx in (mx - 14, mx + 10):
        d.arc([sc(sx - 10), sc(my - 52), sc(sx + 10), sc(my - 24)],
              90, 270, fill=(220, 238, 255, 200), width=sc(4))
        d.arc([sc(sx - 10), sc(my - 76), sc(sx + 10), sc(my - 48)],
              270, 90, fill=(220, 238, 255, 160), width=sc(4))
    # heart on belly (warmth, reads at a glance)
    hx, hy, hs = px, top + 208, 17
    d.ellipse([sc(hx - hs), sc(hy - hs // 2), sc(hx), sc(hy + hs // 2)],
              fill=(240, 96, 110))
    d.ellipse([sc(hx), sc(hy - hs // 2), sc(hx + hs), sc(hy + hs // 2)],
              fill=(240, 96, 110))
    d.polygon([(sc(hx - hs + 2), sc(hy + 2)), (sc(hx + hs - 2), sc(hy + 2)),
               (sc(hx), sc(hy + hs + 6))], fill=(240, 96, 110))

    # string of warm bulbs from lighthouse roof to a pole by the penguin
    pole_x, pole_top = 772, 452
    d.line([(sc(pole_x), sc(pole_top)), (sc(pole_x), sc(724))],
           fill=(96, 58, 40), width=sc(7))
    x0, y0, x1, y1 = lx + 10, top_y - 196, pole_x, pole_top
    bulb_cols = [(255, 205, 90), (255, 150, 140), (150, 220, 255),
                 (170, 240, 170)]
    for i in range(41):
        t = i / 40
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t + math.sin(t * math.pi) * 34
        if i % 4 == 2:
            c = bulb_cols[(i // 4) % 4]
            glow(img, x, y + 12, 26, c, 110)
            d = ImageDraw.Draw(img, "RGBA")
            d.line([(sc(x), sc(y)), (sc(x), sc(y + 8))],
                   fill=(40, 40, 60), width=sc(3))
            d.ellipse([sc(x - 8), sc(y + 8), sc(x + 8), sc(y + 26)], fill=c)
        if i:
            pt = (i - 1) / 40
            px0 = x0 + (x1 - x0) * pt
            py0 = y0 + (y1 - y0) * pt + math.sin(pt * math.pi) * 34
            d.line([(sc(px0), sc(py0)), (sc(x), sc(y))],
                   fill=(30, 34, 58), width=sc(3))

    # alarm clock on the rocks: night-shift gag, nearly dawn
    ax, ay = 500, 700
    d.ellipse([sc(ax - 30), sc(ay - 30), sc(ax + 30), sc(ay + 30)],
              fill=(255, 250, 238), outline=(214, 64, 62), width=sc(7))
    d.ellipse([sc(ax - 38), sc(ay - 44), sc(ax - 14), sc(ay - 24)],
              fill=(214, 64, 62))
    d.ellipse([sc(ax + 14), sc(ay - 44), sc(ax + 38), sc(ay - 24)],
              fill=(214, 64, 62))
    d.line([(sc(ax), sc(ay)), (sc(ax), sc(ay - 20))], fill=(40, 40, 60),
           width=sc(5))
    d.line([(sc(ax), sc(ay)), (sc(ax + 15), sc(ay + 8))], fill=(40, 40, 60),
           width=sc(5))
    d.ellipse([sc(ax - 4), sc(ay - 4), sc(ax + 4), sc(ay + 4)],
              fill=(40, 40, 60))

    # foreground waves + sparkles on the light path
    for x in range(-20, 1044, 64):
        d.arc([sc(x), sc(958), sc(x + 72), sc(992)], 0, 180,
              fill=(150, 212, 245, 170), width=sc(5))
    random.seed(11)
    for _ in range(46):
        x = random.uniform(40, 980)
        y = random.uniform(770, 990)
        star(d, x, y, random.uniform(4, 8), (255, 226, 150, 170))

    # soft vignette
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.ellipse([sc(-260), sc(-260), sc(1284), sc(1284)],
               fill=(0, 0, 0, 0))
    vig = vig.filter(ImageFilter.GaussianBlur(sc(60)))
    img.alpha_composite(vig)

    out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    out.save("/output/entry.png", optimize=True)
    print("wrote /output/entry.png", out.size)


if __name__ == "__main__":
    main()
