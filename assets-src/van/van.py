"""The skins of the Sprinter vans, one model for each build because every build has other windows, and the inside of the cab, one for each generation and roof.
Outlines were measured from the maker's own drawings (docs/VANS.md); every size comes from vans/bodies.json. No star, no badge, no lettering.
   build.sh van.py van_<design id>...   van_cab_<generation>_<s|h|x>...      Nose towards +Z, the van's left towards +X, origin on the ground at mid-length (cab: at the front bumper, height of the load floor)."""
import sys, os, math; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '../exterior')]
from kit import *
import car2; from car2 import crv, crv_open, mirror, prism, both, minus, soft, gaps, band, shrink, headlamp, wiper
matdef('car_head', 'b9b8b3', .85); matdef('car_card', '45474a', .75); matdef('car_lining', 'c9b28a', .6)
D = json.load(open(os.path.join(ROOT, 'vans/bodies.json'))); BODY = {b['id']: b for b in D['bodies']}; DECK, LID = .030, .035
# --- outlines
SH = json.load(open(os.path.join(ROOT, 'vans/shape.json'))); fix = lambda t: {int(k) if k.isdigit() else k: [tuple(p) for p in v] for k, v in t.items()}; NOSE, TOP, PLAN, WINDOW = (fix(SH[k]) for k in ('nose', 'top', 'plan', 'window')); SIDE = {k: [tuple(p) for p in v] for k, v in SH['side'].items()}   # vans/shape.json tells what the numbers are
def outline(g, r, L, d=0.):
    """The closed side view (z from the front bumper backwards is negative)."""
    tail = [(L - .60, TOP[f'{g}{r}'][-1][1]), (L - .32, TOP[f'{g}{r}'][-1][1] - .012), (L - .215, TOP[f'{g}{r}'][-1][1] - .065), (L - .185, TOP[f'{g}{r}'][-1][1] - .17), (L - .145, 1.20), (L - .118, .60), (L - .110, .045, 0), (L - .015, .025), (L, -.040), (L, -.13), (L - .03, -.21, 0), (L - .60, -.26, 0), (L - .9, -.36, 0)]
    if g == 1: tail = [(a + .075 if 0 < L - a < .3 and b > .14 else a, b) for a, b, *c in tail[:6]] + tail[6:]; tail[6] = (L - .045, .045, 0)
    p = crv(NOSE[g] + TOP[f'{g}{r}'] + tail, 4); p = [(-a, b) for a, b in p]; return shrink(p, d) if d else ccw(p)
def halfs(g, r): k = '1' if g == 1 else '3'; pts = SIDE[k] + SIDE['1' + r if g == 1 else r]; w = 1.0 if g != 2 else .9975 / 1.010; return [(x * w, y, *c) if len(c) else (x * w, y) for x, y, *c in pts]
from skin import Skin, obj as skinobj, step, rbox; import numpy as np
SKINS = {}
def detail(g, r, L, zf, zr, ay, RA, press, drop):
    """What is pressed into the metal, in metres; positive goes inwards."""
    y1 = {3: .245, 2: .36, 1: .40}[g]; ye = {3: .33, 2: .30, 1: .24}[g]
    def h(x, y, z):
        ax = np.abs(x); side = step(.72, .86, ax) * step(-.55, -1.0, z) * step(-L + .10, -L + .30, z); d = step(.80, .90, ax) * .006; yc = y1 + (ye - y1) * step(-2.2, -1.1, z)
        t = yc - y; d += side * .0085 * step(-.016, .020, t) * (1 - step(.06, .30, t))                                           # the line along the doors, sharp above and running out below
        t = y - {3: .690, 2: .715, 1: .640}[g]; d += side * .0060 * step(-.016, .022, t) * (1 - step(.10, .60, t)) * (1 - step(-1.35, -.95, z))   # shoulder under the windows
        for a0, b0, a1, b1 in press: d += side * .0085 * (1 - step(-.020, .004, rbox(z, y, a0, b0, a1, b1, .07)))
        for c in (zf, zr): q = np.hypot(z - c, y - ay); d -= step(.70, .84, ax) * (.007 if g > 1 else .006) * (1 - step(RA + .030, RA + .085, q))    # wheel arches
        up = step(.52, .62, y) * (1 - step(-1.02, -.90, -z)) if g > 1 else step(.28, .38, y) * (1 - step(-.90, -.78, -z)); xc = .47 + .22 * step(.10, .95, -z); d += up * .012 * step(0, .055, ax - xc) * (1 - step(.10, .34, ax - xc)); d += up * .006 * (1 - step(.10, .30, ax)) * step(.2, .4, -z)   # bonnet
        top = step(TOP[f'{g}{r}'][-1][1] - .14, TOP[f'{g}{r}'][-1][1] - .06, y) * (1 - step(.56, .66, ax)); u = (-z - 2.62) / .40; d += top * step(2.60, 2.66, -z) * (1 - step(L - .62, L - .56, -z)) * .0060 * (1 - step(.16, .30, np.abs(u - np.floor(u) - .5)))   # beads across the roof
        return d
    return h
def solidbody(g, r, L, d=0., spec=None, rough=False):
    """The closed body, d inside its skin; with `spec` (a key and what detail() needs) the full surface with everything pressed into it."""
    key = (g, r, round(L, 4), 'rough' if rough else spec[0] if spec else None)
    if key not in SKINS:
        first = _rough(g, r, L); w = PLAN[g][-1][0]; tail = [(0, 0), (.5, .003), (w - .13, .012), (w - .07, .045), (w - .03, .12), (w - .012, .24), (w, .5)]
        sk = Skin(outline(g, r, L), mirror(crv_open(halfs(g, r), 10)), crv_open(PLAN[g], 8), tail, L, detail(g, r, L, *spec[1:]) if spec else None); f = sk.full if spec else sk.base
        V, T_ = sk.mesh(first, f, *((5., .012, 7, .0014) if spec else (14., .05, 4, .005) if rough else (6., .025, 5, .0016))); SKINS[key] = (sk, V, T_, sk.normal(V, f))
    sk, V, T_, N = SKINS[key]; return skinobj(V - N * d, T_)
def _rough(g, r, L):
    f = mirror(crv_open(halfs(g, r))); pl = PLAN[g]; w = pl[-1][0]; pl = pl + [(w, L - .9), (w - .004, L - .45), (w - .020, L - .20), (w - .06, L - .06), (w - .12, L - .015), (.5, L + .004), (0, L + .006)]; t = mirror(crv_open([(x, -z) for x, z in pl], 3))
    return both(prism(outline(g, r, L), 'x', -1.3, 1.3), prism(f, 'z', -9, 1), prism(t, 'y', -.6, 2.6))
