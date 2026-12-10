"""Novellion's mascot: a laid-back lion in round glasses, reading a book, drawn in glowing symbols.

Usage: python make_lion.py <out_dir>
Draws the lion as a vector illustration with cairo, then turns it into symbol art.
Writes lion-source.png (the drawing), lion.png (symbols, 1280x1280) and lion-social.png (1280x640).
"""
import math
import sys
from pathlib import Path

import cairocffi as cairo
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
HERE = Path(__file__).resolve().parent
TAG_FONT = str(HERE / "fonts/cinzel-decorative-bold.woff")
TITLE_FONT = str(HERE / "fonts/cinzel-decorative-black.woff")
BG = (14, 9, 12)
RAMP = " .:-=+*#%@"

# Palette (RGB 0..1)
MANE_DEEP = (0.30, 0.07, 0.05)
MANE_DARK = (0.55, 0.15, 0.07)
MANE = (0.80, 0.34, 0.11)
MANE_GOLD = (0.93, 0.58, 0.20)
MANE_LIGHT = (1.00, 0.78, 0.40)
FUR = (0.86, 0.60, 0.30)
FUR_SHADE = (0.55, 0.33, 0.15)
FUR_LIGHT = (0.97, 0.80, 0.52)
MUZZLE = (0.98, 0.88, 0.68)
DARK = (0.14, 0.06, 0.04)
PAGE = (0.97, 0.92, 0.80)
COVER = (0.45, 0.07, 0.07)
FRAME = (0.10, 0.05, 0.03)
STONE = (0.40, 0.34, 0.32)
STONE_LIGHT = (0.58, 0.51, 0.47)
STONE_DARK = (0.20, 0.16, 0.16)


def lerpc(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def spline(ctx, pts, closed=True):
    """Smooth path through points (Catmull-Rom as cubic Beziers)."""
    n = len(pts)
    ctx.move_to(*pts[0])
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0, p1 = pts[(i - 1) % n], pts[i]
        p2, p3 = pts[(i + 1) % n], pts[(i + 2) % n]
        if not closed:
            p0 = pts[max(i - 1, 0)]
            p3 = pts[min(i + 2, n - 1)]
        ctx.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
                     p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1])
    if closed:
        ctx.close_path()


def limb(p0, p1, w0, w1, bulge=1.0):
    """Outline points for a tapered limb from p0 to p1 with rounded ends."""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0
    L = np.linalg.norm(d)
    d /= L
    nrm = np.array([-d[1], d[0]])
    m = (p0 + p1) / 2
    wm = (w0 + w1) / 2 * bulge
    pts = [p0 + nrm * w0 / 2, m + nrm * wm / 2, p1 + nrm * w1 / 2, p1 + d * w1 * 0.45,
           p1 - nrm * w1 / 2, m - nrm * wm / 2, p0 - nrm * w0 / 2, p0 - d * w0 * 0.45]
    return [tuple(p) for p in pts]


def soft(ctx, cx, cy, rx, ry, rgb, alpha, rot=0.0):
    """A soft shadow or highlight: radial falloff in an ellipse."""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    ctx.scale(rx, ry)
    pat = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    pat.add_color_stop_rgba(0, *rgb, alpha)
    pat.add_color_stop_rgba(1, *rgb, 0)
    ctx.set_source(pat)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()


def fur_strokes(ctx, rng, n, flow, cols, w=(1.4, 3.2), length=(12, 30), alpha=0.5):
    """Short curved hairs inside the current clip, following a flow field (angle at x, y)."""
    x0, y0, x1, y1 = ctx.clip_extents()
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        a = flow(x, y) + rng.normal(0, 0.28)
        l = rng.uniform(*length)
        bend = rng.normal(0, 0.35)
        c = cols[rng.integers(len(cols))]
        ctx.set_source_rgba(*c, alpha)
        ctx.set_line_width(rng.uniform(*w))
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(x, y)
        ctx.curve_to(x + math.cos(a) * l * 0.4, y + math.sin(a) * l * 0.4,
                     x + math.cos(a + bend) * l * 0.8, y + math.sin(a + bend) * l * 0.8,
                     x + math.cos(a + bend) * l, y + math.sin(a + bend) * l)
        ctx.stroke()


