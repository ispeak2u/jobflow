"""Generate JobFlow favicon and icon assets. Run once during setup.

Usage:
    python scripts/generate_assets.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

NAVY = (15, 35, 66)      # #0F2342
BLUE = (45, 125, 210)    # #2D7DD2
WHITE = (255, 255, 255)

SCRIPTS_DIR = Path(__file__).resolve().parent
FRONTEND_PUBLIC = SCRIPTS_DIR.parent / 'frontend' / 'public'
FRONTEND_PUBLIC.mkdir(exist_ok=True)

FONT_CANDIDATES = [
    'arialbd.ttf',
    'arial.ttf',
    'C:/Windows/Fonts/arialbd.ttf',
    'C:/Windows/Fonts/arial.ttf',
    '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
    '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
]


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def make_icon(size: int) -> Image.Image:
    """Create a JF icon at the given pixel size on a transparent canvas."""
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    radius = max(2, size // 7)
    draw.rounded_rectangle([0, 0, size - 1, size - 1], radius=radius, fill=(*NAVY, 255))

    font_size = max(6, int(size * 0.47))
    font = load_font(font_size)

    bbox = draw.textbbox((0, 0), 'JF', font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = (size - tw) // 2 - bbox[0]
    y = (size - th) // 2 - bbox[1]
    draw.text((x, y), 'JF', fill=(*BLUE, 255), font=font)

    return img


def save_png(img: Image.Image, path: Path) -> None:
    img.convert('RGBA').save(path, format='PNG')
    print(f'  Saved {path}')


def main() -> None:
    print('Generating JobFlow icon assets...\n')

    sizes = [256, 128, 64, 32, 16]
    icons = {s: make_icon(s) for s in sizes}

    # Desktop launcher .ico  (scripts/jobflow.ico)
    ico_path = SCRIPTS_DIR / 'jobflow.ico'
    icons[256].save(
        ico_path,
        format='ICO',
        sizes=[(s, s) for s in sizes],
        append_images=[icons[s] for s in sizes[1:]],
    )
    print(f'  Saved {ico_path}')

    # Browser favicon.ico
    fav_ico = FRONTEND_PUBLIC / 'favicon.ico'
    icons[256].save(
        fav_ico,
        format='ICO',
        sizes=[(s, s) for s in sizes],
        append_images=[icons[s] for s in sizes[1:]],
    )
    print(f'  Saved {fav_ico}')

    # PNG favicons
    save_png(icons[16], FRONTEND_PUBLIC / 'favicon-16x16.png')
    save_png(icons[32], FRONTEND_PUBLIC / 'favicon-32x32.png')

    # Apple Touch Icon (180×180, solid background required by iOS)
    apple_size = 180
    apple_bg = Image.new('RGB', (apple_size, apple_size), NAVY)
    apple_icon = make_icon(apple_size)
    apple_bg.paste(apple_icon, (0, 0), apple_icon)
    apple_path = FRONTEND_PUBLIC / 'apple-touch-icon.png'
    apple_bg.save(apple_path, format='PNG')
    print(f'  Saved {apple_path}')

    print('\nAll assets generated successfully.')
    print('Add to Quick Start in README:')
    print('    python scripts/generate_assets.py')


if __name__ == '__main__':
    main()
