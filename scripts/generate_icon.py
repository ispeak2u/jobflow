"""Generate the TalentFlow desktop icon (scripts/talentflow.ico). Run once during setup."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

img = Image.new('RGB', (256, 256), color='#0F2342')
draw = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype('arial.ttf', 120)
except OSError:
    font = ImageFont.load_default()

draw.text((64, 80), 'TF', fill='#2D7DD2', font=font)

out_path = Path(__file__).resolve().parent / 'talentflow.ico'
img.save(out_path, format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])
print(f"Saved {out_path}")