def body(ctx, rng, pts, base, shade, light, flow, hair=None, rim=0.45, light_dir=(-1, -1), fur_n=None):
    """Fill an organic shape with gradient light, fur strokes and an edge shadow so it reads as round."""
    ctx.new_path()
    spline(ctx, pts)
    x0, y0, x1, y1 = ctx.path_extents()
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    r = max(x1 - x0, y1 - y0) / 2
    pat = cairo.LinearGradient(cx + light_dir[0] * r, cy + light_dir[1] * r, cx - light_dir[0] * r, cy - light_dir[1] * r)
    pat.add_color_stop_rgb(0, *light)
    pat.add_color_stop_rgb(0.45, *base)
    pat.add_color_stop_rgb(1, *shade)
    ctx.set_source(pat)
    ctx.fill_preserve()
    ctx.clip()
    area = (x1 - x0) * (y1 - y0)
    n = fur_n if fur_n is not None else int(area / 45)
    fur_strokes(ctx, rng, n, flow, hair or [light, base, base, shade], alpha=0.42)
    for wf, af in ((0.34, 0.10), (0.22, 0.14), (0.13, 0.18), (0.06, 0.22)):
        ctx.new_path()
        spline(ctx, pts)
        ctx.set_source_rgba(*DARK, rim * af * 1.6)
        ctx.set_line_width(max(8, r * wf))
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()
    ctx.reset_clip()


def outline(ctx, pts, rgb=DARK, w=3, alpha=0.5):
    ctx.new_path()
    spline(ctx, pts)
    ctx.set_source_rgba(*rgb, alpha)
    ctx.set_line_width(w)
    ctx.stroke()


def lock(ctx, rng, root, ang, length, w0, pal, gravity, wave=0.10, strands=6):
    """One lock of mane: a tapered, wavy ribbon that leaves the head and falls under gravity."""
    n = 18
    step = length / n
    x, y = root
    dx, dy = math.cos(ang), math.sin(ang)
    ph = rng.uniform(0, 6.28)
    fr = rng.uniform(1.2, 2.4)
    pts = [(x, y)]
    for i in range(n):
        f = i / n
        dy += gravity * (0.4 + 1.6 * f)
        px, py = -dy, dx                                   # perpendicular, for the wave
        dx += px * wave * math.sin(f * fr * 6.28 + ph) * 0.35
        dy += py * wave * math.sin(f * fr * 6.28 + ph) * 0.35
        nm = math.hypot(dx, dy)
        dx, dy = dx / nm, dy / nm
        x += dx * step
        y += dy * step
        pts.append((x, y))
    P = np.array(pts)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    N = np.stack([-T[:, 1], T[:, 0]], axis=1)
    f = np.linspace(0, 1, n + 1)
    w = w0 * (0.12 + 0.88 * np.minimum(1, f * 4)) * (1 - f) ** 0.75
    left = P + N * w[:, None] / 2
    right = P - N * w[:, None] / 2
    ctx.new_path()
    ctx.move_to(*left[0])
    for q in left[1:]:
        ctx.line_to(*q)
    for q in right[::-1]:
        ctx.line_to(*q)
    ctx.close_path()
    c0, c1, c2 = pal
    j = rng.uniform(-0.12, 0.12)
    pat = cairo.LinearGradient(*P[0], *P[-1])
    pat.add_color_stop_rgb(0, *lerpc(c0, c1, 0.2 + j))
    pat.add_color_stop_rgb(0.5, *lerpc(c1, c2, 0.15 + j))
    pat.add_color_stop_rgb(1, *lerpc(c1, c2, 0.8 + j))
    ctx.set_source(pat)
    ctx.fill()
    # hair lines along the lock
    for _ in range(strands):
        u = rng.uniform(-0.42, 0.42)
        light = rng.random() < 0.6
        ctx.set_source_rgba(*(c2 if light else c0), 0.55)
        ctx.set_line_width(rng.uniform(1.2, 2.4))
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        k0 = rng.integers(0, 3)
        k1 = rng.integers(n - 4, n)
        for i in range(k0, k1):
            q = P[i] + N[i] * u * w[i]
            (ctx.move_to if i == k0 else ctx.line_to)(*q)
        ctx.stroke()


