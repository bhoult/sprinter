"""The two people who show the scale: 5 ft 4 in and 6 ft 1 in from the crown of the head to the sole of the bare foot.
MakeHuman's own height slider is not in metres, so the body is shaped first, then scaled as a whole, and measured (without hair and shoes).
Writes assets-src/cache/people/<name>.npz and the textures; people.py turns them into models.   python3 assets-src/people/shape.py"""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mh
from mh import rot, align
from PIL import Image, ImageDraw, ImageFilter
SYS = mh.DL + 'sys/'; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../cache/people/'); os.makedirs(OUT, exist_ok=True)
D = np.pi / 180; DOWN = np.array([0., -1, 0])
WHO = dict(
  p_short=dict(height=1.6256, smile=.55, body=dict(gender=.04, age=.60, muscle=.52, weight=.50, height=.5, proportions=.62, cup=.45, firm=.6, race=dict(caucasian=.8, asian=.1, african=.1)), clothes=['female_casualsuit01'], shoes='shoes02', hair='ponytail01', brow='eyebrow006', skin='middleage_caucasian_female', eye='green', shirt=(150, 74, 52)),
  p_tall=dict(height=1.8542, smile=.5, body=dict(gender=.97, age=.62, muscle=.58, weight=.54, height=.5, proportions=.6, race=dict(caucasian=.8, asian=.1, african=.1)), clothes=['male_casualsuit05'], shoes='shoes01', hair='short02', brow='eyebrow001', skin='middleage_caucasian_male', eye='brownlight', shirt=None))
# rotations of the bones, degrees about x (minus: forward), y, z, from a figure that stands straight with hanging arms; the left side, mirrored for the right
POSES = dict(
  stand=dict(upperarm=(4, 0, 9), lowerarm=(-17, -18, -3), hand=(-4, 0, -4), thigh=(-1, 6, 2.5), calf=(3, 0, -1), foot=(-2, 5, -1.5), spine_02=(1, 0, 0), neck_01=(2, 0, 0), curl=16),
  sit=dict(pelvis=(-8, 0, 0), spine_01=(4, 0, 0), spine_02=(4, 0, 0), neck_01=(4, 0, 0), upperarm=(-16, 0, 9), lowerarm=(-56, -62, -4), hand=(10, 0, 0), thigh=(-78, 0, 7), calf=(82, 0, -2), foot=(4, 4, -3), curl=14))

def bind(J):
    """Each bone's own orientation at rest, for a figure whose arms are lifted sideways."""
    mh.rig(); B = {b: np.eye(3) for b in mh.BONES}
    for s in 'lr':
        u, l, h = J[f'upperarm_{s}'], J[f'lowerarm_{s}'], J[f'hand_{s}']; A = B[f'upperarm_{s}'] = align(DOWN, l - u); L = align(A @ DOWN, h - l) @ A
        k = (J[f'index_01_{s}'] + J[f'middle_01_{s}'] + J[f'ring_01_{s}']) / 3; H = align(L @ DOWN, k - h) @ L; H = twist(H, J[f'index_01_{s}'] - J[f'pinky_01_{s}']); B[f'hand_{s}'] = H; B[f'lowerarm_{s}'] = twist(L, (L + H) @ np.array([0., 0, 1]))
        for f in ('thumb', 'index', 'middle', 'ring', 'pinky'):
            A = H
            for q in (1, 2, 3):
                if f != 'thumb': A = align(A @ DOWN, J[f'{f}_0{q + 1}_{s}'] - J[f'{f}_0{q}_{s}']) @ A
                B[f'{f}_0{q}_{s}'] = A
        t, c, f = J[f'thigh_{s}'], J[f'calf_{s}'], J[f'foot_{s}']; B[f'thigh_{s}'] = align(DOWN, c - t); B[f'calf_{s}'] = align(DOWN, f - c)
    return B
def twist(R, to):
    """R turned about its own length so that its front points as near to `to` as it can."""
    a = R @ DOWN; s = R @ np.array([0., 0, 1]); t = to - a * (to @ a); s = s - a * (s @ a); s /= np.linalg.norm(s); t /= np.linalg.norm(t); n = np.arctan2(np.cross(s, t) @ a, np.clip(s @ t, -1, 1)); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return (np.eye(3) + np.sin(n) * K + (1 - np.cos(n)) * K @ K) @ R
