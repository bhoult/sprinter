"""The outer surface of a van as one smooth shape. The maker's side view, front view and plan (vans/shape.json) are kept; between them the surface is rounded as sheet metal is: the front view bends
back towards the corners as the plan does, edges are blended, and pressed lines, wheel arch flares and roof beads are laid on in millimetres. The mesh is fine where the surface bends and coarse where it is flat,
and every point carries the true direction of the surface, so that reflections run without a break.   x: across, y: height over the load floor, z: 0 at the front bumper, backwards negative."""
import math, numpy as np, bpy, bmesh
CELL = .004
def _sd(P, u, v):
    """Signed distance (inside negative) of the grid u x v to a closed outline."""
    P = np.asarray(P, float); Q = np.roll(P, -1, 0); D = Q - P; U, V = np.meshgrid(u, v, indexing='ij'); best = np.full(U.shape, 1e9); ins = np.zeros(U.shape, bool)
    for (ax, ay), (bx, by), (dx, dy) in zip(P, Q, D):
        t = np.clip(((U - ax) * dx + (V - ay) * dy) / max(dx * dx + dy * dy, 1e-12), 0, 1); best = np.minimum(best, (U - ax - t * dx) ** 2 + (V - ay - t * dy) ** 2)
        if ay != by: c = (ay > V) != (by > V); ins ^= c & (U < (bx - ax) * (V - ay) / (by - ay) + ax)
    d = np.sqrt(best); return np.where(ins, -d, d)
def _blur(g, n):
    for _ in range(n):
        for ax in (0, 1): p = np.pad(g, [(1, 1) if a == ax else (0, 0) for a in (0, 1)], 'edge'); g = (p.take(range(0, g.shape[ax]), ax) + 2 * g + p.take(range(2, g.shape[ax] + 2), ax)) / 4
    return g