def mane(ctx, rng, center, radii, n, phis, base_len, w0, pal, gravity, start=(0.6, 0.95), wave=0.10, tilt=0.30):
    cx, cy = center
    rx, ry = radii
    items = []
    for _ in range(n):
        phi = rng.uniform(*phis)
        items.append(phi)
    for phi in sorted(items, key=lambda p: -math.sin(p)):     # lower locks first so upper ones lie over them
        k = rng.uniform(*start)
        root = (cx + rx * k * math.cos(phi), cy + ry * k * math.sin(phi))
        side = abs(math.cos(phi))
        low = max(0.0, math.sin(phi))
        up = max(0.0, -math.sin(phi))
        L = base_len * (0.55 + 0.75 * side) * (1 - 0.55 * low) * (1 - 0.25 * up) * rng.uniform(0.75, 1.15)
        a = phi + (tilt * (1 if math.cos(phi) > 0 else -1) * -1) * side * 0.0
        # lean the roots a little toward falling, so the crown sweeps over rather than standing up
        dxm, dym = math.cos(a), math.sin(a) + 0.35 * side
        a = math.atan2(dym, dxm)
        lock(ctx, rng, root, a, L, w0 * rng.uniform(0.8, 1.25), pal, gravity, wave=wave)


def mid_pal():
    return [MANE_DARK, MANE, MANE_GOLD]


