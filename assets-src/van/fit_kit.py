"""Kit for the fitted van furniture. Every sheet part goes through Fit.ply (or alu, slat, foam): the same numbers build the mesh and are kept as a cut part,
so vans/cuts.json can never drift from what is seen. App coordinates: metres, Y up, front +Z, wall-backed things have their back at z = 0."""
import os, sys, json, re
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE)
for d in ('soft', 'exterior'): sys.path.insert(0, os.path.join(SRC, d))
from kit import *          # assets-src/exterior/kit.py
import cloth as C          # assets-src/soft: Z up, front -Y; kept apart, it has names of its own
import numpy as np
PLY, FR, TOP, SEAT = 'lib_plywood_birch', 'lib_paint_satin@a', 'lib_paint_matte@b', 'lib_linen@c'
BLK, STEEL, EDGE, WHITE, GLASS = 'lib_steel_black', 'lib_steel_brushed', 'ply_edge', 'lib_plastic_white', 'black_glass'
LEAN, SLANT = .176, math.atan(.176); P15, P12, P6, GAP = .015, .012, .006, .003
KICK, KICKZ, TOPT = .080, .060, .030
CUTS = os.path.join(ROOT, 'vans/cuts.json')
def zb(y): return max(0., y - 1) * LEAN          # where the wall is at height y
def box4(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def slot(cx, cy, w, h, seg=5): return rect(w, h, min(w, h) * .499, seg, cx, cy)

def png(name, px):
    """px: rows from the bottom, sRGB 0..1."""
    h, w = px.shape[:2]; f = os.path.join(CACHE, name + '.png'); im = bpy.data.images.new(name, w, h); a = np.ones((h, w, 4), np.float32); a[..., :3] = np.clip(px, 0, 1); im.pixels.foreach_set(a.reshape(-1)); im.filepath_raw = f; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im); return f
def edge_texture():
    """Eleven plies of 15 mm birch seen from the side: long grain pale and streaky, cross grain darker and speckled, thin glue lines."""
    rg = np.random.default_rng(4); W, n, k = 256, 11, 8; H = n * k; px = np.zeros((H, W, 3)); lo = np.array([.60, .43, .26]); hi = np.array([.86, .73, .53])
    for i in range(n):
        long = i % 2 == 0; base = hi if long else lo; line = np.convolve(rg.normal(0, 1, W + 24), np.ones(25) / 25, 'valid')[:W] * 5
        for j in range(k):
            s = (line * .012 + rg.normal(0, .008, W)) if long else rg.normal(0, .045, W); g = .72 if j in (0,) else 1; px[i * k + j] = (base * g)[None] + s[:, None]
    return png('van_ply_edge', px)
matdef('screen_monitor', '0b0d10', rough=.15)
matdef('black_glass', '17191b', rough=.2)

