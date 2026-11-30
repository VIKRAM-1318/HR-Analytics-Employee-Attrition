"""Generate dark-mode radial-glow Power BI canvas background for HR Analytics."""

import argparse
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

DEFAULT_OUTPUT = Path(__file__).resolve().parent / "HR_Analytics_Background.png"


def generate_background(
    output_path: Path | str = DEFAULT_OUTPUT,
    width: int = 1920,
    height: int = 1080,
) -> Path:
    """Render a 16:9 dark-slate canvas with Workforce Blue and Attrition Orange glows."""
    if width <= 0 or height <= 0:
        raise ValueError(f"Canvas dimensions must be positive, got {width}x{height}")

    base_color = np.array([11, 15, 25])
    arr = np.zeros((height, width, 3), dtype=np.uint8)
    arr[:, :] = base_color

    y, x = np.ogrid[:height, :width]

    glow1_x, glow1_y = int(width * 0.15625), int(height * 0.27778)
    glow1_radius = max(width, height) * 0.26
    glow1_color = np.array([14, 116, 144])
    dist1_sq = (x - glow1_x) ** 2 + (y - glow1_y) ** 2
    intensity1 = np.exp(-dist1_sq / (2 * glow1_radius ** 2))

    glow2_x, glow2_y = int(width * 0.84375), int(height * 0.72222)
    glow2_radius = max(width, height) * 0.3125
    glow2_color = np.array([194, 65, 12])
    dist2_sq = (x - glow2_x) ** 2 + (y - glow2_y) ** 2
    intensity2 = np.exp(-dist2_sq / (2 * glow2_radius ** 2))

    for i in range(3):
        glow_channel = (intensity1 * glow1_color[i] * 0.45) + (intensity2 * glow2_color[i] * 0.40)
        arr[:, :, i] = np.clip(arr[:, :, i] + glow_channel, 0, 255).astype(np.uint8)

    img = Image.fromarray(arr).filter(ImageFilter.GaussianBlur(radius=15))
    out_file = Path(output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_file, "PNG")
    print(f"Background image '{out_file.name}' successfully generated ({width}x{height})!")
    return out_file


def main():
    parser = argparse.ArgumentParser(description="Generate HR Analytics Power BI canvas background")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="Output PNG path")
    parser.add_argument("--width", type=int, default=1920, help="Canvas width in pixels")
    parser.add_argument("--height", type=int, default=1080, help="Canvas height in pixels")
    args = parser.parse_args()
    generate_background(output_path=args.output, width=args.width, height=args.height)


if __name__ == "__main__":
    main()