def draw_face(ctx, rng):
    """The face, drawn around (0, 0): broad brow, amber eyes looking down at the book, round glasses."""
    # head shape
    head = [(-132, -108), (-86, -158), (0, -172), (86, -158), (132, -108), (150, -20), (152, 60), (130, 126),
            (72, 170), (0, 186), (-72, 170), (-130, 126), (-152, 60), (-150, -20)]
    body(ctx, rng, head, FUR, FUR_SHADE, FUR_LIGHT, lambda x, y: math.atan2(y - 40, x) + (math.pi if y < 40 else 0) * 0 + 1.57 * 0, fur_n=1500, rim=0.12)
    # forehead tint and brow shadow
    soft(ctx, 0, -110, 95, 52, MANE_DARK, 0.45)
    soft(ctx, 0, -48, 125, 36, FUR_SHADE, 0.55)
    for sx in (-1, 1):
        soft(ctx, sx * 62, -28, 64, 38, DARK, 0.42)             # eye sockets
        soft(ctx, sx * 92, 52, 50, 56, FUR_LIGHT, 0.45)          # cheeks catch light
    # nose bridge, lighter, with dark tear-marks from the eye corners
    ctx.new_path()
    spline(ctx, [(-14, -34), (14, -34), (30, 56), (0, 62), (-30, 56)])
    ctx.set_source_rgba(*FUR_LIGHT, 0.6)
    ctx.fill()
    for sx in (-1, 1):
        ctx.move_to(sx * 22, -20)
        ctx.curve_to(sx * 30, 10, sx * 40, 36, sx * 44, 62)
        ctx.set_source_rgba(*DARK, 0.75)
        ctx.set_line_width(5)
        ctx.stroke()
    # muzzle pads
    for sx in (-1, 1):
        ctx.new_path()
        spline(ctx, [(sx * 6, 78), (sx * 42, 68), (sx * 88, 86), (sx * 94, 122), (sx * 52, 148), (sx * 8, 134)])
        pat = cairo.RadialGradient(sx * 44, 96, 4, sx * 44, 100, 60)
        pat.add_color_stop_rgb(0, *MUZZLE)
        pat.add_color_stop_rgb(1, *FUR_LIGHT)
        ctx.set_source(pat)
        ctx.fill()
        for r in range(3):                                       # whisker spots
            for c in range(3):
                ctx.arc(sx * (36 + c * 14), 98 + r * 14 + c * 2, 2.6, 0, 2 * math.pi)
                ctx.set_source_rgba(*FUR_SHADE, 0.85)
                ctx.fill()
    # chin
    ctx.new_path()
    spline(ctx, [(-44, 140), (0, 134), (44, 140), (36, 176), (0, 186), (-36, 176)])
    ctx.set_source_rgba(*MUZZLE, 0.8)
    ctx.fill()
    # nose
    ctx.new_path()
    spline(ctx, [(-48, 46), (-22, 38), (22, 38), (48, 46), (42, 72), (14, 94), (0, 98), (-14, 94), (-42, 72)])
    pat = cairo.LinearGradient(-30, 40, 30, 96)
    pat.add_color_stop_rgb(0, 0.42, 0.20, 0.17)
    pat.add_color_stop_rgb(1, 0.18, 0.08, 0.07)
    ctx.set_source(pat)
    ctx.fill()
    soft(ctx, -12, 52, 16, 8, (1, 0.8, 0.7), 0.5)               # shine on the nose
    for sx in (-1, 1):                                           # nostrils
        ctx.move_to(sx * 8, 76)
        ctx.curve_to(sx * 22, 70, sx * 28, 62, sx * 26, 56)
        ctx.set_source_rgba(0.04, 0.02, 0.02, 0.9)
        ctx.set_line_width(5)
        ctx.stroke()
    # mouth: calm, a hint of a smile
    ctx.move_to(0, 94)
    ctx.line_to(0, 112)
    ctx.move_to(-74, 114)
    ctx.curve_to(-48, 130, -16, 126, 0, 114)
    ctx.curve_to(16, 126, 48, 130, 74, 114)
    ctx.set_source_rgba(*DARK, 0.95)
    ctx.set_line_width(6)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()
    # eyes: almond, heavy lids, amber iris, gaze down and to the right
    for sx in (-1, 1):
        ex, ey = sx * 58, -30
        ctx.new_path()
        spline(ctx, [(ex - 34, ey + 4), (ex - 12, ey - 15), (ex + 16, ey - 15), (ex + 34, ey + 2),
                     (ex + 14, ey + 13), (ex - 12, ey + 14)])
        ctx.set_source_rgb(0.95, 0.88, 0.72)
        ctx.fill_preserve()
        ctx.clip()
        ctx.arc(ex + 6, ey + 4, 14, 0, 2 * math.pi)
        pat = cairo.RadialGradient(ex + 6, ey + 4, 2, ex + 6, ey + 4, 14)
        pat.add_color_stop_rgb(0, 0.95, 0.62, 0.12)
        pat.add_color_stop_rgb(1, 0.55, 0.25, 0.05)
        ctx.set_source(pat)
        ctx.fill()
        ctx.arc(ex + 7, ey + 5, 6, 0, 2 * math.pi)
        ctx.set_source_rgb(0.03, 0.02, 0.02)
        ctx.fill()
        ctx.arc(ex + 2, ey, 2.6, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.9)
        ctx.fill()
        soft(ctx, ex, ey - 10, 36, 14, DARK, 0.55)               # upper lid shadow
        ctx.reset_clip()
        ctx.new_path()
        spline(ctx, [(ex - 34, ey + 4), (ex - 12, ey - 15), (ex + 16, ey - 15), (ex + 34, ey + 2)], closed=False)
        ctx.set_source_rgba(*DARK, 1)
        ctx.set_line_width(7)
        ctx.stroke()
    # brows
    for sx in (-1, 1):
        ctx.move_to(sx * 112, -48)
        ctx.curve_to(sx * 90, -74, sx * 40, -76, sx * 16, -54)
        ctx.set_source_rgba(*FUR_SHADE, 0.9)
        ctx.set_line_width(12)
        ctx.stroke()
    # round glasses: dark frames so they read at any size, a glint on each lens
    for sx in (-1, 1):
        ex, ey = sx * 58, -26
        ctx.arc(ex, ey, 50, 0, 2 * math.pi)
        ctx.set_source_rgba(0.85, 0.92, 1.0, 0.10)
        ctx.fill_preserve()
        ctx.set_source_rgba(*FRAME, 1)
        ctx.set_line_width(12)
        ctx.stroke()
        ctx.arc(ex, ey, 56, math.pi * 1.15, math.pi * 1.45)
        ctx.set_source_rgba(1, 0.86, 0.5, 0.55)
        ctx.set_line_width(3)
        ctx.stroke()
        ctx.arc(ex - 18, ey - 20, 9, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.55)
        ctx.fill()
    ctx.move_to(-10, -34)
    ctx.curve_to(-5, -46, 5, -46, 10, -34)
    ctx.set_source_rgba(*FRAME, 1)
    ctx.set_line_width(9)
    ctx.stroke()
    for sx in (-1, 1):                                           # temple arms disappear into the mane
        ctx.move_to(sx * 108, -30)
        ctx.line_to(sx * 150, -36)
        ctx.set_line_width(8)
        ctx.stroke()
    # ears
    return


