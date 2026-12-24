#!/usr/bin/env python3
"""Render the 1 Prompt Art promo video (720x1280, 30fps, ~18.5s) as PNG frames.

Creative: one shared canvas that visibly repaints itself each time a stranger's
prompt lands. Hook first ("What if everyone painted the SAME picture?"), then
three prompts transform the same scene (dawn lighthouse -> star rain -> tiny
cat), a strip of saved moments, and an end card inviting the viewer to add
their own prompt at 1prompt.art. Frames go to /tmp/1pa-frames; ffmpeg encodes.
"""
import math
import os
import random
import shutil

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 720, 1280, 30
OUT = "/tmp/1pa-frames"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

random.seed(20261224)
STARS = [(random.uniform(0, W), random.uniform(0, 620), random.uniform(1.5, 3.5)) for _ in range(140)]
RAIN = [(random.uniform(0, W), random.uniform(0, H), random.uniform(260, 420)) for _ in range(70)]


def font(path, size):
    return ImageFont.truetype(path, size)


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))


def clamp01(x):
    return max(0.0, min(1.0, x))


def ease(t):
    t = clamp01(t)
    return t * t * (3 - 2 * t)


def gradient(img, top, bottom):
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=mix(top, bottom, y / H))


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def center_text(draw, text, y, fnt, fill, max_w=640, leading=1.18):
    for line in wrap(draw, text, fnt, max_w):
        w = draw.textlength(line, font=fnt)
        draw.text(((W - w) / 2, y), line, font=fnt, fill=fill)
        y += fnt.size * leading
    return y


def scene(img, t):
    """The shared painting. t in seconds; prompts land at 3.0 / 6.5 / 10.0."""
    dawn = ease((t - 3.4) / 1.6)          # prompt 1 paints in
    night = ease((t - 6.9) / 1.6)         # prompt 2 repaints to night
    cat_in = ease((t - 10.4) / 1.2)       # prompt 3 adds the cat

    sky_top = mix(mix((24, 22, 38), (58, 74, 140), dawn), (8, 10, 34), night)
    sky_bot = mix(mix((38, 34, 54), (250, 160, 92), dawn), (26, 30, 70), night)
    gradient(img, sky_top, sky_bot)
    d = ImageDraw.Draw(img, "RGBA")

    # Sun rising with dawn, sinking as night takes over.
    sun_y = lerp(980, 560, dawn) + 520 * night
    if dawn > 0.02 and night < 0.98:
        r = 86
        for glow in range(4, 0, -1):
            d.ellipse([W / 2 - r - glow * 26, sun_y - r - glow * 26,
                       W / 2 + r + glow * 26, sun_y + r + glow * 26],
                      fill=(255, 190, 110, 26))
        d.ellipse([W / 2 - r, sun_y - r, W / 2 + r, sun_y + r], fill=(255, 214, 140))

    # Moon + stars for the star-rain repaint.
    if night > 0.02:
        for x, y, r in STARS:
            a = int(230 * night * (0.55 + 0.45 * math.sin(t * 2.4 + x)))
            d.ellipse([x - r, y - r, x + r, y + r], fill=(235, 240, 255, max(0, a)))
        mx, my, mr = 556, 210, 52
        d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(240, 242, 230, int(255 * night)))
        d.ellipse([mx - mr + 34, my - mr - 10, mx + mr + 34, my + mr - 10],
                  fill=sky_top + (int(255 * night),))
        # Falling star rain.
        for x, y0, speed in RAIN:
            y = (y0 + speed * max(0.0, t - 6.9)) % (H + 120) - 60
            d.line([(x, y), (x - 14, y + 44)], fill=(200, 220, 255, int(190 * night)), width=3)
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 255, 255, int(230 * night)))

    # Sea.
    sea = mix(mix((30, 28, 48), (44, 84, 130), dawn), (14, 22, 54), night)
    d.rectangle([0, 880, W, H], fill=sea)
    for i in range(26):
        y = 906 + i * 14
        off = 26 * math.sin(t * 1.6 + i * 1.7)
        a = int(90 * max(dawn, night))
        d.line([(40 + off, y), (190 + off, y)], fill=(255, 220, 170, a), width=3)
        d.line([(430 - off, y + 6), (620 - off, y + 6)], fill=(190, 215, 255, a), width=3)

    # Rocky island + lighthouse (arrives with prompt 1).
    if dawn > 0.02:
        rock = mix((52, 48, 66), (30, 30, 46), night)
        d.polygon([(150, 920), (250, 800), (430, 790), (560, 920)], fill=rock)
        lx, base, top = 352, 806, 470
        stripe_h = (base - top) / 5
        for i in range(5):
            y0, y1 = top + i * stripe_h, top + (i + 1) * stripe_h
            w0 = lerp(30, 46, i / 5)
            w1 = lerp(30, 46, (i + 1) / 5)
            col = (238, 240, 244) if i % 2 == 0 else (216, 64, 64)
            col = mix(col, (90, 96, 130), night * 0.55)
            d.polygon([(lx - w0, y0), (lx + w0, y0), (lx + w1, y1), (lx - w1, y1)], fill=col)
        d.rectangle([lx - 34, top - 44, lx + 34, top], fill=(40, 42, 58))
        lamp = mix((255, 226, 150), (255, 240, 190), night)
        d.ellipse([lx - 17, top - 38, lx + 17, top - 6], fill=lamp)
        d.polygon([(lx - 42, top - 44), (lx + 42, top - 44), (lx, top - 84)], fill=(216, 64, 64))
        # Sweeping beam once night falls.
        if night > 0.05:
            ang = 0.5 * math.sin(t * 0.9)
            for sgn in (1, -1):
                ex = lx + sgn * 430 * math.cos(ang)
                ey = (top - 22) + sgn * 430 * math.sin(ang) * 0.55
                d.polygon([(lx, top - 22), (ex, ey - 46), (ex, ey + 46)],
                          fill=(255, 238, 180, int(52 * night)))

    # The tiny cat, sitting on the rock, tail swishing (prompt 3).
    if cat_in > 0.02:
        cx, cy = 478, 796
        s = cat_in
        body = (18, 18, 26)
        d.ellipse([cx - 30 * s, cy - 44 * s, cx + 30 * s, cy + 6 * s], fill=body)
        d.ellipse([cx - 21 * s, cy - 82 * s, cx + 21 * s, cy - 40 * s], fill=body)
        d.polygon([(cx - 19 * s, cy - 72 * s), (cx - 15 * s, cy - 96 * s), (cx - 4 * s, cy - 78 * s)], fill=body)
        d.polygon([(cx + 19 * s, cy - 72 * s), (cx + 15 * s, cy - 96 * s), (cx + 4 * s, cy - 78 * s)], fill=body)
        wag = 16 * math.sin(t * 3.2)
        d.line([(cx + 26 * s, cy), (cx + (52 + wag) * s, cy - 34 * s)], fill=body, width=max(2, int(9 * s)))
        for ex in (-8, 8):
            d.ellipse([cx + ex * s - 3, cy - 64 * s, cx + ex * s + 3, cy - 56 * s], fill=(255, 214, 120))
    return img