def pose(J, B, P):
    """Bone matrices (rotation, joint position, rest joint) of a pose."""
    G, X = {}, {}
    for b in mh.BONES:
        s = -1 if b.endswith('_r') else 1; n = b[:-2] if b[-2:] in ('_l', '_r') else b; a = P.get(n, (0, 0, 0))
        if n[:-3] in ('index', 'middle', 'ring', 'pinky'): a = (0, 0, -P['curl'] * (1.25 if n.startswith(('ring', 'pinky')) else 1))
        if n == 'thumb_02': a = (0, 0, -8)
        Q = rot('z', s * a[2] * D) @ rot('y', s * a[1] * D) @ rot('x', a[0] * D); p = mh.PARENT[b]
        while p and p not in G: p = None
        G[b] = (G[p] if p else np.eye(3)) @ Q; X[b] = X[p] + G[p] @ (B[p].T @ (J[b] - J[p])) if p else J[b].copy()
    return [(G[b] @ B[b].T, X[b], J[b]) for b in mh.BONES]
def skin(V, W, M): return sum(W[:, i:i + 1] * ((V - j) @ R.T + x) for i, (R, x, j) in enumerate(M) if W[:, i].any())

def used(uv, ft, size, grow=9):
    im = Image.new('L', (size, size)); d = ImageDraw.Draw(im)
    for t in ft: d.polygon([(uv[i, 0] * size, (1 - uv[i, 1]) * size) for i in t], fill=255)
    return im.filter(ImageFilter.MaxFilter(grow))
def tex(src, dst, size=1024, keep=None, edit=None):
    """keep: mask of what the model shows; everything else becomes the mean colour, so that nothing unseen is shipped."""
    a = np.asarray(Image.open(src).convert('RGBA'), np.float32).copy(); a = edit(a) if edit else a
    if keep is not None: m = np.asarray(keep.resize(a.shape[1::-1])) > 0; a[~m, :3] = a[m][:, :3].mean(0)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((size, size), Image.LANCZOS).save(OUT + dst)
def brow(a): a[..., 3] = np.clip(a[..., 3] * 2.2, 0, 255); a[..., :3] = (92, 66, 48); return a
def tan(a): a[..., :3] *= (.95, .87, .80); return a
def dye(colour, p):
    """The blue shirt in another colour, without the print and the orange seams: the cloth keeps the light and dark of its weave. The shirt is every piece of the pattern in the upper half and the two sleeves at the right."""
    c = mh.components(len(p.vt), p.ft); mid = {i: p.vt[c == i].mean(0) for i in np.unique(c[p.ft[:, 0]])}; top = np.array([mid[i][1] > .57 or mid[i][0] > .78 for i in c[p.ft[:, 0]]])
    def f(a):
        r, g, b = a[..., 0], a[..., 1], a[..., 2]; shirt = np.asarray(used(p.vt, p.ft[top], a.shape[0], 13)) > 0; lum = a[..., :3].mean(-1); blue = shirt & (b > r + 60) & (b > 110); m = lum[blue].mean(); k = np.where(blue, np.clip(lum / m, .8, 1.15), 1.0); a[shirt, :3] = (np.array(colour) * k[..., None])[shirt]; return a
    return f
def cloth_tex(p): return p.path[:-6] + '_diffuse.png', p.path[:-6] + '_normal.png'

