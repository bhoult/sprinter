"""The dog who shows the scale: a black Labrador Retriever of 110 lb (49.9 kg), standing and lying.
Breed standard: 22 1/2 to 24 1/2 in at the withers for a male, half an inch either way allowed, elbows at half that height, a body a little longer than high. A dog of 110 lb is far above the standard's 65 to 80 lb, so
this one stands 25 in (0.635 m) and is broad: `fat` widens trunk and thighs until the volume of the body is that of 49.9 kg (a dog floats just so: 1.0 kg per litre). The shape is a smooth union of ellipsoids and round cones."""
import math, numpy as np
from kit import *
import openvdb
KG = 49.9; HIGH = 25 * .0254; LONG = .91; HEAD = (0, .77, .40); BIG = 1.14; A = lambda v: np.array(v, np.float32)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def ell(P, c, r, tilt=0):
    q = P - A(c); r = A(r)
    if tilt: t = rad(tilt); q = np.stack([q[..., 0], q[..., 1] * cos(t) + q[..., 2] * sin(t), -q[..., 1] * sin(t) + q[..., 2] * cos(t)], -1)
    a = np.linalg.norm(q / r, axis=-1); b = np.linalg.norm(q / (r * r), axis=-1); return a * (a - 1) / np.maximum(b, 1e-6)
def cone(P, a, ra, b, rb): a, b = A(a), A(b); d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)
def tri(P, a, b, c, r):
    a, b, c = A(a), A(b), A(c); n = np.cross(b - a, c - a); n = n / np.linalg.norm(n); q = P - ((P - a) @ n)[..., None] * n; inside = np.ones(P.shape[:-1], bool)
    for u, v in ((a, b), (b, c), (c, a)): inside &= ((q - u) @ np.cross(n, v - u)) >= 0
    e = np.minimum(np.minimum(cone(P, a, 0, b, 0), cone(P, b, 0, c, 0)), cone(P, c, 0, a, 0)); return np.where(inside, abs((P - a) @ n), e) - r
# legs: joints of the left side (x, y, z), per pose; the trunk moves down by `drop`
POSE = dict(
  stand=dict(drop=0., neck=0., shoulder=(.092, .455, .262), elbow=(.108, .330, .150), wrist=(.098, .125, .178), knuckle=(.100, .050, .200), paw=(.102, .028, .222), hip=(.078, .490, -.285), knee=(.108, .325, -.180), hock=(.094, .175, -.355), heel=(.094, .050, -.340), foot=(.096, .026, -.313),
    tail=[(0, .575, -.375, .040), (0, .545, -.470, .036), (0, .455, -.560, .028), (0, .345, -.610, .020), (0, .270, -.622, .011)]),
  down=dict(drop=.285, neck=.0, shoulder=(.105, .170, .262), elbow=(.142, .058, .125), wrist=(.128, .036, .365), knuckle=(.126, .034, .420), paw=(.125, .028, .450), hip=(.098, .200, -.270), knee=(.158, .165, -.085), hock=(.146, .046, -.340), heel=(.156, .036, -.220), foot=(.158, .027, -.170),
    tail=[(0, .270, -.375, .040), (.03, .170, -.465, .034), (.10, .060, -.540, .026), (.20, .026, -.565, .019), (.29, .018, -.530, .011)]))