rr = lambda a0, y0, a1, y1, r=.05, n=5: rpoly(ccw([(a0, y0), (a1, y0), (a1, y1), (a0, y1)]), r, n)
def tyre(m, x, y, z, r, w, s, steel=False):
    """A van's wheel: high tyre on a 16 inch rim. s: side it faces."""
    R0 = r * .555
    with m.at(T(x, y, z), R('Z', -90 * s)):
        h = w / 2; tr = []
        for i, t in enumerate([-.70, -.64, -.28, -.21, .21, .28, .64, .70]): tr += [(r if i % 2 == 0 else r - .011, t * h), (r - .011 if i % 2 == 0 else r, t * h + .0005)]
        m.lathe([(R0 - .012, -h * .80), (R0 + .02, -h * .92), (r * .80, -h * 1.02), (r * .93, -h * .95), (r - .008, -h * .80)] + tr + [(r - .008, h * .80), (r * .955, h * .91), (r * .93, h * .955), (r * .915, h * .945), (r * .80, h * 1.02), (r * .70, h * 1.0), (r * .69, h * .97), (R0 + .02, h * .93), (R0 - .012, h * .82)], 'car_tyre', 32, ang=34)
        if steel: m.lathe([(R0 - .012, h * .84), (R0 + .010, h * .90), (R0 - .004, h * .74), (R0 - .030, h * .30), (R0 * .80, h * .10), (R0 * .66, h * .02), (R0 * .60, h * .20), (R0 * .40, h * .26), (.052, h * .28), (.050, h * .50), (0, h * .52)], 'car_rim', 32, ang=40)
        else:
            m.lathe([(R0 - .012, h * .84), (R0 + .008, h * .90), (R0 + .010, h * .84), (R0 - .004, h * .74), (R0 - .022, h * .60), (R0 - .030, -h * .8)], 'car_rim', 32, ang=40); m.lathe([(.165, -.02), (.165, -.002), (.09, -.002), (0, .0)], 'car_disc', 30, ang=30); m.lathe([(R0 - .031, -h * .5), (0, -h * .5)], 'car_dark', 24); m.lathe([(.085, h * .30), (.080, h * .62), (.050, h * .70), (.032, h * .78), (0, h * .79)], 'car_rim', 20, ang=35)
            for i in range(6):
                with m.at(R('Y', 60 * i + 9)): hw0, hw1, ri, ro, y0, y1, t = .034, .030, .060, R0 - .016, h * .60, h * .72, .030; V = [(-hw0, y0, ri), (hw0, y0, ri), (hw1, y1, ro), (-hw1, y1, ro), (-hw0 * 1.4, y0 - t, ri), (hw0 * 1.4, y0 - t, ri), (hw1 * 1.6, y1 - t, ro), (-hw1 * 1.6, y1 - t, ro), (0, y0 + .006, ri), (0, y1 + .005, ro)]; m.mesh([Vec(v) for v in V], [(0, 8, 9, 3), (8, 1, 2, 9), (1, 5, 6, 2), (4, 0, 3, 7), (5, 4, 7, 6)], 'car_rim', ang=30)
        for i in range(6): a = rad(60 * i + 30); m.cyl(.010, .014, 'car_chrome', .062 * cos(a), h * (.30 if steel else .70), .062 * sin(a), seg=6, b=.002)
def moved(o, *M):
    me = o.data.copy(); k = Matrix();
    for x in M: k = k @ x
    me.transform(k); r = bpy.data.objects.new('m', me); bpy.context.scene.collection.objects.link(r); return r

def corner_normals(o, sk, f, ang=32, tol=.0016):
    """Points, faces and normals of an object: where it still lies on the skin the skin's own direction, elsewhere smooth up to an angle."""
    me = o.data; me.shade_smooth(); me.set_sharp_from_angle(angle=rad(ang)); n = len(me.vertices); V = np.empty(n * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); nl = len(me.loops); C = np.empty(nl * 3); me.corner_normals.foreach_get('vector', C); C = C.reshape(-1, 3); I = np.empty(nl, int); me.loops.foreach_get('vertex_index', I)
    np_ = len(me.polygons); S = np.empty(np_, int); K = np.empty(np_, int); me.polygons.foreach_get('loop_start', S); me.polygons.foreach_get('loop_total', K); FN = np.empty(np_ * 3); me.polygons.foreach_get('normal', FN); FN = np.repeat(FN.reshape(-1, 3), K, axis=0)
    if sk is not None and n: on = np.abs(f(V)) < tol; N = sk.normal(V, f); use = on[I] & ((N[I] * FN).sum(1) > cos(rad(48))); C[use] = N[I][use]
    I = I.tolist(); C = C.tolist(); return V.tolist(), [tuple(I[a:a + k]) for a, k in zip(S.tolist(), K.tolist())], [[Vec(c) for c in C[a:a + k]] for a, k in zip(S.tolist(), K.tolist())]
FD = {3: [(-1.24, .70), (-1.33, .56), (-1.36, .20), (-1.42, -.10), (-1.50, -.285), (-2.36, -.285), (-2.375, .3), (-2.355, 1.05), (-2.335, 1.505), (-1.93, 1.50), (-1.76, 1.44), (-1.62, 1.29), (-1.24, .70)],
      1: [(-1.10, .66), (-1.19, .50), (-1.24, .10), (-1.30, -.12), (-1.38, -.285), (-2.22, -.285), (-2.245, .3), (-2.225, 1.0), (-2.20, 1.44), (-1.80, 1.425), (-1.64, 1.37), (-1.48, 1.18), (-1.10, .66)]}; FD[2] = FD[3]