def draw_ear(ctx, rng, cx, cy, flip):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(flip, 1)
    pts = [(-34, 10), (-30, -22), (0, -38), (30, -22), (36, 10), (14, 30), (-14, 30)]
    body(ctx, rng, pts, FUR, FUR_SHADE, FUR_LIGHT, lambda x, y: -1.57, fur_n=120, rim=0.4)
    ctx.new_path()
    spline(ctx, [(-18, 12), (-16, -12), (0, -22), (16, -12), (20, 12), (0, 20)])
    ctx.set_source_rgba(*MANE_DEEP, 0.85)
    ctx.fill()
    ctx.restore()


def draw_book(ctx, rng):
    """An open book seen slightly from above, drawn around (0, 0) before rotation."""
    # cover shows as a rim
    ctx.new_path()
    spline(ctx, [(-150, -92), (0, -80), (150, -92), (160, 88), (0, 100), (-160, 88)])
    ctx.set_source_rgb(*COVER)
    ctx.fill_preserve()
    ctx.set_source_rgba(*DARK, 0.8)
    ctx.set_line_width(4)
    ctx.stroke()
    for sx in (-1, 1):
        ctx.new_path()
        spline(ctx, [(sx * 4, -72), (sx * 70, -90), (sx * 140, -80), (sx * 146, 70), (sx * 70, 78), (sx * 4, 88)])
        pat = cairo.LinearGradient(sx * 4, 0, sx * 146, 0)
        pat.add_color_stop_rgb(0, 0.82, 0.74, 0.60)
        pat.add_color_stop_rgb(0.25, *PAGE)
        pat.add_color_stop_rgb(1, 0.93, 0.87, 0.74)
        ctx.set_source(pat)
        ctx.fill()
        for r in range(9):
            y = -60 + r * 15
            x0, x1 = sx * 24, sx * (124 - (30 if r == 8 else 0))
            ctx.move_to(x0, y + 4 * sx * 0)
            ctx.curve_to(x0 + (x1 - x0) * 0.3, y - 3, x0 + (x1 - x0) * 0.7, y + 3, x1, y)
            ctx.set_source_rgba(0.38, 0.30, 0.24, 0.8)
            ctx.set_line_width(4)
            ctx.stroke()
    ctx.move_to(0, -74)
    ctx.line_to(0, 90)
    ctx.set_source_rgba(0.25, 0.18, 0.14, 0.9)
    ctx.set_line_width(6)
    ctx.stroke()


def draw_paw(ctx, rng, cx, cy, rx, ry, rot, fingers=3):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    pts = [(-rx, 0), (-rx * 0.7, -ry * 0.8), (0, -ry), (rx * 0.75, -ry * 0.75), (rx, 0), (rx * 0.7, ry * 0.8), (0, ry), (-rx * 0.7, ry * 0.8)]
    body(ctx, rng, pts, FUR, FUR_SHADE, FUR_LIGHT, lambda x, y: -1.57, fur_n=160, rim=0.4)
    for k in range(fingers - 1):
        x = -rx * 0.3 + k * rx * 0.55
        ctx.move_to(x, ry * 0.05)
        ctx.curve_to(x + 3, ry * 0.45, x + 3, ry * 0.7, x, ry * 0.92)
        ctx.set_source_rgba(*DARK, 0.7)
        ctx.set_line_width(4)
        ctx.stroke()
    ctx.restore()