def body(P, X, p, fat):
    """P: points with x folded to the left side, X: the true points (tail)."""
    d = p['drop']; f = fat; T_ = lambda y: y - d; g = P.copy(); D = lambda *a: ell(g, (a[0], T_(a[1]), a[2]), (a[3] * f, a[4] * (1 + (f - 1) * .55), a[5]), *a[6:]); s = D(0, .470, .105, .143, .163, .235)                    # ribcage
    for a, k in (((0, .455, .262, .108, .122, .098), .05), ((0, .553, .150, .078, .078, .170, 4), .06), ((0, .505, -.130, .128, .122, .215), .06), ((0, .425, -.080, .120, .112, .215), .06), ((0, .520, -.275, .118, .104, .125), .06), ((0, .562, -.080, .062, .060, .270), .06), ((.080, .500, .200, .050, .125, .080, -18), .05), ((.066, .455, -.285, .068, .135, .108, 10), .05)): s = smin(s, D(*a), k)
    s = smin(s, cone(g, (0, .545 - d, .225), .092, (0, .700 - d, .345), .082), .05); s = smin(s, cone(g, (0, .475 - d, .285), .078, (0, .650 - d, .368), .066), .04)                                                      # neck
    # head
    H = (g + A([0, d + .042, .030]) - A(HEAD)) / BIG + A(HEAD); s = smin(s, ell(H, (0, .795, .432), (.078, .068, .088), 6), .035); s = smin(s, ell(H, (.040, .762, .452), (.038, .044, .056)), .025); s = smin(s, ell(H, (.030, .826, .487), (.028, .020, .030)), .022)
    m = cone(H * A([.86, 1, 1]), (0, .772, .505), .046, (0, .766, .600), .035); m = smin(m, ell(H, (.022, .752, .575), (.022, .030, .050)), .016); m = smin(m, cone(H, (0, .738, .480), .036, (0, .730, .580), .022), .010); s = smin(s, m, .028)
    s = smin(s, tri(H, (.062, .838, .468), (.074, .822, .384), (.092, .728, .448), .0095), .012); s = np.maximum(s, -(np.linalg.norm(H - A([.0375, .8035, .5185]), axis=-1) - .0112)) if False else s
    # legs
    J = {k: A(v) for k, v in p.items() if k not in ('drop', 'neck', 'tail')}; s = smin(s, cone(g, J['shoulder'], .064, J['elbow'], .047), .045); s = smin(s, cone(g, J['elbow'], .046, J['wrist'], .029), .03); s = smin(s, cone(g, J['wrist'], .029, J['knuckle'], .026), .02)
    s = smin(s, cone(g, J['hip'], .078, J['knee'], .052), .05); s = smin(s, cone(g, J['knee'], .050, J['hock'], .027), .035); s = smin(s, cone(g, J['hock'], .028, J['heel'], .024), .018)
    for c, w in ((J['paw'], 1.0), (J['foot'], .9)):
        q = ell(g, c, (.037 * w, .029 * w, .044 * w))
        for i in range(4): q = smin(q, ell(g, c + A([(-.0255 + .017 * i) * w, -.005, (.036 if i in (1, 2) else .026) * w]), (.0105 * w, .017 * w, .023 * w)), .006)
        s = smin(s, q, .02)
    t = p['tail']
    for a, b in zip(t, t[1:]): s = smin(s, cone(X, a[:3], a[3], b[:3], b[3]), .022)
    return np.maximum(s, -P[..., 1])                                                                                                                                                                              # soles flat on the floor
def shape(pose, fat, h=.0045):
    """Mesh of the zero surface. Worked out on a coarse grid first, then finely only near the surface."""
    m = 4; H = h * m; lo, hi = A([-.36, -.03, -.70]), A([.36, .93, .70]); n = np.ceil((hi - lo) / H).astype(int); f = lambda Q: body(np.stack([abs(Q[..., 0]), Q[..., 1], Q[..., 2]], -1), Q, POSE[pose], fat)
    axis = lambda c, st: [(lo[i] + st * np.arange(c[i])).astype(np.float32) for i in range(3)]; C = f(np.stack(np.meshgrid(*axis(n, H), indexing='ij'), -1)); N = n * m; near = abs(C) < H * 2.2
    big = lambda a: a.repeat(m, 0).repeat(m, 1).repeat(m, 2); s = np.roll(big(np.where(C < 0, -3 * h, 3 * h)), (0, 0, 0), (0, 1, 2)).astype(np.float32); at = np.argwhere(big(near)); s[tuple(at.T)] = f((at * h + lo).astype(np.float32))
    g = openvdb.FloatGrid(1.0); g.copyFromArray(np.clip(s, -3 * h, 3 * h)); v, q = g.convertToQuads(0.0); return (v.astype(float) * h + lo) * [1, 1, LONG], q[:, ::-1]