HX = {3: -1.36, 2: -1.36, 1: -1.24}   # where the cab doors hang
def van(design):
    d = json.load(open(os.path.join(ROOT, f'designs/{design}.json'))); v = d['van']; b = BODY[v['body']]; g = b['gen']; r = {'standard': 's', 'high': 'h', 'super high': 'x'}[b['roof']]; mm = lambda k: b[k] / 1000; L = mm('length'); drop = .07 if b['drive'] == 'front' else 0.; Y = mm('floor') + drop; F = -drop + DECK   # F: finished floor over the datum
    P = 'car_paint@a'; X = lambda wx: wx - L / 2; ZF, ZR = -mm('front'), -mm('front') - mm('wheelbase'); rad_, tw = b['tyre'][1] / 2000, b['tyre'][0] / 1000; ay = -.315 if g > 1 else -.335; RA = .455 if g > 1 else .425; wide = b['width'] / 2000; tx = [b['track'][0] / 2000, b['track'][1] / 2000]; wy = rad_ - .012; dual = b.get('dual', False)
    sw, sh = b['slider'][0] / 1000, b['slider'][1] / 1000; z1 = -(b['start'] / 1000 + .09); z0 = z1 - sw; door = rr(z0, -.02 - drop, z1, sh - drop - .01, .07); rw, rh = b['rear'][0] / 2000, b['rear'][1] / 1000; back = rr(-rw, .052, rw, rh - drop - .01, .07); head = TOP[f'{g}{r}'][-1][1]
    wheels = [[round(q, 4) for q in (s * (x + o), wy, z + L / 2)] + [s, rad_, tw] for s in (-1, 1) for z, x, fr in ((ZF, tx[0], 1), (ZR, tx[1], 0)) for o in ((.145, -.125) if dual and not fr else (0,))]
    doors = {'hinge_slider': dict(kind='slide', move=[.072, 0, round(sw + .015, 4)], rest=1), 'hinge_door_l': dict(kind='turn', deg=-62, rest=0), 'hinge_door_r': dict(kind='turn', deg=62, rest=0)}
    doors.update(hinge_rear_l=dict(kind='turn', deg=-104, rest=int(bool(v.get('rear_open')))), hinge_rear_r=dict(kind='turn', deg=104, rest=int(bool(v.get('rear_open')))))
    m = Model(f'van_{design}', 'van', 'floor', ['vehicle', 'outdoor'], noproxy=True, extra=dict(note=f"{b['id']}: {b['length']} x {b['width']} x {b['height']} mm", wheels=wheels, doors=doors, wheel_style='steel' if dual or g == 1 else 'trail' if b['drive'] == 'all' else 'road'))
    # pressed panels in the sides, where the maker has them; windows sit in them
    a_, e_ = z0 - .14, L + z0; spans = [(z1 - .10, z0 + .12)] + ([(a_, a_ - (e_ - .55) / 2 + .06), (a_ - (e_ - .55) / 2 - .06, -L + .41)] if e_ > 2.6 else [(a_, -L + .41)]); py = {'s': 1.43, 'h': 1.50, 'x': 1.50}[r] - (.05 if g == 1 else 0)
    spec = (design, ZF, ZR, ay, RA, [(e, .78, a, py) for a, e in spans], drop); body = lambda q=0.: solidbody(g, r, L, q, spec); smooth = lambda q: solidbody(g, r, L, q); whole = body(); sk = SKINS[(g, r, round(L, 4), design)][0]; fs = SKINS.get((g, r, round(L, 4), None)) or (smooth(0), SKINS[(g, r, round(L, 4), None)])[1]
    U = T(0, Y, L / 2)
    def lay(o, mat, *M, on=None, ang=32, tol=.0016):
        """An object cut from the body: its outside keeps the smooth direction of the skin. on: the depth under the smooth skin at which it lies, if it does not lie on the pressed one."""
        if not len(o.data.polygons): return
        V, F_, N = corner_normals(o, sk, sk.full if on is None else (lambda p: sk.base(p) + on), ang, tol); K = U
        for q in M: K = K @ q
        m.stack.append(K); m.mesh(V, F_, mat, N=N); m.stack.pop()
    front = lambda x, y, dz=0.: _onto(sk, x, y, 'z') + dz; flank = lambda z, y: _onto(sk, z, y, 'x')
    wells = [prism([(z + RA * cos(rad(a)), ay + RA * sin(rad(a))) for a in range(0, 360, 5)], 'x', *sorted((s * .50, s * 1.3))) for s in (-1, 1) for z in (ZF, ZR)]
    cavity = both(solidbody(g, r, L, .024, rough=True), prism([(.2, -.05 - drop), (-L, -.05 - drop), (-L, 2.4), (.2, 2.4)], 'x', -1.3, 1.3), prism([(-.86, -.6), (-L - .1, -.6), (-L - .1, 2.6), (-.86, 2.6)], 'x', -1.4, 1.4))
    glass = [(s, [X(w['span'][0]), F + w['y'][0], X(w['span'][1]), F + w['y'][1]]) for w in v.get('windows', []) for s in [-1 if w['side'] == 'south' else 1]]; cuts = [prism(rr(min(q[0], q[2]) - .026, q[1] - .026, max(q[0], q[2]) + .026, q[3] + .026, .080), 'x', *sorted((s * .3, s * 1.3))) for s, q in glass]
    dg = [z0 + .13, .80, z1 - .11, min(1.43, sh - .16)]; rg = [[-rw + .13, F + .78, -.09, F + min(1.42, rh - DECK - .16)], [.09, F + .78, rw - .13, F + min(1.42, rh - DECK - .16)]]
    pwo = crv([(-a, y, *c) for a, y, *c in WINDOW[g]], 5); pw = [prism(inset(ccw(pwo), -.016), 'x', *sorted((s * .3, s * 1.3))) for s in (-1, 1)]; wsb, wst = {3: (.90, 1.500), 2: (.93, 1.515), 1: (.83, 1.460)}[g]; ws = mirror(crv_open([(0, wsb - .02), (.60, wsb - .012), (.80, wsb + .035), (.795, wsb + .12), (.735, wst - .10), (.68, wst - .02), (.50, wst + .012), (0, wst + .022)], 6)); wz = (-1.80, -.72)
    # front: lamps, grille
    if g == 3: grille = mirror([(0, -.04), (.50, -.04), (.565, .02), (.630, .31), (.60, .385), (0, .40)]); lamp = [(.60, .275), (.70, .262), (1.05, .33), (1.05, .555), (.93, .545), (.645, .43)]; lz = -.62
    elif g == 2: grille = mirror([(0, .10), (.47, .10), (.53, .16), (.585, .36), (.56, .42), (0, .435)]); lamp = [(.585, .13), (.66, .095), (1.05, .20), (1.05, .60), (.96, .585), (.70, .43), (.61, .36)]; lz = -.80
    else: grille = mirror([(0, -.08), (.42, -.08), (.47, -.03), (.52, .18), (.49, .235), (0, .25)]); lamp = [(.535, .02), (.62, -.005), (1.0, .06), (1.0, .345), (.90, .335), (.64, .25), (.555, .20)]; lz = -.60
    beside = {3: [(.3, -.2), (-.40, -.2), (-.42, .30), (-.62, .54), (-.62, .7), (.3, .7)], 2: [(.3, -.2), (-.40, -.2), (-.43, .16), (-.60, .36), (-.80, .57), (-.80, .7), (.3, .7)], 1: [(.3, -.3), (-.35, -.3), (-.37, .05), (-.50, .33), (-.50, .5), (.3, .5)]}[g]
    lpoly = lambda s, q=0.: rpoly(shrink(ccw([(s * x, y) for x, y in lamp]), q) if q else ccw([(s * x, y) for x, y in lamp]), .025, 4); gpoly = lambda q=0.: rpoly(shrink(grille, q) if q else ccw(grille), .025, 4)
    def lampshape(q=0.): k = prism(rpoly(shrink(ccw(beside), q) if q else ccw(beside), .02, 2), 'x', -1.3, 1.3); return [both(prism(lpoly(s, q), 'z', lz, .3), k) for s in (-1, 1)]
    lp = lampshape(); gr = prism(gpoly(), 'z', -.30, .3); low = {3: [(0, -.275), (.47, -.275), (.53, -.235), (.50, -.165), (0, -.165)], 2: [(0, -.16), (.50, -.16), (.56, -.10), (.53, .035), (0, .045)], 1: [(0, -.27), (.40, -.27), (.44, -.24), (.42, -.18), (0, -.175)]}[g]; intake = prism(rpoly(ccw(mirror(low)), .015, 3), 'z', -.4, .3)
    fog = {3: [(.62, -.255), (.86, -.225), (.875, -.13), (.66, -.12)], 2: [(.62, -.15), (.84, -.13), (.85, .0), (.64, .02)], 1: [(.58, -.25), (.78, -.24), (.78, -.165), (.60, -.155)]}[g]; fogs = [prism(rpoly(ccw([(s * x, y) for x, y in fog]), .02, 3), 'z', -.5, .3) for s in (-1, 1)]
    ty0, ty1 = {3: (.10, .72), 2: (.10, .74), 1: (.04, .50)}[g]; tl = [prism(rpoly(ccw([(s * .885, ty0), (s * 1.1, ty0), (s * 1.1, ty1), (s * .900, ty1 - .02)]), .02, 3), 'z', -L - .1, -L + (.31 if g > 1 else .20)) for s in (-1, 1)]
    slab = lambda a, b_, *cs, f=body: both(minus(f(a), f(b_)), *cs)   # a layer of the skin between two depths
    dprism = prism(door, 'x', -1.4, -.45); bprism = prism(back, 'z', -L - .3, -L + .30); fdp = [prism(FD[g][:-1], 'x', *sorted((s * .62, s * 1.3))) for s in (-1, 1)]; rear = True   # the rear doors are always leaves of their own
    lo, hi = -.065, .115; dark = prism(ccw([(.2, -.6), (-.70, -.6), (-.70, lo), (-L + .46, lo), (-L + .46, -.6), (-L - .2, -.6), (-L - .2, .046), (-L + .10, .046), (-L + .34, hi), (-.72, hi), (-.60, .13 if g == 3 else .03), (-.2, .10 if g == 3 else .02), (.2, .10 if g == 3 else .02)]), 'x', -1.4, 1.4)
    shell = minus(whole, cavity, *wells, dprism, *([bprism] if rear else []), *cuts, *pw, prism(inset(ccw(ws), -.014), 'z', *wz), gr, *lp, *tl, intake, *fogs)
    if not rear and v.get('rear_glass'): shell = minus(shell, *[prism(rr(q[0] - .026, q[1] - .026, q[2] + .026, q[3] + .026, .085), 'z', -L - .3, -L + .35) for q in rg])
    hood = [(-.93, .62), (-.80, .600), (-.40, .585), (0, .580), (.40, .585), (.80, .600), (.93, .62)] if g > 1 else [(-.90, .40), (-.75, .335), (-.40, .30), (0, .295), (.40, .30), (.75, .335), (.90, .40)]; shell = gaps(shell, [hood], 'z', -.55 if g > 1 else -.45, .3, (1,), w=.006)
    seam = [(.05, .10 if g == 3 else .02), (-.2, .10 if g == 3 else .02), (-.60, .13 if g == 3 else .03), (-.72, hi)]; shell = gaps(shell, [seam], a=.60, b=1.3, w=.004)
    shell = gaps(shell, [[(z1 - .06, -.42), (z1 - .06, -.02 - drop)], [(-L + .46, -.42), (-L + .46, .13)]], a=.80, b=1.3, w=.004)
    if not rear: shell = gaps(shell, [back + [back[0]], [(0, -.05 - drop), (0, rh - drop)]], 'z', -L - .2, -L + .22, (1,), w=.007)
    fz = z0 - .30 if e_ > 2.0 else z0 - .22; flap = rr(fz - .09, .30, fz + .09, .48, .03) if g > 1 else rr(-2.42, .28, -2.27, .43, .03); shell = gaps(shell, [flap + [flap[0]]], a=.8, b=1.3, sides=(1,), w=.0045)
    # cab doors: cut out and hung on their front edge
    grow = lambda q: prism(shrink(FD[g][:-1], -q), 'x', -1.3, 1.3); inner_ = prism([(.62, -.6), (1.3, -.6), (1.3, 2.4), (.62, 2.4)], 'z', -9, 1), prism([(-.62, -.6), (-1.3, -.6), (-1.3, 2.4), (-.62, 2.4)], 'z', -9, 1)
    leaves = [both(minus(shell, *[]), prism(shrink(FD[g][:-1], .0022), 'x', *sorted((s * .62, s * 1.3)))) for s in (1, -1)]; shell = minus(shell, *[prism(shrink(FD[g][:-1], -.0022), 'x', *sorted((s * .62, s * 1.3))) for s in (-1, 1)])
    lay(both(shell, dark), 'car_trim'); lay(minus(shell, dark), P); lay(slab(.030, .034, *[fdp[1]], f=smooth), 'car_dark') if False else None
    film = minus(smooth(.004), smooth(.0085)); frit = minus(smooth(-.0012), smooth(.0045)); big = lambda p, k=.012: inset(ccw(p), -k)
    def pane(q, ax, a, e, mat='glass_tint', rnd=.055, M=(), M0=None):
        m_ = prism(rr(q[0] - .030, q[1] - .030, q[2] + .030, q[3] + .030, rnd + .03), ax, a, e); i_ = prism(rr(q[0] + .014, q[1] + .014, q[2] - .014, q[3] - .014, rnd - .014), ax, a, e); lay(minus(both(frit, m_), i_), 'car_gloss', *M, on=-.0012); lay(both(film, prism(rr(q[0] - .01, q[1] - .01, q[2] + .01, q[3] + .01, rnd), ax, a, e)), mat, *M, on=.004)
        rim = minus(prism(rr(q[0] - .036, q[1] - .036, q[2] + .036, q[3] + .036, rnd + .036), ax, a, e), m_); lay(slab(-.003, .012, rim, f=smooth), 'car_rubber', *M, on=-.003)
    for s, q in glass: pane([min(q[0], q[2]), q[1], max(q[0], q[2]), q[3]], 'x', *sorted((s * .3, s * 1.3)))
    lay(both(film, prism(big(ws), 'z', *wz)), 'glass_car', on=.004); lay(minus(both(frit, prism(big(ws, .018), 'z', *wz)), prism(shrink(ws, .034), 'z', *wz)), 'car_gloss', on=-.0012); lay(slab(-.004, .010, prism(big(ws, .030), 'z', *wz), f=smooth) if False else minus(slab(-.004, .012, prism(big(ws, .028), 'z', *wz), f=smooth), prism(big(ws, .017), 'z', *wz)), 'car_rubber', on=-.004)
    if not rear and v.get('rear_glass'): [pane(q, 'z', -L - .3, -L + .35) for q in rg]
    # --- the cab doors
    for s, lf in ((1, leaves[0]), (-1, leaves[1])):
        m.hinge('hinge_door_l' if s > 0 else 'hinge_door_r', s * (wide - .05), Y, HX[g] + L / 2); lay(both(lf, dark), 'car_trim'); lay(minus(lf, dark), P); side_ = sorted((s * .3, s * 1.3))
        lay(both(film, prism(big(pwo), 'x', *side_)), 'glass_car', on=.004); lay(minus(slab(-.002, .012, prism(big(pwo, .020), 'x', *side_), f=smooth), prism(big(pwo, -.004), 'x', *side_)), 'car_rubber', on=-.002)
        hz_ = {3: -2.20, 2: -2.20, 1: -2.06}[g]; _handle(m, U, s, flank, hz_, .50 if g > 1 else .47, P if g == 3 else 'car_trim'); _strip(lay, slab, s, -2.35 if g > 1 else -2.21, max(ZF - RA - .055, -1.47 if g > 1 else -1.36), lo, hi)
        mz = {3: -1.41, 2: -1.44, 1: -1.27}[g]; my = {3: .80, 2: .83, 1: .76}[g]; mw = b['mirrors'] / 2000; _mirror(m, U, s, mw, my, mz, wide)
        m.stack.append(U @ T(s * (wide - .105), 0, 0)); m.box(.07, .80, .018, 'car_dark', 0, .22, HX[g] - .02 if g > 1 else HX[g] - .02, b=.004); m.stack.pop(); m.endhinge()
    # --- the sliding door, pushed back beside the body
    m.hinge('hinge_slider', 0, 0, 0); off = T(-.072, 0, -sw - .015); leaf = both(minus(whole, smooth(.040)), prism(shrink(door, .005), 'x', -1.4, -.45)); inn = both(minus(smooth(.038), smooth(.050)), prism(shrink(door, .035), 'x', -1.4, -.45))
    if v.get('door_glass'): leaf = minus(leaf, prism(rr(dg[0] - .026, dg[1] - .026, dg[2] + .026, dg[3] + .026, .085), 'x', -1.4, -.3)); inn = minus(inn, prism(rr(dg[0] - .02, dg[1] - .02, dg[2] + .02, dg[3] + .02, .07), 'x', -1.4, -.3)); pane(dg, 'x', -1.4, -.3, rnd=.06, M=(off,))
    lay(minus(leaf, dark), P, off); lay(both(leaf, dark), 'car_trim', off); lay(inn, 'car_card', off); _handle(m, U @ off, -1, flank, z1 - .19, .50 if g > 1 else .47, P if g == 3 else 'car_trim'); _strip(lay, slab, -1, z0 + .02, z1 - .02, lo, hi, off)
    lay(minus(slab(.004, .040, prism(shrink(door, .003), 'x', -1.4, -.45), f=smooth), prism(shrink(door, .016), 'x', -1.4, -.45)), 'car_rubber', off, on=.004) if False else None; m.endhinge()
    # its rail, and the rubber round the opening
    ry = .73 if g > 1 else .60; za, zb = z0 - .04, -L + .42; n = 14; zz = [za + (zb - za) * i / n for i in range(n + 1)]; m.stack.append(U); m.tube([Vec((-flank(z, ry) + .006, ry, z)) for z in zz], 1, 'car_dark', prof=rpoly(rect(.030, .034), .004, 1), up=(1, 0, 0), ang=50); [m.tube([Vec((-flank(z, ry) - .001, ry + q, z)) for z in zz], 1, P, prof=rpoly(rect(.010, .008), .002, 1), up=(1, 0, 0), ang=50) for q in (-.022, .022)]; m.stack.pop()
    lay(minus(slab(.012, .040, prism(shrink(door, -.002), 'x', -1.4, -.45), f=smooth), prism(shrink(door, .012), 'x', -1.4, -.45)), 'car_rubber', on=.012)
    # --- rear doors, held open a little past a right angle
    if rear:
        rd = both(minus(whole, smooth(.045)), minus(prism(shrink(back, .004), 'z', -L - .3, -L + .30)))
        lay(minus(slab(.012, .045, prism(shrink(back, -.002), 'z', -L - .3, -L + .30), f=smooth), prism(shrink(back, .012), 'z', -L - .35, -L + .35)), 'car_rubber', on=.012)
        for s in (-1, 1):
            half = prism([(s * .003, -.6), (s * 1.2, -.6), (s * 1.2, 2.4), (s * .003, 2.4)], 'z', -L - .4, -L + .4); lf = both(rd, half); hx, hz = s * (rw + .02), -L + .115; M = (); q = rg[1] if s > 0 else rg[0]; m.hinge('hinge_rear_l' if s > 0 else 'hinge_rear_r', hx, Y, hz + L / 2)
            if v.get('rear_glass'): lf = minus(lf, prism(rr(q[0] - .026, q[1] - .026, q[2] + .026, q[3] + .026, .085), 'z', -L - .4, -L + .4)); pane(q, 'z', -L - .3, -L + .3, rnd=.06, M=M)
            lay(minus(lf, dark), P, *M); lay(both(lf, dark), 'car_trim', *M); card = both(minus(smooth(.043), smooth(.058)), prism(rr(*sorted((s * .05, s * (rw - .06)))[:1], .03 - drop, sorted((s * .05, s * (rw - .06)))[1], .70, .05), 'z', -L - .3, -L + .3)); lay(card, 'car_card', *M)
            if s > 0: lay(both(minus(smooth(.014), smooth(.044)), prism([(-.022, .02 - drop), (.022, .02 - drop), (.022, rh - drop - .03), (-.022, rh - drop - .03)], 'z', -L - .3, -L + .3)), 'car_rubber', on=.014)
            m.stack += [U]; _rear_fittings(m, sk, s, g, rw, L, drop, rh); m.stack.pop(); m.endhinge()
    else: m.stack.append(U); [_rear_fittings(m, sk, s, g, rw, L, drop, rh) for s in (-1, 1)]; m.stack.pop()
    # --- lamps
    for s, l, k in zip((-1, 1), lp, lampshape(.006)):
        lay(slab(.0005, .0045, l), 'glass_lamp', on=None, tol=.006); lay(minus(slab(.006, .125, l, f=smooth), both(smooth(.004), minus(k, prism([(x, y) for x, y in ((-2, -1), (2, -1), (2, 2), (-2, 2))], 'z', -9, lz - .5)), minus(whole, smooth(.105)))), 'car_gloss')
        ring = lambda a, b_: minus(prism(lpoly(s, a), 'z', lz, .3), prism(lpoly(s, b_), 'z', lz - .1, .4)); under = prism([(-1.2, -.5), (1.2, -.5), (1.2, {3: .40, 2: .30, 1: .12}[g]), (-1.2, {3: .40, 2: .30, 1: .12}[g])], 'z', -2, 1); lay(slab(.022, .040, ring(.022, .034), under, f=smooth), 'car_light', on=.022); lay(slab(.040, .050, ring(.010, .060), f=smooth), 'car_chrome' if g < 3 else 'car_dark', on=.040)
        m.stack.append(U); units = {3: [(.775, .388, .050, 1), (.905, .425, .043, 0)], 2: [(.735, .245, .066, 1), (.865, .335, .074, 0)], 1: [(.700, .120, .074, 1), (.850, .190, .060, 0)]}[g]
        for x, y, q, lens in units:
            with m.at(T(s * x, y, front(x, y) - .058), R('Y', s * 12), R('X', 90)):
                m.lathe([(q * 1.12, .012), (q * 1.10, .018), (q * 1.02, .014), (q * .90, -.012), (q * .62, -.040), (q * .30, -.052), (0, -.054)], 'car_chrome', 28, ang=50)
                if lens: m.lathe([(q * .74, -.010), (q * .72, .004), (q * .56, .020), (q * .30, .031), (0, .035)], 'glass_lamp', 24, ang=80); m.lathe([(q * .86, .0), (q * .84, .008), (q * .74, .004), (q * .73, -.02)], 'car_steel', 28, ang=40)
                else: m.lathe([(q * .20, -.05), (q * .19, .0), (0, .006)], 'car_light', 12, ang=60)
        ax_, ay_ = {3: (.70, .345), 2: (.70, .37), 1: (.90, .27)}[g]; m.stack.append(m.stack[-1] @ T(s * ax_, ay_, front(ax_, ay_) - .034) @ R('Y', s * 14)); m.box(.085, .020, .006, 'car_amber', 0, 0, 0, b=.002); m.stack.pop(); m.stack.pop()
    # --- grille: a back wall, a net of thin bars, broad blades with a bright edge, a frame; all bent like the front itself
    pr = lambda poly, a=-.30, e=.3: prism(poly, 'z', a, e); lay(slab(.070, .080, gr, f=smooth), 'car_dark'); ga = min(p[1] for p in grille); gb = max(p[1] for p in grille); inner = pr(gpoly(.014)); n = {3: 3, 2: 3, 1: 4}[g]
    bars = [pr([(-.7, ga + q * .024), (.7, ga + q * .024), (.7, ga + q * .024 + .005), (-.7, ga + q * .024 + .005)]) for q in range(int((gb - ga) / .024) + 1)]; [lay(slab(.040, .058, q, inner, f=smooth), 'car_trim') for q in bars]
    with m.at(U): [m.beam((x, ga + .02, front(x, (ga + gb) / 2) - .052), (x, gb - .02, front(x, (ga + gb) / 2) - .052), .005, .012, 'car_trim', b=.001) for x in [-.56 + .04 * i for i in range(29)] if abs(x) < .50]
    for i in range(n):
        y = ga + (gb - ga) * (i + .5) / n; t = (gb - ga) / n * .24; lay(slab(.004, .046, pr([(-.7, y - t), (.7, y - t), (.7, y + t), (-.7, y + t)]), inner, f=smooth), 'car_gloss', on=.004); lay(slab(-.0005, .014, pr([(-.7, y - t - .001), (.7, y - t - .001), (.7, y - t + .009), (-.7, y - t + .009)]), inner, f=smooth), 'car_chrome', on=-.0005)
    lay(minus(slab(-.005, .050, gr, f=smooth), inner), 'car_gloss', on=-.005)
    lay(slab(.075, .085, intake, f=smooth), 'car_dark'); [lay(slab(.018, .050, pr([(-.7, y), (.7, y), (.7, y + .012), (-.7, y + .012)]), intake, f=smooth), 'car_trim', on=.018) for y in [low[0][1] + .012 + .030 * i for i in range(int((max(p[1] for p in low) - low[0][1]) / .030))]]
    for s, l in zip((-1, 1), fogs):
        lay(slab(.030, .040, l, f=smooth), 'car_trim', on=.030); fx, fy = s * sum(p[0] for p in fog) / 4, sum(p[1] for p in fog) / 4
        with m.at(U, T(fx, fy, front(abs(fx), fy) - .030), R('Y', s * 28), R('X', 90)): m.lathe([(.052, -.01), (.052, .012), (.044, .015), (.040, .004)], 'car_dark', 24, ang=40); m.lathe([(.040, .0), (.030, -.022), (0, -.030)], 'car_chrome', 20, ang=50); m.lathe([(.043, .008), (.030, .013), (0, .015)], 'glass_lamp', 20, ang=60)
    m.stack.append(U); py_ = -.105 if g > 1 else -.135; m.box(.52, .125, .012, 'car_trim', 0, py_, front(.2, py_) + .002, b=.004); m.box(.305, .152, .003, 'car_plate', 0, py_, front(.1, py_) + .011, b=.001)
    for x in (.30, .62): [m.lathe([(.011, 0), (.010, .003), (0, .0035)], 'car_dark', 12, at=(0, 0, 0)) if False else m.stack.append(m.stack[-1] @ T(s * x, .03 if g > 1 else -.05, front(x, .03 if g > 1 else -.05)) @ R('X', 90)) or m.lathe([(.012, -.004), (.012, .002), (.009, .003), (0, .003)], 'car_dark', 14) or m.stack.pop() for s in (-1, 1)] if g > 1 else None
    # wipers, the plastic under the windscreen, washers
    for x0, x1, xr in ((-.48, -.16, .62), (.30, .62, .62)):
        a_w = (x0 + .30, wsb - .012, -wsx(g, wsb) - .0); wz_ = lambda x, y: front(abs(x), y) + .012; m.beam((x0 + .30, wsb + .004, wz_(x0 + .30, wsb + .010)), (x0 + .06, wsb + .040, wz_(x0 + .06, wsb + .04) + .012), .016, .014, 'car_dark', b=.004); pts = [Vec((x0 - .28 + .64 * i / 8, wsb + .030 + .022 * i / 8, wz_(x0 - .28 + .64 * i / 8, wsb + .030 + .022 * i / 8) - .004)) for i in range(9)]; m.tube(pts, 1, 'car_rubber', prof=rpoly(rect(.010, .016), .002, 1), up=(0, 1, 1), ang=50)
    cy = {3: .868, 2: .893, 1: .80}[g]; cz = [front(x, cy - .012) for x in (0, .3, .6, .74)]; m.tube([Vec((x, cy - .004, front(abs(x), cy - .012) + .004)) for x in [-.74 + 1.48 * i / 16 for i in range(17)]], 1, 'car_trim', prof=rpoly(rect(.075, .012), .004, 1), up=(0, 1, 0), ang=50)
    m.stack.pop()
    # --- tail lamps in three colours, reflectors, the high brake lamp
    parts = {3: [(0, .16, 'car_light'), (.16, .30, 'car_amber'), (.30, 1, 'car_tail')], 2: [(0, .18, 'car_tail'), (.18, .34, 'car_light'), (.34, .52, 'car_amber'), (.52, 1, 'car_tail')], 1: [(0, .22, 'car_light'), (.22, .45, 'car_amber'), (.45, 1, 'car_tail')]}[g]
    for t, s in zip(tl, (-1, 1)):
        bed = both(minus(whole, smooth(.040)), t); lay(both(bed, smooth(.010)), 'car_dark')
        for a, e, mat in parts: ya, ye_ = ty0 + (ty1 - ty0) * a + .0015, ty0 + (ty1 - ty0) * e - .0015; lay(slab(-.004, .012, t, prism([(-1.2, ya), (1.2, ya), (1.2, ye_), (-1.2, ye_)], 'z', -L - .2, -L + .5), f=smooth), mat, on=-.004); [lay(slab(-.0052, -.0035, t, prism([(-1.2, y), (1.2, y), (1.2, y + .0022), (-1.2, y + .0022)], 'z', -L - .2, -L + .5), f=smooth), 'car_dark') for y in [ya + .035 * (i + 1) for i in range(int((ye_ - ya) / .035 - .3))]] if mat == 'car_tail' else None
    m.stack.append(U); hy = head - (.10 if r == 's' else .13); m.box(.42, .025, .03, 'car_tail', 0, hy, _onto(sk, 0, hy, 'back') + .008, b=.006); [m.box(.09, .040, .008, 'car_tail', s * .72, -.02, _onto(sk, .72, -.02, 'back') - .001, b=.003) for s in (-1, 1)]
    if g > 1 and not rear: pass
    m.stack.pop()
    # --- strips along the sides, between the doors and wheels
    for s in (-1, 1):
        ends = [(ZR + RA + .055, z0 - .02 if s < 0 else (-2.39 if g > 1 else -2.24))]
        for a, e in ends:
            if e - a > .12: _strip(lay, slab, s, a, e, lo, hi)
        if (z1 + .02) < (-2.39 if g > 1 else -2.24) and s < 0: _strip(lay, slab, s, z1 + .01, -2.39 if g > 1 else -2.24, lo, hi)
        if ZR - RA - .055 > -L + .50: _strip(lay, slab, s, -L + .47, ZR - RA - .055, lo, hi)
        m.stack.append(U); [m.box(.006, .024, .062, 'car_amber', s * (flank(z, .025) + .010), .025, z, b=.002) for z in (-L * .62,)]; m.stack.pop()
    _under(m, U, g, b, L, ZF, ZR, ay, RA, Y, wide, tx, wy, rad_, dual, drop, flank, lay, slab)
    by = defaultdict(int); [by.__setitem__(p[1], by[p[1]] + sum(len(f) - 2 for f in p[3])) for p in m.parts]; print('TRIS', m.name, sum(by.values()), dict(by)); return m
