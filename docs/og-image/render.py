#!/usr/bin/env python3
"""Render the dotenvx-gui GitHub social preview (1280x640 PNG).

Editable source for docs/og-image.png. Re-run after changing copy or colours:
    python3 docs/og-image/render.py
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1280, 640
OUT = Path(__file__).resolve().parent.parent / "og-image.png"
ROOT = Path(__file__).resolve().parents[2]
MONO = "/System/Library/Fonts/SFNSMono.ttf"
SANS = "/System/Library/Fonts/SFNS.ttf"
SERIF = "/System/Library/Fonts/NewYork.ttf"
COND = "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf"
DIN = "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf"
EMOJI = "/System/Library/Fonts/Apple Color Emoji.ttc"


def font(size, weight="Regular", path=MONO):
    f = ImageFont.truetype(path, size)
    if weight:
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
    return f


def tint(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def tw(d, s, f):
    return d.textlength(s, font=f)


def rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if tw(d, trial, f) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def paste_rgba(img, path, box, mode="fit", radius=0):
    im = Image.open(path).convert("RGBA")
    bx1, by1, bx2, by2 = box
    bw, bh = bx2 - bx1, by2 - by1
    if mode == "stretch":
        im = im.resize((bw, bh), Image.LANCZOS)
    else:
        s = min(bw / im.width, bh / im.height)
        im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
        bx1 += (bw - im.width) // 2
        by1 += (bh - im.height) // 2
    if radius:
        mask = Image.new("L", im.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=radius, fill=255)
        im.putalpha(mask)
    img.paste(im, (int(bx1), int(by1)), im)
    return (int(bx1), int(by1), int(bx1 + im.width), int(by1 + im.height))


def save(img):
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes, {W}x{H})")


_TMP = ImageDraw.Draw(Image.new("RGB", (1, 1)))


def fit_font(text, maxw, size, weight="Heavy", path=MONO):
    while size > 12:
        f = font(size, weight, path)
        if _TMP.textlength(text, font=f) <= maxw:
            return f
        size -= 2
    return font(size, weight, path)


def shade(c, factor):
    r, g, b = tint(c)
    return tuple(max(0, min(255, round(v * factor))) for v in (r, g, b))


def tracked(d, xy, text, f, fill, spacing=2):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + spacing
    return x


def bez(p0, p1, p2, n=28):
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((
            (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1],
        ))
    return pts


def dashed(d, pts, fill, width=2, dash=10, gap=7):
    dist = 0.0
    on = True
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        seg = math.hypot(x2 - x1, y2 - y1)
        if seg == 0:
            continue
        ux, uy = (x2 - x1) / seg, (y2 - y1) / seg
        pos = 0.0
        while pos < seg:
            step = min((dash if on else gap) - dist, seg - pos)
            if on:
                d.line((x1 + ux * pos, y1 + uy * pos, x1 + ux * (pos + step), y1 + uy * (pos + step)), fill=fill, width=width)
            pos += step
            dist += step
            if dist >= (dash if on else gap):
                dist = 0.0
                on = not on
def main():
    PAPER, PAPER_D, INK, WOOD, WOOD_D = "#F1E8D5", "#E7DBC3", "#241B12", "#241A12", "#1A120C"
    GREEN, GREEN_L, GOLD, MUTED, BLUE = "#2F5D42", "#4C8562", "#D2A04C", "#8A7A63", "#3D5A86"
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # paper grain
    for x in range(0, W, 12):
        d.line((x, 0, x, H), fill="#EDE2CC", width=1)
    for y in range(0, H, 46):
        d.line((0, y, W, y), fill="#EBDFC8", width=1)

    def seal(cx, cy, r, fill, ring, hole):
        pts = []
        n = 28
        for i in range(n * 2):
            ang = math.pi * i / n
            rad = r * (1.0 if i % 2 == 0 else 0.9)
            pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
        d.polygon(pts, fill=fill)
        d.ellipse((cx - r * 0.72, cy - r * 0.72, cx + r * 0.72, cy + r * 0.72), outline=ring, width=max(1, round(r * 0.07)))
        d.ellipse((cx - r * 0.2, cy - r * 0.36, cx + r * 0.2, cy + r * 0.04), fill=hole)
        d.polygon([(cx - r * 0.11, cy - r * 0.05), (cx + r * 0.11, cy - r * 0.05),
                   (cx + r * 0.19, cy + r * 0.4), (cx - r * 0.19, cy + r * 0.4)], fill=hole)

    # ---------------- left column ----------------
    seal(112, 98, 48, GREEN, GREEN_L, PAPER)
    tracked(d, (172, 54), "SEALED MANIFEST", font(18, "Semibold"), "#8A6A2F", 2.6)
    d.text((168, 78), "dotenvx GUI", font=font(60, "Bold", SERIF), fill=INK)

    serif = font(33, "Medium", SERIF)
    d.text((66, 178), "A calm local workspace", font=serif, fill="#2B2117")
    d.text((66, 220), "for your .env files.", font=serif, fill="#2B2117")

    sub = font(21, "Regular", SANS)
    y = 286
    for line in wrap(d, "View, edit, encrypt, decrypt, and run with dotenvx \u2014 everything stays on localhost:7843.", sub, 480):
        d.text((66, y), line, font=sub, fill="#5E4E3B")
        y += 30

    # command card
    cx1, cy1, cx2, cy2 = 64, 394, 548, 478
    rr(d, (cx1, cy1, cx2, cy2), 16, fill=WOOD, outline="#3A2C1E", width=2)
    for gx in range(cx1 + 14, cx2 - 4, 14):
        d.line((gx, cy1 + 6, gx, cy2 - 6), fill="#2A1F15", width=2)
    d.text((cx1 + 24, cy1 + 18), "$", font=font(22, "Bold"), fill=GOLD)
    d.text((cx1 + 46, cy1 + 16), "dotenvx run -- npm start", font=font(22, "Semibold"), fill="#F4ECDD")
    d.text((cx1 + 24, cy1 + 54), "decrypts in memory \u00b7 child process only", font=font(15), fill="#B7A68C")

    for k, label in enumerate(("LOCAL ONLY", "SEALED VALUES", "NO CLOUD")):
        px = 64 + k * 164
        rr(d, (px, 506, px + 152, 540), 17, fill="#E4EDE2", outline="#A9C4AE", width=1)
        d.text((px + 76, 523), label, font=font(15, "Bold"), fill=GREEN, anchor="mm")

    d.text((64, 594), "github.com/toshon-jennings/dotenvx-gui", font=font(17), fill="#8A7A63")

    # ---------------- editor window ----------------
    x1, y1, x2, y2 = 600, 44, 1218, 596
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((x1 + 4, y1 + 12, x2 - 4, y2 + 10), radius=22, fill=(60, 45, 25, 60))
    shadow = shadow.filter(ImageFilter.GaussianBlur(16))
    img = Image.alpha_composite(img.convert("RGBA"), shadow).convert("RGB")
    d = ImageDraw.Draw(img)

    emask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(emask).rounded_rectangle((x1, y1, x2, y2), radius=20, fill=255)
    win = Image.new("RGB", (W, H), PAPER)
    wd = ImageDraw.Draw(win)
    # header wood
    wd.rectangle((x1, y1, x2, y1 + 68), fill=WOOD)
    for gx in range(x1, x2, 9):
        wd.line((gx, y1, gx, y1 + 68), fill="#2C2016" if (gx // 9) % 2 else "#231910", width=2)
    for k, col in enumerate((GOLD, GREEN_L, "#B85C4A")):
        wd.ellipse((x1 + 26 + k * 24, y1 + 27, x1 + 40 + k * 24, y1 + 41), fill=col)
    # active tab
    wd.rounded_rectangle((x1 + 112, y1 + 18, x1 + 338, y1 + 68), radius=10, fill=PAPER)
    wd.rectangle((x1 + 112, y1 + 52, x1 + 338, y1 + 68), fill=PAPER)
    wd.text((x1 + 132, y1 + 30), ".env.production", font=font(19, "Bold"), fill=INK)
    wd.text((x1 + 360, y1 + 30), ".env.local", font=font(18), fill="#B8A68B")

    # body rows
    rows = [
        ("# .env.production", "", "comment"),
        ("STRIPE_KEY=", "encrypted:BD3f9a71c2e84b", "SEALED"),
        ("SUPABASE_URL=", "https://xyz.supabase.co", "plain"),
        ("DB_PASSWORD=", "encrypted:BD71c2f0e9a13d", "SEALED"),
        ("RESEND_API_KEY=", "encrypted:BD9e04b6d1f77a", "SEALED"),
        ("NODE_ENV=", "production", "plain"),
    ]
    ry = y1 + 104
    for left, right, state in rows:
        if state == "comment":
            wd.text((x1 + 36, ry), left, font=font(19, "Medium"), fill=MUTED)
        else:
            lf = font(19, "Bold")
            wd.text((x1 + 36, ry), left, font=lf, fill=INK)
            lx = x1 + 36 + int(tw(wd, left, lf)) + 2
            if state == "SEALED":
                val = right[:21] + "\u2026"
                wd.rounded_rectangle((lx - 4, ry - 3, lx + tw(wd, val, font(19, "Medium")) + 8, ry + 28), radius=6, fill="#DCEADB")
                wd.text((lx + 2, ry), val, font=font(19, "Medium"), fill=GREEN)
                pw = 96
                px = x2 - 34 - pw
                wd.rounded_rectangle((px, ry - 2, px + pw, ry + 26), radius=14, fill="#2F5D42")
                wd.text((px + pw // 2, ry + 12), "SEALED", font=font(13, "Bold"), fill="#F1E8D5", anchor="mm")
            else:
                wd.text((lx + 2, ry), right, font=font(19, "Medium"), fill=BLUE)
                pw = 66
                px = x2 - 34 - pw
                wd.rounded_rectangle((px, ry - 2, px + pw, ry + 26), radius=14, outline="#C9BBA2", width=1)
                wd.text((px + pw // 2, ry + 12), "plain", font=font(13, "Semibold"), fill=MUTED, anchor="mm")
        ry += 56

    # status bar
    sy = y2 - 60
    wd.rectangle((x1, sy, x2, y2), fill=WOOD)
    for gx in range(x1, x2, 9):
        wd.line((gx, sy, gx, y2), fill="#2C2016" if (gx // 9) % 2 else "#231910", width=2)
    wd.ellipse((x1 + 28, sy + 26, x1 + 40, sy + 38), fill="#7FCF8E")
    wd.text((x1 + 50, sy + 17), "every value encrypted", font=font(19, "Semibold"), fill="#F1E8D5")
    wd.text((x2 - 92, sy + 18), "5 keys \u00b7 3 sealed", font=font(16), fill="#C3B296", anchor="ra")

    img.paste(win, (0, 0), emask)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x1, y1, x2, y2), radius=20, outline="#3A2C1E", width=2)
    seal(1168, 560, 36, GREEN, GREEN_L, PAPER)
    save(img)


if __name__ == "__main__":
    main()