def draw_lion(S=1000):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S)
    ctx = cairo.Context(surf)
    ctx.scale(S / 1000, S / 1000)
    ctx.translate(70, 50)
    ctx.scale(0.9, 0.9)
    rng = np.random.default_rng(11)
    down = lambda x, y: 1.45
    HEAD = (388, 322)
    FS = 0.95                                               # face scale

    # Stone seat and ground shadow
    stone = [(380, 800), (470, 760), (700, 752), (880, 780), (930, 850), (900, 950), (640, 985), (420, 975), (350, 920)]
    body(ctx, rng, stone, STONE, STONE_DARK, STONE_LIGHT, lambda x, y: 0.2 + 0.4 * math.sin(x / 37), hair=[STONE_LIGHT, STONE, STONE_DARK], rim=0.5, fur_n=900)
    soft(ctx, 560, 950, 440, 46, (0, 0, 0), 0.55)

    # Tail curling out behind the seat
    path = [(760, 850), (860, 860), (930, 810), (940, 730), (905, 678)]
    for col, wd in ((FUR_SHADE, 30), (FUR, 20)):
        ctx.new_path()
        spline(ctx, path, closed=False)
        ctx.set_source_rgb(*col)
        ctx.set_line_width(wd)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
    body(ctx, rng, [(880, 700), (905, 650), (940, 650), (950, 700), (925, 740), (895, 735)], MANE_DARK, MANE_DEEP, MANE, lambda x, y: -1.4, fur_n=160, rim=0.3)

    # Legs: right (viewer's right), then left; knees forward, shins down, feet planted
    body(ctx, rng, limb((610, 790), (790, 760), 150, 104), FUR, FUR_SHADE, FUR_LIGHT, lambda x, y: 0.0, rim=0.5)
    body(ctx, rng, limb((790, 770), (805, 905), 96, 74), FUR, FUR_SHADE, FUR_LIGHT, lambda x, y: 1.57, rim=0.5)
    draw_paw(ctx, rng, 812, 925, 62, 28, 0.0, fingers=4)
    body(ctx, rng, limb((560, 800), (310, 760), 160, 110), FUR, FUR_SHADE, FUR_LIGHT, lambda x, y: math.pi, rim=0.5)
    body(ctx, rng, limb((305, 775), (300, 905), 100, 76), FUR, FUR_SHADE, FUR_LIGHT, lambda x, y: 1.57, rim=0.5)
    draw_paw(ctx, rng, 296, 928, 64, 28, 0.0, fingers=4)

    # Torso, leaning forward
    torso = [(325, 520), (400, 478), (505, 478), (595, 520), (645, 640), (618, 770), (525, 805), (430, 790), (372, 700), (332, 610)]
    body(ctx, rng, torso, FUR, FUR_SHADE, FUR_LIGHT, down, rim=0.5)
    soft(ctx, 500, 650, 130, 150, FUR_LIGHT, 0.45)

    # Book arm (viewer's right): shoulder to elbow
    body(ctx, rng, limb((585, 535), (700, 660), 92, 82), FUR, FUR_SHADE, FUR_LIGHT, lambda x, y: 1.0, rim=0.5)
    # Support arm's upper part (viewer's left)
    body(ctx, rng, limb((345, 538), (316, 690), 96, 90), FUR, FUR_SHADE, FUR_LIGHT, lambda x, y: 1.6, rim=0.5)

    # Back of the mane: long dark locks over the crown, sides and shoulders
    deep = [MANE_DEEP, MANE_DARK, MANE]
    RX, RY = 150 * FS, 185 * FS
    mane(ctx, rng, HEAD, (RX, RY), 150, (-math.pi * 1.12, math.pi * 0.18), 300, 40, deep, 0.085, start=(0.55, 0.95))
    soft(ctx, HEAD[0], HEAD[1] + 10, 185, 225, MANE_DEEP, 0.85)
    # ruff and beard: shorter locks that fall from the jaw over the chest and shoulders
    mane(ctx, rng, (HEAD[0], HEAD[1] + 30), (RX * 0.95, RY * 0.95), 90, (math.pi * 0.08, math.pi * 0.92), 220, 36, mid_pal(), 0.095, start=(0.7, 1.0))

    # Head, tilted a little toward the book
    ctx.save()
    ctx.translate(*HEAD)
    ctx.rotate(0.13)
    ctx.scale(FS, FS)
    draw_ear(ctx, rng, -112, -128, 1)
    draw_ear(ctx, rng, 112, -128, -1)
    draw_face(ctx, rng)
    ctx.restore()

    # Front of the mane frames the face, sweeping out and down over the shoulders
    mane(ctx, rng, HEAD, (RX * 0.98, RY * 0.98), 130, (-math.pi * 1.06, math.pi * 0.12), 270, 30, mid_pal(), 0.085, start=(0.9, 1.0))
    mane(ctx, rng, HEAD, (RX * 0.98, RY * 0.98), 90, (-math.pi * 1.0, math.pi * 0.06), 210, 22, [MANE, MANE_GOLD, MANE_LIGHT], 0.090, start=(0.94, 1.02), wave=0.14)

    soft(ctx, 640, 770, 200, 40, (0, 0, 0), 0.40)               # book's shadow on the thigh
    soft(ctx, 520, 700, 40, 120, (0, 0, 0), 0.30)               # and on the belly
    # The book, held in front of him, tilted toward his face; it rests on the knee
    ctx.save()
    ctx.translate(655, 645)
    ctx.rotate(-0.20)
    draw_book(ctx, rng)
    ctx.restore()
    draw_paw(ctx, rng, 805, 705, 52, 46, -0.5, fingers=3)       # the paw holding the book's lower right edge

    soft(ctx, 400, 520, 70, 40, (0, 0, 0), 0.30)                # the fist's shadow on the chest
    # Support forearm, elbow on the knee, fist under the chin
    body(ctx, rng, limb((318, 700), (386, 545), 100, 84), FUR, FUR_SHADE, FUR_LIGHT, lambda x, y: -1.1, rim=0.55)
    draw_paw(ctx, rng, 404, 508, 62, 46, -0.35, fingers=4)

    buf = surf.get_data()
    arr = np.ndarray((S, S, 4), np.uint8, buf).copy()      # BGRA, premultiplied
    rgb = arr[:, :, [2, 1, 0]].astype(np.float32)
    alpha = arr[:, :, 3].astype(np.float32) / 255
    return rgb, alpha


