import sys, os, json, glob
from PIL import Image, ImageFilter
import numpy as np
src, dst, posef = sys.argv[1], sys.argv[2], sys.argv[3]
frames = [int(a) for a in sys.argv[4].split('-')]
os.makedirs(dst, exist_ok=True)
expo = {int(k): v[16] for k, v in json.load(open(posef)).items()}
BASE = os.path.dirname(os.path.abspath(__file__)) + '/..'
# (image, target width px, centre x, centre y, start frame, end frame, slide px)
TEXTS = [
    (Image.open(f'{BASE}/txt_top.webp').convert('RGBA'), 1200, 960, 168, 270, 300, 18),
    (Image.open(f'{BASE}/txt_bottom.webp').convert('RGBA'), 1600, 960, 900, 286, 316, -18),
]
def ease(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3
for f in range(frames[0], frames[1] + 1):
    im = Image.open(os.path.join(src, 'f%04d.png' % f)).convert('RGBA')
    fade = 2 ** min(0.0, expo[f])  # follow the scene's exposure fade
    for img, tw, cx, cy, f0, f1, slide in TEXTS:
        t = ease((f - f0) / (f1 - f0))
        if t <= 0: continue
        sc = 1.035 - 0.035 * t
        w = int(tw * sc); h = int(img.height * tw / img.width * sc)
        layer = img.resize((w, h), Image.LANCZOS)
        blur = 5 * (1 - t)
        if blur > 0.3:
            layer = layer.filter(ImageFilter.GaussianBlur(blur))
        a = np.array(layer).astype(np.float32)
        a[..., 3] *= t * fade
        layer = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        y = cy + slide * (1 - t)
        im.alpha_composite(layer, (int(cx - w / 2), int(y - h / 2)))
    if f >= 398:
        k = max(0.0, (416 - f) / 18.0) ** 1.5
        im = Image.fromarray((np.array(im).astype(np.float32) * [k, k, k, 1]).astype(np.uint8))
    im.convert('RGB').save(os.path.join(dst, 'f%04d.png' % f))
print('ok')