def volume(v, q): t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; return float(np.einsum('ij,ij->i', a, np.cross(b, c)).sum() / 6)
def fur(n=512):
    """Short hair: a tile of fine strokes, all nearly one way, as a normal map."""
    r = np.random.default_rng(5); h = np.zeros((n, n), np.float32); yy, xx = np.mgrid[-3:4, -26:27]
    for _ in range(9000): a = r.normal(0, .22); u, w = xx * cos(a) + yy * sin(a), -xx * sin(a) + yy * cos(a); s = np.clip(1 - abs(w) / 1.3, 0, 1) * np.clip(1 - abs(u) / 24, 0, 1); i, j = r.integers(n, size=2); np.maximum.at(h, ((yy + i) % n, (xx + j) % n), (s * r.uniform(.4, 1)).astype(np.float32))
    gx, gy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0); N = np.dstack([-gx * .8, -gy * .8, np.ones_like(h)]); N /= np.linalg.norm(N, axis=-1, keepdims=True); a = np.ones((n, n, 4), np.float32); a[..., :3] = N * .5 + .5
    im = bpy.data.images.new('fur', n, n); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(a.ravel()); f = os.path.join(CACHE, 'people', 'fur_n.png'); os.makedirs(os.path.dirname(f), exist_ok=True); im.filepath_raw = f; im.file_format = 'PNG'; im.save(); return f
def withers(v): return v[(abs(v[:, 2] - .15) < .03) & (abs(v[:, 0]) < .03)][:, 1].max()
def thin(v, q, n):
    me = bpy.data.meshes.new('dog'); me.from_pydata(v.tolist(), [], q.tolist()); o = bpy.data.objects.new('dog', me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / (2 * len(q)); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); return np.array([x.co for x in e.vertices]), [tuple(p.vertices) for p in e.polygons]
def lab():
    lo, hi = .7, 1.5                                                                                                                                                                                                 # how broad, so that the volume at 25 in is right
    for _ in range(8): f = (lo + hi) / 2; v, q = shape('stand', f, .012); k = HIGH / withers(v); lo, hi = (f, hi) if abs(volume(v, q)) * k ** 3 * 1000 < KG else (lo, f)
    s = Model('p_lab', 'people', noproxy=True); matdef('dog_coat', '0e0e0f', .72, normal=fur()); matdef('dog_nose', '0b0b0c', .30); matdef('dog_eye', '2a1409', .06)
    for pose in ('stand', 'down'):
        v, q = shape(pose, f); q = q if volume(v, q) > 0 else q[:, ::-1]; k = HIGH / withers(v) if pose == 'stand' else k; v = v * k; d = POSE[pose]['drop']
        w = v[:, 1] > .35 - d; c = v[(abs(v[:, 2] - .1) < .02) & w][:, 0]; print(f'lab {pose}: breadth {f:.3f}, scale {k:.3f}, volume {volume(v, q) * 1000:.1f} litres, withers {withers(v):.3f} m = {withers(v) / .0254:.1f} in, head top {v[:, 1].max():.2f}, size {np.ptp(v, axis=0).round(2)}, chest width {np.ptp(c):.2f}')
        np.savez_compressed(os.path.join(CACHE, 'people', f'p_lab_{pose}.npz'), v=v, f=np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]))   # for outline.py
        s.hinge(pose, 0, 0, 0); V, F = thin(v, q, 24000); s.mesh(V.tolist(), F, 'dog_coat', ang=180); n, m, *g, U = s.parts[-1]; s.parts[-1] = (n, m, *g, [[(u / .16, w / .16) for u, w in r] for r in U])
        for x in (-1, 1):                                                                                                                                                                                             # eyes where a line from inside the skull comes out, a third of the ball showing
            a = A([x * .030 * BIG, .728 - d + (.034 - .008) * BIG, (.37 + .06 * BIG) * LONG]) * k; u = A([x * .42, .06, .90]); u = u / np.linalg.norm(u); t = (v - a) @ u; near = np.linalg.norm(v - a - t[:, None] * u, axis=1) < .005; e = a + u * (t[near & (t > 0)].min() - .0065); s.lathe([(.0115 * sin(i * pi / 8), -.0115 * cos(i * pi / 8)) for i in range(9)], 'dog_eye', 14, at=tuple(e))
        m = v[(abs(v[:, 0]) < .006) & (abs(v[:, 1] - (.728 - d + .006 * BIG) * k) < .006)]; z = m[:, 2].max()
        with s.at(T(0, (.728 - d + .012 * BIG) * k, z - .006), S(1, .78, .72)): s.lathe([(.0175 * sin(i * pi / 8), -.0175 * cos(i * pi / 8)) for i in range(9)], 'dog_nose', 18)
    return s
