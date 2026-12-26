"""The skins of the Sprinter vans, one model for each build because every build has other windows, and the inside of the cab, one for each generation and roof.
Outlines were measured from the maker's own drawings (docs/VANS.md); every size comes from vans/bodies.json. No star, no badge, no lettering.
   build.sh van.py van_<design id>...   van_cab_<generation>_<s|h|x>...      Nose towards +Z, the van's left towards +X, origin on the ground at mid-length (cab: at the front bumper, height of the load floor)."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '../exterior')]
from kit import *
import car2; from car2 import crv, crv_open, mirror, prism, both, minus, soft, gaps, band, shrink, headlamp, wiper
matdef('car_head', 'b9b8b3', .85); matdef('car_card', '45474a', .75); matdef('car_lining', 'c9b28a', .6)
D = json.load(open(os.path.join(ROOT, 'vans/bodies.json'))); BODY = {b['id']: b for b in D['bodies']}; DECK, LID = .030, .035
# --- outlines
SH = json.load(open(os.path.join(ROOT, 'vans/shape.json'))); fix = lambda t: {int(k) if k.isdigit() else k: [tuple(p) for p in v] for k, v in t.items()}; NOSE, TOP, PLAN, WINDOW = (fix(SH[k]) for k in ('nose', 'top', 'plan', 'window')); SIDE = {k: [tuple(p) for p in v] for k, v in SH['side'].items()}   # vans/shape.json tells what the numbers are
def outline(g, r, L, d=0.):
    """The closed side view (z from the front bumper backwards is negative)."""
    tail = [(L - .60, TOP[f'{g}{r}'][-1][1]), (L - .32, TOP[f'{g}{r}'][-1][1] - .012), (L - .215, TOP[f'{g}{r}'][-1][1] - .065), (L - .185, TOP[f'{g}{r}'][-1][1] - .17), (L - .145, 1.20), (L - .118, .60), (L - .105, .16, 0), (L - .015, .135), (L, .06), (L, -.10), (L - .03, -.20, 0), (L - .60, -.26, 0), (L - .9, -.36, 0)]
    if g == 1: tail = [(a + .075 if 0 < L - a < .3 and b > .14 else a, b) for a, b, *c in tail[:6]] + tail[6:]; tail[6] = (L - .04, .16, 0)
    p = crv(NOSE[g] + TOP[f'{g}{r}'] + tail, 4); p = [(-a, b) for a, b in p]; return shrink(p, d) if d else ccw(p)
def halfs(g, r): k = '1' if g == 1 else '3'; pts = SIDE[k] + SIDE['1' + r if g == 1 else r]; w = 1.0 if g != 2 else .9975 / 1.010; return [(x * w, y, *c) if len(c) else (x * w, y) for x, y, *c in pts]
def solidbody(g, r, L, d=0.):
    f = mirror(crv_open(halfs(g, r))); pl = PLAN[g]; w = pl[-1][0]; pl = pl + [(w, L - .9), (w - .004, L - .45), (w - .020, L - .20), (w - .06, L - .06), (w - .12, L - .015), (.5, L + .004), (0, L + .006)]; t = mirror(crv_open([(x, -z) for x, z in pl], 3)); s = lambda p: shrink(p, d) if d else p
    return both(prism(outline(g, r, L, d), 'x', -1.3, 1.3), prism(s(f), 'z', -9, 1), prism(s(t), 'y', -.6, 2.6))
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

def van(design):
    d = json.load(open(os.path.join(ROOT, f'designs/{design}.json'))); v = d['van']; b = BODY[v['body']]; g = b['gen']; r = {'standard': 's', 'high': 'h', 'super high': 'x'}[b['roof']]; mm = lambda k: b[k] / 1000; L = mm('length'); drop = .07 if b['drive'] == 'front' else 0.; Y = mm('floor') + drop; F = -drop + DECK   # F: finished floor over the datum
    m = Model(f'van_{design}', 'van', 'floor', ['vehicle', 'outdoor'], noproxy=True, extra=dict(note=f"{b['id']}: {b['length']} x {b['width']} x {b['height']} mm")); P = 'car_paint@a'; X = lambda wx: wx - L / 2   # world x of the design to z of the outlines
    ZF, ZR = -mm('front'), -mm('front') - mm('wheelbase'); rad_, tw = b['tyre'][1] / 2000, b['tyre'][0] / 1000; ay = -.315 if g > 1 else -.335; RA = .455 if g > 1 else .425
    whole = solidbody(g, r, L); S1, S2 = solidbody(g, r, L, .0045), solidbody(g, r, L, .024); wide = b['width'] / 2000
    rail = rr
    # openings
    sw, sh = mm('slider') if False else b['slider'][0] / 1000, b['slider'][1] / 1000; z1 = -(b['start'] / 1000 + .09); z0 = z1 - sw; door = rr(z0, -.02 - drop, z1, sh - drop - .01, .07); rw, rh = b['rear'][0] / 2000, b['rear'][1] / 1000; back = rr(-rw, -.02 - drop, rw, rh - drop - .01, .09)
    head = TOP[f'{g}{r}'][-1][1]
    wells = [prism([(z + RA * cos(rad(a)), ay + RA * sin(rad(a))) for a in range(0, 360, 8)], 'x', *sorted((s * .50, s * 1.3))) for s in (-1, 1) for z in (ZF, ZR)]
    cavity = both(S2, prism([(.2, -.05 - drop), (-L, -.05 - drop), (-L, 2.4), (.2, 2.4)], 'x', -1.3, 1.3), prism([(-.86, -.6), (-L - .1, -.6), (-L - .1, 2.6), (-.86, 2.6)], 'x', -1.4, 1.4))
    glass = [(s, [X(w['span'][0]), F + w['y'][0], X(w['span'][1]), F + w['y'][1]]) for w in v.get('windows', []) for s in [-1 if w['side'] == 'south' else 1]]; cuts = [prism(rr(q[0], q[1], q[2], q[3], .055), 'x', *sorted((s * .3, s * 1.3))) for s, q in glass]
    dg = [z0 + .13, .80, z1 - .11, min(1.43, sh - .16)]; rg = [[-rw + .13, F + .78, -.09, F + min(1.42, rh - DECK - .16)], [.09, F + .78, rw - .13, F + min(1.42, rh - DECK - .16)]]
    pw = [prism(crv([(-a, y, *c) for a, y, *c in WINDOW[g]], 5), 'x', *sorted((s * .3, s * 1.3))) for s in (-1, 1)]; wsb, wst = {3: (.90, 1.500), 2: (.93, 1.515), 1: (.83, 1.460)}[g]; ws = mirror(crv_open([(0, wsb - .02), (.60, wsb - .012), (.80, wsb + .035), (.795, wsb + .12), (.735, wst - .10), (.68, wst - .02), (.50, wst + .012), (0, wst + .022)])); wz = (-1.75, -.72)
    # pressed panels in the sides, where there is no window
    skin = minus(whole, S1); press = []
    spans = [(z1 - .10, z0 + .12)] + ([(z0 - .14, z0 - .14 - (L + z0 - .55) / 2 + .06), (z0 - .14 - (L + z0 - .55) / 2 - .06, -L + .41)] if L + z0 > 2.6 else [(z0 - .14, -L + .41)]); py = {'s': 1.43, 'h': 1.50, 'x': 1.50}[r] - (.05 if g == 1 else 0)
    for a, e in spans:
        for s in (-1, 1): press.append(both(skin, prism(rr(e, .78, a, py, .07), 'x', *sorted((s * .3, s * 1.3)))))
    body = minus(whole, cavity, *wells, *press)
    # front: lamps, grille
    if g == 3: grille = mirror([(0, -.04), (.50, -.04), (.565, .02), (.630, .31), (.60, .385), (0, .40)]); lamp = [(.60, .275), (.70, .262), (1.05, .33), (1.05, .555), (.93, .545), (.645, .43)]; lz = -.62
    elif g == 2: grille = mirror([(0, .10), (.47, .10), (.53, .16), (.585, .36), (.56, .42), (0, .435)]); lamp = [(.585, .13), (.66, .095), (1.05, .20), (1.05, .60), (.96, .585), (.70, .43), (.61, .36)]; lz = -.80
    else: grille = mirror([(0, -.08), (.42, -.08), (.47, -.03), (.52, .18), (.49, .235), (0, .25)]); lamp = [(.535, .02), (.62, -.005), (1.0, .06), (1.0, .345), (.90, .335), (.64, .25), (.555, .20)]; lz = -.60
    gr = prism(rpoly(ccw(grille), .02, 2), 'z', -.16, .3); beside = {3: [(.3, -.2), (-.40, -.2), (-.42, .30), (-.62, .54), (-.62, .7), (.3, .7)], 2: [(.3, -.2), (-.40, -.2), (-.43, .16), (-.60, .36), (-.80, .57), (-.80, .7), (.3, .7)], 1: [(.3, -.3), (-.35, -.3), (-.37, .05), (-.50, .33), (-.50, .5), (.3, .5)]}[g]
    def lampshape(d=0.): k = prism(rpoly(shrink(ccw(beside), d) if d else ccw(beside), .02, 2), 'x', -1.3, 1.3); return [both(prism(rpoly(shrink(ccw([(s * x, y) for x, y in lamp]), d) if d else ccw([(s * x, y) for x, y in lamp]), .025, 3), 'z', lz, .3), k) for s in (-1, 1)]
    lp = lampshape(); grdeep = gr; lens = [both(minus(whole, S1), l) for l in lp]; inward = lambda d: moved(solidbody(g, r, L), T(0, 0, -d), Matrix.Diagonal(((wide - d) / wide, 1, 1, 1)));   # the body drawn inwards by d at front and sides, without the folds an offset of the outline gets in its corners
    back1, back2 = inward(.095), inward(.105); lampdeep = [minus(l, back2) for l in lp]   # past the skin on purpose: faces that lie on each other leave slivers
    ty0, ty1 = {3: (.10, .72), 2: (.10, .74), 1: (.04, .50)}[g]; tl = [prism(rpoly(ccw([(s * .895, ty0), (s * 1.1, ty0), (s * 1.1, ty1), (s * .905, ty1 - .02)]), .02, 2), 'z', -L - .1, -L + (.30 if g > 1 else .20)) for s in (-1, 1)]; tails = [both(minus(whole, solidbody(g, r, L, .03)), t) for t in tl]
    opening = [prism(door, 'x', -1.4, -.45)] + ([prism(back, 'z', -L - .3, -L + .30)] if v.get('rear_open') else [])
    shell = minus(body, *opening, *cuts, *pw, prism(ws, 'z', *wz), grdeep, *lampdeep, *tl)
    if not v.get('rear_open') and v.get('rear_glass'): shell = minus(shell, *[prism(rr(q[0], q[1], q[2], q[3], .06), 'z', -L - .3, -L + .35) for q in rg])
    fd = {3: [(-1.24, .70), (-1.33, .56), (-1.36, .20), (-1.42, -.10), (-1.50, -.285), (-2.36, -.285), (-2.375, .3), (-2.355, 1.05), (-2.335, 1.505), (-1.93, 1.50), (-1.76, 1.44), (-1.62, 1.29), (-1.24, .70)]}; fd[2] = fd[3]; fd[1] = [(-1.10, .66), (-1.19, .50), (-1.24, .10), (-1.30, -.12), (-1.38, -.285), (-2.22, -.285), (-2.245, .3), (-2.225, 1.0), (-2.20, 1.44), (-1.80, 1.425), (-1.64, 1.37), (-1.48, 1.18), (-1.10, .66)]
    dl = door + [door[0]]; lines = [fd[g]]; shell = gaps(shell, lines, a=.75, b=1.3); shell = gaps(shell, [dl], a=.6, b=1.3, sides=(1,), w=.0035) if False else shell
    hood = [(-.93, .62), (-.80, .600), (-.40, .585), (0, .580), (.40, .585), (.80, .600), (.93, .62)] if g > 1 else [(-.90, .40), (-.75, .335), (-.40, .30), (0, .295), (.40, .30), (.75, .335), (.90, .40)]; shell = gaps(shell, [hood], 'z', -.55, .3, (1,)) if g > 1 else gaps(shell, [hood], 'z', -.45, .3, (1,))
    if not v.get('rear_open'): shell = gaps(shell, [back + [back[0]], [(0, -.05 - drop), (0, rh - drop)]], 'z', -L - .2, -L + .22, (1,))
    # slide rail behind the door, fuel flap
    ry = .73 if g > 1 else .60; shell = minus(shell, *[both(minus(whole, solidbody(g, r, L, .02)), prism([(z0 - .02, ry - .012), (-L + .42, ry - .012), (-L + .42, ry + .012), (z0 - .02, ry + .012)], 'x', -1.3, -.6))]) if False else shell
    # dark plastic: bumpers, a band along the sides
    lo, hi = -.065, .115; dark = prism(ccw([(.2, -.6), (-.70, -.6), (-.70, lo), (-L + .46, lo), (-L + .46, -.6), (-L - .2, -.6), (-L - .2, .155), (-L + .46, hi), (-.72, hi), (-.60, .13 if g == 3 else .03), (-.2, .10 if g == 3 else .02), (.2, .10 if g == 3 else .02)]), 'x', -1.4, 1.4)
    m.add_object(moved(soft(both(shell, dark), .006, 1), T(0, Y, L / 2)), 'car_trim', yup=True, ang=17); m.add_object(moved(soft(minus(shell, dark), .005, 1), T(0, Y, L / 2)), P, yup=True, ang=17)
    put = lambda o, mat, ang=32: m.add_object(moved(o, T(0, Y, L / 2)), mat, yup=True, ang=ang)
    # glass
    film = minus(solidbody(g, r, L, .004), solidbody(g, r, L, .008)); frit = minus(solidbody(g, r, L, -.0012), solidbody(g, r, L, .0035)); big = lambda p, k=.012: inset(ccw(p), -k)
    def pane(q, ax, a, e, mat='glass_tint', rnd=.055): m_ = prism(rr(q[0] - .028, q[1] - .028, q[2] + .028, q[3] + .028, rnd + .028), ax, a, e); i_ = prism(rr(q[0] + .012, q[1] + .012, q[2] - .012, q[3] - .012, rnd - .012), ax, a, e); put(minus(both(frit, m_), i_), 'car_gloss'); put(both(film, prism(rr(q[0] - .01, q[1] - .01, q[2] + .01, q[3] + .01, rnd), ax, a, e)), mat)
    for s, q in glass: pane([min(q[0], q[2]), q[1], max(q[0], q[2]), q[3]], 'x', *sorted((s * .3, s * 1.3)))
    for s in (-1, 1): put(both(film, prism(big(crv([(-a, y, *c) for a, y, *c in WINDOW[g]], 5)), 'x', *sorted((s * .3, s * 1.3)))), 'glass_car')
    put(both(film, prism(big(ws), 'z', *wz)), 'glass_car'); put(minus(both(frit, prism(big(ws, .018), 'z', *wz)), prism(shrink(ws, .03), 'z', *wz)), 'car_gloss')
    if not v.get('rear_open') and v.get('rear_glass'): [pane(q, 'z', -L - .3, -L + .35) for q in rg]
    # the sliding door, pushed back beside the body
    leaf = both(minus(whole, solidbody(g, r, L, .040)), prism(shrink(door, .004), 'x', -1.4, -.45)); leaf = minus(leaf, *press[:1]); inner = both(minus(solidbody(g, r, L, .038), solidbody(g, r, L, .050)), prism(shrink(door, .035), 'x', -1.4, -.45)); off = T(-.072, Y, L / 2 - sw - .015); lead = lambda o, mat: m.add_object(moved(o, off), mat, yup=True, ang=36)
    if v.get('door_glass'): hole = prism(rr(*dg, .06), 'x', -1.4, -.3); leaf = minus(leaf, hole); inner = minus(inner, prism(rr(dg[0] - .02, dg[1] - .02, dg[2] + .02, dg[3] + .02, .07), 'x', -1.4, -.3)); lead(both(film, prism(rr(dg[0] - .01, dg[1] - .01, dg[2] + .01, dg[3] + .01, .06), 'x', -1.4, -.3)), 'glass_tint'); lead(minus(both(frit, prism(rr(dg[0] - .03, dg[1] - .03, dg[2] + .03, dg[3] + .03, .09), 'x', -1.4, -.3)), prism(rr(dg[0] + .012, dg[1] + .012, dg[2] - .012, dg[3] - .012, .048), 'x', -1.4, -.3)), 'car_gloss')
    lead(soft(minus(leaf, dark), .005, 1), P); lead(soft(both(leaf, dark), .005, 1), 'car_trim'); lead(inner, 'car_card')
    # rear doors, held open a little past a right angle
    if v.get('rear_open'):
        rear = both(minus(whole, solidbody(g, r, L, .045)), prism(shrink(back, .004), 'z', -L - .3, -L + .30))
        for s in (-1, 1):
            half = prism([(s * .004, -.6), (s * 1.2, -.6), (s * 1.2, 2.4), (s * .004, 2.4)], 'z', -L - .4, -L + .4); lf = both(rear, half); hx, hz = s * (rw + .02), -L + .115; M = (T(0, Y, L / 2), T(hx, 0, hz), R('Y', -s * 104), T(-hx, 0, -hz)); q = rg[1] if s > 0 else rg[0]
            if v.get('rear_glass'): lf = minus(lf, prism(rr(*q, .06), 'z', -L - .4, -L + .4)); m.add_object(moved(both(film, prism(rr(q[0] - .01, q[1] - .01, q[2] + .01, q[3] + .01, .06), 'z', -L - .3, -L + .3)), *M), 'glass_tint', yup=True, ang=30)
            m.add_object(moved(soft(lf, .005, 1), *M), P, yup=True, ang=17); card = both(minus(solidbody(g, r, L, .043), solidbody(g, r, L, .058)), prism(rr(*sorted((s * .05, s * (rw - .06)))[:1], .03 - drop, sorted((s * .05, s * (rw - .06)))[1], .70, .05), 'z', -L - .3, -L + .3)); m.add_object(moved(card, *M), 'car_card', yup=True, ang=17)
    for l in lens: put(l, 'glass_lamp')
    for l, k in zip(lp, lampshape(.007)): put(both(minus(solidbody(g, r, L, .012), inward(.112)), minus(l, minus(k, back1))), 'car_dark')
    for t in tails: put(soft(t, .004, 1), 'car_tail')
    # what one sees through grille and lamps
    m.stack.append(T(0, Y, L / 2)); ga = {3: (-.02, .37), 2: (.12, .42), 1: (-.06, .23)}[g]; gw = {3: 1.10, 2: 1.08, 1: .94}[g]; dz = {3: .012, 2: .03, 1: .04}[g]; m.box(gw + .1, ga[1] - ga[0] + .02, .02, 'car_dark', 0, (ga[0] + ga[1]) / 2, -.125, b=.002)
    n = {3: 5, 2: 3, 1: 4}[g]
    for i in range(n): y = ga[0] + (ga[1] - ga[0]) * (i + .5) / n; t = (y - ga[0]) / (ga[1] - ga[0]); w = gw * (.86 + .12 * t); pts = [Vec((x * w / 2, y, -dz - .02 - .055 * abs(x) ** 2.4)) for x in [k / 7 - 1 for k in range(15)]]; m.tube(pts, 1, 'car_trim' if g != 2 else 'car_gloss', prof=rpoly(rect((ga[1] - ga[0]) / n * (.42 if g == 3 else .5), .03), .006, 1), up=(0, 0, 1), ang=50)
    if g == 1: headlamp(m, .74, .135, -.20, .30, .17, 22, P)
    elif g == 2: headlamp(m, .80, .265, -.235, .28, .22, 30, P)
    else: headlamp(m, .82, .385, -.215, .30, .14, 32, P)
    for s in (-1, 1): m.box(.16, .055, .014, 'car_light', s * (.74 if g > 1 else .70), -.17, -.115 if g > 1 else -.12, b=.006)
    m.box(.50, .115, .010, 'car_plate', 0, -.105 if g > 1 else -.15, .012, b=.003); m.box(.36, .13, .008, 'car_plate', .42 if g > 1 else 0, .22 if g > 1 else .30, -L + (.098 if g > 1 else .03), b=.003) if not v.get('rear_open') else None
    for x0 in (-.36, .30): m.beam((x0 + .10, wsb + .012, -wsx(g, wsb) + .014), (x0 + .02, wsb + .035, -wsx(g, wsb + .035) + .016), .016, .014, 'car_dark', b=.003); m.beam((x0 - .30, wsb + .030, -wsx(g, wsb + .03) + .016), (x0 + .34, wsb + .050, -wsx(g, wsb + .05) + .016), .010, .018, 'car_dark', b=.003)
    m.box(1.30, .018, .16, 'car_dark', 0, {3: .868, 2: .893, 1: .80}[g] - .006, {3: -.80, 2: -.83, 1: -.67}[g], b=.004)
    for s in (-1, 1):   # mirrors, handles, side lights, wheels, inner arches
        mz = {3: -1.41, 2: -1.44, 1: -1.27}[g]; my = {3: .80, 2: .83, 1: .76}[g]; mw = b['mirrors'] / 2000; m.box(.16, .05, .09, 'car_trim', s * (mw - .20), my + .02, mz, b=.015); m.cushion(.215, .37, .13, 'car_trim', s * (mw - .108), my, mz + .02, r=.045, crown=.008, n=4, wrinkle=0); m.box(.175, .215, .004, 'car_chrome', s * (mw - .105), my + .235, mz - .046, b=.001); m.box(.175, .085, .004, 'car_chrome', s * (mw - .105), my + .070, mz - .046, b=.001)
        m.box(.024, .034, .20, P if g == 3 else 'car_trim', s * (wide - .012), .47, {3: -2.20, 2: -2.20, 1: -2.06}[g], b=.010); m.box(.010, .028, .06, 'car_amber', s * (wide - .002), .055, -L * .62, b=.003); m.box(.010, .028, .06, 'car_amber', s * (wide - .012), .055, -1.30, b=.003)
    m.box(.024, .034, .20, P if g == 3 else 'car_trim', -(wide + .062), .47, z1 - .16 - sw - .015, b=.010)   # of the open sliding door
    m.box(.030, .026, L + z0 - .42, 'car_dark', -(wide - .055 if g > 1 else wide - .03), ry, (z0 - .04 - L + .42) / 2, b=.004)   # its rail
    if v.get('rear_open') is not True: m.box(.17, .05, .026, 'car_trim', .15, .30 if g > 1 else .36, -L + .098 if g > 1 else -L + .035, b=.010); [m.box(.05, .09, .04, 'car_trim', s * (rw + .035), y, -L + .15 if g > 1 else -L + .08, b=.008) for s in (-1, 1) for y in (.35, 1.05)]
    m.box(.42, .025, .03, 'car_tail', 0, head - (.10 if r == 's' else .13), -L + (.200 if g > 1 else .112), b=.006)
    m.box(1.35, .03, L - .8, 'car_dark', 0, -.33, -L / 2, b=.004); m.cyl(.045, .5, 'car_disc', -.55, -.36, -L + .8, seg=14) if False else None
    m.stack.pop(); tx = [b['track'][0] / 2000, b['track'][1] / 2000]; wy = rad_ - .012
    for s in (-1, 1):
        for z, x, fr in ((ZF, tx[0], 1), (ZR, tx[1], 0)):
            zz = z + L / 2
            if b.get('dual') and not fr: tyre(m, s * (x + .145), wy, zz, rad_, tw, s, True); tyre(m, s * (x - .125), wy, zz, rad_, tw, s, True)
            else: tyre(m, s * x, wy, zz, rad_, tw, s, steel=b.get('dual', False) or g == 1)
            ra = RA - .004; wi = .51 if fr else b['arches'] / 2000 + .03; pts = [(ra * cos(rad(a)), ra * sin(rad(a))) for a in range(-14, 195, 9)]; V = [Vec((s * q, Y + ay + w_, zz + u)) for u, w_ in pts for q in (wi, wide - .05)]; m.mesh(V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)[::-s] for i in range(len(pts) - 1)], 'car_dark', ang=60); m.mesh([Vec((s * wi, Y + ay + w_, zz + u)) for u, w_ in pts], [tuple(range(len(pts)))[::s]], 'car_dark')
            if b.get('dual') and not fr:   # flared wing over the two wheels
                pts = [((RA + k) * cos(rad(a)), (RA + k) * sin(rad(a))) for a in range(-8, 189, 8) for k in (0, .05)]; n_ = len(pts) // 2; V = []; 
                for u, w_ in pts: V += [Vec((s * (wide + .075), Y + ay + w_, zz + u))]
                V += [Vec((s * (wide - .03), Y + ay + w_ * 1.06, zz + u * 1.06)) for u, w_ in pts]; k_ = len(pts); F_ = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)[::s] for i in range(n_ - 1)] + [(2 * i + 1, k_ + 2 * i + 1, k_ + 2 * i + 3, 2 * i + 3)[::s] for i in range(n_ - 1)] + [(2 * i, 2 * i + 2, k_ + 2 * i + 2, k_ + 2 * i)[::s] for i in range(n_ - 1)]; m.mesh(V, F_, 'car_trim', ang=50)
            else: lip = [Vec((s * (wide - .012 - .10 * max(0, sin(rad(a)) * (RA + .02) + ay - .45)), Y + ay + (RA + .010) * sin(rad(a)), zz + (RA + .010) * cos(rad(a)))) for a in range(-10, 191, 8)]; m.tube(lip, 1, 'car_trim' if g != 3 else 'car_trim', prof=rpoly(rect(.030, .030), .008, 1), up=(s, 0, 0), ang=50)
    by = defaultdict(int); [by.__setitem__(p[1], by[p[1]] + sum(len(f) - 2 for f in p[3])) for p in m.parts]; print('TRIS', m.name, dict(by)); return m
def wsx(g, y):
    """How far behind the bumper the windscreen lies at a height."""
    p = [q[:2] for q in NOSE[g]]; p = p[{3: 14, 2: 13, 1: 13}[g]:]
    for a, b in zip(p, p[1:]):
        if a[1] <= y <= b[1]: return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])
    return p[0][0]

def cab(g, r):
    """The inside of the cab: lining with its windows, dashboard, wheel, pedals, door cards. z: 0 at the front bumper, y: 0 at the load floor."""
    m = Model(f'van_cab_{g}_{r}', 'van', 'floor', ['vehicle'], proxy=900); L = 6.; e = 2.35 if g > 1 else 2.335
    o, i = solidbody(g, r, L, .030), solidbody(g, r, L, .062); ws = {3: (.90, 1.500), 2: (.93, 1.515), 1: (.83, 1.460)}[g]; W = mirror(crv_open([(0, ws[0] - .02), (.60, ws[0] - .012), (.80, ws[0] + .035), (.795, ws[0] + .12), (.735, ws[1] - .10), (.68, ws[1] - .02), (.50, ws[1] + .012), (0, ws[1] + .022)])); f = {3: .95, 2: .98, 1: .80}[g]
    room = prism([(-f, .0), (-e, .0), (-e, 2.5), (-f, 2.5)], 'x', -1.4, 1.4); sh = both(minus(o, i, prism(shrink(W, .006), 'z', -1.75, -.72), *[prism(shrink(crv([(-a, y, *c) for a, y, *c in WINDOW[g]], 5), .006), 'x', *sorted((s * .3, s * 1.4))) for s in (-1, 1)]), room)
    cardtop = prism([(1, -.5), (-9, -.5), (-9, .80), (1, .80)], 'x', -1.4, 1.4); m.add_object(soft(both(sh, cardtop), .004, 1), 'car_card', yup=True, ang=40); m.add_object(soft(minus(sh, cardtop), .004, 1), 'car_head', yup=True, ang=40)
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
    for s in (-1, 1): m.box(.055, .05, .55, 'car_inside', s * .845, .56, -1.86, b=.018); m.box(.05, .10, .62, 'car_inside', s * .850, .10, -1.84, b=.02); m.box(.02, .03, .12, 'car_chrome', s * .825, .66, -1.62, b=.006); m.beam((s * .86, 1.44, -2.31), (s * .885, .45, -2.31), .046, .003, 'car_dark', b=.001)
    m.box(.24, .065, .03, 'car_inside', 0, ws[1] - .075, -wsx(g, ws[1] - .08) - .10, b=.012); m.box(.22, .052, .004, 'car_chrome', 0, ws[1] - .075, -wsx(g, ws[1] - .08) - .117, b=.001); [m.box(.36, .012, .15, 'car_head', s * .38, ws[1] - .02, -wsx(g, ws[1] - .03) - .13, b=.004) for s in (-1, 1)]
    return m
for q in os.listdir(os.path.join(ROOT, 'designs')):
    if q.endswith('.json') and q != 'index.json' and '"van"' in open(os.path.join(ROOT, 'designs', q)).read(): REG['van_' + q[:-5]] = lambda n=q[:-5]: van(n)
for g in (1, 2, 3):
    for r in 'shx': REG[f'van_cab_{g}_{r}'] = lambda g=g, r=r: cab(g, r)
if __name__ == '__main__': run()