def _onto(sk, a, y, way):
    """Where the skin is: 'z' how far back the front lies at (x, y); 'back' the same behind; 'x' the half width at (z, y)."""
    key = (id(sk), round(a, 3), round(y, 3), way)
    if key in _seen: return _seen[key]
    if way == 'x': P = lambda t: np.array([[t, y, a]]); lo, hi = .4, 1.2
    elif way == 'z': P = lambda t: np.array([[a, y, -t]]); lo, hi = 2.6, -.2
    else: P = lambda t: np.array([[a, y, -t]]); lo, hi = sk.L - 1.0, sk.L + .3
    for _ in range(22):
        mid = (lo + hi) / 2
        if sk.full(P(mid))[0] < 0: lo = mid
        else: hi = mid
    _seen[key] = lo if way == 'x' else -lo; return _seen[key]
_seen = {}
def _handle(m, U, s, flank, z, y, mat):
    x = flank(z, y)
    with m.at(U, T(s * x, y, z), R('Z', 0)): m.cushion(.012, .070, .200, 'car_dark', s * -.004, -.004, 0, r=.005, crown=.001, n=3, wrinkle=0); m.tube([Vec((s * .004, 0, .095)), Vec((s * .026, .002, .080)), Vec((s * .031, .002, 0)), Vec((s * .026, .002, -.080)), Vec((s * .004, 0, -.095))], 1, mat, prof=rpoly(rect(.030, .014), .006, 2), up=(0, 1, 0), ang=60); m.stack.append(m.stack[-1] @ T(s * .006, -.002, -.118) @ R('Z', -90 * s)); m.lathe([(.011, -.002), (.010, .003), (0, .003)], 'car_chrome', 12); m.stack.pop()
