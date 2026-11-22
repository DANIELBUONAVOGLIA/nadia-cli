import cv2, numpy as np, json
im = cv2.imread('../logo.jpg'); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
# --- text contours (traced at 4x)
x0, x1, y0, y1 = 725, 1436, 456, 562
crop = g[y0:y1, x0:x1]
up = cv2.resize(crop, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
up = cv2.GaussianBlur(up, (5, 5), 0)
mask = (up > 75).astype(np.uint8) * 255
cs, hier = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
out = []
for c in cs:
    if cv2.contourArea(c) < 40: continue
    a = cv2.approxPolyDP(c, 1.2, True)[:, 0, :]
    out.append({'pts': [[x0 + x / 4, y0 + y / 4] for x, y in a]})
json.dump(out, open('text.json', 'w'))
print('text contours', len(out))
# --- coin heightmap (crop square around coin)
CX, CY, R = 425.5, 498.5, 260
c = g[int(CY - R):int(CY + R), int(CX - R):int(CX + R)]
c = cv2.resize(c, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
lo = cv2.GaussianBlur(c, (0, 0), 25)          # remove broad shading
hi = cv2.GaussianBlur(c, (0, 0), 1.2)
h = 0.65 * (hi - lo) / 60.0 + 0.35 * (hi / 255.0)
h = np.clip((h - np.percentile(h, 1)) / (np.percentile(h, 99.5) - np.percentile(h, 1)), 0, 1)
cv2.imwrite('height.png', (h * 65535).astype(np.uint16))
print('height', h.shape)