CHARSET = " .:-=+*xoO%&#@8"


def ink_ramp(chars, cw, ch, font):
    """Sort glyphs by how much ink they lay down, so luminance can pick one."""
    dens = []
    for c in chars:
        im = Image.new("L", (cw, ch), 0)
        ImageDraw.Draw(im).text((0, 0), c, font=font, fill=255)
        dens.append(np.asarray(im, np.float32).mean() / 255)
    order = np.argsort(dens)
    return [chars[i] for i in order], np.array(dens)[order]


def to_symbols(rgb, alpha, W, H, box, cw, ch, title=None, tagline=None, bright=0.9):
    """Tone and direction: the glyph's ink follows the light, and in fur or mane its slant follows the hair."""
    bx, by, bs = box
    cols, rows = bs // cw, bs // ch
    hh, ww = alpha.shape
    if hh != ww:                                             # photos: pad to a square first, centred
        S = max(hh, ww)
        py, px = (S - hh) // 2, (S - ww) // 2
        rgb = np.pad(rgb, ((py, S - hh - py), (px, S - ww - px), (0, 0)))
        alpha = np.pad(alpha, ((py, S - hh - py), (px, S - ww - px)))
    ys, xs = np.where(alpha > 0.3)
    side = min(int(max(ys.max() - ys.min(), xs.max() - xs.min()) * 1.06), alpha.shape[0])
    cy0, cx0 = (ys.max() + ys.min()) // 2, (xs.max() + xs.min()) // 2
    y0, x0 = max(0, cy0 - side // 2), max(0, cx0 - side // 2)
    y0, x0 = min(y0, alpha.shape[0] - side), min(x0, alpha.shape[1] - side)
    rgb, alpha = rgb[y0:y0 + side, x0:x0 + side], alpha[y0:y0 + side, x0:x0 + side]
    src = cv2.resize(rgb, (cols * cw, rows * ch), interpolation=cv2.INTER_AREA)
    a_px = cv2.resize(alpha, (cols * cw, rows * ch), interpolation=cv2.INTER_AREA)
    lum_px = (0.30 * src[:, :, 0] + 0.59 * src[:, :, 1] + 0.11 * src[:, :, 2]) / 255
    cell_rgb = cv2.resize(src, (cols, rows), interpolation=cv2.INTER_AREA)
    cell_a = cv2.resize(a_px, (cols, rows), interpolation=cv2.INTER_AREA)
    lum = cv2.resize(lum_px, (cols, rows), interpolation=cv2.INTER_AREA)
    # strong local contrast, then stretch the figure's own range to fill the whole ramp
    l8 = np.clip(lum * 255, 0, 255).astype(np.uint8)
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(10, 10)).apply(l8).astype(np.float32) / 255
    inside = cell_a > 0.5
    lo, hi = np.percentile(clahe[inside], (4, 97))
    tone = np.clip((0.35 * lum + 0.65 * clahe - lo * 0.65) / (hi - lo + 1e-6), 0, 1)
    # hair direction from the structure tensor of the pixel-level light
    sm = cv2.GaussianBlur(lum_px, (0, 0), 1.3)
    gx = cv2.Sobel(sm, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(sm, cv2.CV_32F, 0, 1, ksize=3)
    jxx = cv2.resize(gx * gx, (cols, rows), interpolation=cv2.INTER_AREA)
    jyy = cv2.resize(gy * gy, (cols, rows), interpolation=cv2.INTER_AREA)
    jxy = cv2.resize(gx * gy, (cols, rows), interpolation=cv2.INTER_AREA)
    mag = np.sqrt(jxx + jyy)
    coh = np.sqrt((jxx - jyy) ** 2 + 4 * jxy ** 2) / (jxx + jyy + 1e-6)
    theta = 0.5 * np.arctan2(2 * jxy, jxx - jyy)                 # gradient direction; the stroke runs across it
    mono = ImageFont.truetype(MONO, int(ch * 1.0))
    ramp, dens = ink_ramp(CHARSET, cw, ch, mono)
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(3)
    for _ in range(int(W * H / 2600)):
        d.text((rng.uniform(0, W), rng.uniform(0, H)), rng.choice(list(".·:")), font=mono, fill=(52, 30, 38))
    edge_thr = np.percentile(mag[cell_a > 0.5], 80)
    for r in range(rows):
        for c in range(cols):
            if cell_a[r, c] < 0.45:
                continue
            t = float(tone[r, c])
            if t < 0.05:
                continue
            ch_i = min(len(ramp) - 1, int((t ** 1.1) * (len(ramp) - 1) + 0.5))
            g = ramp[ch_i]
            if mag[r, c] > edge_thr and coh[r, c] > 0.80 and 0.30 < t < 0.80:
                th = theta[r, c]                                    # gradient angle (y down)
                vx, vy = -math.sin(th), math.cos(th)                # stroke direction, perpendicular to it
                if abs(vx) > 2.2 * abs(vy):
                    g = "-"
                elif abs(vy) > 2.2 * abs(vx):
                    g = "|"
                else:
                    g = "/" if vx * vy < 0 else "\\"
            if g == " ":
                continue
            col = cell_rgb[r, c]
            hue = col / max(col.max(), 1.0)                         # the colour at full strength
            level = 70 + 170 * t ** bright                              # brightness follows the tone
            d.text((bx + c * cw, by + r * ch), g, font=mono, fill=tuple(int(min(255, v * level)) for v in hue))
    if title:
        tf = ImageFont.truetype(TITLE_FONT, title[1])
        d.text((title[2], title[3]), title[0], font=tf, fill=(240, 74, 62), anchor=title[4])
    if tagline:
        tf = ImageFont.truetype(TAG_FONT, tagline[1])
        d.text((tagline[2], tagline[3]), tagline[0], font=tf, fill=(190, 138, 134), anchor=tagline[4])
    arr = np.asarray(img)
    small = cv2.resize(arr, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    glow = cv2.resize(cv2.GaussianBlur(small, (0, 0), 3.0), (W, H), interpolation=cv2.INTER_LINEAR)
    return Image.fromarray(cv2.addWeighted(arr, 1.0, glow, 0.7, 0))


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rgb, alpha = draw_lion(1000)
    src = Image.fromarray(np.dstack([rgb, alpha * 255]).astype(np.uint8), "RGBA")
    src.save(out / "lion-source.png")
    to_symbols(rgb, alpha, 1280, 1280, (40, 40, 1200), 4, 7).save(out / "lion.png")
    to_symbols(rgb, alpha, 1280, 640, (20, 20, 600), 3, 5,
               title=("NOVELLION", 96, 930, 270, "mm"),
               tagline=("TEAR IT DOWN.  BUILD IT UP.", 34, 930, 370, "mm")).save(out / "lion-social.png")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out")