def _strip(lay, slab, s, a, e, lo, hi, *M):
    k = prism(rr(a, lo + .006, e, hi - .006, .016, 3), 'x', *sorted((s * .5, s * 1.3))); lay(slab(-.0095, .004, k), 'car_trim', *M, tol=.02); lay(slab(-.0120, -.008, prism(rr(a + .02, lo + .055, e - .02, hi - .055, .010, 3), 'x', *sorted((s * .5, s * 1.3)))), 'car_trim', *M, tol=.02)
def _mirror(m, U, s, mw, my, mz, wide):
    with m.at(U):
        m.tube([Vec((s * (wide - .06), my - .03, mz - .01)), Vec((s * (wide + .02), my - .015, mz + .01)), Vec((s * (mw - .16), my + .02, mz + .02))], 1, 'car_trim', prof=rpoly(rect(.075, .055), .02, 3), up=(0, 0, 1), ang=60); m.cushion(.030, .16, .15, 'car_trim', s * (wide - .055), my - .03, mz - .02, r=.012, crown=.002, n=3, wrinkle=0)
        m.cushion(.200, .350, .125, 'car_trim', s * (mw - .100), my, mz + .02, r=.050, crown=.016, n=6, wrinkle=0); m.cushion(.184, .334, .020, 'car_dark', s * (mw - .100), my, mz - .040, r=.008, crown=.001, n=4, wrinkle=0)
        m.box(.164, .205, .003, 'car_chrome', s * (mw - .100), my + .055, mz - .0515, b=.001); m.box(.164, .080, .003, 'car_chrome', s * (mw - .100), my - .105, mz - .0515, b=.001); m.box(.006, .026, .075, 'car_amber', s * (mw - .001), my + .02, mz + .035, b=.002)
