# Art

The scripts that draw the README banner, the lion and the link preview. You don't need any of this to use Novellion.

- `make_banner.py` renders the animated banner: `python make_banner.py out` writes `banner.gif`, `banner.png` and `social-preview.png` into `out/`.
- `photo_ascii.py` turns a warm-toned photo into the lion: `python photo_ascii.py photo.jpg --crop 0.0 0.12 1.0 0.95 --out lion.png --social social-preview.png`.
- `make_lion.py` is the symbol engine both use.

They need Python with `numpy`, `opencv-python`, `Pillow` and `cairocffi`, plus `ffmpeg` for the GIF.

## Credits

- The lion in `assets/lion.png` and `assets/social-preview.png` is symbol art made from a photo by Vineeth Vinod on [Unsplash](https://unsplash.com/photos/5heNPFNzHR8). Unsplash doesn't require credit; it's here as a thank-you. The photo itself isn't in this repo.
- Title and tagline font: **Cinzel Decorative** by Natanael Gama, under the SIL Open Font License 1.1 (`fonts/OFL.txt`).
