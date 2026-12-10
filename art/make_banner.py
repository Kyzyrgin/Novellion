"""Render the Novellion README banner: NOVELLION in glowing symbols that a claw tears apart and rebuilds.

Usage: python make_banner.py <out_dir>
Writes banner.gif (animated, 960x320), banner.png (still) and social-preview.png (1280x640).
"""
import math
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
TITLE_FONT = str(HERE / "fonts/cinzel-decorative-black.woff")
TAG_FONT = str(HERE / "fonts/cinzel-decorative-bold.woff")
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

BG = (14, 9, 12)
RAMP = " .:-=+*#%@"           # dark -> bright, for shading the letters
FLY = "·:;+*×#%&$§¤/\\"       # glyphs while torn apart
# Cinzel Black has hairline arms (E, L); a stroke around the glyphs keeps every arm thick enough for the character grid.
STROKE = 2
CLAW_ANGLE = math.radians(62)  # claw marks run from upper right to lower left


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def gold(b):
    """Brightness 0..1 -> dark ember, blood red, bright red, white-hot."""
    stops = [(0.0, (70, 6, 12)), (0.5, (188, 22, 32)), (0.8, (250, 62, 50)), (1.0, (255, 150, 126))]
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if b <= t1:
            k = (b - t0) / (t1 - t0)
            return tuple(int(lerp(x, y, k)) for x, y in zip(c0, c1))
    return stops[-1][1]