def _rear_fittings(m, sk, s, g, rw, L, drop, rh):
    zb = lambda x, y: _onto(sk, x, y, 'back')
    for y in (.22, .95, rh - drop - .22): m.stack.append(m.stack[-1] @ T(s * (rw + .012), y, zb(rw, y) - .004)); m.box(.075, .085, .020, 'car_trim', -s * .020, 0, 0, b=.006); m.cyl(.011, .10, 'car_trim', s * .014, -.05, -.004, seg=12, b=.002); m.stack.pop()
    if s > 0: y = .33 if g > 1 else .38; m.box(.19, .055, .022, 'car_trim', .125, y, zb(.12, y) - .006, b=.010); m.box(.10, .020, .012, 'car_dark', .125, y - .012, zb(.12, y) - .018, b=.004)
    else: y = .22 if g > 1 else .28; m.box(.36, .185, .008, 'car_trim', -.40, y, zb(.4, y) - .002, b=.004); m.box(.305, .152, .003, 'car_plate', -.40, y - .006, zb(.4, y) - .009, b=.001); m.box(.30, .018, .020, 'car_dark', -.40, y + .100, zb(.4, y + .1) - .008, b=.005)
def _under(m, U, g, b, L, ZF, ZR, ay, RA, Y, wide, tx, wy, rad_, dual, drop, flank, lay, slab):
    """What shows below: liners in the wheel arches, axles, springs, brakes, the frame, exhaust, tank, spare wheel, mud flaps."""
    for s in (-1, 1):
        for z, fr in ((ZF, 1), (ZR, 0)):
            wi = .50 if fr else b['arches'] / 2000 + .03; ra = RA - .006; pts = [(ra * cos(rad(a)), ra * sin(rad(a))) for a in range(-24, 205, 6)]; q = wide - .030; m.stack.append(U)
            m.mesh([Vec((s * x, ay + w, z + u)) for u, w in pts for x in (wi, q)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)[::-s] for i in range(len(pts) - 1)], 'car_rubber', ang=60); m.mesh([Vec((s * wi, ay + w, z + u)) for u, w in pts], [tuple(range(len(pts)))[::-s]], 'car_rubber')
            a0 = math.degrees(math.asin((-.012 - ay) / ra)); arc = [(ra * cos(rad(a0 + (180 - 2 * a0) * i / 14)), ra * sin(rad(a0 + (180 - 2 * a0) * i / 14))) for i in range(15)]
            if not fr: m.mesh([Vec((s * (b['inner'] / 2000 - .008), ay + w, z + u)) for u, w in arc], [tuple(range(15))[::-s]], 'car_rubber')   # the wall of the room stands in the upper part of the arch
            lip = [Vec((s * (min(flank(z + (RA + .003) * cos(rad(a)), max(ay + (RA + .003) * sin(rad(a)), -.33)), wide) - .012), ay + (RA + .001) * sin(rad(a)), z + (RA + .001) * cos(rad(a)))) for a in range(-3, 184, 6)]; m.tube(lip, 1, 'car_dark', prof=rpoly(rect(.022, .006), .002, 1), up=(s, 0, 0), ang=50); m.stack.pop()
            if dual and not fr:   # flared wing over the two wheels
                P2 = [((RA + k) * cos(rad(a)), (RA + k) * sin(rad(a))) for a in range(-8, 189, 6) for k in (-.007, .05)]; n_ = len(P2) // 2; m.stack.append(U); V = [Vec((s * (wide + .075), ay + w_, z + u)) for u, w_ in P2] + [Vec((s * (wide - .03), ay + w_ * f_, z + u * f_)) for q_, (u, w_) in enumerate(P2) for f_ in ((1.06 if q_ % 2 else 1.),)]; k_ = len(P2)
                m.mesh(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)[::-s] for i in range(n_ - 1)] + [(2 * i + 1, k_ + 2 * i + 1, k_ + 2 * i + 3, 2 * i + 3)[::-s] for i in range(n_ - 1)] + [(2 * i, 2 * i + 2, k_ + 2 * i + 2, k_ + 2 * i)[::-s] for i in range(n_ - 1)], 'car_trim', ang=50); m.stack.pop()
    h = lambda y: y - Y; ax = h(wy); m.stack.append(U)
    for s in (-1, 1):
        m.box(.075, .10, L - 1.1, 'car_dark', s * .42, -.27, -L / 2 - .05, b=.006); m.beam((s * .42, -.30, ZF), (s * (tx[0] - .10), ax - .06, ZF), .07, .045, 'car_dark', b=.01); m.cyl(.035, .34, 'car_dark', s * (tx[0] - .17), ax, ZF, seg=12); m.cyl(.055, .20, 'car_dark', s * (tx[0] - .17), ax + .12, ZF, seg=12)
        pts = [Vec((s * .52, ax + .02 + .16 * (abs(t) ** 2), ZR + t * .62)) for t in [-1 + .2 * i for i in range(11)]]; [m.tube([p - Vec((0, .012 * k, 0)) for p in pts[k:len(pts) - k]], 1, 'car_steel', prof=rpoly(rect(.065, .010), .002, 1), up=(1, 0, 0), ang=50) for k in range(3)]; m.beam((s * .50, ax - .02, ZR - .06), (s * .44, -.24, ZR - .22), .045, .045, 'car_dark', b=.02)
        if ZR - RA - .06 > -L + .1: m.box(.24, .26, .008, 'car_rubber', s * (tx[1] + (.02 if dual else 0)), -.44, ZR - RA - .03, b=.002)
        m.box(.24, .16, .008, 'car_rubber', s * (tx[0]), -.42, ZF - RA - .02, b=.002)
    m.stack.append(m.stack[-1] @ T(0, ax, ZR) @ R('Z', 90)); m.cyl(.045, 2 * tx[1] - .20, 'car_steel', 0, -tx[1] + .10, 0, seg=16); m.stack.pop(); m.blob(.13, 'car_steel', 0, ax, ZR, sub=2, amp=0) if b['drive'] != 'front' else None
    if b['drive'] != 'front': m.stack.append(m.stack[-1] @ T(0, ax + .02, ZR + .1) @ R('X', 90)); m.cyl(.035, abs(ZR - ZF) - .8, 'car_steel', 0, 0, 0, seg=12); m.stack.pop()
    if b['drive'] in ('all', 'four', '4x4', 'awd'): m.stack.append(m.stack[-1] @ T(0, ax, ZF) @ R('Z', 90)); m.cyl(.035, 2 * tx[0] - .20, 'car_steel', 0, -tx[0] + .10, 0, seg=12); m.stack.pop()
    m.box(.40, .20, .95, 'car_dark', .30 if g > 1 else -.30, -.36, (ZF + ZR) / 2 - .1, b=.03); ex = [Vec((-.30, -.36, ZF - .6)), Vec((-.32, -.37, ZR + .75)), Vec((-.26, -.30, ZR + .1)), Vec((-.30, -.36, max(ZR - .75, -L + .35)))]; m.tube(fillet(ex, .10, 4), .028, 'car_steel', seg=12); m.cyl(.085, .55, 'car_steel', 0, 0, 0, seg=6) if False else None
    m.stack.append(m.stack[-1] @ T(-.31, -.365, ZF - 1.0) @ R('X', 90)); m.cyl(.085, .55, 'car_steel', 0, 0, 0, seg=18, b=.02); m.stack.pop()
    if ZR - RA - .75 > -L - .1 and not dual: m.stack.append(m.stack[-1] @ T(0, -.36, ZR - .80)); m.lathe([(.15, .06), (.22, .08), (.30, .09), (.33, .06), (.33, -.06), (.30, -.09), (.22, -.08), (.15, -.06)], 'car_tyre', 28, ang=40); m.cyl(.16, .02, 'car_steel', 0, -.04, 0, seg=20); m.stack.pop()
    m.box(1.10, .012, 1.0, 'car_dark', 0, -.365, -.95, b=.002); m.stack.pop()

