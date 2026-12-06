#!/usr/bin/env python3
"""Render a newspaper front page (1024x1024 PNG) from news.json.

Reads news.json next to this script and writes entry.png next to it.
Tomorrow's real edition needs only a new news.json - no code change.
"""
import json
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
BG = (248, 244, 233)      # newsprint cream
INK = (20, 20, 20)        # near-black ink
ACCENT = (139, 26, 26)    # deep red for kickers
MUTED = (90, 84, 72)      # warm grey for source lines
RULE = (60, 56, 48)
CARD_BG = (255, 253, 247)
SKY = (176, 205, 224)
SKY_DUSK = (232, 190, 150)

FONT_DIR = "/usr/share/fonts/truetype/noto"
SERIF_BLACK = os.path.join(FONT_DIR, "NotoSerif-Black.ttf")
SERIF_BOLD = os.path.join(FONT_DIR, "NotoSerif-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "NotoSerif-Regular.ttf")
SANS = os.path.join(FONT_DIR, "NotoSans-Regular.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "NotoSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns list of lines that fit max_width."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, sizes, fnt_path, max_width, max_lines):
    """Largest font size (from sizes) wrapping text to at most max_lines."""
    for size in sizes:
        fnt = font(fnt_path, size)
        lines = wrap(draw, text, fnt, max_width)
        if len(lines) <= max_lines:
            return fnt, lines
    fnt = font(fnt_path, sizes[-1])
    return fnt, wrap(draw, text, fnt, max_width)[:max_lines]


def cap_lines(draw, text, fnt, max_width, max_lines):
    """Wrap text to at most max_lines, truncating the last with an ellipsis."""
    lines = wrap(draw, text, fnt, max_width)
    if len(lines) <= max_lines:
        return lines
    lines = lines[:max_lines]
    last = lines[-1]
    while last and draw.textlength(last + " …", font=fnt) > max_width:
        last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
    lines[-1] = (last + " …").strip()
    return lines


def draw_text_block(draw, x, y, lines, fnt, fill=INK, leading=None):
    """Draw wrapped lines; returns y just below the last line."""
    """Draw wrapped lines; returns y just below the last line."""
    if leading is None:
        leading = int(fnt.size * 1.28)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- illustrations
# Each art function draws into the given box using fractional coordinates,
# so the same scene scales to the tall lead illustration and the short
# card bands. fx/fy run 0..1 across the box.
def _fx(box, fx):
    return box[0] + fx * (box[2] - box[0])


def _fy(box, fy):
    return box[1] + fy * (box[3] - box[1])


def _r(d, box, x0, y0, x1, y1, **kw):
    d.rectangle([_fx(box, x0), _fy(box, y0), _fx(box, x1), _fy(box, y1)], **kw)


def _e(d, box, x0, y0, x1, y1, **kw):
    d.ellipse([_fx(box, x0), _fy(box, y0), _fx(box, x1), _fy(box, y1)], **kw)


def _p(d, box, pts, **kw):
    d.polygon([(_fx(box, x), _fy(box, y)) for x, y in pts], **kw)


def _l(d, box, pts, **kw):
    d.line([(_fx(box, x), _fy(box, y)) for x, y in pts], **kw)


def art_mine(d, box):
    _r(d, box, 0, 0, 1, 1, fill=SKY_DUSK)
    _e(d, box, 0.80, 0.06, 0.94, 0.34, fill=(240, 214, 130))
    _p(d, box, [(0, 1), (0.25, 0.30), (0.50, 1)], fill=(122, 96, 66))
    _p(d, box, [(0.33, 1), (0.64, 0.22), (0.92, 1)], fill=(96, 76, 52))
    _r(d, box, 0, 0.86, 1, 1, fill=(188, 152, 104))
    # mine headframe
    _p(d, box, [(0.78, 0.86), (0.82, 0.16), (0.86, 0.16), (0.90, 0.86)],
       outline=INK, width=3)
    _l(d, box, [(0.78, 0.86), (0.86, 0.16)], fill=INK, width=3)
    _l(d, box, [(0.90, 0.86), (0.82, 0.16)], fill=INK, width=3)
    _e(d, box, 0.81, 0.12, 0.87, 0.26, outline=INK, width=3)
    _l(d, box, [(0.84, 0.26), (0.84, 0.86)], fill=INK, width=2)
    # haul truck: safety-yellow dump truck, drawn in front of the spoil heap.
    # Wheels are circles in pixel space (not fractional ellipses) so they
    # stay round whatever box aspect this scene is drawn into.
    bw = box[2] - box[0]
    bh = box[3] - box[1]
    _e(d, box, 0.05, 0.905, 0.37, 0.97, fill=(160, 128, 84))  # ground shadow
    _p(d, box, [(0.07, 0.68), (0.235, 0.68), (0.215, 0.83), (0.07, 0.83)],
       fill=(232, 176, 40), outline=(120, 80, 10))           # dump bed
    _l(d, box, [(0.075, 0.715), (0.228, 0.715)], fill=(120, 80, 10), width=2)
    _r(d, box, 0.235, 0.71, 0.315, 0.84,
       fill=(210, 148, 28), outline=(120, 80, 10))            # cab
    _r(d, box, 0.25, 0.73, 0.30, 0.79, fill=(198, 224, 238))  # cab window
    _r(d, box, 0.07, 0.83, 0.315, 0.855, fill=(40, 36, 30))   # chassis
    for cx_f in (0.125, 0.275):
        cx, cy = _fx(box, cx_f), _fy(box, 0.885)
        r = min(bw, bh) * 0.055
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=INK)  # tyre
        d.ellipse([cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45],
                  fill=(150, 150, 148))                        # hub


def art_tanker(d, box):
    _r(d, box, 0, 0, 1, 1, fill=SKY)
    _e(d, box, 0.05, 0.08, 0.16, 0.30, fill=(245, 222, 150))
    _r(d, box, 0, 0.68, 1, 1, fill=(38, 84, 118))
    _r(d, box, 0.08, 0.40, 0.92, 0.68, fill=(150, 52, 40))
    for i, col in enumerate([(220, 110, 60), (60, 110, 70), (220, 110, 60), (70, 80, 120)]):
        _r(d, box, 0.16 + i * 0.19, 0.22, 0.32 + i * 0.19, 0.40, fill=col)
    _e(d, box, 0.82, 0.16, 0.96, 0.44, fill=(90, 90, 90))
    _e(d, box, 0.88, 0.04, 0.99, 0.26, fill=(120, 120, 120))
    _p(d, box, [(0.90, 0.44), (0.88, 0.28), (0.92, 0.32), (0.94, 0.20),
                (0.97, 0.34)], fill=(245, 150, 40))
    for i in range(5):
        wx = 0.10 + i * 0.19
        d.arc([_fx(box, wx), _fy(box, 0.76), _fx(box, wx + 0.12), _fy(box, 0.92)],
              180, 360, fill=(220, 235, 245), width=2)


def art_city(d, box):
    _r(d, box, 0, 0, 1, 1, fill=(58, 74, 96))
    _e(d, box, 0.84, 0.08, 0.94, 0.30, fill=(240, 232, 200))
    heights = [0.66, 0.44, 0.82, 0.52, 0.72, 0.38, 0.60]
    for i, h in enumerate(heights):
        bx = i / len(heights) + 0.015
        _r(d, box, bx, 1 - h, bx + 1 / len(heights) - 0.03, 1, fill=(28, 34, 46))
        wy = 1 - h + 0.08
        while wy < 0.94:
            wx = bx + 0.03
            while wx < bx + 1 / len(heights) - 0.07:
                _r(d, box, wx, wy, wx + 0.018, wy + 0.045, fill=(245, 210, 110))
                wx += 0.05
            wy += 0.12
    _r(d, box, 0, 0.97, 1, 1, fill=(20, 24, 34))


def art_capitol(d, box):
    _r(d, box, 0, 0, 1, 1, fill=SKY)
    d.pieslice([_fx(box, 0.30), _fy(box, 0.14), _fx(box, 0.70), _fy(box, 0.64)],
               180, 360, fill=(240, 240, 235))
    _r(d, box, 0.30, 0.38, 0.70, 0.46, fill=(240, 240, 235))
    _r(d, box, 0.495, 0.05, 0.505, 0.16, fill=INK)
    _e(d, box, 0.485, 0.02, 0.515, 0.10, fill=INK)
    _r(d, box, 0.08, 0.86, 0.92, 0.92, fill=(225, 222, 210))
    _r(d, box, 0.12, 0.46, 0.88, 0.86, fill=(245, 243, 235))
    for i in range(6):
        colx = 0.16 + i * 0.125
        _r(d, box, colx, 0.50, colx + 0.05, 0.86, fill=(210, 206, 192))
    _r(d, box, 0.12, 0.46, 0.88, 0.50, fill=(225, 222, 210))
    _r(d, box, 0, 0.92, 1, 1, fill=(110, 130, 90))


def art_court(d, box):
    _r(d, box, 0, 0, 1, 1, fill=(214, 206, 190))
    _r(d, box, 0.06, 0.82, 0.94, 0.90, fill=(120, 100, 76))
    _r(d, box, 0.30, 0.52, 0.70, 0.82, fill=(235, 230, 218))
    _r(d, box, 0.495, 0.18, 0.505, 0.52, fill=INK)
    _r(d, box, 0.28, 0.22, 0.72, 0.26, fill=INK)
    _l(d, box, [(0.32, 0.25), (0.32, 0.48)], fill=INK, width=2)
    _l(d, box, [(0.68, 0.25), (0.68, 0.48)], fill=INK, width=2)
    _e(d, box, 0.485, 0.14, 0.515, 0.22, fill=INK)
    d.pieslice([_fx(box, 0.27), _fy(box, 0.44), _fx(box, 0.37), _fy(box, 0.62)],
               0, 180, fill=(150, 120, 70))
    d.pieslice([_fx(box, 0.63), _fy(box, 0.44), _fx(box, 0.73), _fy(box, 0.62)],
               0, 180, fill=(150, 120, 70))


def art_phone(d, box):
    _r(d, box, 0, 0, 1, 1, fill=(52, 78, 110))
    hb = box[3] - box[1]
    d.rounded_rectangle([_fx(box, 0.38), _fy(box, 0.04), _fx(box, 0.62), _fy(box, 0.96)],
                        radius=12, fill=(24, 28, 34))
    d.rounded_rectangle([_fx(box, 0.395), _fy(box, 0.12), _fx(box, 0.605), _fy(box, 0.88)],
                        radius=6, fill=(200, 225, 240))
    cx = _fx(box, 0.50)
    d.rounded_rectangle([cx - hb * 0.11, _fy(box, 0.30), cx + hb * 0.11, _fy(box, 0.50)],
                        radius=4, fill=(40, 90, 140))
    d.arc([cx - hb * 0.075, _fy(box, 0.20), cx + hb * 0.075, _fy(box, 0.36)],
          180, 360, fill=(40, 90, 140), width=max(2, int(hb * 0.03)))
    if hb >= 90:
        fnt = font(SANS_BOLD, max(10, int(hb * 0.17)))
        d.text((cx, _fy(box, 0.54)), "16-", font=fnt, fill=(40, 90, 140), anchor="ma")
        d.text((cx, _fy(box, 0.74)), "OFF LIMITS",
               font=font(SANS_BOLD, max(8, int(hb * 0.09))),
               fill=(40, 90, 140), anchor="ma")


ART = {
    "mine": art_mine,
    "tanker": art_tanker,
    "city": art_city,
    "capitol": art_capitol,
    "court": art_court,
    "phone": art_phone,
}


# ---------------------------------------------------------------- page build
def render(data):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    m = 30  # margin
    right = W - m

    # --- masthead
    y = 26
    d.line([(m, y), (right, y)], fill=RULE, width=2)
    y += 12
    f_mast = font(SERIF_BLACK, 60)
    d.text((W // 2, y), data["paper"], font=f_mast, fill=INK, anchor="ma")
    y += 76
    f_date = font(SERIF_BOLD, 24)
    d.text((W // 2, y), data["edition_date"], font=f_date, fill=ACCENT, anchor="ma")
    y += 38
    f_sub = font(SANS, 15)
    d.text((W // 2, y), "WORLD EDITION  ·  ALL STORIES SOURCED AND DATED",
           font=f_sub, fill=MUTED, anchor="ma")
    y += 30
    d.line([(m, y), (right, y)], fill=RULE, width=4)
    d.line([(m, y + 7), (right, y + 7)], fill=RULE, width=1)

    # --- lead story
    lead = data["lead"]
    ly = y + 26
    art_x = 640
    ART[lead.get("art", "city")](d, (art_x, ly, right, ly + 270))
    d.rectangle([art_x, ly, right, ly + 270], outline=RULE, width=2)
    f_kick = font(SANS_BOLD, 17)
    d.text((m, ly), lead["kicker"], font=f_kick, fill=ACCENT)
    f_head, lines = fit_lines(d, lead["headline"], [47, 42, 38], SERIF_BOLD,
                              art_x - m - 24, 2)
    ty = draw_text_block(d, m, ly + 30, lines, f_head, leading=int(f_head.size * 1.18))
    f_body = font(SERIF, 21)
    body = cap_lines(d, lead["body"], f_body, art_x - m - 24, 4)
    ty = draw_text_block(d, m, ty + 12, body, f_body, leading=28)
    f_src = font(SANS, 16)
    d.text((m, ty + 12),
           "Source: %s, %s" % (lead["source"], lead["date"]),
           font=f_src, fill=MUTED)

    # --- divider
    dy = ly + 300
    d.line([(m, dy), (right, dy)], fill=RULE, width=2)

    # --- smaller stories: 3 across, then 2 across
    stories = data["stories"]
    gap = 18
    col_w3 = (W - 2 * m - 2 * gap) // 3
    col_w2 = (W - 2 * m - gap) // 2
    row1_y, row1_h = dy + 18, 224
    row2_y, row2_h = row1_y + row1_h + gap, 188

    for i, st in enumerate(stories):
        if i < 3:
            x = m + i * (col_w3 + gap)
            w, top, h = col_w3, row1_y, row1_h
        else:
            j = i - 3
            x = m + j * (col_w2 + gap)
            w, top, h = col_w2, row2_y, row2_h
        d.rectangle([x, top, x + w, top + h], fill=CARD_BG, outline=RULE, width=1)
        art_h = 70 if i < 3 else 54
        ART[st.get("art", "city")](d, (x + 1, top + 1, x + w - 1, top + art_h))
        d.line([(x, top + art_h), (x + w, top + art_h)], fill=RULE, width=1)
        tx = x + 12
        tw = w - 24
        cy = top + art_h + 8
        d.text((tx, cy), st["kicker"], font=font(SANS_BOLD, 13), fill=ACCENT)
        cy += 19
        f_h, hl = fit_lines(d, st["headline"], [20, 18], SERIF_BOLD, tw, 2)
        cy = draw_text_block(d, tx, cy, hl, f_h, leading=int(f_h.size * 1.15))
        f_b = font(SERIF, 15)
        max_body = 3 if i < 3 else 2
        bl = cap_lines(d, st["body"], f_b, tw, max_body)
        draw_text_block(d, tx, cy + 4, bl, f_b, leading=18)
        d.text((tx, top + h - 22),
               "Source: %s, %s" % (st["source"], st["date"]),
               font=font(SANS, 13), fill=MUTED)

    # --- footer
    fy = row2_y + row2_h + 14
    d.line([(m, fy), (right, fy)], fill=RULE, width=1)
    d.text((W // 2, fy + 8), data.get("footer_note", ""),
           font=font(SANS, 14), fill=MUTED, anchor="ma")
    return img


def main():
    with open(os.path.join(HERE, "news.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    img = render(data)
    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    print("wrote %s  %dx%d  %d bytes" % (out, img.width, img.height, size))
    if size > 1048576:
        # fall back to a palette-quantised copy to stay under the 1 MiB cap
        img.convert("P", palette=Image.ADAPTIVE, colors=256).save(out, optimize=True)
        size = os.path.getsize(out)
        print("quantised to %d bytes" % size)


if __name__ == "__main__":
    main()
