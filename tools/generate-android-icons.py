"""Resize the selected artwork into white-background Android launcher resources.

Requires Pillow: python -m pip install pillow
Run from any directory: python tools/generate-android-icons.py
"""

import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
DENSITIES = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}


def centered_artwork(artwork, size, *, radius=None):
    width, height = artwork.size
    if radius is None:
        scale = size * 0.86 / max(width, height)
    else:
        cx, cy = (width - 1) / 2, (height - 1) / 2
        alpha = artwork.getchannel("A")
        extent = max(
            math.hypot(x - cx, y - cy)
            for y in range(height)
            for x in range(width)
            if alpha.getpixel((x, y)) > 0
        )
        scale = radius / extent
    mark = artwork.resize(
        (max(1, round(width * scale)), max(1, round(height * scale))),
        Image.Resampling.LANCZOS,
    )
    canvas = Image.new("RGBA", (size, size))
    canvas.alpha_composite(mark, ((size - mark.width) // 2, (size - mark.height) // 2))
    return canvas


def preview(foreground, destination):
    tile = 288
    sheet = Image.new("RGB", (tile * 3, tile + 52), "#E8EEF5")
    draw = ImageDraw.Draw(sheet)
    for index, (shape, surround) in enumerate(
        [("circle", "#E8EEF5"), ("squircle", "#E8EEF5"), ("circle", "#15263C")]
    ):
        sheet.paste(surround, (tile * index, 0, tile * (index + 1), tile))
        mask = Image.new("L", (tile, tile))
        outline = ImageDraw.Draw(mask)
        bounds = (8, 8, tile - 9, tile - 9)
        if shape == "circle":
            outline.ellipse(bounds, fill=255)
        else:
            outline.rounded_rectangle(bounds, radius=64, fill=255)
        backdrop = Image.new("RGB", (tile, tile), "#FFFFFF")
        sheet.paste(backdrop, (tile * index, 0), mask)
        # Adaptive icons display the central 72 dp of each 108 dp layer.
        layer = foreground.resize((432, 432), Image.Resampling.LANCZOS)
        visible = layer.crop((72, 72, 360, 360))
        assert all(
            a == 0 or mask.getpixel((x, y)) > 0
            for y in range(tile)
            for x in range(tile)
            if (a := visible.getpixel((x, y))[3]) > 16
        ), "Adaptive icon was clipped by a launcher mask"
        sheet.paste(visible, (tile * index, 0), visible)
        draw.text((tile * index + 20, tile + 10), f"{shape} / {surround}", fill="#123A70")
    destination.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source", type=Path, default=ROOT / "assets/branding/disksize-icon-source.png"
    )
    parser.add_argument("--preview", type=Path)
    args = parser.parse_args()
    source = Image.open(args.source).convert("RGBA")
    bounds = source.getbbox()
    if not bounds or source.getchannel("A").getextrema() != (0, 255):
        raise ValueError("The icon source must contain opaque artwork and transparency")
    artwork = source.crop(bounds)
    res = ROOT / "android/app/src/main/res"
    for density, factor in DENSITIES.items():
        directory = res / f"mipmap-{density}"
        directory.mkdir(parents=True, exist_ok=True)
        size = round(48 * factor)
        icon = Image.new("RGBA", (size, size), "#FFFFFF")
        icon.alpha_composite(centered_artwork(artwork, size))
        icon.save(directory / "ic_launcher.png", optimize=True)
        # 108 dp foreground; all visible artwork fits the 66 dp safe circle,
        # with an extra 1 dp guard for resampling and launcher movement.
        foreground = centered_artwork(artwork, round(108 * factor), radius=32 * factor)
        foreground.save(directory / "ic_launcher_foreground.png", optimize=True)
        print(f"{density}: legacy {size}px, adaptive layer {foreground.width}px")
    if args.preview:
        preview(foreground, args.preview)


if __name__ == "__main__":
    main()