for name, w in WHO.items():
    if len(sys.argv) > 1 and name not in sys.argv[1:]: continue
    V = mh.make(w['body'])
    for t, v in (('mouth-corner-puller', 1), ('mouth-elevation', .25), ('eyebrows-left-up', .35), ('eyebrows-right-up', .35), ('eyebrows-left-extern-up', .3), ('eyebrows-right-extern-up', .3)): mh.add(V, 'expression/units/caucasian/' + t, v * w['smile'])
    g = mh.groups(); body = g['body']; lo, hi = V[body, 1].min(), V[body, 1].max(); k = w['height'] / (hi - lo); V = (V - [0, lo, 0]) * k; J = mh.joints(V); B = bind(J); W = mh.base_weights()
    P = {q: mh.proxy(n) for q, n in [('hair', w['hair']), ('brow', w['brow']), ('eye', 'high-poly'), ('shoes', w['shoes'])] + [(f'cloth{i}', c) for i, c in enumerate(w['clothes'])]}
    _, vt, F, FT, G = mh.base(); hide = set()
    for q in ('shoes', 'cloth0'): hide |= set(P[q].delete)
    bodyset = np.zeros(len(V), bool); bodyset[body] = True; hid = np.zeros(len(V), bool); hid[list(hide)] = True; see = bodyset[F].all(1) & ~hid[F].any(1); keep, idx = np.unique(F[see], return_inverse=True); parts = {'skin': (V[keep], idx.reshape(-1, 3), vt, FT[see], W[keep])}
    for q, p in P.items():
        v, on = p.fit(V), np.ones(len(p.f), bool)
        if q == 'eye': a = np.asarray(Image.open(SYS + f"eyes/materials/{w['eye']}_eye.png").convert('RGBA'))[..., 3]; c = p.vt[p.ft].mean(1); on = a[((1 - c[:, 1]) * 1023).astype(int), (c[:, 0] * 1023).astype(int)] > 128   # without the clear skin of the eyeball
        if q == 'shoes': hem = P['cloth0'].fit(V)[P['cloth0'].f].reshape(-1, 3)[:, 1].min(); on = v[p.f][..., 1].min(1) < hem + .02   # no socks inside the trousers
        i, f = np.unique(p.f[on], return_inverse=True); parts[q] = (v[i], f.reshape(-1, 3), p.vt, p.ft[on], p.weights(W)[i])
    tex(SYS + f"skins/{w['skin']}/" + [f for f in os.listdir(SYS + 'skins/' + w['skin']) if f.endswith('.png')][0], name + '_skin.png', 1024, used(vt, FT[see], 2048), tan); tex(SYS + f"eyes/materials/{w['eye']}_eye.png", name + '_eye.png', 256)
    tex(P['hair'].path[:-6] + '_diffuse.png', name + '_hair.png', 1024); tex(P['brow'].path[:-6] + '.png' if os.path.exists(P['brow'].path[:-6] + '.png') else [os.path.join(P['brow'].dir, f) for f in os.listdir(P['brow'].dir) if f.endswith('.png')][0], name + '_brow.png', 512, None, brow)
    for q in ('cloth0', 'shoes'):
        d, n = cloth_tex(P[q]); tex(d, f'{name}_{q}.png', 1024 if q == 'cloth0' else 512, used(P[q].vt, P[q].ft, 1024), dye(w['shirt'], P[q]) if q == 'cloth0' and w['shirt'] else None)
        if os.path.exists(n): tex(n, f'{name}_{q}_n.png', 1024 if q == 'cloth0' else 512)
    out = {}
    for pn, ps in POSES.items():
        M = pose(J, B, ps); S = {q: skin(v, wt, M) for q, (v, *_, wt) in parts.items()}; b = skin(V, W, M)[body]
        # standing: soles on the floor; sitting: the seat at y = 0, the hip joints at z = 0
        hip = (M[mh.BONES.index('thigh_l')][1] + M[mh.BONES.index('thigh_r')][1]) / 2
        o = np.array([hip[0], S['shoes'][:, 1].min(), hip[2]]) if pn == 'stand' else np.array([hip[0], np.percentile(S['cloth0'][(abs(S['cloth0'][:, 2] - hip[2]) < .08)][:, 1], 1), hip[2]])
        for q in S: out[f'{pn}/{q}/v'] = S[q] - o
        f = S['shoes'] - o; print(name, pn, 'body', round(b[:, 1].max() - b[:, 1].min(), 4), 'top of head above the ground' if pn == 'stand' else 'top of head above the seat', round(b[:, 1].max() - o[1], 3), 'soles', round(f[:, 1].min(), 3), 'toes', round(f[:, 2].max(), 3), 'width', round(np.ptp(S['cloth0'][:, 0]), 2))
    for q, (_, f, uv, ft, _) in parts.items(): out[f'{q}/f'] = f; out[f'{q}/uv'] = uv; out[f'{q}/ft'] = ft
    print(name, 'rest height', round(np.ptp(V[body, 1]), 4), {q: len(x[1]) for q, x in parts.items()}); np.savez_compressed(OUT + name + '.npz', **out)
