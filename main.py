#!/usr/bin/env python3
"""Draw a newspaper front page summing up Sunday 6 December 2026.

Pure PIL drawing with the built-in default bitmap font only (no font files,
no network, no randomness). Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR).
Deterministic: the same bytes on every run.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 243, 232)
INK = (20, 20, 20)
RED = (178, 34, 34)
BLUE = (28, 68, 128)
GREY = (90, 86, 78)

FONT = ImageFont.load_default()


def big_text(img, x, y, text, scale, fill=INK, anchor="la", bg=PAPER):
    """Draw text with the default font, scaled up with NEAREST sampling."""
    tmp = Image.new("RGB", (1, 1), bg)
    d = ImageDraw.Draw(tmp)
    bbox = d.textbbox((0, 0), text, font=FONT)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tile = Image.new("RGB", (tw + 4, th + 4), bg)
    td = ImageDraw.Draw(tile)
    td.text((2 - bbox[0], 2 - bbox[1]), text, font=FONT, fill=fill)
    tile = tile.resize((tile.width * scale, tile.height * scale), Image.NEAREST)
    if anchor == "ma":  # centred on x
        x = x - tile.width // 2
    elif anchor == "ra":
        x = x - tile.width
    img.paste(tile, (x, y))
    return tile.width, tile.height


def text_w(text, scale):
    return int(FONT.getlength(text)) * scale


def wrap(text, max_w, scale):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(img, x, y, text, max_w, scale=2, leading=30, fill=INK):
    for line in wrap(text, max_w, scale):
        big_text(img, x, y, line, scale, fill=fill)
        y += leading
    return y


def rule(img, x0, y, x1, w=2, fill=INK):
    d = ImageDraw.Draw(img)
    d.line([(x0, y), (x1, y)], fill=fill, width=w)


def draw_scales(img, x0, y0, x1, y1):
    """Scales of justice in a framed panel."""
    d = ImageDraw.Draw(img)
    d.rectangle([x0, y0, x1, y1], outline=INK, width=3)
    d.rectangle([x0 + 8, y0 + 8, x1 - 8, y1 - 8], fill=(232, 222, 200))
    cx = (x0 + x1) // 2
    mid = y0 + 26
    d.line([(cx, y0 + 22), (cx, y1 - 42)], fill=INK, width=5)
    d.line([(cx - 88, mid + 26), (cx + 88, mid + 26)], fill=INK, width=5)
    d.ellipse([cx - 8, y0 + 12, cx + 8, y0 + 28], fill=RED)
    for s in (-1, 1):
        px = cx + s * 88
        d.line([(px, mid + 26), (px - 34, mid + 78)], fill=INK, width=3)
        d.line([(px, mid + 26), (px + 34, mid + 78)], fill=INK, width=3)
        d.line([(px - 34, mid + 78), (px + 34, mid + 78)], fill=INK, width=3)
        d.pieslice([px - 34, mid + 62, px + 34, mid + 96], 0, 180, fill=(196, 164, 92))
    d.rectangle([cx - 52, y1 - 42, cx + 52, y1 - 30], fill=INK)
    d.rectangle([cx - 66, y1 - 30, cx + 66, y1 - 20], fill=INK)
    big_text(img, x0 + 14, y1 - 74, "JUSTICE", 2, fill=GREY)


def draw_tunnel(img, x0, y0, x1, y1):
    """Expressway tunnel with fire and smoke."""
    d = ImageDraw.Draw(img)
    d.rectangle([x0, y0, x1, y1], outline=INK, width=3)
    d.rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], fill=(52, 52, 58))
    cx = (x0 + x1) // 2
    d.pieslice([cx - 95, y0 + 30, cx + 95, y0 + 220], 180, 360, fill=(24, 24, 28))
    d.rectangle([cx - 95, y0 + 125, cx + 95, y1 - 3], fill=(24, 24, 28))
    d.rectangle([x0 + 3, y1 - 46, x1 - 3, y1 - 3], fill=(70, 70, 76))
    d.line([(cx - 4, y1 - 46), (cx - 4, y1 - 3)], fill=(250, 200, 40), width=4)
    d.line([(cx + 4, y1 - 46), (cx + 4, y1 - 3)], fill=(250, 200, 40), width=4)
    # flames
    for dx, fh, col in ((-46, 66, (255, 120, 0)), (-14, 92, (255, 170, 0)),
                        (18, 76, (255, 120, 0)), (44, 54, (255, 200, 60))):
        fx = cx + dx
        d.polygon([(fx - 20, y1 - 46), (fx, y1 - 46 - fh), (fx + 20, y1 - 46)],
                  fill=col)
    # smoke
    for sx, sy, r in ((cx - 70, y0 + 52, 22), (cx - 30, y0 + 34, 26),
                      (cx + 18, y0 + 44, 22), (cx + 62, y0 + 30, 18)):
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(150, 148, 142))
    big_text(img, x0 + 12, y0 + 10, "GUANGDONG, CHINA", 2,
             fill=(240, 240, 235), bg=(52, 52, 58))


def draw_mine(img, x0, y0, x1, y1):
    """Mountains and a mine entrance."""
    d = ImageDraw.Draw(img)
    d.rectangle([x0, y0, x1, y1], outline=INK, width=3)
    d.rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], fill=(214, 196, 158))
    d.ellipse([x1 - 62, y0 + 12, x1 - 22, y0 + 52], fill=(250, 190, 60))
    d.polygon([(x0 + 3, y1 - 3), (x0 + 90, y0 + 60), (x0 + 190, y1 - 3)],
              fill=(146, 108, 66))
    d.polygon([(x0 + 130, y1 - 3), (x0 + 250, y0 + 40), (x1 - 3, y1 - 3)],
              fill=(120, 88, 54))
    d.polygon([(x0 + 90, y0 + 60), (x0 + 72, y0 + 84), (x0 + 108, y0 + 84)],
              fill=(250, 250, 245))
    cx = (x0 + x1) // 2
    d.pieslice([cx - 40, y1 - 64, cx + 40, y1 + 6], 180, 360, fill=(30, 28, 26))
    d.rectangle([cx - 40, y1 - 32, cx + 40, y1 - 3], fill=(30, 28, 26))
    d.rectangle([cx - 40, y1 - 64, cx + 40, y1 - 3], outline=(230, 210, 170),
                width=3)
    big_text(img, x0 + 12, y0 + 10, "REKO DIQ, PAKISTAN", 2, fill=INK)


def draw_jet(img, x0, y0, x1, y1):
    """Fighter jet over the sea."""
    d = ImageDraw.Draw(img)
    d.rectangle([x0, y0, x1, y1], outline=INK, width=3)
    d.rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], fill=(176, 208, 232))
    d.ellipse([x1 - 66, y0 + 12, x1 - 26, y0 + 52], fill=(250, 200, 80))
    cx = (x0 + x1) // 2
    cy = y0 + 40
    # tail fin, fuselage dart, swept main wing below
    d.polygon([(x0 + 52, cy + 2), (x0 + 74, cy - 26), (x0 + 92, cy + 2)],
              fill=(90, 98, 108))
    d.polygon([(x0 + 34, cy + 4), (cx + 92, cy - 8), (cx + 118, cy + 2),
               (cx + 92, cy + 12), (x0 + 34, cy + 12)], fill=(70, 78, 88))
    d.polygon([(cx - 16, cy + 10), (cx + 22, cy + 12), (cx + 46, cy + 30),
               (cx + 10, cy + 30)], fill=(90, 98, 108))
    d.ellipse([x0 + 56, cy - 4, x0 + 70, cy + 10], fill=(250, 200, 80))
    sea = y1 - 34
    d.rectangle([x0 + 3, sea, x1 - 3, y1 - 3], fill=(28, 88, 148))
    for k in range(5):
        wx = x0 + 22 + k * 62
        d.arc([wx, sea + 8, wx + 44, sea + 26], 0, 180, fill=(255, 255, 255),
              width=3)
    big_text(img, x0 + 12, y0 + 10, "STRAIT OF HORMUZ", 2, fill=INK)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, W - 9, H - 9], outline=INK, width=3)
    mx = 36  # margin
    rx = W - mx

    # ---- Masthead ----
    big_text(img, W // 2, 26, "THE DAILY GLOBE", 7, anchor="ma")
    rule(img, mx, 108, rx, 3)
    big_text(img, W // 2, 120, "SUNDAY, 6 DECEMBER 2026", 3, fill=RED, anchor="ma")
    big_text(img, W // 2, 152, "THE WORLD'S NEWS IN ONE PAGE - ALL FIRST REPORTED 6 DEC 2026",
             2, fill=GREY, anchor="ma")
    rule(img, mx, 182, rx, 3)
    rule(img, mx, 188, rx, 1)

    # ---- Lead story: Fort Hood execution ----
    y = 206
    big_text(img, mx, y, "FORT HOOD GUNMAN", 4)
    big_text(img, mx, y + 52, "EXECUTED BY FIRING SQUAD", 4)
    y += 112
    y = para(img, mx, y,
             "Ex-Army major Nidal Hasan, who killed 13 people at Fort Hood "
             "in 2009, is put to death by a US military firing squad in "
             "Texas - the first US military execution in more than six "
             "decades.", 560, scale=2, leading=30)
    draw_scales(img, 640, 206, rx, 430)

    # ---- Story 2: China tunnel fire ----
    y = 452
    rule(img, mx, y, rx, 2)
    y += 14
    draw_tunnel(img, mx, y, 330, y + 190)
    big_text(img, 352, y, "26 KILLED IN CHINA", 3)
    big_text(img, 352, y + 44, "TUNNEL FIRE", 3)
    para(img, 352, y + 96,
         "A lorry catches fire inside an expressway tunnel in Guangdong. "
         "Smoke traps drivers and passengers; state media puts the death "
         "toll at 26.", 636, scale=2, leading=30)

    # ---- Stories 3 and 4, side by side ----
    y = 676
    rule(img, mx, y, rx, 2)
    y += 14
    half = (rx - mx - 24) // 2
    x2 = mx + half + 24
    draw_mine(img, mx, y, mx + half, y + 100)
    big_text(img, mx, y + 110, "8 KILLED IN PAKISTAN", 2)
    big_text(img, mx, y + 134, "MINE ATTACK", 2)
    para(img, mx, y + 164,
         "Gunmen storm the Reko Diq mine in Balochistan. Eight killed and "
         "hostages seized; troops kill the attackers.", half, scale=2,
         leading=25)
    draw_jet(img, x2, y, rx, y + 100)
    big_text(img, x2, y + 110, "US F-16 DOWN IN THE GULF", 2)
    para(img, x2, y + 136,
         "A US fighter jet crashes near the Strait of Hormuz; the pilot is "
         "rescued. Cause unknown as tensions run high.", half, scale=2,
         leading=25)

    # ---- Also today ----
    y = 932
    rule(img, mx, y, rx, 2)
    big_text(img, mx, y + 10, "ALSO TODAY", 2, fill=RED)
    para(img, mx, y + 36,
         "MI6: 600,000 Russian troops killed in Ukraine  |  Houthis "
         "threaten Riyadh; Saudi coalition responds  |  Reuters: China "
         "tested a satellite missile interception.",
         rx - mx, scale=2, leading=26)

    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    img.save(os.path.join(out, "entry.png"), format="PNG")


if __name__ == "__main__":
    main()