class Grid:
    def __init__(s, P, soft=6, pad=.25):
        P = np.asarray(P, float); lo, hi = P.min(0) - pad, P.max(0) + pad; s.lo = lo; u, v = (np.arange(lo[k], hi[k], CELL) for k in (0, 1)); s.g = _blur(_sd(P, u, v), soft)
    def __call__(s, u, v):
        a = np.clip((u - s.lo[0]) / CELL, 0, s.g.shape[0] - 1.001); b = np.clip((v - s.lo[1]) / CELL, 0, s.g.shape[1] - 1.001); i, j = a.astype(int), b.astype(int); f, h = a - i, b - j; g = s.g
        return (g[i, j] * (1 - f) + g[i + 1, j] * f) * (1 - h) + (g[i, j + 1] * (1 - f) + g[i + 1, j + 1] * f) * h
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def smax(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.maximum(a, b) + h * h * k / 4
def rbox(u, v, a0, b0, a1, b1, r):
    qx, qy = np.abs(u - (a0 + a1) / 2) - (a1 - a0) / 2 + r, np.abs(v - (b0 + b1) / 2) - (b1 - b0) / 2 + r; return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
class Skin:
    """side: closed outline (z, y); front: closed outline (x, y); plan: half outline [(half width, distance behind the bumper)] of front and tail."""
    def __init__(s, side, front, nose, tail, L, detail=None):
        top = max(p[1] for p in side); A = [(z, y + (.12 * float(step(2.55, 2.95, np.float64(-z)) * (1 - step(L - .75, L - .50, np.float64(-z)))) if y > top - .2 else 0)) for z, y in side]   # over the middle the front view alone says how the roof is arched
        s.A, s.B, s.L = Grid(A), Grid(front), L; s.detail = detail; s.half = max(p[0] for p in front); X = np.linspace(0, s.half + .1, 220)
        f = lambda pts, lim: np.interp(np.minimum(X, lim), [p[0] for p in pts], [p[1] for p in pts]); ker = np.exp(-np.linspace(-2, 2, 21) ** 2); ker /= ker.sum()
        sm = lambda q: np.convolve(np.concatenate([q[10:0:-1], q, np.full(10, q[-1])]), ker, 'valid'); s.X = X; s.cf = sm(f(nose, s.half * .955)); s.cr = sm(f(tail, s.half * .985))
    def base(s, p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; cf, cr = np.interp(x, s.X, s.cf), np.interp(x, s.X, s.cr); w = step(-2.6, -2.0, z); high = 1 - .35 * step(.6, 1.5, y); k = .035 + .085 * step(-2.3, -1.5, z) * step(.40, .75, y)
        a = s.A(z + cf * w * high - cr * (1 - step(-s.L + .5, -s.L + .8, z)), y); return smax(a, s.B(p[:, 0], y), k)
    def full(s, p): return s.base(p) + (s.detail(p[:, 0], p[:, 1], p[:, 2]) if s.detail else 0.)
    def grad(s, p, f=None, e=.004):
        f = f or s.full; g = np.empty_like(p)
        for k in range(3): d = np.zeros(3); d[k] = e; g[:, k] = (f(p + d) - f(p - d)) / (2 * e)
        return g
    def normal(s, p, f=None): g = s.grad(p, f); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
    def settle(s, p, f, n=4):
        for _ in range(n): g = s.grad(p, f); d = f(p)[:, None]; p = p - np.clip(d / np.maximum((g * g).sum(1, keepdims=True), .05), -.05, .05) * g
        return p
    def mesh(s, rough, f, turn=3.5, least=.009, rounds=7, off=.0011):
        """rough: a closed object near the surface. Gives points and triangles."""
        o = rough.copy(); o.data = rough.data.copy(); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .06; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
        me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); T = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3)
        for _ in range(3):   # even out the steps of the voxels while moving onto the surface
            E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); S = np.zeros_like(V); c = np.zeros(len(V)); np.add.at(S, E[:, 0], V[E[:, 1]]); np.add.at(c, E[:, 0], 1); V = s.settle(V * .4 + .6 * S / c[:, None], f, 3)
        lim = math.cos(math.radians(turn))
        for _ in range(rounds):
            E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); E, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.reshape(3, -1).T; a, b = V[E[:, 0]], V[E[:, 1]]; l = np.linalg.norm(b - a, axis=1); N = s.normal(V, f); big = l > least; bad = np.zeros(len(E), bool); ix = np.where(big)[0]
            prev = N[E[ix, 0]]; na, nb = N[E[ix, 0]], N[E[ix, 1]]; hit = np.zeros(len(ix), bool)
            for t in (.2, .4, .6, .8, 1.): q = a[ix] + (b[ix] - a[ix]) * t; n = N[E[ix, 1]] if t == 1. else s.normal(q, f); mid = na * (1 - t) + nb * t; mid /= np.maximum(np.linalg.norm(mid, axis=1, keepdims=True), 1e-9); hit |= ((n * prev).sum(1) < lim) & ((n * mid).sum(1) < math.cos(math.radians(turn * .5))) | (np.abs(f(q)) > off); prev = n
            bad[ix] = hit
            if not bad.any(): break
            new = np.full(len(E), -1); new[bad] = len(V) + np.arange(bad.sum()); V = np.concatenate([V, s.settle((a[bad] + b[bad]) / 2, f, 3)]); M = new[inv]; k = (M >= 0).sum(1); out = [T[k == 0]]
            for r in range(3):
                i0, i1, i2 = r, (r + 1) % 3, (r + 2) % 3; q = (k == 1) & (M[:, i0] >= 0); t, m_ = T[q], M[q]; out += [np.stack([t[:, i0], m_[:, i0], t[:, i2]], 1), np.stack([m_[:, i0], t[:, i1], t[:, i2]], 1)]
                q = (k == 2) & (M[:, i2] < 0); t, m_ = T[q], M[q]; out += [np.stack([m_[:, i0], t[:, i1], m_[:, i1]], 1), np.stack([t[:, i0], m_[:, i0], m_[:, i1]], 1), np.stack([t[:, i0], m_[:, i1], t[:, i2]], 1)]
            q = k == 3; t, m_ = T[q], M[q]; out += [np.stack([t[:, 0], m_[:, 0], m_[:, 2]], 1), np.stack([m_[:, 0], t[:, 1], m_[:, 1]], 1), np.stack([m_[:, 2], m_[:, 1], t[:, 2]], 1), m_]; T = np.concatenate(out)
        return V, T
def obj(V, T, name='skin'): me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(int(i) for i in t) for t in T]); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