def wsx(g, y):
    """How far behind the bumper the windscreen lies at a height."""
    p = [q[:2] for q in NOSE[g]]; p = p[{3: 14, 2: 13, 1: 13}[g]:]
    for a, b in zip(p, p[1:]):
        if a[1] <= y <= b[1]: return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])
    return p[0][0]

def cab(g, r):
    """The inside of the cab: lining with its windows, dashboard, wheel, pedals, door cards. z: 0 at the front bumper, y: 0 at the load floor."""
    m = Model(f'van_cab_{g}_{r}', 'van', 'floor', ['vehicle'], proxy=900, extra=dict(doors={'hinge_door_l': dict(kind='turn', deg=-62, rest=0), 'hinge_door_r': dict(kind='turn', deg=62, rest=0)})); hang = lambda s: m.hinge('hinge_door_l' if s > 0 else 'hinge_door_r', s * ({3: 1.01, 2: .9975, 1: .9665}[g] - .05), 0, HX[g]); L = 6.; e = 2.35 if g > 1 else 2.335
    o, i = solidbody(g, r, L, .030), solidbody(g, r, L, .062); ws = {3: (.90, 1.500), 2: (.93, 1.515), 1: (.83, 1.460)}[g]; W = mirror(crv_open([(0, ws[0] - .02), (.60, ws[0] - .012), (.80, ws[0] + .035), (.795, ws[0] + .12), (.735, ws[1] - .10), (.68, ws[1] - .02), (.50, ws[1] + .012), (0, ws[1] + .022)])); f = {3: .95, 2: .98, 1: .80}[g]
    room = prism([(-f, .0), (-e, .0), (-e, 2.5), (-f, 2.5)], 'x', -1.4, 1.4); sh = both(minus(o, i, prism(shrink(W, .006), 'z', -1.75, -.72), *[prism(shrink(crv([(-a, y, *c) for a, y, *c in WINDOW[g]], 5), .006), 'x', *sorted((s * .3, s * 1.4))) for s in (-1, 1)]), room)
    cardtop = prism([(1, -.5), (-9, -.5), (-9, .80), (1, .80)], 'x', -1.4, 1.4); dp = {q: prism(shrink(FD[g][:-1], .012), 'x', *sorted((q * .70, q * 1.3))) for q in (-1, 1)}; fixed = minus(sh, *dp.values()); m.add_object(soft(both(fixed, cardtop), .004, 1), 'car_card', yup=True, ang=40); m.add_object(soft(minus(fixed, cardtop), .004, 1), 'car_head', yup=True, ang=40)
    for q in (1, -1):   # what is on the doors goes with them
        leaf = both(sh, prism(shrink(FD[g][:-1], .015), 'x', *sorted((q * .70, q * 1.3)))); hang(q); m.add_object(soft(both(leaf, cardtop), .004, 1), 'car_card', yup=True, ang=40); m.add_object(soft(minus(leaf, cardtop), .004, 1), 'car_head', yup=True, ang=40); m.endhinge()
    y = {3: .80, 2: .82, 1: .74}[g]; z = {3: -1.02, 2: -1.05, 1: -.90}[g]; k = {3: 0, 2: .02, 1: .10}[g]
    dash = crv([(z + .10, y - .30, 0), (z + .16, y - .02), (z + .10, y + .03), (z - .10, y + .035), (z - .24, y + .015), (z - .30, y - .05), (z - .29, y - .16), (z - .22, y - .30), (z - .16, y - .42, 0)], 4); m.add_object(soft(prism(dash, 'x', -.84 + k * .4, .84 - k * .4), .012, 2), 'car_inside', yup=True, ang=40)
    m.box(1.80, y - .02, .03, 'car_inside', 0, (y - .02) / 2, z - .02, b=.004); m.box(1.72, .012, .50, 'car_dark', 0, .006, z - .27, b=.002); [m.box(.03, .62, .40, 'car_inside', q * (.90 if g > 1 else .86), .31, z - .20, b=.004) for q in (-1, 1)]
    m.box(.30, .42, .26, 'car_inside', 0, y - .36, z - .20, b=.03); m.box(.27, .17, .014, 'car_gloss', 0, y + .02 if g == 3 else y - .11, z - (.265 if g == 3 else .335), b=.006); [m.box(.075, .05, .008, 'car_dark', .10 * q, y - .23, z - .335, b=.006) for q in (-1, 0, 1)]
    for s in (-1, 1): m.lathe([(.055, 0), (.050, .012), (.040, .004), (0, .004)], 'car_dark', 20, at=(s * .70, y - .01, z - .255)) if False else m.box(.13, .075, .010, 'car_dark', s * .70, y - .04, z - .305, b=.008)
    m.cushion(.36, .11, .16, 'car_inside', .40, y - .005, z - .16, r=.05, crown=.01, n=4, wrinkle=0); m.box(.30, .085, .006, 'car_gloss', .40, y + .05, z - .245, b=.003)
    with m.at(T(.40, y - .045, z - .44), R('X', -52)):   # flatter than a car's
        m.tube([Vec((.19 * cos(a * pi / 14), 0, .19 * sin(a * pi / 14))) for a in range(28)], .015, 'car_dark', seg=8, closed=True); m.lathe([(.075, -.03), (.070, .014), (.045, .024), (0, .026)], 'car_inside', 18); [m.beam((.06 * cos(a), 0, .06 * sin(a)), (.18 * cos(a), -.002, .18 * sin(a)), .040, .014, 'car_dark', b=.004) for a in (0, pi, pi / 2)]; m.beam((0, -.03, 0), (0, -.24, -.03), .07, .07, 'car_inside', b=.02)
    for x, h in ((.30, .10), (.44, .13), (.56, .10)): m.box(.06, h, .014, 'car_dark', x, .16, z - .13, b=.004)
    m.beam((0, y - .20, z - .33), (.01, y - .12, z - .42), .030, .030, 'car_dark', b=.008); m.box(.055, .06, .05, 'car_gloss', .01, y - .10, z - .44, b=.015)
    for s in (-1, 1): hang(s); m.box(.055, .05, .55, 'car_inside', s * .845, .56, -1.86, b=.018); m.box(.05, .10, .62, 'car_inside', s * .850, .10, -1.84, b=.02); m.box(.02, .03, .12, 'car_chrome', s * .825, .66, -1.62, b=.006); m.endhinge(); m.beam((s * .86, 1.44, -2.31), (s * .885, .45, -2.31), .046, .003, 'car_dark', b=.001)
    m.box(.24, .065, .03, 'car_inside', 0, ws[1] - .075, -wsx(g, ws[1] - .08) - .10, b=.012); m.box(.22, .052, .004, 'car_chrome', 0, ws[1] - .075, -wsx(g, ws[1] - .08) - .117, b=.001); [m.box(.36, .012, .15, 'car_head', s * .38, ws[1] - .02, -wsx(g, ws[1] - .03) - .13, b=.004) for s in (-1, 1)]
    return m
for q in os.listdir(os.path.join(ROOT, 'designs')):
    if q.endswith('.json') and q != 'index.json' and '"van"' in open(os.path.join(ROOT, 'designs', q)).read(): REG['van_' + q[:-5]] = lambda n=q[:-5]: van(n)
for g in (1, 2, 3):
    for r in 'shx': REG[f'van_cab_{g}_{r}'] = lambda g=g, r=r: cab(g, r)
if __name__ == '__main__': run()