class Fit(Model):
    def __init__(s, name, category, tags, size, wall=True, tints=None, lights=None, proxy=450, top=None, anchor='floor', box=True, over=None, extra=None, seed=1):
        """size: (x, y, z) of the table; wall: back at z = 0, else the footprint is centred; box: outside size must come out of the cut parts; over: {'+y': 'tap'}: what may stand out of the table's box."""
        super().__init__(name, category, anchor=anchor, tags=['van', *tags], tints=tints, lights=lights, proxy=proxy, top=top, extra=extra, seed=seed)
        s.size, s.wall, s.isbox, s.over = size, wall, box, over or {}; s.cuts, s.hard, s.steps, s.pal, s.keeps = [], {}, [], [], []; MATDEF.pop('props', None)
        if EDGE not in MATDEF: matdef(EDGE, 'c9ac7c', rough=.62, tex=edge_texture())
    # ---- materials: a tuple (face, rim, axis) splits an extrusion; '#rrggbb' is a swatch of the model's one small colour chart
    def mesh(s, V, F, mat, **k):
        if isinstance(mat, tuple): return s._split(V, F, *mat, **k)
        if mat[0] == '#':
            if mat not in s.pal: s.pal.append(mat)
            i = s.pal.index(mat); assert i < 64; k['uv'] = [[((i % 8 + .5) / 8, (i // 8 + .5) / 8)] * len(f) for f in F]; k.pop('grain', None); k.pop('off', None); mat = 'props'
        return super().mesh(V, F, mat, **k)
    def _split(s, V, F, face, rim, axis, **k):
        a = 'xyz'.index(axis); A_ = []; B = []; UV = []; V = [Vec(v) for v in V]; lo = min(v[a] for v in V); hi = max(v[a] for v in V); ax = Vec([float(i == a) for i in range(3)]); o = s.r.random()
        for f in F:
            n = Vec((0, 0, 0))
            for i in range(1, len(f) - 1): n += (V[f[i]] - V[f[0]]).cross(V[f[i + 1]] - V[f[0]])
            if n.length > 0 and abs(n.normalized()[a]) < .3: t = ax.cross(n.normalized()); B.append(f); UV.append([(V[v].dot(t) + o, (V[v][a] - lo) / max(hi - lo, 1e-6)) for v in f])
            else: A_.append(f)
        super().mesh(V, A_, face, **k)
        if rim == EDGE: k.pop('grain', None); super().mesh(V, B, EDGE, uv=UV, **k)
        else: super().mesh(V, B, rim, **k)
        return s
    def quad(s, x0, x1, y0, y1, z, mat): return s.mesh([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], mat)
    # ---- cut parts
    def ply(s, name, axis, poly, at, t=P15, cut='ply15', face=PLY, holes=(), grain='y', edges=(), note=None, show=True, rec=True, b=.0008, rim=EDGE):
        """One sheet part. poly in the plane across `axis` (x: (z,y), y: (x,z), z: (x,y)), `at` its lower face along the axis. holes: {'c':(x,y),'r':r,'for':..} or {'poly':[..],'for':..}. grain: x or y of the outline."""
        poly = ccw(poly)
        if rec: s.record(name, axis, poly, at, t, cut, holes, grain, edges, note)
        if show: s.extrude(poly, t, (face, rim, axis), axis, at={'x': (at, 0, 0), 'y': (0, at, 0), 'z': (0, 0, at)}[axis], b=b, holes=[circle(h['r'], 18, *h['c']) if 'c' in h else h['poly'] for h in holes], grain={'x': 'zy', 'y': 'xz', 'z': 'xy'}[axis]['xy'.index(grain)] if grain else None)
        return s
    def record(s, name, axis, poly, at, t, cut, holes=(), grain=None, edges=(), note=None):
        poly = ccw(poly); x0, y0 = min(p[0] for p in poly), min(p[1] for p in poly); q = lambda v: (lambda r: int(r) if r == int(r) else r)(round(v * 1000, 1)); mm = lambda p: [q(p[0] - x0), q(p[1] - y0)]; ol = []
        for p in poly:
            m = mm(p)
            if not ol or m != ol[-1]: ol.append(m)
        while len(ol) > 1 and ol[0] == ol[-1]: ol.pop()
        hs = [dict(c=mm(h['c']), r=q(h['r']), **{'for': h['for']}) if 'c' in h else dict(poly=[mm(p) for p in ccw(h['poly'])], **{'for': h['for']}) for h in holes]
        d = dict(name=name, mat=cut, t=q(t), qty=1, outline=ol, holes=hs, grain=grain, edges=list(edges));
        if note: d['note'] = note
        s.cuts.append((d, s.stack[-1].copy(), axis, (x0, y0), at))
    def keep(s, name, poly, y0, y1):
        """Room that a bought part (sink, cooktop) needs below the worktop: the check lets no cut part into it."""
        s.record(name, 'y', poly, y0, y1 - y0, 'keep'); s.keeps.append(s.cuts.pop())
    def hw(s, name, n=1): s.hard[name] = s.hard.get(name, 0) + n
    def step(s, text): text in s.steps or s.steps.append(text)
    def alu(s, name, p, q, note=None, mat=STEEL):
        """30 x 30 aluminium profile with its grooves, centre line from p to q."""
        L = (Vec(q) - Vec(p)).length; g = []
        for a in range(4):
            c, d = cos(a * pi / 2), sin(a * pi / 2); g += [(c * x - d * y, d * x + c * y) for x, y in ((.015, -.0142), (.015, -.004), (.0095, -.004), (.0095, .004), (.015, .004), (.015, .0142))]
        with s.at(aim(p, q)): s.extrude(g, L, mat, 'y')
        with s.at(aim(p, q), R('Z', 90)): s.record(name, 'z', box4(0, -.015, L, .015), -.015, .03, 'alu30', grain=None, note=note)
    def slats(s, name, xs, z0, z1, y, w=.07, t=.018, along='z', show=True):
        for x in xs:
            p = box4(x - w / 2, z0, x + w / 2, z1) if along == 'z' else box4(z0, x - w / 2, z1, x + w / 2); s.ply(name, 'y', rpoly(p, .004, 1), y, t, 'slat', grain='y' if along == 'z' else 'x', show=show, edges=['long sides'])
    # ---- soft things
    def soft(s, parts, mat=None):
        for p in parts if isinstance(parts, list) else [parts]: s.mesh([(v[0], v[2], -v[1]) for v in p.V], [tuple(int(i) for i in f) for f in p.F], mat or p.mat, uv=[[tuple(c) for c in t] for t in p.UV], N=[[Vec((n[0], n[2], -n[1])) for n in t] for t in p.N])
        return s
    def cush(s, name, w, d, t, mat=SEAT, r=None, n=(8, 8, 2), crown=(.004, .004, .012), wob=.002, seed=0, corner=.03, seg=3, rec=True, seam=True, note=None):
        """Foam cushion lying on y = 0 of the current frame, w along x, d along z, with a piped seam round top and bottom. The foam is recorded a little smaller than the cover."""
        r = r or min(.03, t * .3); s.soft(C.pad(w, d, t, r=r, mat=mat, crown=crown, n=n, seg=seg, wob=wob, seed=seed, corner=corner))
        if seam:
            q = rect(w - r * .5, d - r * .5, corner * .8, 3)
            for y in (r * .28, t - r * .28): s.tube([(a, y, b) for a, b in q], .0021, mat, seg=4, closed=True, caps=False)
        if rec: s.record(name, 'y', box4(-w / 2, -d / 2, w / 2, d / 2), 0, t, 'foam', note=note)
    def pile(s, x, y, z, w, d, cs, t=.055):
        """Pile of folded blankets or jumpers, folds towards +Z."""
        for i, c in enumerate(cs):
            for j in (0, 1):
                with s.at(T(x + s.r.uniform(-.004, .004), y + j * t / 2, z), R('Y', s.r.uniform(-1.5, 1.5))): s.soft(C.pad(w - .005 * j, d - .004 * i, t / 2 + .002, r=t * .22, mat=c, crown=(.002, .003, .003), n=(3, 2, 1), seg=2, wob=.004, seed=i * 2 + j, corner=.02))
            y += t
    def bed(s, w, l, h, t=.12, mat='lib_cotton', duvet='lib_linen@c', back=None, pillows=(0,), pw=.62, pd=.40, pmat=('lib_cotton', 'lib_cotton'), yf=.40, flap=.26, side=.03, foot=.02, th=.034, tris=4200, seed=1, halves=1, lean=38, fold=None, res=.026, sim=None):
        """Made bed in the current frame: mattress w (x) by l (z), top at h, head at -Z. The covers are tucked in, nothing leaves w x l by more than a finger."""
        h0 = sim or h; m = C.pad(w - .022, l - .012, t, r=.032, mat=mat, crown=(.002, .002, .008), n=(8, 12, 2), seg=3, z=h0 - t, wob=.002, seed=seed, corner=.05); out = [m]; deck = C.rbox(w + .02, l + .02, .1, z=h0 - t - .1); d = []
        if duvet: d = C.duvet(w - .02, l - .02, h0, [m, deck], foot=foot, side=side, yf=yf, flap=flap, th=th, skew=.03, seed=seed, mats=(duvet, fold or duvet), tris=tris, res=res, corner=.10); d = C.fit(d, x=w / 2 + .004, y0=-l / 2 - .002, soft=.03)
        pl = []
        for i, x in enumerate(pillows): pl += C.prop(C.fill(pw, pd, .0165, seed=(seed + i) % 4, mat=pmat[i % len(pmat)], tris=900), x, l / 2 + .004, h0 + .004, lean=lean + 3 * i, rz=(-3, 4)[i % 2], roll=(1, -2)[i % 2], chop=.012, slump=.3, squash=1.2)
        if d: d = C.cull(d, [m] + d + pl)
        with s.at(T(0, h - h0, 0)):
            s.soft(out + d + pl)
            for i in range(halves): W = l / halves; s.record('Mattress' if halves == 1 else 'Mattress half', 'y', box4(-w / 2, -l / 2 + W * i, w / 2, -l / 2 + W * (i + 1)), h0 - t, t, 'foam', note='cold foam with a zipped cover' if halves == 1 else 'cold foam, two halves side by side in zipped covers')
    # ---- fronts, drawers, carcass
    def hole_at(s, kind, x0, x1, y0, y1):
        d = .046; return {'top': ((x0 + x1) / 2, y1 - d), 'bottom': ((x0 + x1) / 2, y0 + d), 'tl': (x0 + d, y1 - d), 'tr': (x1 - d, y1 - d), 'bl': (x0 + d, y0 + d), 'br': (x1 - d, y0 + d), 'l': (x0 + d, (y0 + y1) / 2), 'r': (x1 - d, (y0 + y1) / 2)}[kind]
    def front(s, name, x0, x1, y0, y1, z, hole=None, holes=(), dark=True, face=FR, note=None, show=True, rec=True, r=.0175):
        """Laminate-faced front in the cell x0..x1, y0..y1 (cell edges, the gap is taken off here), back at z. A dark sheet behind it makes gaps and finger holes read as depth."""
        g = GAP / 2; h = list(holes)
        if hole: h.append({'c': s.hole_at(hole, x0, x1, y0, y1), 'r': r, 'for': 'finger hole'})
        s.ply(name, 'z', rpoly(box4(x0 + g, y0 + g, x1 - g, y1 - g), .0025, 1), z, P15, 'hpl', face, h, 'y', ['all round'], note, show, rec, b=.001)
        if dark: s.quad(x0 + g, x1 - g, y0 + g, y1 - g, z - .0012, BLK)
    def drawer(s, x0, x1, a, b, y0, y1, z, depth, name='Drawer', hole='top'):
        """Front in the cell, box of its own behind it (cut parts only, nobody sees it): 13 mm each side for the slides, 6 mm bottom under the sides."""
        s.front(f'{name} front', x0, x1, y0, y1, z, hole); L = max(l for l in (.20, .25, .30, .35, .40, .45, .50, .55, .60, .65) if l <= depth - .008); hb = math.floor((y1 - y0 - .084) * 200) / 200; xa, xb = a + .013, b - .013; yb = y0 + .018
        for x in (xa, xb - P12): s.ply(f'{name} box side', 'x', box4(z - L, yb, z, yb + hb), x, P12, 'ply12', grain='x', edges=['top'], show=False)
        for zz in (z - L, z - P12): s.ply(f'{name} box front and back', 'z', box4(xa + P12, yb, xb - P12, yb + hb), zz, P12, 'ply12', grain='x', edges=['top'], show=False)
        s.ply(f'{name} bottom', 'y', box4(xa, z - L, xb, z), yb - P6, P6, 'ply6', grain='x', show=False); s.hw(f'Drawer slide {round(L * 1000)} mm, locking', 2); s.hw('Push latch for a finger hole, 15 mm front')
    def fridge(s, x0, x1, y0, y1, z, drawer=False, vent=.075):
        """Face of a 12 V compressor fridge: dark door, steel trim, recessed grip, vent slots below."""
        g = .004; x0 += g; x1 -= g; y0 += g; y1 -= g; w = x1 - x0; cx = (x0 + x1) / 2; s.quad(x0 - .003, x1 + .003, y0 - .003, y1 + .003, z - .002, BLK); yd = y0 + vent
        s.box(w, y1 - yd - .004, .016, GLASS, cx, (y1 + yd) / 2 + .002, z + .006, b=.004)
        for yy, h in ((yd + .004, .004), (y1 - .002, .004)): s.box(w, h, .0175, STEEL, cx, yy, z + .006, b=.001)
        s.box(w, vent - .004, .010, BLK, cx, y0 + vent / 2 - .002, z + .003, b=.002)
        for i in range(5): s.box(w - .05, .0045, .006, STEEL, cx, y0 + .014 + i * .0115, z + .0085, b=.001)
        if drawer: s.box(w * .5, .016, .0045, STEEL, cx, y1 - .032, z + .0136, b=.002)
        else: s.box(.016, min(.26, (y1 - yd) * .4), .0045, STEEL, x0 + .030, (y1 + yd) / 2 + .05, z + .0136, b=.002)
    def unit(s, W, D, H, cols, tall=False, nose=.015, sides=None, topped=True, slab=None, kick=True, zf=None, holes=(), rails=True, sholes=()):
        """Carcass with columns of cells. cols: [(width, [cell, ...])], cells from the top: (kind, height or None, ...). Kinds: drawer, door (hinge l/r), blank, fridge, dfridge, open (nothing in front). Returns the cells as (kind, a, b, y0, y1): clear inside."""
        zf = zf or (D - P15 if tall or not topped else D - P15 - nose); BD = zf - .002; U = H if (tall or not topped) else H - TOPT; bk = P6; s.BD, s.UND, s.zf = BD, U, zf; k = KICK if kick else 0
        xs = [-W / 2]
        for w, _ in cols: xs.append(xs[-1] + w)
        assert abs(xs[-1] - W / 2) < 1e-6, (s.name, xs)
        toe = [(.046, 0), (BD - KICKZ, 0), (BD - KICKZ, KICK), (BD, KICK)] if kick else [(.046, 0), (BD, 0)]
        so = sides or toe + [(BD, U)] + ([(bk + zb(U), U), (bk, 1.)] if U > 1 else [(bk, U)]) + [(bk, .05), (.046, .05)]
        for x in (-W / 2, W / 2 - P15): s.ply('Side', 'x', so, x, holes=sholes, edges=['front'], note=('toe notch 60 x 80, ' if kick else '') + 'service notch 40 x 50 at the back' + ('' if max(p[1] for p in so) <= 1 else ', back edge slanted 10 degrees above 1000 mm'))
        i0, i1 = -W / 2 + P15, W / 2 - P15; s.ply('Bottom', 'y', box4(i0, bk, i1, BD), k, edges=['front'], grain='x')
        if tall: s.ply('Top panel', 'y', box4(i0, bk + zb(U), i1, BD), U - P15, edges=['front'], grain='x')
        elif rails:
            s.ply('Top rail', 'y', box4(i0, BD - .06, i1, BD), U - P15, grain='x', edges=['front']); s.ply('Back rail', 'z', box4(i0, U - .08, i1, U), bk, grain='x')
        for x in xs[1:-1]: s.ply('Divider', 'x', [(bk, k + P15), (BD, k + P15), (BD, U - P15)] + ([(bk + zb(U - P15), U - P15), (bk, 1.)] if U > 1 else [(bk + P15, U - P15), (bk + P15, U - .08), (bk, U - .08)] if rails else [(bk, U - P15)]), x - P15 / 2, edges=['front'])
        s.step('Cut all parts, label them with their letters and round every edge that stays visible with a 2 mm bit.'); s.step('Glue and screw the bottom {Bottom}' + (' and the top panel {Top panel} ' if tall else ', the front rail {Top rail} and the upright back rail {Back rail} ' if rails else ' ') + 'between the sides {Side}' + (', then slide in and screw the dividers {Divider}.' if len(cols) > 1 else '.'))
        out = []; boards = []
        for i, (w, cells) in enumerate(cols):
            x0, x1 = xs[i], xs[i + 1]; a = x0 + (P15 if i == 0 else P15 / 2); b = x1 - (P15 if i == len(cols) - 1 else P15 / 2); lo, hi = k + (.0015 if kick else .0035), U - (.0015 if topped and not tall else 0); free = hi - lo - sum(c[1] or 0 for c in cells); sh = free / max(1, sum(c[1] is None for c in cells)); y1 = hi
            for j, c in enumerate(cells):
                y0 = y1 - (c[1] or sh); kind = c[0]
                if j + 1 < len(cells) and (kind != 'drawer' or cells[j + 1][0] != 'drawer'): boards.append((a, b, y0 - P15 / 2))
                out.append((kind, a, b, y0, y1, x0, x1, c)); y1 = y0
        for a, b, y in boards: s.ply('Fixed shelf', 'y', box4(a, bk + zb(y + P15), b, BD), y, edges=['front'], grain='x')
        if boards: s.step('Screw in the fixed shelves {Fixed shelf} through the sides.')
        if U > 1:
            s.ply('Lower back', 'z', box4(-W / 2, 0, W / 2, 1.), 0, P6, 'ply6')
            with s.at(T(0, 1, 0), R('X', math.degrees(SLANT))): s.ply('Upper back', 'z', box4(-W / 2, 0, W / 2, (U - 1) / cos(SLANT)), 0, P6, 'ply6', note='leans 10 degrees with the van wall')
            s.step('Square the carcass with the lower back {Lower back}, then fix the leaning upper back {Upper back} to the slanted edges.')
        else: s.ply('Back', 'z', box4(-W / 2, 0, W / 2, U), 0, P6, 'ply6'); s.step('Square the carcass with the back {Back}.')
        if kick: s.ply('Kick board', 'z', box4(i0, 0, i1, KICK), BD - KICKZ - P12, P12, 'ply12', BLK, grain='x', rim=BLK); s.step('Fix the kick board {Kick board} behind the toe notch.')
        dr = False
        for kind, a, b, y0, y1, x0, x1, c in out:
            if kind == 'drawer': s.drawer(x0, x1, a, b, y0, y1, zf, BD - bk - (P15 if rails and not tall else 0), *c[2:]); dr = True
            elif kind == 'door':
                s.front('Door', x0, x1, y0, y1, zf, c[2]); s.hw('Concealed hinge, 110 degrees', 2 if y1 - y0 < .9 else 3); s.hw('Push latch for a finger hole, 15 mm front')
                if y1 - y0 > .5: s.ply('Loose shelf', 'y', box4(a + .001, bk + .002 + zb((y0 + y1) / 2 + .02), b - .001, BD - .03), (y0 + y1) / 2, P12, 'ply12', grain='x', edges=['front'], show=False)
            elif kind == 'blank': s.front('Fixed front', x0, x1, y0, y1, zf, holes=[{'poly': slot((x0 + x1) / 2 + d, y1 - .07, .008, .06), 'for': 'air slot'} for d in [-.06 + .02 * q for q in range(7)]])
            elif kind in ('fridge', 'dfridge'): s.fridge(x0, x1, y0, y1, zf, kind == 'dfridge'); s.hw(c[2])
        if dr: s.step('Glue and pin the drawer boxes, mount the slides level with 13 mm of room each side, hang the boxes and screw the fronts {Drawer front} on from inside with 3 mm gaps.')
        if any(c[0] == 'door' for c in out): s.step('Hang the doors {Door} on their hinges and set the push latches behind the finger holes.')
        return out
    def worktop(s, W, D, holes=(), face=TOP, name='Worktop', upstand=0):
        """30 mm top with a ply lip in front that stands 9 mm proud, so nothing slides off on a bend."""
        U = s.UND; s.ply(name, 'y', rpoly(box4(-W / 2, 0, W / 2, D - P12), 0), U, TOPT, 'top30', face, holes, 'x', ['left', 'right'], b=.0012)
        s.ply('Front rim', 'z', rpoly([(-W / 2, U - .006, .002), (W / 2, U - .006, .002), (W / 2, U + TOPT + .009, .008), (-W / 2, U + TOPT + .009, .008)], .002, 3), D - P12, P12, 'ply12', PLY, grain='x', edges=['top', 'ends'], b=.0016); s.step('Screw the worktop {%s} on from below and glue the front rim {Front rim} to its edge, 9 mm proud.' % name)
        if upstand: s.ply('Upstand', 'z', rpoly([(-W / 2, U + TOPT, 0), (W / 2, U + TOPT, 0), (W / 2, U + TOPT + upstand, .012), (-W / 2, U + TOPT + upstand, .012)]), 0, P12, 'ply12', PLY, grain='x', edges=['top', 'ends'], b=.0012); s.step('Glue and seal the upstand {Upstand} along the wall.')
    # ---- small hard things
    def dish(s, poly, levels, mat, x=0, y=0, z=0, cap=True, ang=40):
        """Bowl or lid from one outline seen from above ((x, -z), anticlockwise) and levels (inset or its own outline, height), from the outer rim over the edge and down inside (or up a closed body: list from the bottom up)."""
        V = []; F = []; n = len(poly); P = ccw(poly)
        for q, h in levels: V += [(x + a, y + h, z - b) for a, b in (ccw(q) if isinstance(q, list) else inset(P, q) if q else P)]
        for k in range(len(levels) - 1):
            for i in range(n): j = (i + 1) % n; F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
        if cap: F.append(tuple((len(levels) - 1) * n + i for i in range(n)))
        return s.mesh(V, F, mat, ang=ang)
    def tap(s, x, z, y, h=.20, reach=.13, mat=BLK, fold=False):
        """Slim tap: base, neck, spout towards +Z, small lever."""
        s.cyl(.021, .008, mat, x, y, z, 14, b=.002); s.cyl(.011, .05, mat, x, y + .008, z, 12)
        if fold: s.tube(fillet([(x, y + .05, z), (x, y + h * .62, z), (x, y + h * .62, z + reach), (x, y + h * .52, z + reach)], .014, 4), .0075, mat, 10); s.cyl(.012, .026, mat, x, y + .055, z, 12); s.cyl(.0115, .024, mat, x - .012, y + h * .62, z, 12, axis='x')
        else: s.tube(fillet([(x, y + .05, z), (x, y + h, z), (x, y + h, z + reach), (x, y + h * .70, z + reach)], .055, 6), .0075, mat, 10)
        s.tube([(x + .010, y + .036, z), (x + .034, y + .040, z), (x + .058, y + .054, z)], .0042, mat, 8); s.hw('Slim folding tap, 12 V switch' if fold else 'Slim tap, 12 V switch')
    def cooktop(s, x, z, y, w=.48, d=.32):
        """Black glass plate, two gas burners with grates, two knobs."""
        s.box(w, .006, d, GLASS, x, y + .003, z, b=.002)
        for i, (dx, r) in enumerate(((-w * .245, .044), (w * .245, .034))):
            with s.at(T(x + dx, y + .006, z - .025)):
                s.lathe([(r + .012, 0), (r + .010, .003), (r, .004), (r, .012), (r * .82, .014), (r * .8, .019), (0, .020)], BLK, 20)
                for a in range(4):
                    with s.at(R('Y', 45 + 90 * a)): s.tube(fillet([(.098, 0, 0), (.098, .026, 0), (.022, .026, 0)], .008, 2), .0032, BLK, 6)
                s.tube([(.098 * cos(q * pi / 8), .003, .098 * sin(q * pi / 8)) for q in range(16)], .0032, BLK, 5, closed=True)
            s.cyl(.015, .018, STEEL, x + (-.045, .045)[i], y + .006, z + d / 2 - .035, 14, b=.002)
        s.keep('cooktop body', rect(.45, .29, .02, 2, x, z), y - .065, y - TOPT); s.hw('Two-burner gas cooktop with glass plate, 480 x 320 mm'); s.hw('Gas locker connection with shut-off valve')
    # ---- output
    def letters(s):
        """Equal parts become one entry; letters follow the building order."""
        out = []; seen = {}
        for d, *_ in s.cuts:
            k = json.dumps({a: b for a, b in d.items() if a != 'qty'}, sort_keys=True)
            if k in seen: seen[k]['qty'] += 1
            else: seen[k] = e = dict(d); out.append(e)
        L = lambda i: (L(i // 26 - 1) if i > 25 else '') + chr(65 + i % 26); parts = [dict(id=L(i), **d) for i, d in enumerate(out)]
        def sub(m):
            ids = [p['id'] for p in parts if p['name'] == m[1]]; assert ids, f'{s.name}: step names no part {m[1]}'; return '(' + ', '.join(ids) + ')'
        return dict(size=[round(v * 1000) for v in (s.size[0], s.size[2], s.size[1])], parts=parts, hardware=[dict(name=n, qty=q) for n, q in s.hard.items()], steps=[re.sub(r'\{([^}]+)\}', sub, t) for t in s.steps])
    def save(s):
        if s.pal:
            a = np.zeros((64, 64, 3))
            for i, h in enumerate(s.pal): a[i // 8 * 8:i // 8 * 8 + 8, i % 8 * 8:i % 8 * 8 + 8] = [int(h[j:j + 2], 16) / 255 for j in (1, 3, 5)]
            matdef('props', 'b0a89a', rough=.6, tex=png(s.name + '_props', a))
        if 'tints' in s.meta: used = {p[1][-1] for p in s.parts if '@' in p[1]}; s.meta['tints'] = {k: v for k, v in s.meta['tints'].items() if k in used}
        super().save(); DONE.append(s)
DONE = []
PROUD = ('Front rim', 'Upstand', 'Lid', 'Sink lid half')   # parts meant to stand above the table's height

# ---- checks ------------------------------------------------------------------------------------------------------------------
def frame(e, inv=False):
    """Matrix from a part's own millimetres (outline x, y, thickness) to the model's metres."""
    d, M, axis, (x0, y0), at = e; k = .001; L = {'z': ((k, 0, 0, x0), (0, k, 0, y0), (0, 0, k, at)), 'x': ((0, 0, k, at), (0, k, 0, y0), (k, 0, 0, x0)), 'y': ((k, 0, 0, x0), (0, 0, k, at), (0, k, 0, y0))}[axis]
    m = np.array([*L, (0, 0, 0, 1)]); m = np.array(M) @ m; return np.linalg.inv(m) if inv else m
def corners(e): d = e[0]; P = np.array([(*p, z, 1) for p in d['outline'] for z in (0, d['t'])]); return (P @ frame(e).T)[:, :3]
def inside(P, poly):
    q = np.array(poly, float); r = np.zeros(len(P), bool)
    for a, b in zip(q, np.roll(q, -1, 0)):
        c = (a[1] > P[:, 1]) != (b[1] > P[:, 1])
        with np.errstate(divide='ignore', invalid='ignore'): r ^= c & (P[:, 0] < (b[0] - a[0]) * (P[:, 1] - a[1]) / (b[1] - a[1]) + a[0])
    return r
def isin(P, d, m=1.):
    """Points (mm, in the part's frame) that lie in its material, at least m below its faces."""
    r = (P[:, 2] > m) & (P[:, 2] < d['t'] - m) & inside(P[:, :2], d['outline'])
    for h in d['holes']: r &= ~(inside(P[:, :2], h['poly']) if 'poly' in h else np.hypot(P[:, 0] - h['c'][0], P[:, 1] - h['c'][1]) < h['r'])
    return r
def check(s):
    """Sizes of mesh and cut parts against the table, sheet limits, and that no two parts want the same place."""
    bad = []; W, H, D = s.size; want = dict(zip(('-x', '+x', '-y', '+y', '-z', '+z'), (-W / 2, W / 2, 0, H, 0 if s.wall else -D / 2, D if s.wall else D / 2)))
    def cmp(lo, hi, tol, what, over):
        got = dict(zip(want, (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])))
        for k in want:
            o = got[k] - want[k]; out = o if k[0] == '+' else -o
            if abs(o) > tol and not (k in over and (out > 0 or k == '-y')): bad.append(f'{what} {k} is {got[k]:.3f}, table {want[k]:.3f}')
        return got
    a, b = s.bounds(); got = cmp(a, b, .0101, 'mesh', s.over)
    if s.isbox and s.cuts: P = np.vstack([corners(e) for e in s.cuts]); Y = max(corners(e)[:, 1].max() for e in s.cuts if e[0]['name'] not in PROUD); hi = P.max(0); cmp(P.min(0), (hi[0], Y, hi[2]), .0031, 'parts', {})
    for e in s.cuts:
        x, y = np.ptp(np.array(e[0]['outline'], float), 0)
        if e[0]['mat'] not in ('alu30', 'cloth') and (max(x, y) > 2440 or min(x, y) > 1220): bad.append(f"{e[0]['name']} {x:.0f} x {y:.0f} is larger than a sheet")
        if min(x, y) < 20 and e[0]['mat'] != 'alu30': bad.append(f"{e[0]['name']} {x:.0f} x {y:.0f} is too narrow")
    B = [(c.min(0), c.max(0)) for c in map(corners, s.cuts)]; hit = set()
    for i, e in enumerate(s.cuts):
        d = e[0]; o = np.array(d['outline'], float); lo, hi = o.min(0), o.max(0); n = [max(3, int((hi[k] - lo[k]) / 9)) for k in (0, 1)]; g = np.stack(np.meshgrid(np.linspace(lo[0] + 1.6, hi[0] - 1.6, n[0]), np.linspace(lo[1] + 1.6, hi[1] - 1.6, n[1]), np.linspace(1.6, d['t'] - 1.6, 4)), -1).reshape(-1, 3); g = g[isin(g, d)]; Q = np.c_[g, np.ones(len(g))] @ frame(e).T
        for j, f in enumerate(s.cuts):
            if i == j or np.any(np.minimum(B[i][1], B[j][1]) - np.maximum(B[i][0], B[j][0]) < .0016): continue
            k = isin((Q @ frame(f, True).T)[:, :3], f[0], 1.6).sum()
            if k > 2: hit.add(tuple(sorted((d['name'], f[0]['name']))))
    for e in s.keeps:
        d = e[0]; o = np.array(d['outline'], float); g = np.stack(np.meshgrid(np.linspace(1, o[:, 0].max() - 1, 40), np.linspace(1, o[:, 1].max() - 1, 40), np.linspace(1.6, d['t'] - 1.6, 12)), -1).reshape(-1, 3); g = g[isin(g, d)]; Q = np.c_[g, np.ones(len(g))] @ frame(e).T
        for f in s.cuts:
            if isin((Q @ frame(f, True).T)[:, :3], f[0], .5).any(): hit.add((d['name'], f[0]['name']))
    bad += [f'{x} runs into {y}' for x, y in sorted(hit)]; return bad, got
def finish():
    """Merge the cut lists of what was built into vans/cuts.json and print what is wrong."""
    try: J = json.load(open(CUTS))
    except FileNotFoundError: J = {}
    n = 0
    for s in DONE:
        if s.cuts: J[s.name] = s.letters(); n += 1
        elif s.name in J: del J[s.name]
        bad, got = check(s); over = ', '.join(f'{k} {got[k]:.3f} ({w})' for k, w in s.over.items())
        print(f"check of what was BUILT {s.name}: {'ok' if not bad else 'Error: ' + '; '.join(bad)}{'  stands out: ' + over if over else ''}  [{len(s.cuts)} parts, {len(J[s.name]['parts']) if s.cuts else 0} kinds, {len(set(p[1] for p in s.parts))} mats]")
    t = json.dumps(J, sort_keys=True, separators=(',', ':')); t = re.sub(r'("v_[a-z0-9_]+":\{)', r'\n\1', t); t = t.replace('{"edges"', '\n  {"edges"').replace('"size":', '\n "size":').replace('"steps":', '\n "steps":').replace('"hardware":', '\n "hardware":'); tmp = CUTS + '.tmp'; open(tmp, 'w').write(t + '\n'); json.loads(t); os.replace(tmp, CUTS); print(f'cuts of what was BUILT: {n} models written, {len(J)} in the file')