def title_cells(W, H, cw, ch, title_h_frac, title_y_frac):
    """Shade NOVELLION on a character grid. Returns list of (x, y, brightness)."""
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    size = 200
    while True:
        font = ImageFont.truetype(TITLE_FONT, size)
        box = d.textbbox((0, 0), "NOVELLION", font=font, stroke_width=STROKE)
        if box[2] - box[0] <= W * 0.9 and box[3] - box[1] <= H * title_h_frac:
            break
        size -= 2
    tw, th = box[2] - box[0], box[3] - box[1]
    d.text(((W - tw) / 2 - box[0], H * title_y_frac - th / 2 - box[1]), "NOVELLION", font=font, fill=255, stroke_width=STROKE, stroke_fill=255)
    m = np.asarray(mask).astype(np.float32) / 255
    m = cv2.dilate(m, np.ones((5, 1), np.uint8))          # hairline arms (E, L) need a little more body on the grid
    # Light from the upper left: brighter where the shape's edge faces it.
    soft = cv2.GaussianBlur(m, (0, 0), 3)
    gx = cv2.Sobel(soft, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(soft, cv2.CV_32F, 0, 1, ksize=3)
    dist = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 3)
    cells = []
    for gyi in range(H // ch):
        for gxi in range(W // cw):
            x0, y0 = gxi * cw, gyi * ch
            cov = m[y0:y0 + ch, x0:x0 + cw].mean()
            if cov < 0.45:
                continue
            cx, cy = x0 + cw // 2, y0 + ch // 2
            facing = float(np.clip((gx[cy, cx] + gy[cy, cx]) * 3.0, -0.10, 0.35))   # edges facing the light brighter; clamped so thin arms never go dark
            depth = min(dist[cy, cx] / 6.0, 1.0)
            b = 0.40 + 0.30 * depth + facing + 0.08 * (1 - cy / H)
            b *= 0.55 + 0.45 * min(cov / 0.5, 1.0)             # thin strokes read a little dimmer
            cells.append((x0, y0, float(min(max(b, 0.30), 1.0))))
    return cells


def ramp_char(b):
    return RAMP[min(len(RAMP) - 1, max(1, int(b * (len(RAMP) - 1) + 0.5)))]


class Scene:
    def __init__(self, W, H, cw=6, ch=10, title_h=0.56, title_y=0.42, tag_y=0.82, seed=7, subtitle=None):
        self.subtitle = subtitle
        self.W, self.H, self.cw, self.ch = W, H, cw, ch
        self.rng = np.random.default_rng(seed)
        self.mono = ImageFont.truetype(MONO, int(ch * 1.0))
        self.tagfont = ImageFont.truetype(TAG_FONT, max(14, int(H * 0.06)))
        self.tag_y = H * tag_y
        self.cells = title_cells(W, H, cw, ch, title_h, title_y)
        n = len(self.cells)
        self.home = np.array([(x, y) for x, y, _ in self.cells], dtype=np.float32)
        self.bright = np.array([b for _, _, b in self.cells], dtype=np.float32)
        self.glyph = [ramp_char(b) for b in self.bright]
        # Three claw marks: parallel lines across the title.
        d = np.array([-math.cos(CLAW_ANGLE), math.sin(CLAW_ANGLE)])      # along the claw (down-left)
        nrm = np.array([d[1], -d[0]])                                    # across it
        cx = W * 0.5
        self.claw_d, self.claw_n = d, nrm
        self.claws = [np.array([cx + off, H * 0.42]) for off in (-W * 0.13, 0.0, W * 0.13)]
        rel = self.home[:, None, :] - np.array(self.claws)[None, :, :]
        side = rel @ nrm                                                 # signed distance to each claw
        nearest = np.argmin(np.abs(side), axis=1)
        sd = side[np.arange(n), nearest]
        along = (rel[np.arange(n), nearest] @ d)
        # Break as the claw passes (top to bottom along the stroke), closest cells first.
        self.t_break = 1.25 + 0.30 * smooth_arr((along + H * 0.5) / (H * 1.1)) + 0.08 * np.clip(np.abs(sd) / 120, 0, 1)
        speed = 90 + 160 * np.exp(-np.abs(sd) / 60) + 40 * self.rng.random(n)
        dirn = np.sign(sd + 1e-3)[:, None] * nrm[None, :] + 0.35 * self.rng.normal(size=(n, 2))
        dirn /= np.linalg.norm(dirn, axis=1, keepdims=True)
        self.vel = dirn * speed[:, None]
        self.spin = self.rng.integers(0, len(FLY), n)
        # Rebuild left to right.
        self.t_build = 2.75 + 0.55 * (self.home[:, 0] / W) + 0.12 * self.rng.random(n)
        self.build_len = 0.75
        self.stars = [(self.rng.uniform(0, W), self.rng.uniform(0, H), self.rng.choice(list(".·:"))) for _ in range(int(W * H / 2600))]

    def drift(self, t, i=None):
        """Position of torn particles at time t (after their break)."""
        dt = np.clip(t - self.t_break, 0, None)
        k, g = 2.2, 55.0
        p = self.home + self.vel * ((1 - np.exp(-k * dt)) / k)[:, None]
        p[:, 1] += 0.5 * g * dt ** 2
        return p

    def frame(self, t, loop=4.8, still=False):
        W, H = self.W, self.H
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)
        for x, y, c in self.stars:
            d.text((x, y), c, font=self.mono, fill=(52, 30, 38))
        if still:
            pos = self.home
            broken = np.zeros(len(self.home), bool)
            k_build = np.ones(len(self.home))
        else:
            start = self.drift(self.t_build)
            k_build = np.array([smooth((t - s) / self.build_len) for s in self.t_build])
            torn = self.drift(min(t, 10))
            pos = np.where((t < self.t_build)[:, None], torn, start + (self.home - start) * k_build[:, None])
            broken = (t >= self.t_break) & (k_build < 1)
        flick = 0.06 * math.sin(t * 2 * math.pi / loop * 2)
        for i, (x, y) in enumerate(pos):
            b = self.bright[i]
            if broken[i]:
                kb = k_build[i]
                heat = max(0.0, 1 - (t - self.t_break[i]) / 0.9) if t < self.t_build[i] else kb
                col = tuple(int(lerp(c1, c0, heat)) for c0, c1 in zip(gold(min(1, b + 0.2)), (78, 24, 34)))
                ch = FLY[(self.spin[i] + int(t * 14)) % len(FLY)] if kb < 0.85 else self.glyph[i]
            else:
                bb = min(1.0, max(0.1, b + flick * (1 if i % 3 else -1)))
                col, ch = gold(bb), self.glyph[i]
            if -10 < x < W and -12 < y < H:
                d.text((float(x), float(y)), ch, font=self.mono, fill=col)
        if not still:
            self.draw_claws(d, t)
        self.draw_tagline(d, t, still)
        arr = np.asarray(img)
        small = cv2.resize(arr, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        glow = cv2.GaussianBlur(small, (0, 0), 3.0)
        glow = cv2.resize(glow, (W, H), interpolation=cv2.INTER_LINEAR)
        out = cv2.addWeighted(arr, 1.0, glow, 0.9, 0)
        return Image.fromarray(out)

    def draw_claws(self, d, t):
        t0, t1 = 1.2, 1.55            # the swipe
        if not (t0 <= t <= 1.95):
            return
        prog = smooth((t - t0) / (t1 - t0))
        fade = 1 - smooth((t - t1) / 0.4)
        L = self.H * 1.1
        for j, c in enumerate(self.claws):
            start = c - self.claw_d * L * 0.5 + np.array([(j - 1) * 6, 0])
            steps = int(L / 9)
            for s in range(int(steps * prog)):
                p = start + self.claw_d * s * 9
                k = s / max(steps, 1)
                w = (1 - abs(k - 0.5) * 2) ** 0.6 * fade
                if w <= 0.03:
                    continue
                col = tuple(int(v * w) for v in (255, 205, 190))
                for off in (-1.5, 1.5):
                    d.text((float(p[0] + off), float(p[1])), "/", font=self.mono, fill=col)

    def draw_tagline(self, d, t, still):
        left, right = "TEAR IT DOWN.", "BUILD IT UP."
        gap = "   "
        full = left + gap + right
        bw = d.textlength(full, font=self.tagfont)
        x = (self.W - bw) / 2
        hl = 0 if still else (1 if 1.15 <= t < 2.7 else 2 if 2.7 <= t < 4.2 else 0)
        for part, idx in ((left, 1), (gap, 0), (right, 2)):
            lit = hl == idx
            col = (255, 128, 108) if lit else (150, 104, 110)
            d.text((x, self.tag_y), part, font=self.tagfont, fill=col, anchor="lm")
            x += d.textlength(part, font=self.tagfont)
        if self.subtitle:
            sub = ImageFont.truetype(MONO, int(self.H * 0.03))
            d.text((self.W / 2, self.tag_y + self.H * 0.09), self.subtitle, font=sub, fill=(160, 120, 124), anchor="mm")


def smooth_arr(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    frames_dir = out / "frames"
    frames_dir.mkdir(exist_ok=True)
    scene = Scene(960, 320, cw=4, ch=7, title_h=0.68, title_y=0.43)
    fps, loop = 15, 4.8
    n = int(fps * loop)
    for f in range(n):
        scene.frame(f / fps, loop).save(frames_dir / f"f{f:03d}.png")
    scene.frame(0, still=True).save(out / "banner.png")
    social = Scene(1280, 640, cw=5, ch=9, title_h=0.42, title_y=0.42, tag_y=0.70,
                   subtitle="an open-source AI worldbuilding skill  ·  github.com/Kyzyrgin/Novellion")
    social.frame(0, still=True).save(out / "social-preview.png")
    pal = out / "palette.png"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(fps), "-i", str(frames_dir / "f%03d.png"),
                    "-vf", "palettegen=max_colors=128:stats_mode=diff", str(pal)], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(fps), "-i", str(frames_dir / "f%03d.png"),
                    "-i", str(pal), "-lavfi", "paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle",
                    "-loop", "0", str(out / "banner.gif")], check=True)
    print("particles:", len(scene.home), "frames:", n, "gif bytes:", (out / "banner.gif").stat().st_size)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "out")
