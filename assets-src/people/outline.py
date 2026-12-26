"""Outlines of the figures for the drawings: both people from the front, the dog standing and lying from the side. Traced from the models, millimetres, feet at 0.   python3 assets-src/people/outline.py -> vans/figures.json"""
import json, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(H, '../cache/people/'); S = 3   # millimetres per pixel
def trace(tris, mm=5):
    lo = tris.reshape(-1, 2).min(0) - .03; n = np.ceil((tris.reshape(-1, 2).max(0) + .03 - lo) * 1000 / S).astype(int); im = Image.new('L', tuple(n)); d = ImageDraw.Draw(im)
    for t in (tris - lo) * 1000 / S: d.polygon([tuple(p) for p in t], fill=255)
    m = np.asarray(im.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))) > 0; y, x = np.argwhere(m)[0]; N = [(0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1)]; p, k, out = (y, x), 0, []
    while True:   # walk round the edge
        out.append(p)
        for i in range(8):
            j = (k + 6 + i) % 8; q = (p[0] + N[j][0], p[1] + N[j][1])
            if m[q]: p, k = q, j; break
        if p == (y, x): break
    P = np.array(out)[:, ::-1] * S / 1000 + lo
    def thin(a):   # Douglas and Peucker
        if len(a) < 3: return a
        u = a[-1] - a[0]; w = a - a[0]; e = abs(u[0] * w[:, 1] - u[1] * w[:, 0]) / np.linalg.norm(u) if np.linalg.norm(u) > 1e-9 else np.linalg.norm(w, axis=1); i = int(e.argmax()); return np.vstack([thin(a[:i + 1])[:-1], thin(a[i:])]) if e[i] * 1000 > mm else a[[0, -1]]
    h = len(P) // 2; return (np.vstack([thin(P[:h + 1])[:-1], thin(P[h:])]) * 1000).round().astype(int).tolist()
out = {}
for n in ('short', 'tall'): d = np.load(C + f'p_{n}.npz'); out[n] = trace(np.concatenate([d[f'stand/{q}/v'][d[q + '/f']][..., :2] for q in ('skin', 'hair', 'shoes', 'cloth0')]))
for n in ('stand', 'down'): d = np.load(C + f'p_lab_{n}.npz'); out['dog_' + n] = trace(d['v'][d['f']][..., [2, 1]])
json.dump(out, open(os.path.join(H, '../../vans/figures.json'), 'w'), separators=(',', ':')); print({k: (len(v), np.ptp(np.array(v), axis=0).tolist()) for k, v in out.items()})