def prompt_bubble(draw, text, t, start):
    """A typed prompt pill near the top, like someone just submitted it."""
    appear = ease((t - start) / 0.35)
    if appear <= 0:
        return
    shown = text[: max(0, int(len(text) * clamp01((t - start - 0.15) / 0.9)))]
    fnt = font(REG, 37)
    label = f'"{shown}'
    w = min(640, draw.textlength(f'"{text}"', font=fnt) + 64)
    x0, y0 = (W - w) / 2, 96 - 26 * (1 - appear)
    draw.rounded_rectangle([x0, y0, x0 + w, y0 + 84], radius=42, fill=(255, 255, 255, int(238 * appear)))
    draw.text((x0 + 32, y0 + 20), label, font=fnt, fill=(26, 26, 40, int(255 * appear)))


def frame(t):
    img = Image.new("RGB", (W, H), (24, 22, 38))
    scene(img, t)
    d = ImageDraw.Draw(img, "RGBA")

    if t < 3.4:  # hook over the blank canvas
        a = int(255 * ease(t / 0.4) * (1 - ease((t - 2.9) / 0.5)))
        y = center_text(d, "What if everyone", 400, font(BOLD, 66), (255, 255, 255, a))
        y = center_text(d, "painted the", y + 6, font(BOLD, 66), (255, 255, 255, a))
        y = center_text(d, "SAME picture?", y + 10, font(BOLD, 78), (255, 205, 110, a))
        center_text(d, "one canvas · anyone can add to it", y + 34, font(REG, 36), (220, 224, 240, a))

    prompts = [(3.0, "a lighthouse at dawn"), (6.5, "make it rain stars"), (10.0, "add a tiny cat")]
    for start, text in prompts:
        if start <= t < start + 3.5:
            prompt_bubble(d, text, t, start)
    if 3.4 <= t < 13.5:
        center_text(d, "every prompt repaints the whole picture", 1130, font(BOLD, 38),
                    (255, 255, 255, 235))

    if t >= 13.5:  # saved-moments strip, then end card
        fade = ease((t - 13.5) / 0.6)
        overlay = Image.new("RGBA", (W, H), (10, 10, 24, int(196 * fade)))
        img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"), (0, 0))
        d = ImageDraw.Draw(img, "RGBA")
        if t < 16.0:
            center_text(d, "every stage stays", 270, font(BOLD, 54), (255, 255, 255))
            center_text(d, "saved as its own moment", 346, font(REG, 40), (210, 216, 238))
            for i, tt in enumerate((5.6, 9.1, 12.6)):
                thumb = Image.new("RGB", (W, H))
                scene(thumb, tt)
                thumb = thumb.resize((196, 348))
                x = 42 + i * 224
                d.rounded_rectangle([x - 5, 515, x + 201, 868], radius=16, fill=(255, 255, 255))
                img.paste(thumb, (x, 520))
            center_text(d, "moment 1 · moment 2 · moment 3 · yours?", 920, font(REG, 36),
                        (255, 220, 160))
        else:
            a = ease((t - 16.0) / 0.5)
            center_text(d, "1 Prompt Art", 360, font(BOLD, 84), (255, 255, 255, int(255 * a)))
            center_text(d, "one shared painting.", 500, font(REG, 42), (226, 230, 248, int(255 * a)))
            center_text(d, "one prompt a day,", 560, font(REG, 42), (226, 230, 248, int(255 * a)))
            center_text(d, "from anyone.", 618, font(REG, 42), (226, 230, 248, int(255 * a)))
            y = center_text(d, "add yours today", 730, font(BOLD, 58), (255, 205, 110, int(255 * a)))
            center_text(d, "1prompt.art", y + 26, font(BOLD, 64), (255, 255, 255, int(255 * a)))
    return img


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    total = int(18.5 * FPS)
    for i in range(total):
        frame(i / FPS).save(f"{OUT}/f{i:04d}.png")
    print(f"rendered {total} frames to {OUT}")


if __name__ == "__main__":
    main()
