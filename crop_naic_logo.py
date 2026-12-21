"""
crop_naic_logo.py
=================
Makes images/naic_logo.png from images/naiclogo.webp: trims the light grey square
around the circular NAIC seal and makes everything outside the circle transparent.
The seal itself is not altered. Needs Pillow. Run: python crop_naic_logo.py
"""

from pathlib import Path
from PIL import Image, ImageDraw

IMAGES_FOLDER = Path(__file__).resolve().parent / "images"
SOURCE_IMAGE = IMAGES_FOLDER / "naiclogo.webp"
OUTPUT_IMAGE = IMAGES_FOLDER / "naic_logo.png"

# Seal position in the 600x600 source, in pixels.
# The radius runs just past the black ring, dropping the grey outside it.
# Center and radius come from the extent of the dark outer-ring pixels.
DARK_PIXEL_LEVEL = 60     # grey level (0-255) below which a pixel counts as the black ring
RING_MARGIN = 8           # pixels of white rim kept outside the black ring
MASK_OVERSAMPLE = 4       # draw the circle larger, then shrink, for a smooth edge


def main() -> None:
    seal = Image.open(SOURCE_IMAGE).convert("RGB")
    dark_pixels = seal.convert("L").point(lambda level: 255 if level < DARK_PIXEL_LEVEL else 0)
    left, top, right, bottom = dark_pixels.getbbox()
    print("dark ring extent (left, top, right, bottom):", (left, top, right, bottom))

    center_x, center_y = (left + right) // 2, (top + bottom) // 2
    radius = max(right - left, bottom - top) // 2 + RING_MARGIN
    print("center:", (center_x, center_y), "radius:", radius)

    cropped = seal.crop((center_x - radius, center_y - radius, center_x + radius, center_y + radius))
    mask_size = 2 * radius * MASK_OVERSAMPLE
    circle_mask = Image.new("L", (mask_size, mask_size), 0)
    ImageDraw.Draw(circle_mask).ellipse((0, 0, mask_size - 1, mask_size - 1), fill=255)
    cropped.putalpha(circle_mask.resize(cropped.size, Image.LANCZOS))
    cropped.save(OUTPUT_IMAGE, optimize=True)
    print("wrote", OUTPUT_IMAGE.name, cropped.size)


if __name__ == "__main__":
    main()
