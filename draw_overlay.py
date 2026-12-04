#!/usr/bin/env python3
"""
overlay_all.py - drop this next to UrS0Mq.png and run it. No arguments.

    python3 overlay_all.py

Writes 8 PNGs, one per candidate reading order:

    overlay_1_in-out-AB.png        overlay_5_arms-in-out-AB.png
    overlay_2_in-out-BA.png        overlay_6_arms-in-out-BA.png
    overlay_3_out-in-AB.png        overlay_7_arms-out-in-AB.png
    overlay_4_out-in-BA.png        overlay_8_arms-out-in-BA.png

RED  = the A chain (glyph at theta_k)
BLUE = the B chain (glyph at theta_k + 180)
Numbers are the position in that reading, 1 .. 256.

Geometry (fixed - the picture determines this):
    theta_k = 90.0501 + 49.73946 * k       k = 0..127
    R_k     = 50.6057 + 75.4179 * sqrt(k + 0.5)
    each k drawn twice, 180 deg apart;  em box 66.1 px
    centre for drawing on the ink = (1023.90, 1017.96)
    true geometric centre = (1023.5, 1023.5) = the coin

Needs Pillow only:  pip install pillow
"""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont

IMAGE = 'UrS0Mq.png'
CX, CY = 1023.90, 1017.96          # centre that puts the boxes on the glyph ink
CXG, CYG = 1023.5, 1023.5          # true geometric centre (the coin)
T0, ALPHA = 90.0501, 49.73946
B, C = 50.6057, 75.4179
NK, EM = 128, 66.1

RED = (215, 0, 0)                  # A chain
BLUE = (0, 70, 235)                # B chain
GREEN = (0, 170, 0)                # centre marker
DIM = 0.50                         # how much to fade the photo (0 = untouched)

ORDERS = ['in-out-AB', 'in-out-BA', 'out-in-AB', 'out-in-BA',
          'arms-in-out-AB', 'arms-in-out-BA', 'arms-out-in-AB', 'arms-out-in-BA']

FONTS = ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
         '/Library/Fonts/Arial Bold.ttf',
         '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
         'C:/Windows/Fonts/arialbd.ttf']


def load_font(size):
    for p in FONTS:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            pass
    return ImageFont.load_default()


def positions():
    """[(k, 'A'|'B', x, y)], k ascending."""
    out = []
    for k in range(NK):
        ph = math.radians(T0 + ALPHA * k)
        r = B + C * math.sqrt(k + 0.5)
        dx, dy = r * math.cos(ph), r * math.sin(ph)
        out.append((k, 'A', CX + dx, CY - dy))
        out.append((k, 'B', CX - dx, CY + dy))
    return out


def sequence(order):
    pts = positions()
    A, Bs = pts[0::2], pts[1::2]
    first, second = (A, Bs) if order.endswith('AB') else (Bs, A)
    if 'out-in' in order:
        first, second = first[::-1], second[::-1]
    if order.startswith('arms'):
        return list(first) + list(second)
    return [p for pair in zip(first, second) for p in pair]


def render(base, order, path):
    im = Image.blend(base, Image.new('RGB', base.size, 'white'), DIM)
    d = ImageDraw.Draw(im)
    f = load_font(19)
    fh = load_font(26)
    h = EM / 2.0
    for i, (k, side, x, y) in enumerate(sequence(order), start=1):
        col = RED if side == 'A' else BLUE
        d.rectangle([x - h, y - h, x + h, y + h], outline=col, width=1)
        lbl = str(i)
        try:
            l, t, r_, b_ = d.textbbox((0, 0), lbl, font=f)
            tw, th = r_ - l, b_ - t
        except Exception:
            tw, th = 8 * len(lbl), 12
        tx, ty = x - tw / 2.0, y - th / 2.0 - 2
        for ox in (-1, 0, 1):                       # thin white halo, keeps digits legible
            for oy in (-1, 0, 1):
                if ox or oy:
                    d.text((tx + ox, ty + oy), lbl, font=f, fill=(255, 255, 255))
        d.text((tx, ty), lbl, font=f, fill=col)
    # 1 px centre marker
    d.ellipse([CXG - 5, CYG - 5, CXG + 5, CYG + 5], outline=GREEN, width=1)
    d.point((CXG, CYG), fill=GREEN)
    d.text((20, 18), 'READING ORDER  [%s]    1 = first, 256 = last' % order, font=fh, fill=(0, 0, 0))
    d.text((20, 52), 'RED = A chain (theta_k)      BLUE = B chain (theta_k + 180)', font=fh, fill=(0, 0, 0))
    d.text((20, 86), 'theta = %.4f + %.5f k     R = %.4f + %.4f sqrt(k+0.5)     k = 0..127'
           % (T0, ALPHA, B, C), font=fh, fill=(0, 0, 0))
    im.save(path)
    print('  wrote', path)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    for cand in (IMAGE, os.path.join(here, IMAGE)):
        if os.path.exists(cand):
            src = cand
            break
    else:
        sys.exit('Cannot find %s - put it in this folder (%s) and run again.' % (IMAGE, os.getcwd()))
    base = Image.open(src).convert('RGB')
    print('using', src, base.size)
    for i, order in enumerate(ORDERS, start=1):
        render(base, order, 'overlay_%d_%s.png' % (i, order))
    print('done - 8 files, one per reading order.')


if __name__ == '__main__':
    main()