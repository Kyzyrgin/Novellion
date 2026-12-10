"""Turn a photo into glowing symbol art: the warm subject is kept, a cool background is dropped.

    python photo_ascii.py photo.jpg --crop 0.0 0.12 1.0 0.95 --out lion.png --social social-preview.png
"""
import argparse
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_lion as m  # noqa: E402


def prep(path, crop):
    im = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    h, w = im.shape[:2]
    x0, y0, x1, y1 = [int(v) for v in (crop[0] * w, crop[1] * h, crop[2] * w, crop[3] * h)]
    im = im[y0:y1, x0:x1]
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    warm = np.clip((r - b - 6) / 26, 0, 1)                   # orange/brown fur and rock; teal leaves and sky fall away
    lum = (0.3 * r + 0.59 * g + 0.11 * b) / 255
    warm *= np.clip((lum - 0.035) / 0.05, 0, 1)              # pure shadow stays empty
    warm = cv2.GaussianBlur(warm, (0, 0), 1.5)
    # drop stray warm specks: keep only sizeable connected pieces of the subject
    bw = (cv2.dilate((warm > 0.5).astype(np.uint8), np.ones((25, 25), np.uint8)))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(bw)
    keep = np.zeros(n, bool)
    keep[1:] = stats[1:, cv2.CC_STAT_AREA] > 0.03 * bw.size
    warm *= keep[lab]
    # where the photo's own edge cuts the subject, fade out instead of a hard line
    h, w = warm.shape
    fy = np.clip(np.minimum(np.arange(h), h - 1 - np.arange(h)) / (0.10 * h), 0, 1)
    fx = np.clip(np.minimum(np.arange(w), w - 1 - np.arange(w)) / (0.10 * w), 0, 1)
    warm *= (fy[:, None] ** 0.8) * (fx[None, :] ** 0.8)
    return im, warm


def render(path, crop, out, size=1280, cw=4, ch=7, social=None):
    rgb, alpha = prep(path, crop)
    m.to_symbols(rgb, alpha, size, size, (40, 40, size - 80), cw, ch, bright=0.5).save(out)
    if social:
        m.to_symbols(rgb, alpha, 1280, 640, (20, 20, 600), 3, 5, bright=0.5,
                     title=("NOVELLION", 82, 945, 268, "mm"),
                     tagline=("TEAR IT DOWN.  BUILD IT UP.", 27, 945, 360, "mm")).save(social)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('photo')
    ap.add_argument('--crop', type=float, nargs=4, default=(0.0, 0.0, 1.0, 1.0), metavar=('X0', 'Y0', 'X1', 'Y1'),
                    help='fraction of the photo to keep (default: all of it)')
    ap.add_argument('--out', default='lion.png')
    ap.add_argument('--social', default=None, help='also write a 1280x640 link-preview image')
    a = ap.parse_args()
    render(a.photo, a.crop, a.out, social=a.social)
