import cv2, numpy as np
im = cv2.imread('coin_hd.png'); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
x0, x1, y0, y1 = 360, 940, 900, 1575   # Justice figure + throne + scales + branch
c = g[y0:y1, x0:x1]
c = cv2.bilateralFilter(c, 9, 25, 9)
hi = c - cv2.GaussianBlur(c, (0, 0), 5)          # relief detail
lo = cv2.GaussianBlur(c, (0, 0), 3) - cv2.GaussianBlur(c, (0, 0), 30)  # figure mass
v = np.clip((hi - 9) / 16.0, 0, 1) * 0.8 + np.clip((lo - 8) / 30.0, 0, 1) * 0.45
v = cv2.GaussianBlur(np.clip(v, 0, 1), (0, 0), 1.2)
h, w = v.shape
yy, xx = np.mgrid[0:h, 0:w]
r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
v *= np.clip((1.0 - r) / 0.45, 0, 1) ** 1.5
v = cv2.GaussianBlur(v, (0, 0), 1.5)
# remove inscription letters (top-right arc)
cut = np.ones_like(v)
cut[:40] = 0
cut[:150, 290:] = 0
cut[150:275, 515:] = 0
cut = cv2.GaussianBlur(cut, (0, 0), 14)
v *= cut            # soft vignette so it melts into the flare
out = np.zeros((h, w, 4), np.uint8); out[..., :3] = 255; out[..., 3] = (v * 255).astype(np.uint8)
cv2.imwrite('work/icon.png', out); cv2.imwrite('work/icon_preview.jpg', (v * 255).astype(np.uint8))
print(w, h)
