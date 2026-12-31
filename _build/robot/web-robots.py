"""Small web copies of the 10 robots: python3 _build/robot/web-robots.py FOLDER
FOLDER holds the background-free pictures (01-analyst.png and so on). Writes assets/img/robots/*.webp.
Each picture is cut close to the robot, and its floor shadow fades out before the edge."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

out = Path(__file__).resolve().parents[2] / 'assets/img/robots'
out.mkdir(exist_ok=True)
PAD, FADE, HIGH = 44, 110, 520
for p in sorted(Path(sys.argv[1]).glob('*.png')):
    im = Image.open(p).convert('RGBA')
    a = np.array(im)[..., 3]
    ys, xs = np.where(a > 200)
    im = im.crop((max(0, xs.min() - PAD), max(0, ys.min() - PAD), min(im.width, xs.max() + PAD), min(im.height, ys.max() + PAD)))
    a = np.array(im)[..., 3].astype(float)
    solid = np.array(Image.fromarray(((a > 140) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5))) / 255
    h, w = a.shape
    y, x = np.mgrid[0:h, 0:w]
    d = np.clip(np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / FADE, 0, 1)
    d = d * d * (3 - 2 * d)
    haze = np.clip((a - 14) * 255 / 241, 0, 255) * d
    im.putalpha(Image.fromarray((a * solid + haze * (1 - solid)).round().astype('uint8')))
    im = im.resize((round(w * HIGH / h), HIGH), Image.LANCZOS)
    f = out / (p.stem[3:] + '.webp')
    im.save(f, quality=80, method=6, alpha_quality=80)
    print(f.name, im.size, f.stat().st_size)
