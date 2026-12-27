"""Van gear and outside things (docs/VAN-KIT.md, part B): steps, roof, awning, carriers, electrics, water, sport.
Build: assets-src/van/build.sh gear.py [name...]. SIZE holds the box each model has to fill; a build says 'error' when one is off by more than a centimetre."""
import sys, os, struct; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'exterior'))
from kit import *
from life import wheel
REG.clear()   # life.py registers its own models
G = 'lib_steel_galvanized'; K = 'lib_rubber_black'; B = 'lib_steel_black'; PB = 'lib_plastic_black'; PW = 'lib_plastic_white'; BR = 'lib_steel_brushed'; PLY = 'lib_plywood_birch'
matdef('cable_red', 'a3201b', .5); matdef('hose_blue', '2f6d98', .45); matdef('device_grey', '5c6266', .55); matdef('pv_cell', '0c1322', .16); matdef('insect_net', '23262a', .8, alpha=.34, double=True); matdef('fan_dark', '30353a', .6); matdef('lid_smoke', '34383b', .22); matdef('emit_led', '66e39a', emit=3.); matdef('basin', 'c3c5c2', .38); matdef('rope_orange', 'c8622a', .85); matdef('webbing', '26282b', .92)
WEB = 'webbing'; RED = 'cable_red'; LEAN = .176; AWG = -2.31   # AWG: the ground under the awning, 1.95 below the front edge of its cloth
H = lambda w: (-w / 2, w / 2)
def bx(x, y, z): f = lambda q: q if isinstance(q, tuple) else H(q); return tuple(zip(f(x), f(y), f(z)))
# The net's own depth is .06 plus the lean; the helmet in it needs the .21.
SIZE = dict(v_step_2=bx(.62, (0, .487), (0, .52)), v_step_3=bx(.62, (0, .61), (0, .78)), v_fan=bx(.42, (-.03, 0), .42), v_fan_out=bx(.60, (0, .20), .48), v_rack_300=bx(3.0, (0, .16), 1.36), v_rack_400=bx(4.0, (0, .16), 1.36),
  v_solar_175=bx(1.48, (0, .035), .67), v_solar_430=bx(1.722, (0, .030), 1.134), v_deck_120=bx(1.20, (0, .03), 1.30), v_ac_roof=bx(.98, (0, .23), .66), v_dish_flat=bx(.59, (0, .04), .38), v_awning_300=bx(3.0, (AWG, .14), (0, 2.30)), v_awning_case_300=bx(3.0, (0, .14), (0, .13)),
  v_ladder_rear=bx(.36, (0, 1.75), (0, .10)), v_carrier_box=bx(.80, (0, .62), (0, .36)), v_carrier_bike=bx(1.75, (0, 1.05), (0, .50)), v_electric_80=bx(.80, (0, .62), (0, .42)), v_tank_80=bx(.90, (0, .42), (0, .36)), v_garage_slide=bx(1.15, (0, .34), 1.05),
  v_heater_vent=bx(.12, (0, .12), (0, .05)), v_gear_net_90=bx(.90, (0, .60), (0, .21)), v_surfboards=bx(2.10, (-.30, 0), .55), v_skis=bx(1.80, (0, .30), .30), v_dog_bed_80=bx(.80, (0, .22), .55), v_lantern_puck=bx(.07, (-.008, 0), .07),
  v_couch_bed_190=bx(1.90, (0, .86), (0, .72)), v_hang_bins_90=bx(.90, (0, .78), (0, .20)), v_hang_shelf_35=bx(.35, (0, 1.20), (0, .33)), v_beanbag=bx(.88, (0, .72), .88), v_power_station=bx(.46, (0, 1.0), (0, .31)), v_cool_box=bx(.60, (0, .40), (0, .36)),
  v_platform_187=bx(1.72, (0, .89), (0, 1.07)), v_shower_rain=bx((-.39, .38), (-1.90, 0), .71), v_basin_80=bx(.80, (-.029, .003), .80), v_water_box=bx(.80, (0, .28), (0, .46)),
  v_camp_set=bx(1.6, (0, .84), 1.2), v_outdoor_shower=bx(.20, (0, .30), (0, .12)))
PX = {}   # hand-made proxies: soft and stringy things do not thin out by themselves below a thousand triangles
def coarse(f): PX[f.__name__[3:]] = f; return f
def prx(m):
    """Write the parts of m as a proxy file (format: tools/proxy.mjs) to cache/raw/<name>.prx; assets-src/van/proxies.sh puts it in place after packing."""
    V, T3, C, M, names = [], [], [], [], []
    for _, mat, v, F, _, _ in m.parts:
        if mat not in names: names.append(mat)
        b = len(V); V += v; c = MATDEF[mat]['color'] if mat in MATDEF else COL[mat.split('@')[0][4:]]; rgb = [int(c[i:i + 2], 16) for i in (0, 2, 4)]
        for f in F:
            for i in range(1, len(f) - 1): T3.append((b + f[0], b + f[i], b + f[i + 1])); C += rgb + [0]; M.append(names.index(mat))
    pad = lambda q, k: q + k * (-len(q) % 4); js = pad(json.dumps(names).encode(), b' '); print(f'proxy {m.name}: {len(T3)} tris')
    open(os.path.join(RAW, m.name + '.prx'), 'wb').write(b'PRX1' + struct.pack('<2I', len(V), len(T3)) + b''.join(struct.pack('<3f', *v) for v in V) + b''.join(struct.pack('<3I', *t) for t in T3) + bytes(C) + b'MATS' + struct.pack('<I', len(js)) + js + pad(bytes(M), b'\0'))
def gear(cat, anchor='floor', tags='', tints=None, same=None, **k):
    """Register a model; the function only adds the parts. same: materials that are drawn as another one here, to stay within six per model."""
    def deco(f):
        def g():
            n = f.__name__; m = Model(n, cat, anchor, ['van'] + tags.split(), **k); m.meta['tints'] = tints or {}; m.meta.setdefault('lights', []); f(m); m.parts = [(p[0], (same or {}).get(p[1], p[1]), *p[2:]) for p in m.parts]; a, b = m.bounds(); lo, hi = SIZE[n]
            d = [(('xyz'[i], w), round(q[i] - e[i], 3)) for w, q, e in (('min', a, lo), ('max', b, hi)) for i in range(3) if abs(q[i] - e[i]) > .0101]
            if d: print('size error', n, d)
            if n in PX: q = Model(n, ''); PX[n](q); prx(q)
            return m
        REG[f.__name__] = g; return f
    return deco

# ---- parts that come back
def dense(pts, step):
    P = [Vec(p) for p in pts]; L = [0.]
    for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
    n = max(2, round(L[-1] / step)); out = []; j = 0
    for i in range(n + 1):
        t = L[-1] * i / n
        while j < len(P) - 2 and L[j + 1] < t: j += 1
        out.append(P[j].lerp(P[j + 1], min(1, (t - L[j]) / max(1e-9, L[j + 1] - L[j]))))
    return out
def cable(m, pts, r=.004, mat=K, seg=6, n=5): m.tube(spline(pts, n), r, mat, seg=seg)
def loom(m, pts, r=.008, mat=PB, step=.011):
    P = dense(spline(pts, 6), step / 2); m.tube(P, [r if i % 2 else r * .82 for i in range(len(P))], mat, seg=7, ang=25)
def strap(m, pts, w=.025, mat=WEB, up=(0, 1, 0), t=.0024, closed=False): m.tube(pts, 1, mat, prof=rect(w, t), up=up, closed=closed, ang=40)
def ring(m, R, r, mat, y=0, seg=32, s=5): m.tube([(R * sin(2 * pi * k / seg), y, R * cos(2 * pi * k / seg)) for k in range(seg)], r, mat, seg=s, closed=True)
def buckle(m, *fr, w=.034):
    """Cam buckle on a face towards +z, the strap running along y."""
    with m.at(*fr): m.box(w, .044, .005, BR, 0, 0, .004, b=.0015); m.box(w - .006, .026, .009, BR, 0, .005, .010, b=.003); m.cyl(.003, w + .004, BR, -w / 2 - .002, -.010, .009, seg=6, axis='x', b=0)
def tslot(w=.03, d=None, q=.004, e=.006, c=.0012):
    """Section of a slotted aluminium extrusion."""
    x, y = w / 2, (d or w) / 2; r = [(x, -y + c), (x, -q), (x - e, -q), (x - e, q), (x, q), (x, y - c)]; t = [(x - c, y), (q, y), (q, y - e), (-q, y - e), (-q, y), (-x + c, y)]; return r + t + [(-a, -b) for a, b in r + t]
def extr(m, p, q, w=.03, d=None, mat=BR, up=(0, 1, 0)):
    with m.at(aim(p, q, up)): m.extrude(tslot(w, d), (Vec(q) - Vec(p)).length, mat, 'y', ang=30)
def rr(w, d, r, y, x=0, z=0, seg=4): return [Vec((a + x, y, z - b)) for a, b in rect(w, d, r, seg)]
def loft(m, rings, mat, caps=(1, 1), ang=45):
    """Skin over rings of equal count that run counter-clockwise seen from above, bottom first."""
    n = len(rings[0]); V = [v for r in rings for v in r]; F = [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(len(rings) - 1) for i in range(n)]
    if caps[0]: F.append(tuple(range(n - 1, -1, -1)))
    if caps[1]: F.append(tuple((len(rings) - 1) * n + i for i in range(n)))
    m.mesh(V, F, mat, ang=ang)
def strut(m, a, b, r=.008):
    a, b = Vec(a), Vec(b); k = a.lerp(b, .58); m.tube([a, k], r, B, seg=10); m.tube([k, b], r * .45, BR, seg=8)
    for p in (a, b): m.blob(r * 1.1, B, *p, sub=1, amp=0)
def knurl(m, r, h, mat=PB, n=10): m.extrude([((r if i % 2 else r * .86) * cos(pi * i / n), (r if i % 2 else r * .86) * sin(pi * i / n)) for i in range(2 * n)], h, mat, 'y', b=.0015, ang=30)

# ---- steps
def steps(m, D, tops):
    n = len(tops); d = .25; W = .62; g = (D - n * d) / (n - 1); X = .272; top = tops[-1]; st = []
    for i, y in enumerate(tops):
        z1 = D - i * (d + g); z0 = z1 - d; p = [(z0, y - .030), (z0, y)]; k = z0 + .012
        while k < z1 - .062: p += [(k, y), (k + .0015, y - .0035), (k + .0055, y - .0035), (k + .007, y)]; k += .0125
        p += [(z1 - .050, y), (z1 - .050, y - .002), (z1 - .010, y - .002), (z1 - .010, y), (z1 - .004, y), (z1, y - .004), (z1, y - .034), (z1 - .006, y - .034), (z1 - .006, y - .016), (z0 + .006, y - .016), (z0 + .006, y - .030)]
        m.extrude(p, W - .012, BR, 'x', at=(-W / 2 + .006, 0, 0), ang=30); m.box(W - .014, .002, .0385, K, 0, y - .001, z1 - .030, b=0)
        for s in (-1, 1):
            m.extrude(rpoly([(z0, y - .037, .006), (z1, y - .037, .006), (z1, y, .006), (z0, y, .003)], 0, 3), .006, PB, 'x', at=(-W / 2 if s < 0 else W / 2 - .006, 0, 0), b=.0015); m.box(.024, .022, d - .03, B, s * X, y - .028, z0 + d / 2, b=.002)
            m.box(.006, .055, .045, B, s * (X + .006), y - .052, z0 + d / 2 - .01, b=.001); m.screw(s * (X + .009), y - .066, z0 + d / 2 - .01, .007, .005, BR, 'x' if s > 0 else '-x')
        st.append((y, [(-W / 2, z1), (W / 2, z1), (W / 2, z0 - (g if i < n - 1 else 0)), (-W / 2, z0 - (g if i < n - 1 else 0))]))   # what is walked on has no gap between two treads
    y0 = tops[0]; m.box(.56, .045, .028, B, 0, top - .062, .020, b=.003); m.box(.56, .10, .005, B, 0, top - .075, .0025, b=.001)
    for x in (-.2, 0, .2): m.screw(x, top - .108, .005, .009, .006, BR)
    for s in (-1, 1):
        x = s * X; e = 'x' if s > 0 else '-x'; a, b = (s * (X + .014), top - .070, .040), (s * (X + .014), y0 - .055, D - .040); m.beam(a, b, .007, .032, BR, b=.0015); a2, b2 = (s * (X - .017), top - .150, .040), (s * (X - .017), .115, D - .040); m.beam(a2, b2, .006, .024, BR, b=.0015)
        for p in (a, b): m.screw(p[0] + s * .0035, p[1], p[2], .010, .007, BR, e)
        for z, h in ((D - .040, y0 - .042), (.040, top - .075)):
            m.box(.026, h - .085, .026, B, x, .085, z, b=.002, base=True); m.box(.019, .08, .019, BR, x, .018, z, b=.0015, base=True); m.extrude(rpoly(rect(.052, .044, .012, 3)), .020, K, 'y', at=(x, 0, z), b=.003); m.box(.032, .020, .032, PB, x, .088, z, b=.003); m.cyl(.005, .004, BR, x - .002, .125, z + .013, seg=8, axis='z', b=0)
    for z in (D - .040, .040): m.cyl(.008, 2 * X, BR, -X, .112, z, seg=10, axis='x', b=0)
    fl = round(top + tops[0], 3); m.meta['treads'] = [[y] + [round(c, 4) for q in p for c in q] for y, p in st]; m.meta['steps'] = [dict(y=y, poly=[[round(c, 4) for c in q] for q in p]) for y, p in st]
    path = [[0, 0, round(D + .30, 3)]] + [[0, y, round(D - i * (d + g) - d / 2, 3)] for i, y in enumerate(tops)] + [[0, fl, -.30]]
    m.meta.update(rise=top, footprint=[-W / 2, 0, W / 2, D], entry=path[0], exit=path[-1], entryDir=[0, -1], exitDir=[0, -1], path=path, width=W, run=D, note='Under a sliding door: back at z=0, down towards +Z.')
@gear('stairs', 'wall', 'steps entry outside aluminium', proxy=300, top=.487)
def v_step_2(m): steps(m, .52, [.243, .487])
@gear('stairs', 'wall', 'steps entry outside aluminium', proxy=400, top=.61)
def v_step_3(m): steps(m, .78, [.203, .407, .61])

# ---- roof
@gear('roof', 'ceiling', 'fan vent', proxy=200, extra=dict(note='Seen from below, flush with the ceiling.'))
def v_fan(m):
    r = .176
    with m.at(R('X', 180)):   # built upwards from the ceiling, then turned over
        m.extrude(rect(.42, .42, .045, 5), .013, PW, 'y', b=.004, holes=[circle(r, 40)], ang=50); m.lathe([(r + .022, .012), (r + .018, .021), (r + .004, .026), (r - .004, .022), (r - .004, .0)], PW, 40, ang=50); m.lathe([(r, .0012), (0, .0012)], 'fan_dark', 40)
        for i in range(10):
            with m.at(R('Y', 36 * i)): m.grid(lambda u, v: ((.5 - u) * (.030 + .052 * v), .0085 + (u - .5) * .013, .038 + .122 * v + .010 * sin(pi * u)), 3, 3, PW, thick=.0015, ang=70)
        m.lathe([(.046, .003), (.046, .014), (.038, .017), (0, .018)], PW, 24); m.lathe([(r - .004, .0195), (0, .0195)], 'insect_net', 40)
        for a in (0, 45, 90, 135):
            with m.at(R('Y', a)): m.box(2 * r - .01, .002, .003, PW, 0, .0205, 0, b=0)
        ring(m, .10, .0014, PW, .0205, 32, 4); m.lathe([(.018, .019), (.018, .028), (.013, .030), (0, .030)], PB, 16)
        with m.at(T(.168, .012, .168), R('Y', 45)): m.extrude(rect(.062, .034, .008, 3), .003, PB, 'y', b=.001); [m.cyl(.0045, .002, PW, -.018 + .012 * k, .003, 0, seg=8, b=0) for k in range(4)]
        for x, z in ((-1, 1), (-1, -1), (1, -1)): m.cyl(.006, .002, BR, x * .180, .012, z * .180, seg=10, b=.0005)
@gear('roof', 'floor', 'fan vent outside', noproxy=True, extra=dict(note='Stands on the roof; the hood opens towards -X, the rear.'))
def v_fan_out(m):
    m.extrude(rect(.43, .43, .03, 4), .005, 'device_grey', 'y', b=.002); m.extrude(rect(.41, .41, .025, 4), .012, PW, 'y', b=.003, holes=[rect(.34, .34, .02, 3)]); m.extrude(rect(.372, .372, .03, 4), .066, PW, 'y', b=.004, holes=[rect(.350, .350, .02, 3)]); m.box(.352, .003, .352, PB, 0, .050, 0, b=0)
    for i in range(9): m.box(.350, .003, .003, PW, 0, .056, -.14 + i * .035, b=0)
    for a in (-1, 1):
        for b in (-1, 0, 1): m.screw(a * .197, .012, b * .15, .005, .003, BR, 'y'); m.screw(b * .15, .012, a * .197, .005, .003, BR, 'y')
    with m.at(T(.296, .058, 0), R('Z', -11.2)):   # hood, hinged at the front
        L = .608; c = -L / 2; loft(m, [rr(L - .006, .474, .05, .004, c), rr(L, .48, .053, .008, c), rr(L - .006, .474, .050, .018, c), rr(L - .05, .43, .06, .030, c), rr(L - .16, .33, .06, .037, c), rr(L - .34, .18, .05, .040, c)], 'lid_smoke', caps=(0, 1), ang=60)
        loft(m, [rr(L - .01, .47, .048, .006, c), rr(L - .02, .46, .044, .003, c)][::-1], PB, caps=(1, 0)); m.box(L - .10, .012, .010, PB, c, -.002, .20, b=.002); m.box(L - .10, .012, .010, PB, c, -.002, -.20, b=.002)
    for s in (-1, 1): m.beam((.10, .058, s * .190), (-.13, .135, s * .196), .005, .014, BR, b=.001); m.screw(.10, .058, s * .194, .006, .004, BR, 'z' if s > 0 else '-z'); m.box(.05, .022, .012, PB, .175, .064, s * .180, b=.003)
    m.cyl(.040, .05, PB, 0, .045, 0, seg=18, b=.006); cable(m, [(.19, .03, .1), (.215, .012, .13), (.21, .006, .19)], .004)

def rack(m, L):
    """Side plates with cut-outs, slotted cross bars every 0.45, feet, a curved fairing in front (+X)."""
    n = int((L - .34) / .45) + 1; xs = [-(n - 1) * .225 - .05 + .45 * i for i in range(n)]; zz = .672; x0, x1 = -L / 2, L / 2 - .10
    P = rpoly([(x0, .060, .012), (x1 - .02, .060, .02), (x1, .10, .03), (x1 - .07, .154, .05), (x0 + .05, .154, .05), (x0, .115, .02)], 0, 4); holes = [rpoly([(a + .075, .078), (a + .375, .078), (a + .355, .108), (a + .095, .108)], .012, 3) for a in xs if a + .39 < x1 - .06]
    for s in (-1, 1):
        m.extrude(P, .005, B, 'z', at=(0, 0, s * zz), center=True, holes=holes, b=.001); m.box(x1 - x0 - .14, .007, .022, B, (x0 + x1) / 2 - .01, .1565, s * (zz - .003), b=.002); m.box(x1 - x0 - .06, .005, .022, B, (x0 + x1) / 2 - .01, .0625, s * (zz - .010), b=.001)
        for a in xs:
            for k in (-.011, .011): m.screw(a + k, .126, s * (zz + .0025), .0055, .004, BR, 'z' if s > 0 else '-z')
        for a in xs[::2] + ([xs[-1]] if n % 2 == 0 else []):   # feet: rubber, angle, bolt with a big washer
            m.extrude(rect(.085, .060, .012, 3), .008, K, 'y', at=(a + .06, 0, s * .650), b=.002); m.box(.075, .006, .052, B, a + .06, .011, s * .650, b=.0015); m.box(.075, .078, .006, B, a + .06, .046, s * .668, b=.0015); m.beam((a + .06, .012, s * .632), (a + .06, .06, s * .666), .006, .012, B, b=.001)
            m.cyl(.013, .003, BR, a + .06, .014, s * .640, seg=12, b=0); m.screw(a + .06, .017, s * .640, .008, .006, BR, 'y'); m.screw(a + .035, .066, s * .671, .006, .004, BR, 'z' if s > 0 else '-z'); m.screw(a + .085, .066, s * .671, .006, .004, BR, 'z' if s > 0 else '-z')
    for a in xs: extr(m, (a, .124, -zz + .003), (a, .124, zz - .003), .045, .024, up=(0, 1, 0)); m.box(.0065, .002, 2 * zz - .02, PB, a, .1305, 0, b=0)
    bow = lambda v: .055 * abs(2 * v - 1) ** 2.4
    m.grid(lambda u, v: (L / 2 - .004 - bow(v) - .105 * u ** 1.7, .012 + .140 * u, (.5 - v) * 1.36), 6, 20, B, thick=.004, ang=60); m.tube([(L / 2 - .006 - bow(k / 20), .010, (.5 - k / 20) * 1.35) for k in range(21)], .006, K, seg=6)
    for z in (-.45, 0, .45): m.beam((L / 2 - .10, .070, z), (xs[-1], .112, z), .025, .005, B, b=.001); m.screw(L / 2 - .040, .102, z, .006, .006, BR, 'y')
    m.meta.update(top=.136, note=f'Fairing at +X. Panels and decks stand on the cross bars at y=0.136, between z=-0.66 and 0.66.')
@gear('roof', 'floor', 'rack outside', noproxy=True)
def v_rack_300(m): rack(m, 3.0)
@gear('roof', 'floor', 'rack outside', noproxy=True)
def v_rack_400(m): rack(m, 4.0)
@gear('roof', 'floor', 'solar outside', noproxy=True, extra=dict(note='Lies flat, underside of the frame at y=0.'))
def v_solar_175(m):
    w, d, t, f = 1.48, .67, .035, .012; m.box(w - .01, .005, d - .01, PB, 0, t - .0065, 0, b=0); p = .1610; y = t - .0036; q = .0775; c = .012
    for i in range(9):
        for j in range(4):
            x, z = (i - 4) * p, (j - 1.5) * p; o = [(-q + c, q), (q - c, q), (q, q - c), (q, -q + c), (q - c, -q), (-q + c, -q), (-q, -q + c), (-q, q - c)]; m.mesh([(x + a, y, z + b) for a, b in o], [tuple(range(8))], 'pv_cell')
    for j in range(4):
        for k in range(5): m.box(8.95 * p, .0003, .0011, BR, 0, y + .0002, (j - 1.5) * p + (k - 2) * .030, b=0)
    for s in (-1, 1):
        m.box(w, t, f, B, 0, t / 2, s * (d - f) / 2, b=.0015); m.box(f, t, d - 2 * f, B, s * (w - f) / 2, t / 2, 0, b=.0015); m.box(w - .02, .002, .028, B, 0, .001, s * (d / 2 - .016), b=0)
        for x in (-.45, .45): m.box(.05, .012, .003, BR, x, .016, s * (d / 2 - .0008), b=.0005)
    m.box(.12, .018, .08, PB, .60, .018, 0, b=.003); [cable(m, [(.56, .015, s * .03), (.45, .010, s * .06), (.25, .008, s * .10)], .003, n=4) for s in (-1, 1)]
@gear('roof', 'floor', 'solar outside', noproxy=True, extra=dict(note='A house-size panel of 108 half cells. Lies flat, underside of the frame at y=0.'))
def v_solar_430(m):
    w, d, t, f = 1.722, 1.134, .030, .011; m.box(w - .01, .005, d - .01, PB, 0, t - .0065, 0, b=0); px, pz = .0932, .1842; y = t - .0036; a, b, c = .0455, .0911, .008
    for i in range(18):
        for j in range(6):
            x = (i - 8.5) * px + (.006 if i > 8 else -.006); z = (j - 2.5) * pz; k = 1 if i % 2 else -1; o = [(-a, b), (a - c, b), (a, b - c), (a, -b + c), (a - c, -b), (-a, -b)]; o = o if k > 0 else [(-u, -v) for u, v in o]; m.mesh([(x + u, y, z + v) for u, v in o], [tuple(range(6))], 'pv_cell')
    for j in range(6):
        for k in range(9): m.box(17.9 * px, .0003, .0006, BR, 0, y + .0002, (j - 2.5) * pz + (k - 4) * .0202, b=0)
    for s in (-1, 1):
        m.box(w, t, f, B, 0, t / 2, s * (d - f) / 2, b=.0015); m.box(f, t, d - 2 * f, B, s * (w - f) / 2, t / 2, 0, b=.0015); m.box(w - .02, .002, .030, B, 0, .001, s * (d / 2 - .016), b=0)
    m.box(.09, .016, .06, PB, .0, .018, 0, b=.003); [cable(m, [(.05 * s, .015, 0), (.25 * s, .010, .03), (.45 * s, .008, .05)], .003, n=4) for s in (-1, 1)]
@gear('roof', 'floor', 'deck outside wood', noproxy=True, top=.03, extra=dict(note='Slats along X on three aluminium battens.'))
def v_deck_120(m):
    n = 13; p = 1.311 / n
    for x in (-.52, 0, .52): m.box(.050, .010, 1.28, BR, x, .005, 0, b=.0015)
    for i in range(n):
        z = (i - (n - 1) / 2) * p; m.box(1.20, .020, p - .011, 'lib_wood_deck', 0, .020, z, b=.0025)
        for x in (-.52, 0, .52): [m.screw(x, .0293, z + s * .028, .0042, .0006, BR, 'y') for s in (-1, 1)]
@gear('roof', 'floor', 'air conditioner cooling outside', noproxy=True, extra=dict(note='Front towards +X.'))
def v_ac_roof(m):
    R0 = [(.012, -.465, .465, .305, .06), (.020, -.482, .482, .322, .08), (.050, -.490, .490, .330, .085), (.080, -.489, .478, .328, .085), (.120, -.482, .440, .316, .09), (.160, -.466, .375, .296, .10), (.192, -.440, .290, .268, .11), (.213, -.405, .190, .232, .11), (.225, -.350, .080, .180, .10), (.2285, -.290, .000, .130, .08)]
    loft(m, [rr(b - a, 2 * h, r, y, (a + b) / 2, seg=7) for y, a, b, h, r in R0], PW, ang=60); m.extrude(rect(.86, .56, .05, 4), .014, K, 'y')
    for y, o in ((.052, .0012),): loft(m, [rr(.98 + 2 * o - .003, .66 + 2 * o - .003, .085, y + k, 0, seg=7) for k in (0, .0045)], PB, caps=(0, 0))
    for s in (-1, 1):   # side grilles follow the slope
        with m.at(T(-.21, .126, s * .3125), R('X', -s * 24)): m.box(.40, .062, .006, PB, 0, 0, 0, b=.002); [m.box(.392, .0045, .010, PW, 0, -.024 + k * .012, s * .003, b=.0012) for k in range(5)]; [m.box(.006, .06, .011, PW, x, 0, s * .003, b=.001) for x in (-.1, .1)]
        for x in (-.40, .36): m.screw(x, .034, s * .3275, .006, .003, BR, 'z' if s > 0 else '-z')
    with m.at(T(-.4785, .118, 0), R('Z', -9)): m.box(.006, .070, .42, PB, 0, 0, 0, b=.002); [m.box(.010, .0045, .412, PW, -.003, -.027 + k * .0135, 0, b=.0012) for k in range(5)]
    with m.at(T(-.145, .2262, 0)): m.cyl(.105, .003, PB, 0, 0, 0, seg=28, b=0); [ring(m, .022 + .0165 * k, .0018, PW, .0022, 28, 4) for k in range(6)]; [m.box(.205, .002, .004, PW, 0, .0026, 0, b=0) if a == 0 else m.at(R('Y', a)).__enter__().box(.205, .002, .004, PW, 0, .0026, 0, b=0) and m.stack.pop() for a in (0, 60, 120)]
    for s in (-1, 1): m.tube([(.33, .1755, s * .10), (.29, .1885, s * .10), (.12, .2175, s * .10), (.08, .2205, s * .10)], .010, PW, seg=8)
@gear('roof', 'floor', 'antenna internet outside', noproxy=True)
def v_dish_flat(m):
    w, d = .59, .38; loft(m, [rr(w - .03, d - .03, .030, .012), rr(w - .004, d - .004, .036, .017), rr(w, d, .038, .024), rr(w - .002, d - .002, .037, .031), rr(w - .012, d - .012, .033, .0362), rr(w - .06, d - .06, .02, .0385), rr(w - .30, d - .24, .01, .040)], PW, ang=60)
    loft(m, [rr(w + .0006, d + .0006, .038, .0205), rr(w + .0010, d + .0010, .038, .0222)], PB, caps=(0, 0))
    for i in range(13): m.box(.46, .009, .004, 'device_grey', 0, .0085, -.12 + i * .02, b=.001)
    for sx in (-1, 1):
        for sz in (-1, 1): m.box(.034, .004, .05, B, sx * .245, .002, sz * .150, b=.001); m.box(.028, .012, .028, B, sx * .245, .009, sz * .145, b=.002); m.screw(sx * .245, .004, sz * .166, .005, .004, BR, 'y')
    m.box(.045, .014, .020, PB, -.21, .012, .178, b=.003)
    cable(m, [(-.23, .012, .15), (-.262, .008, .12), (-.28, .006, .02), (-.27, .006, -.10)], .0042)

# ---- awning
def cassette(m, out):
    W = 3.0; C = 'lib_paint_satin@b'; hs = [(0, 0), (.080, 0), (.080, .006), (.007, .006), (.007, .131), (.055, .132), (.096, .120), (.110, .100), (.110, .087), (.117, .087), (.118, .102, .01), (.103, .127, .02), (.057, .140, .03), (0, .140)]
    m.extrude(rpoly(hs, 0, 3), W - .05, C, 'x', at=(-W / 2 + .025, 0, 0), ang=35)
    for s in (-1, 1):
        x = -W / 2 if s < 0 else W / 2 - .026; m.extrude(rpoly([(0, 0), (.092, 0, .02), (.124, .030, .03), (.1255, .095, .03), (.105, .131, .02), (.057, .1402, .03), (0, .1402)], 0, 4), .026, PB, 'x', at=(x, 0, 0), b=.004); m.screw(s * W / 2 - s * .002, .070, .060, .012, .002, BR, 'x' if s > 0 else '-x', seg=10)
    for x in (-1.1, 0, 1.1): m.box(.10, .130, .004, B, x, .070, .0045, b=.001)
    m.cyl(.040 if out else .050, W - .06, 'lib_linen@c', -W / 2 + .03, .066, .058, seg=18, axis='x', b=0)
def leadbar(m, z, y):
    """Front bar; (z,y) is its lower back edge, 0.05 deep and 0.082 high."""
    W = 3.0; m.extrude(rpoly([(z, y), (z + .034, y, .012), (z + .050, y + .030, .02), (z + .050, y + .066, .014), (z + .040, y + .082, .008), (z, y + .082, .004), (z, y + .062), (z + .006, y + .058), (z + .006, y + .046), (z, y + .042)], 0, 3), W - .05, 'lib_paint_satin@b', 'x', at=(-W / 2 + .025, 0, 0), ang=35)
    for s in (-1, 1): m.extrude(rpoly([(z, y), (z + .034, y, .012), (z + .050, y + .030, .02), (z + .050, y + .066, .014), (z + .040, y + .082, .008), (z, y + .082, .004)], 0, 3), .026, PB, 'x', at=(-W / 2 if s < 0 else W / 2 - .026, 0, 0), b=.003)
@gear('awning', 'wall', 'shade outside closed', tints={'b': '#3b3e41', 'c': '#5f7068'}, proxy=200, extra=dict(note='The awning rolled in. Origin at the middle of its lower back edge.'))
def v_awning_case_300(m): cassette(m, False); leadbar(m, .080, .004)
@gear('awning', 'wall', 'shade outside', tints={'a': '#e6dfd0', 'b': '#3b3e41', 'c': '#5f7068'}, proxy=420, extra=dict(ground=AWG, note='Origin at the middle of the lower back edge of the case; the feet of the legs are at y=-2.31, 1.95 below the front edge of the cloth, which slopes 12 degrees.'), same={G: BR, B: PB})
def v_awning_300(m):
    cassette(m, True); zf, yf = 2.245, -.437; leadbar(m, zf, yf); a = Vec((0, .100, .080)); b = Vec((0, yf + .076, zf + .004)); W = 2.90
    f = lambda x: lambda u, v: (x[0] + (x[1] - x[0]) * u, a.y + (b.y - a.y) * v - .022 * sin(pi * v) - .003 * sin(pi * v) * cos((x[0] + (x[1] - x[0]) * u) * 9), a.z + (b.z - a.z) * v)
    n = 7; p = W / (n + (n - 1) * .42); x = -W / 2
    for i in range(2 * n - 1): q = p if i % 2 == 0 else p * .42; g = f((x, x + q)); m.grid(lambda u, v: g(u, 1 - v), 2, 9, 'lib_linen@c' if i % 2 == 0 else 'lib_linen@a', thick=.0016, ang=70); x += q
    for s in (-1, 1):
        S0, E, W1 = Vec((s * 1.36, .035, .090)), Vec((s * .86, -.215, 1.13)), Vec((s * 1.24, yf + .030, zf - .006))
        for p0, p1 in ((S0, E), (E, W1)): m.tube([p0, p1], 1, BR, prof=rpoly(rect(.026, .040), .009, 2), up=(0, 1, 0), ang=40)
        for j, r in ((S0, .026), (E, .027), (W1, .022)): m.cyl(r, .056, PB, j.x, j.y - .028, j.z, seg=14, b=.004)
        m.tube([E + Vec((0, .024, 0)), W1 + Vec((0, .026, 0))], .003, B, seg=5)
        x = s * 1.40; z = zf + .022; y0 = AWG; m.box(.030, .050, .034, PB, x, yf - .014, z, b=.005); m.cyl(.0145, 1.06, BR, x, yf - 1.08, z, seg=12, b=0); m.cyl(.0112, yf - 1.05 - y0 - .02, BR, x, y0 + .02, z, seg=10, b=0)
        m.cyl(.021, .055, PB, x, yf - 1.10, z, seg=12, b=.004); m.box(.012, .044, .030, PB, x, yf - 1.075, z + .020, b=.003); m.cyl(.018, .035, PB, x, y0 + .010, z, seg=12, b=.004); m.extrude(rpoly(rect(.10, .060, .014, 3)), .010, PB, 'y', at=(x, y0, z - .005), b=.003)
        for k in (-1, 1): m.tube([(x + k * .034, y0 + .008, z - .005), (x + k * .036, y0 + .060, z - .005), (x + k * .036 + .012, y0 + .064, z - .005)], .003, G, seg=5)

# ---- on the rear doors
@gear('carrier', 'wall', 'ladder rear outside', proxy=200)
def v_ladder_rear(m):
    X, z = .1665, .0865
    for s in (-1, 1):
        x = s * X; m.tube(fillet([(x, .026, .004), (x, .026, z), (x, 1.724, z), (x, 1.724, .004)], .055, 5), .0132, BR, seg=12)
        for y in (.026, 1.724): m.extrude(rect(.050, .052, .010, 3), .005, K, at=(s * .1535, y, 0), b=.001); m.extrude(rect(.046, .048, .009, 3), .005, BR, at=(s * .1535, y, .004), b=.0015); m.screw(s * .1355, y + .013, .009, .006, .004, G); m.screw(s * .1355, y - .013, .009, .006, .004, G)
        for y in (.62, 1.16): m.cyl(.0165, .034, PB, x, y - .017, z, seg=12, b=.003); m.box(.014, .022, z - .012, BR, x, y, z / 2 - .002, b=.002); m.extrude(rect(.026, .060, .008, 3), .006, K, at=(s * .165, y, 0), b=.001); m.screw(s * .165, y + .020, .006, .005, .004, G); m.screw(s * .165, y - .020, .006, .005, .004, G)
    for i in range(6):
        y = .215 + i * .262; m.tube([(-X, y, z), (X, y, z)], 1, BR, prof=rpoly(rect(.030, .022), .009, 3), up=(0, 1, 0), caps=False, ang=50); m.box(.255, .0045, .020, K, 0, y + .0118, z, b=.0015)
        for k in range(12): m.box(.005, .003, .019, K, -.115 + k * .0209, y + .0146, z, b=0)
@gear('carrier', 'wall', 'box storage rear outside', proxy=300)
def v_carrier_box(m):
    zb, w, y0, h = .050, .80, .045, .575; cy = y0 + h / 2
    for s in (-1, 1): m.box(.040, .56, .022, B, s * .27, .0, .013, b=.003, base=True); m.box(.036, .036, .27, B, s * .27, .026, .150, b=.003); [m.box(.075, .05, .008, B, s * .27, y, .006, b=.002) for y in (.10, .47)]; [m.screw(s * .27 + k * .028, y, .010, .0065, .005, BR) for y in (.10, .47) for k in (-1, 1)]
    for y in (.16, .42): m.box(.58, .036, .024, B, 0, y, .036, b=.003)
    m.extrude(rect(w, h, .035, 5, 0, cy), .268, BR, at=(0, 0, zb), b=.008, ang=40, grain='x'); m.extrude(rect(w - .016, h - .016, .030, 4, 0, cy), .008, K, at=(0, 0, zb + .266)); zd = zb + .272; m.extrude(rect(w - .004, h - .004, .034, 5, 0, cy), .022, BR, at=(0, 0, zd), b=.007, ang=40, grain='x')
    for k in range(3): m.extrude(rect(w - .16, .050, .024, 5, 0, cy - .155 + k * .125), .005, BR, at=(0, 0, zd + .0205), b=.0042, ang=60)
    for s in (-1, 1):
        with m.at(T(s * .27, cy + .215, zd + .0205)): m.extrude(rect(.115, .075, .012, 3), .004, B, b=.0015); m.extrude(rect(.095, .055, .009, 3), .001, PB, at=(0, 0, .0036)); m.box(.070, .015, .008, BR, 0, 0, .0085, b=.003); m.cyl(.009, .006, BR, 0, 0, .004, seg=12, axis='z')
        with m.at(T(s * (w / 2 - .002), cy + .04, zb + .14), R('Y', 90 * s)): m.box(.13, .05, .003, B, 0, 0, 0, b=.001)
    for x in (-.24, .24): m.cyl(.0065, .11, BR, x - .055, y0 + .004, zd + .003, seg=10, axis='x'); m.box(.10, .035, .003, BR, x, y0 + .022, zd + .0215, b=.001); [m.screw(x + k * .032, y0 + .026, zd + .023, .004, .002, G) for k in (-1, 0, 1)]
    m.meta['note'] = 'Hangs on the rear door; frame against z=0.'

def mtb(m):
    """Hardtail riding towards +X in the plane z=0, wheels on y=0; bars cut to 0.48."""
    F = 'lib_paint_satin@c'; r = .355; ra, fa = Vec((-.52, r, 0)), Vec((.52, r, 0)); bb = Vec((-.095, .325, 0)); st = Vec((-.225, .700, 0)); hb = Vec((.318, .762, 0)); ht = hb + Vec((-.047, .100, 0)); up = (ht - hb).normalized(); z = lambda q: Vec((0, 0, q))
    for c in (ra, fa):
        with m.at(T(*c)): wheel(m, r - .003, .027, rim=.020, hw=.11, spokes=24, seg=40, tread=7)
        with m.at(T(c.x, c.y, -.040), R('X', 90)): m.lathe([(.058, -.001), (.083, -.001), (.083, .001), (.058, .001), (.058, -.001)], BR, 28); [m.at(R('Y', 72 * k)).__enter__().box(.050, .002, .008, B, .036, 0, 0, b=0) and m.stack.pop() for k in range(5)]
    for k in range(48):   # tyre knobs
        a = 2 * pi * k / 48
        for c in (ra, fa):
            with m.at(T(*c), R('Z', math.degrees(a))): m.box(.006, .014, .020, K, r - .003, 0, .009 * (-1) ** k, b=0)
    m.tube([bb, st], .0165, F, seg=12); m.tube([st + Vec((.012, -.03, 0)), ht + Vec((.005, -.030, 0))], .0170, F, seg=12); m.tube(spline([bb, bb.lerp(hb, .5) + Vec((.01, -.012, 0)), hb + Vec((-.004, .016, 0))], 4), .0235, F, seg=12); m.tube([hb, ht], .0235, F, seg=14); m.cyl(.022, .078, B, bb.x, bb.y, -.039, seg=14, axis='z')
    for s in (-1, 1):
        m.tube(spline([bb + z(s * .022), bb.lerp(ra, .35) + z(s * .046), ra + z(s * .066)], 4), .0105, F, seg=8); m.tube([st + Vec((.004, -.05, s * .012)), ra + Vec((0, .012, s * .064))], .0075, F, seg=8); c = hb - up * .030 + z(s * .054); e = fa + z(s * .058); k = c.lerp(e, .42); m.tube([c + up * .012, k], .0165, BR, seg=12); m.tube([k, e - (e - c).normalized() * .004], [.0225, .0195], B, seg=12); m.cyl(.0245, .014, B, k.x, k.y - .007, k.z, seg=12)
        m.cyl(.008, .014, BR, ra.x, ra.y, s * .068 - (.014 if s < 0 else 0), seg=8, axis='z'); m.cyl(.008, .012, BR, fa.x, fa.y, s * .066 - (.012 if s < 0 else 0), seg=8, axis='z')
    c = hb - up * .030; m.box(.044, .034, .150, B, c.x, c.y, 0, b=.010); tp = ht + up * .020; m.tube([ht, tp], .0185, B, seg=12); hc = tp + Vec((.050, .010, 0)); m.tube([tp - up * .004, hc], .0185, B, seg=10)
    m.tube(spline([hc + Vec((-.030, .034, -.236)), hc + Vec((-.012, .030, -.13)), hc + z(-.04), hc + z(.04), hc + Vec((-.012, .030, .13)), hc + Vec((-.030, .034, .236))], 5), .0125, B, seg=10)
    for s in (-1, 1): m.tube([hc + Vec((-.018, .0325, s * .145)), hc + Vec((-.031, .034, s * .240))], .0168, K, seg=10); m.box(.026, .020, .022, B, hc.x - .006, hc.y + .028, s * .128, b=.005); m.tube([hc + Vec((.014, .020, s * .122)), hc + Vec((.018, .012, s * .200))], .004, BR, seg=6); m.tube(spline([hc + Vec((.012, .026, s * .12)), hc + Vec((.075, .01, s * .06)), hc + Vec((.060, -.10, s * .02)), hb + Vec((.018, .02, s * .024))], 4), .0025, B, seg=4)
    d = (st - bb).normalized(); m.tube([st, st + d * .115], .0135, B, seg=12); m.lathe([(.022, 0), (.022, .020), (.0145, .024)], B, 12, at=(st.x + .003, st.y - .010, 0)); sp = st + d * .130; V = [(-.135, .068), (-.09, .072), (-.03, .048), (.03, .024), (.10, .018), (.135, .013)]
    with m.at(T(sp.x, sp.y, 0)): m.extrude(rpoly(V + [(.142, 0)] + [(x, -q) for x, q in reversed(V)] + [(-.140, 0)], .012, 2), .034, PB, 'y', b=.011, ang=60); [m.tube([(-.09, .002, s * .024), (.0, -.010, s * .020), (.10, .004, s * .010)], .0035, BR, seg=6) for s in (-1, 1)]
    with m.at(T(bb.x, bb.y, .050), R('X', 90)): m.lathe([(.050, -.0015), (.070, -.0015), (.073, 0), (.070, .0015), (.050, .0015)], B, 28, ang=30); m.cyl(.021, .012, B, 0, -.006, 0, seg=14); [m.beam((0, 0, 0), (.066 * cos(a), 0, .066 * sin(a)), .014, .004, B, b=.001) for a in (.3, 1.87, 3.44, 5.01)]
    for s, a in ((1, -.45), (-1, pi - .45)): e = bb + Vec((.170 * cos(a), .170 * sin(a), s * .070)); m.beam(bb + z(s * .070), e, .022, .013, B, b=.004, up=(0, 0, 1)); m.box(.095, .016, .080, PB, e.x, e.y, s * .118, b=.004)
    with m.at(T(ra.x, ra.y, .044), R('X', 90)): m.lathe([(.020, -.014), (.066, -.014), (.066, -.011), (.052, -.006), (.052, -.002), (.038, .003), (.038, .007), (.020, .012)], BR, 20, ang=25)
    c = []; rc, rs = .072, .040; dx = bb - ra; L = dx.length; al = math.asin((rc - rs) / L); ba = math.atan2(dx.y, dx.x)
    for k in range(11): t = ba + pi / 2 + al - (pi + 2 * al) * k / 10; c.append((bb.x + rc * cos(t), bb.y + rc * sin(t), .049))
    for k in range(8): t = ba - pi / 2 - al - (pi - 2 * al) * k / 7; c.append((ra.x + rs * cos(t), ra.y + rs * sin(t), .049))
    m.tube(c, 1, B, prof=rect(.006, .007), closed=True, up=(0, 0, 1), ang=30); m.box(.026, .085, .014, B, ra.x + .022, ra.y - .085, .052, b=.004)
@gear('carrier', 'wall', 'bike rear outside sport', tints={'c': '#b5552b'}, proxy=500, extra=dict(note='One bike on a rear-door carrier; frame against z=0.'))
def v_carrier_bike(m):
    zb, yt = .260, .110
    with m.at(T(0, yt, zb)): mtb(m)
    for s in (-1, 1): m.tube(fillet([(s * .30, .0125, .400), (s * .30, .0125, .020), (s * .30, .74, .020)], .05, 5), .0125, BR, seg=10); [m.box(.050, .045, .010, PB, s * .30, y, .007, b=.003) for y in (.16, .60)]; [m.screw(s * .30 + k * .019, y, .012, .005, .004, BR) for y in (.16, .60) for k in (-1, 1)]; m.box(.034, .060, .070, PB, s * .30, .048, zb, b=.004); m.cyl(.015, .02, K, s * .30, .0125, .395, seg=10, axis='z', b=.003)
    for y in (.30, .72): m.cyl(.0125, .60, BR, -.30, y, .020, seg=10, axis='x', b=0)
    m.extrude([(-.042, .066), (-.042, .030), (.042, .030), (.042, .066), (.038, .066), (.026, .0355), (-.026, .0355), (-.038, .066)], 1.42, BR, 'x', at=(-.71, .044, zb), ang=25)
    for s in (-1, 1): m.box(.012, .044, .088, PB, s * .712, .092, zb, b=.004)
    m.tube([(.06, .72, .022), (.075, .665, .205)], .0105, BR, seg=10); m.box(.040, .055, .030, PB, .06, .72, .028, b=.006); m.box(.062, .064, .052, PB, .078, .640, .232, b=.010); m.at(T(.06, .753, .030)).__enter__(); knurl(m, .020, .020); m.stack.pop()
    for x in (-.52, .52):   # ratchet straps over the rims
        strap(m, [(x - .02, .080, zb + .044), (x - .02, .169, zb + .036), (x - .02, .194, zb), (x - .02, .169, zb - .036), (x - .02, .080, zb - .044)], .022, WEB, up=(0, 0, 1)); buckle(m, T(x - .02, .119, zb + .042), w=.028)

# ---- electrics and water
def battery(m, x, z, y0=.015):
    w, h, d = .262, .205, .172
    with m.at(T(x, y0, z)):
        loft(m, [rr(w - .008, d - .008, .010, 0), rr(w - .002, d - .002, .012, .006), rr(w - .002, d - .002, .012, h - .034)], PW, ang=40); loft(m, [rr(w, d, .013, h - .036), rr(w, d, .013, h - .012), rr(w - .010, d - .010, .010, h - .006)], PB, ang=40); m.box(w - .05, .062, .001, PB, 0, .105, d / 2, b=0); m.box(w - .05, .006, .0014, RED, 0, .067, d / 2, b=0)
        for s in (-1, 1):
            m.cyl(.011, .010, BR, s * .095, h - .007, .045, seg=12); m.box(.034, .015, .036, RED if s < 0 else PB, s * .095, h + .006, .045, b=.004)
        m.tube(fillet([(-.055, h - .010, -.03), (-.055, h + .006, -.03), (.055, h + .006, -.03), (.055, h - .010, -.03)], .008, 3), .004, WEB, seg=6)
@gear('energy', 'floor', 'electric battery inside', proxy=400, top=.62, extra=dict(note='Back at z=0, front towards +Z.'), same={K: PB, WEB: PB, 'device_grey': BR, 'hose_blue': PB})
def v_electric_80(m):
    w, h, d, t = .80, .62, .42, .015; m.box(w, t, d - .001, PLY, 0, h - t / 2, d / 2, b=.0015, grain='x'); m.box(w - 2 * t, t, d - .02, PLY, 0, t / 2, d / 2 - .008, b=.001, grain='x'); m.box(w - 2 * t, h - 2 * t, .009, PLY, 0, h / 2, .0045, b=0, grain='x')
    for s in (-1, 1): m.box(t, h - t, d - .001, PLY, s * (w - t) / 2, (h - t) / 2, d / 2, b=.0015, grain='y'); [m.box(.0012, .012, .075, PB, s * (w / 2 - .0003), .42 + k * .026, .20, b=0) for k in range(5)]
    b = .036; m.extrude(rect(w - 2 * t, h - 2 * t + .015, 0, 1, 0, (h - t) / 2), .015, PLY, at=(0, 0, d - .018), b=.0015, holes=[rect(w - 2 * t - 2 * b, h - 2 * t - 2 * b, .018, 4, 0, h / 2)], grain='x'); m.box(w - .07, h - .07, .004, 'glass_sheet', 0, h / 2, d - .021, b=0)
    for x in (-.35, 0, .35):
        for y in (.030, h - .032): m.screw(x, y, d - .0032, .006, .002, BR, seg=10)
    for y in (.20, .42): m.screw(-.367, y, d - .0032, .006, .002, BR, seg=10); m.screw(.367, y, d - .0032, .006, .002, BR, seg=10)
    zb = .235; battery(m, -.225, zb); battery(m, .055, zb); strap(m, [(-.37, .017, zb + .02), (-.362, .223, zb + .02), (.192, .223, zb + .02), (.196, .017, zb + .02)], .025, WEB, up=(0, 0, 1)); m.box(.03, .006, .036, BR, -.085, .2265, zb + .02, b=.001)
    with m.at(T(-.205, .305, .010)):   # inverter: finned extrusion, end plate with sockets
        W, HH, D = .310, .205, .085; m.box(W - .012, HH - .02, D - .006, 'device_grey', 0, HH / 2, D / 2, b=.002); [m.box(W - .012, .0035, D, 'device_grey', 0, .006 + k * (HH - .012) / 15, D / 2 + .004, b=.0008) for k in range(16)]
        for s in (-1, 1): m.box(.010, HH, D + .008, PB, s * (W / 2 - .005), HH / 2, D / 2 + .004, b=.002)
        m.box(.115, .085, .006, PB, .055, HH / 2, D + .009, b=.002); [m.lathe([(.017, 0), (.0155, .001), (.0145, -.003), (0, -.003)], PW, 16) and m.stack.pop() for q in (-.026, .026) if m.at(T(.055 + q, HH / 2 + .012, D + .012), R('X', 90)).__enter__()]; m.box(.010, .0045, .002, RED, .055, HH / 2 - .028, D + .0125, b=0); m.box(.018, .010, .004, PW, .020, HH / 2 - .028, D + .012, b=.001)
    with m.at(T(.065, .395, .010)):   # charge controller
        [m.box(.150, .006, .034, 'device_grey', 0, .006 + k * .0125, .017, b=.001) for k in range(12)]; m.box(.154, .148, .028, PB, 0, .074, .040, b=.005); m.box(.004, .004, .001, RED, -.045, .118, .0545, b=0); m.box(.060, .032, .0014, 'device_grey', .010, .104, .0543, b=0); m.box(.120, .020, .012, 'device_grey', 0, .014, .048, b=.002); [m.screw(-.045 + k * .018, .014, .054, .0035, .001, BR) for k in range(6)]
    for y, c in ((.520, RED), (.465, K)):   # bus bars on stand-offs
        m.box(.165, .022, .004, BR, .272, y, .040, b=.001); [m.cyl(.008, .030, PB, .272 + s * .074, y, .009, seg=8, axis='z', b=0) for s in (-1, 1)]; [m.screw(.214 + k * .029, y, .042, .0065, .006, BR) for k in range(5)]
    m.box(.150, .100, .024, PB, .272, .345, .021, b=.003); [(m.box(.013, .019, .012, RED if k % 3 == 0 else 'hose_blue' if k % 3 == 1 else PW, .216 + k * .0225, .345 + r * .024, .038, b=.001)) for k in range(6) for r in (-1, 1)]
    with m.at(T(.052, .325, .010), R('X', 90)): m.lathe([(.036, 0), (.036, .020), (.030, .026), (0, .026)], PB, 20); m.box(.013, .018, .050, RED, 0, .034, 0, b=.004); m.cyl(.019, .010, RED, 0, .024, 0, seg=16)
    bt = .236; R1 = [(-.320, bt - .01, zb + .045), (-.320, .262, zb + .02), (-.24, .268, .16), (-.06, .272, .06), (.020, .300, .032)]; cable(m, R1, .0065, RED); cable(m, [(.085, .330, .030), (.150, .37, .045), (.165, .47, .055), (.205, .520, .050)], .0065, RED); cable(m, [(.150, bt - .01, zb + .045), (.165, .270, zb), (.182, .33, .09), (.185, .42, .055), (.212, .465, .050)], .0065, K)
    cable(m, [(-.130, bt - .01, zb + .045), (-.115, .258, zb + .040), (-.055, .258, zb + .040), (-.040, bt - .01, zb + .045)], .0060, K); cable(m, [(.243, .520, .050), (.225, .572, .055), (.0, .580, .055), (-.060, .555, .05), (-.050, .50, .05)], .0060, RED); cable(m, [(.243, .465, .050), (.198, .50, .06), (.165, .562, .058), (.0, .566, .068), (-.044, .53, .060), (-.050, .46, .055)], .0060, K)
    for k in range(6): cable(m, [(.216 + k * .0225, .300, .034), (.216 + k * .0225, .272, .040), (.245 + k * .010, .245, .040), (.262 + k * .005, .20, .035)], .0022, RED if k % 2 else K, seg=5, n=3)
    loom(m, [(.275, .225, .035), (.278, .14, .032), (.285, .075, .035), (.330, .045, .05), (.384, .045, .06)], .013); loom(m, [(.02, .404, .056), (.015, .384, .058), (-.035, .38, .050), (-.040, .45, .040), (-.040, .59, .035), (-.12, .597, .035), (-.384, .597, .035)], .009); [m.box(.034, .008, .034, BR, x, .597, .030, b=.001) for x in (-.15, -.30)]
    m.extrude(rect(.115, .085, .008, 3, .285, .118), .030, 'device_grey', at=(0, 0, .15), b=.003); m.box(.09, .004, .14, BR, .285, .073, .080, b=0)
@gear('water', 'floor', 'tank pump inside', proxy=360, extra=dict(note='Back at z=0, front towards +Z.'), same={PB: K, WEB: K, PW: 'tank_white', 'device_grey': BR, 'glass_tube': 'glass_bowl', RED: K})
def v_tank_80(m):
    m.box(.90, .015, .36, PLY, 0, .0075, .18, b=.0015); cx, w, d, z = -.120, .640, .322, .182; q = []
    for y, e, r in ((.015, .020, .035), (.022, .006, .045), (.040, 0, .05), (.110, 0, .05), (.118, .010, .048), (.128, .010, .048), (.136, 0, .05), (.262, 0, .05), (.270, .010, .048), (.280, .010, .048), (.288, 0, .05), (.352, 0, .05), (.374, .008, .045), (.385, .030, .035)): q.append(rr(w - 2 * e, d - 2 * e, r, y, cx, z, 5))
    loft(m, q, 'tank_white', ang=50); m.lathe([(.075, 0), (.075, .006), (.070, .008)], 'tank_white', 28, at=(cx - .12, .384, z)); m.at(T(cx - .12, .390, z)).__enter__(); knurl(m, .064, .024, PB, 18); m.cyl(.045, .006, PB, 0, .024, 0, seg=20, b=.002); m.stack.pop()
    for x in (cx - .23, cx + .20):
        zf, zk = z + d / 2 + .003, z - d / 2 - .003; strap(m, fillet([(x, .016, zf + .010), (x, .05, zf), (x, .386, zf), (x, .388, zk), (x, .016, zk)], .040, 4), .030, WEB, up=(0, 0, 1)); buckle(m, T(x, .200, zf), w=.040); m.box(.05, .005, .022, BR, x, .0175, zf + .004, b=.001); m.screw(x + .017, .020, zf + .006, .005, .003, BR, 'y')
    m.tube([(cx + .02, .05, z + d / 2 + .004), (cx + .02, .35, z + d / 2 + .004)], .005, 'glass_tube', seg=8); [m.box(.020, .020, .012, PB, cx + .02, y, z + d / 2 + .003, b=.003) for y in (.050, .350)]
    m.box(.215, .40, .015, PLY, .3425, .215, .0075, b=.001, grain='y'); X = .335
    with m.at(T(X - .085, .085, .070)):   # diaphragm pump
        m.box(.165, .006, .080, BR, .080, -.046, 0, b=.001); [m.cyl(.011, .012, K, x, -.070 + .015, s * .030, seg=8, b=.002) for x in (.02, .14) for s in (-1, 1)]; m.cyl(.034, .112, 'device_grey', .062, 0, 0, seg=20, axis='x', b=.005); m.box(.012, .070, .074, PB, .062, 0, 0, b=.003); m.extrude(rpoly(rect(.076, .078, .014, 3)), .060, PB, 'x', at=(0, 0, 0), b=.005); m.box(.026, .022, .030, PB, .03, .046, 0, b=.003); [m.cyl(.009, .035, PB, .030, .010, s * .036 - (.035 if s < 0 else 0), seg=10, axis='z') for s in (-1, 1)]
        for a in range(4): m.screw(-.0, .026 * (1 if a & 1 else -1), .026 * (1 if a & 2 else -1), .004, .003, BR, '-x')
    with m.at(T(X + .02, .20, .068)): m.lathe([(0, 0), (.022, .001), (.028, .008), (.030, .085), (.032, .088)], 'glass_bowl', 20, ang=60); m.lathe([(0, .008), (.018, .008), (.018, .085)], PW, 14); m.lathe([(.034, .084), (.036, .088), (.036, .108), (.028, .118), (0, .118)], PB, 20); m.box(.095, .024, .024, PB, 0, .102, 0, b=.004); m.box(.05, .040, .052, PB, 0, .118, -.030, b=.003)
    HB = 'hose_blue'; cable(m, [(cx + w / 2 - .004, .055, .10), (.235, .055, .115), (.258, .072, .125), (.272, .093, .128), (.280, .095, .105)], .0085, HB, 8); cable(m, [(.280, .095, .036), (.262, .10, .026), (.246, .16, .030), (.250, .29, .050), (.275, .302, .066), (.31, .302, .068)], .0085, HB, 8); cable(m, [(.400, .302, .068), (.425, .302, .070), (.432, .33, .068), (.430, .40, .060), (.430, .418, .060)], .0085, HB, 8)
    m.cyl(.018, .016, PB, cx + w / 2 - .003, .055, .10, seg=12, axis='x'); [m.lathe([(.0095, -.004), (.0105, -.004), (.0105, .004), (.0095, .004)], BR, 12, at=p) for p in ((.250, .20, .036), (.432, .345, .066))]; loom(m, [(cx + .16, .386, .11), (cx + .17, .404, .10), (cx + .22, .404, .07), (cx + .30, .39, .035), (cx + .36, .36, .03)], .013); cable(m, [(X + .08, .10, .06), (.435, .13, .035), (.44, .22, .022), (.436, .30, .02)], .003, RED); cable(m, [(X + .08, .09, .06), (.442, .12, .035), (.446, .22, .022), (.442, .30, .02)], .003)
matdef('tank_white', 'dfe3e2', .42)
@gear('energy', 'wall', 'heating vent inside', proxy=200)
def v_heater_vent(m):
    with m.at(T(0, .06, 0), R('X', 90)):
        m.lathe([(.0600, 0), (.0600, .005), (.0575, .009), (.0480, .014), (.0445, .014), (.0445, .004)], PB, 36, ang=40); m.lathe([(.0460, .0145), (.0452, .0155), (.0440, .0145)], BR, 36, ang=80); m.lathe([(.044, .003), (0, .003)], 'fan_dark', 28)
        with m.at(R('Z', 7), R('X', -8)):   # the ball turns in its ring
            m.lathe([(.0425, .008), (.0435, .018), (.0420, .030), (.0385, .040), (.0360, .0420), (.0345, .0400), (.0345, .010)], PB, 32, ang=50)
            for k in range(5):
                x = -.026 + k * .013; L = 2 * math.sqrt(.0345 ** 2 - x ** 2)
                with m.at(T(x, .030, 0), R('Z', 28)): m.box(.0022, .020, L, PB, 0, 0, 0, b=.0008)
            m.box(.066, .004, .005, PB, 0, .024, 0, b=.001); m.cyl(.0055, .010, BR, 0, .036, .0, seg=10, b=.002)
        for a in (45, 165, 285): m.screw(.053 * sin(rad(a)), .0112, .053 * cos(rad(a)), .0032, .0012, BR, 'y')

# ---- garage and hobbies
def crate(m, w, h, d, mat, *fr):
    """Stacking crate with ribs, rim and grip openings."""
    with m.at(*fr):
        m.extrude(rect(w - .016, d - .016, .016, 3), h - .004, mat, 'y', b=.001, holes=[rect(w - .023, d - .023, .013, 3)]); m.box(w - .022, .004, d - .022, mat, 0, .012, 0, b=0); m.extrude(rect(w, d, .020, 3), .016, mat, 'y', at=(0, h - .016, 0), b=.002, holes=[rect(w - .024, d - .024, .012, 3)]); m.extrude(rect(w - .004, d - .004, .018, 3), .007, mat, 'y', at=(0, h * .62, 0), b=.001, holes=[rect(w - .02, d - .02, .012, 3)])
        for s in (-1, 1):
            n = int(w / .062); [m.box(.004, h - .03, .007, mat, (k - (n - 1) / 2) * .062, .010, s * (d / 2 - .0055), b=.001, base=True) for k in range(n)]; n = int(d / .062); [m.box(.007, h - .03, .004, mat, s * (w / 2 - .0055), .010, (k - (n - 1) / 2) * .062, b=.001, base=True) for k in range(n)]
            m.extrude(rect(.115, .036, .014, 4, 0, h - .052), .003, mat, 'z', at=(0, 0, s * (d / 2 - .002)), center=True, b=.001); m.extrude(rect(.098, .024, .011, 4, 0, h - .052), .0036, PB, 'z', at=(0, 0, s * (d / 2 - .002)), center=True)
@gear('storage', 'floor', 'garage slide crates tools inside', tints={'a': '#54605a', 'b': '#8f9594', 'c': '#a8703c'}, proxy=460, extra=dict(note='Centred on its footprint; pulls out towards -X, the rear doors.'), same={PB: K, WEB: K, B: K, G: BR, 'rope_orange': 'lib_cotton@c', 'lib_paint_satin@b': 'lib_cotton@c', 'lib_knit@a': 'lib_cotton@b'})
def v_garage_slide(m):
    X, Z = .575, .525
    for s in (-1, 1):   # floor rail, middle rail, tray rail
        z = s * .475; m.extrude([(-.026, 0), (.026, 0), (.026, .030), (.020, .030), (.020, .005), (-.020, .005), (-.020, .030), (-.026, .030)], 2 * X - .03, G, 'x', at=(-X + .025, 0, z), ang=25); m.box(2 * X - .05, .018, .030, B, -.0, .018, z, b=.002); m.box(2 * X - .05, .012, .040, G, 0, .034, z, b=.001); [m.screw(-.45 + k * .3, .006, z + s * .034, .007, .004, BR, 'y') for k in range(4)]; [m.box(.05, .004, .030, G, -.45 + k * .3, .002, z + s * .034, b=.001) for k in range(4)]
    m.box(2 * X - .06, .012, 2 * Z - .05, PLY, .0, .046, 0, b=.001); m.box(2 * X - .08, .003, 2 * Z - .07, K, 0, .0535, 0, b=0); y = .055
    for s in (-1, 1): extr(m, (-X + .015, .058, s * (Z - .016)), (X, .058, s * (Z - .016)), .030, .036); extr(m, (s * (X - .0152), .058, -Z + .031), (s * (X - .0152), .058, Z - .031), .030, .036)
    for sx in (-1, 1):
        for sz in (-1, 1): m.box(.036, .042, .036, PB, sx * (X - .018), .058, sz * (Z - .018), b=.005)
    m.tube(fillet([(-X + .020, .078, -.09), (-X + .020, .100, -.09), (-X + .020, .100, .09), (-X + .020, .078, .09)], .015, 3), .008, PB, seg=8); m.box(.020, .020, .060, 'rope_orange', -X + .016, .086, .22, b=.004)
    A, C = 'lib_paint_satin@a', 'lib_cotton@c'
    crate(m, .40, .285, .30, A, T(.335, y, -.330), R('Y', 1.5)); crate(m, .40, .235, .30, A, T(.330, y, .005), R('Y', -1))
    for k in range(3): m.cyl(.040, .20, C if k else 'lib_paint_satin@b', .235 + k * .095, y + .055, -.36 + .02 * k, seg=14, b=.012)          # rolled cloths and a flask upright in the high crate
    m.cushion(.34, .075, .24, C, .33, y + .125, .005, r=.030, crown=.012, n=5); m.cushion(.33, .055, .23, 'lib_cotton@b', .33, y + .060, .005, r=.022, crown=.006, n=4)
    for x in (.22, .45): strap(m, fillet([(x, .060, .165), (x, y + .240, .162), (x, y + .240, -.150)], .02, 3), .025, WEB, up=(0, 0, 1)); buckle(m, T(x, y + .13, .165))
    with m.at(T(-.235, y, -.255), R('Y', 4)):   # tool bag
        m.cushion(.46, .205, .235, 'lib_cotton@b', 0, .004, 0, r=.045, crown=.012, n=8); m.extrude(rect(.45, .225, .03, 3), .022, K, 'y', b=.004)
        for s in (-1, 1): [m.cushion(.125, .105, .026, 'lib_cotton@b', x, .035, s * .119, r=.011, crown=.0, n=4) for x in (-.15, 0, .15)]; [m.box(.110, .022, .006, WEB, x, .135, s * .131, b=.002) for x in (-.15, 0, .15)]; strap(m, spline([(-.10, .03, s * .1335), (-.10, .10, s * .1335), (-.10, .185, s * .112), (-.055, .262, s * .035), (.055, .262, s * .035), (.10, .185, s * .112), (.10, .10, s * .1335), (.10, .03, s * .1335)], 4), .024, WEB, up=(1, 0, 0))
        m.box(.38, .004, .018, WEB, 0, .222, 0, b=.001); m.cyl(.016, .12, K, -.06, .262, 0, seg=10, axis='x', b=.005); [m.cyl(.009, .10, m_, x, .185, z, seg=8, b=.003) for x, z, m_ in ((.15, .06, 'rope_orange'), (.18, .05, PB))]
    P = [((.018 + .0062 * a) * cos(a), (.018 + .0062 * a) * sin(a)) for a in [k * 2 * pi / 14 for k in range(int(14 * 1.42) + 1)]]   # rolled mat along x
    with m.at(T(-.255, y + .076, .345), R('X', 40)): Q = [(a * (1 + .0085 / math.hypot(a, b)), b * (1 + .0085 / math.hypot(a, b))) for a, b in P]; m.extrude(P + Q[::-1], .56, 'lib_knit@a', 'x', at=(-.28, 0, 0), ang=60); [ring_x(m, x, .0775, .022) for x in (-.18, .18)]
def ring_x(m, x, r, w): m.tube([(x, r * cos(2 * pi * k / 24), r * sin(2 * pi * k / 24)) for k in range(24)], 1, WEB, prof=rect(.0026, w), up=(1, 0, 0), closed=True, ang=40)
@gear('storage', 'wall', 'net garage sport inside', tints={'a': '#d9d6cd', 'b': '#3f6b78'}, proxy=300, extra=dict(note='Leans with the wall above 1.00 m (0.176 per metre). The frame and net are 0.06 deep; the helmet bulges it to about 0.17 in front of the wall.'))
def v_gear_net_90(m):
    shear = Matrix(((1, 0, 0, 0), (0, 1, 0, 0), (0, LEAN, 1, 0), (0, 0, 0, 1))); hx, hy = -.235, .345; bxx = .335
    def bulge(x, y): return .030 + .112 * math.exp(-(((x - hx) / .150) ** 4 + ((y - hy) / .125) ** 4)) + .046 * math.exp(-(((x - bxx) / .060) ** 4 + ((y - .27) / .16) ** 4)) + .026 * math.exp(-(((x - .08) / .13) ** 4 + ((y - .30) / .17) ** 4))
    with m.at(shear):
        for y in (.012, .588): extr(m, (-.45, y, .013), (.45, y, .013), .024, .024); [m.screw(x, y, .025, .005, .002, BR) for x in (-.36, 0, .36)]; [m.tube(fillet([(x, y, .024), (x, y, .040), (x, y + (.014 if y > .3 else -.004), .040)], .006, 2), .0025, PB, seg=5) for x in [-.42 + .12 * k for k in range(8)]]
        for s in (-1, 1): extr(m, (s * .438, .024, .013), (s * .438, .576, .013), .024, .024)
        x0, x1, y0, y1 = -.425, .425, .022, .578; p = .078
        for sg in (-1, 1):
            c = -1.2
            while c < 1.2:   # elastic net, x = c + sg*y, clipped to the frame
                a = max(y0, min((x0 - c) * sg, (x1 - c) * sg)); b = min(y1, max((x0 - c) * sg, (x1 - c) * sg))
                if b - a > .02: k = max(3, int((b - a) / .038)); m.tube([(c + sg * (a + (b - a) * i / k), a + (b - a) * i / k, bulge(c + sg * (a + (b - a) * i / k), a + (b - a) * i / k) + (.0015 * sg)) for i in range(k + 1)], .0019, K, seg=3, caps=False)
                c += p
        m.tube([(x, y, bulge(x, y)) for x, y in dense2([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], .06)], .003, K, seg=4, closed=True)
        for i in range(8): q = m.r.uniform; a, b, o = .082 + q(-.008, .008), .128 + q(-.01, .01), q(0, .010); m.tube([(.075 + a * cos(2 * pi * k / 22) + .004 * i, .295 + b * sin(2 * pi * k / 22) + q(-.002, .002), .010 + .0050 * i + o * abs(cos(2 * pi * k / 22))) for k in range(22)], .0056, 'rope_orange', seg=5, closed=True)
        for i in range(5): ring_e(m, (.075, .185 + i * .0105, .030), .017, .020, 'rope_orange')
        with m.at(T(bxx, .115, .046)): m.lathe([(0, 0), (.034, 0), (.037, .006), (.037, .185), (.033, .205), (.022, .220), (.022, .228)], 'lib_paint_satin@b', 20, ang=50); m.lathe([(.025, .226), (.026, .230), (.026, .252), (.021, .258), (0, .259)], PB, 18); m.tube(fillet([(-.016, .250, 0), (-.016, .285, 0), (.016, .285, 0), (.016, .250, 0)], .012, 3), .004, PB, seg=6)
        with m.at(T(hx, hy, .010)):   # helmet, its opening to the wall
            f = lambda k, a0, a1: lambda u, v: (.142 * k * sin(rad(-82 + 164 * u)), .108 * k * cos(rad(-82 + 164 * u)) ** .8 * sin(rad(a0 + (a1 - a0) * v)), .126 * k * cos(rad(-82 + 164 * u)) ** .8 * cos(rad(a0 + (a1 - a0) * v)))
            m.grid(f(.925, -88, 88), 12, 12, PB, thick=.004, ang=70)
            for a0, a1 in ((-88, -57), (-47, -19), (-11, 11), (19, 47), (57, 88)): m.grid(f(1., a0, a1), 12, 3, 'lib_paint_satin@a', thick=.010, ang=55)
            for u in (.33, .66): m.grid(lambda a, b: f(.985, -86, 86)(u - .03 + .06 * a, b), 2, 14, 'lib_paint_satin@a', thick=.008, ang=55)
def dense2(P, step): return [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for a, b in zip(P, P[1:] + P[:1]) for n in [max(1, round(math.dist(a, b) / step))] for k in range(n)]
def ring_e(m, c, a, b, mat): m.tube([(c[0] + a * cos(2 * pi * k / 12), c[1], c[2] + b * sin(2 * pi * k / 12)) for k in range(12)], .005, mat, seg=5, closed=True)

def board(m, L, W, bands, fins, flip=1):
    """Surfboard along x, nose at +x, deck up, middle of the belly at y=0."""
    def f(u, v):
        t = 2 * u - 1; e = abs(t); w = W / 2 * max(0, 1 - e ** (2.3 if t > 0 else 3.4)) ** (.62 if t > 0 else .5) + .001; h = .062 * max(0, 1 - e ** 3.2) ** .6 + .002; a = 2 * pi * v; c, s = cos(a), sin(a); ro = .058 * max(0, t) ** 2.6 + .028 * max(0, -t) ** 2.4
        return (t * L / 2, ro + h * .45 + h * (.55 if s > 0 else .45) * math.copysign(abs(s) ** .85, s), w * math.copysign(abs(c) ** .8, c))
    for u0, u1, mat in bands: m.grid(lambda u, v: f(u0 + (u1 - u0) * (sin(u * pi / 2) if u1 == 1 else 1 - cos(u * pi / 2) if u0 == 0 else u), v), max(1, round(24 * (u1 - u0) + (4 if u1 == 1 else 3 if u0 == 0 else 0))), 16, mat, ang=75)   # closer rings towards nose and tail
    for s in (0, 1): m.tube([Vec(f(.02 + .95 * k / 16, .25 + .5 * s)) + Vec((0, -.0012 if s == 0 else .0012, 0)) for k in range(17)], 1, 'lib_oak_light', prof=rect(.005, .003), up=(0, 1, 0), ang=40)
    if fins:
        for x, z, c in ((-L / 2 + .16, 0, 1), (-L / 2 + .30, .125, .9), (-L / 2 + .30, -.125, .9)): m.extrude(rpoly([(x - .055 * c, .010), (x + .055 * c, .010), (x + .015 * c, -.060 * c), (x - .050 * c, -.100 * c), (x - .062 * c, -.095 * c)], .010, 3), .007, PB, 'z', at=(0, .004, z), center=True, b=.0025, ang=50)
    else:
        for i in range(7): m.box(.030, .004, .24, K, -L / 2 + .17 + i * .036, .066, 0, b=.0015)   # deck pad
@gear('sport', 'ceiling', 'surf inside', tints={'a': '#ece7db', 'b': '#5b8a8c', 'c': '#d08a3e'}, proxy=300, same={PB: K, WEB: K, G: BR, 'lib_oak_light': 'lib_enamel@c'})
def v_surfboards(m):
    A, Q, C = 'lib_enamel@a', 'lib_enamel@b', 'lib_enamel@c'
    with m.at(T(0, -.2150, 0), R('X', 180)): board(m, 2.10, .500, [(0, .16, A), (.16, .20, C), (.20, .24, A), (.24, .27, C), (.27, 1, A)], True)
    with m.at(T(.10, -.208, 0)): board(m, 1.80, .475, [(0, .64, Q), (.64, .70, A), (.70, 1, Q)], False)
    for x in (-.42, .58):
        for s in (-1, 1): m.box(.060, .006, .040, BR, x, -.003, s * .250, b=.0015); m.screw(x - .02, -.006, s * .25, .006, .004, G, '-y'); m.screw(x + .02, -.006, s * .25, .006, .004, G, '-y'); m.box(.036, .022, .008, PB, x, -.016, s * .262, b=.002)
        strap(m, fillet([(x, -.006, .264), (x, -.215, .268), (x, -.2985, .170), (x, -.2985, -.170), (x, -.215, -.268), (x, -.006, -.264)], .09, 5), .038, WEB, up=(0, 0, 1)); buckle(m, T(x, -.115, .266), w=.046)
def ski(m, mat, dy=0):
    """One ski along x, base at y=0, tip at +x; the binding stands on it."""
    w = lambda u: .044 + .020 * abs(2 * u - 1.0) ** 2 * (1.12 if u > .5 else 1); end = lambda u: math.sqrt(max(0, 1 - ((u - .925) / .075) ** 2)) if u > .925 else math.sqrt(max(0, 1 - ((.02 - u) / .02) ** 2)) if u < .02 else 1; y = lambda u: .012 + .058 * max(0, (u - .86) / .14) ** 2 + .006 * max(0, (.06 - u) / .06) ** 2
    U = [0, .003, .01, .02, .10, .25, .45, .62, .78, .86, .90, .925, .945, .962, .976, .986, .993, .998, 1]; M = len(U) - 1
    for a, b, t in ((-1, -.30, mat), (-.30, .30, 'lib_enamel@b'), (.30, 1, mat)): m.grid(lambda p, v: (-.90 + 1.80 * U[round(p * M)], y(U[round(p * M)]), -w(U[round(p * M)]) * max(.05, end(U[round(p * M)])) * (a + (b - a) * v)), M, 1, t, thick=.011, ang=40)
    with m.at(T(-.06 + dy, .012, 0)):
        m.box(.32, .010, .056, PB, 0, .005, 0, b=.002); m.extrude(rpoly([(.10, .008), (.185, .008), (.180, .034), (.150, .050), (.095, .040)], .008, 3), .058, PB, 'z', center=True, b=.004); m.box(.020, .012, .078, BR, .092, .036, 0, b=.004)
        m.extrude(rpoly([(-.19, .008), (-.075, .008), (-.090, .046), (-.150, .056), (-.200, .030)], .009, 3), .052, PB, 'z', center=True, b=.004); m.box(.055, .010, .030, RED, -.165, .050, 0, b=.003); [m.tube([(-.05, .010, s * .044), (-.115, .012, s * .050), (-.165, .003, s * .052)], .0028, BR, seg=5) for s in (-1, 1)]
@gear('sport', 'floor', 'ski snow inside', tints={'a': '#c9512e', 'b': '#ece9e1', 'c': '#2f4f6b'}, proxy=300, same={PB: K, WEB: K, RED: 'lib_enamel@a'})
def v_skis(m):
    y = .122; pz = .078
    for x in (-.42, .50): m.box(.070, .022, .290, PLY, x, .011, 0, b=.003, grain='z'); m.box(.066, .014, .284, K, x, .028, 0, b=.004); [m.box(.05, .05, .012, PLY, x, .045, s * .143, b=.003) for s in (-1, 1)]
    for s, mat, d in ((-1, 'lib_enamel@a', .10), (1, 'lib_enamel@c', -.13)):
        for t in (-1, 1):
            with m.at(T(0, y - .010, s * pz), R('X', 90 * t), T(0, .0005, 0)): ski(m, mat, d + .012 * t)
    for i, (z, yy, f) in enumerate(((-.095, .224, 1), (-.035, .243, -1), (.035, .227, 1), (.095, .245, -1))):   # poles, two each way
        with m.at(T(0, yy, z), R('Y', 180 if f < 0 else 0), R('Z', .6)): m.tube([(-.62, 0, 0), (.62, 0, 0)], [.0085, .0062], BR, seg=8); m.tube([(-.74, 0, 0), (-.735, 0, 0), (-.70, 0, 0), (-.66, 0, 0), (-.61, 0, 0)], [.010, .017, .0135, .0155, .0115], K, seg=9); m.cyl(.0055, .035, BR, .615, 0, 0, seg=6, axis='x', r2=.002, b=0); m.at(T(.565, 0, 0), R('Z', -90)).__enter__(); m.lathe([(.008, -.008), (.014, 0), (.044, .004), (.046, .008), (.012, .010), (.008, .018)], PB, 16, ang=40); m.stack.pop(); strap(m, [(-.735, -.012, 0), (-.72, -.030, .012), (-.64, -.034, .022), (-.60, -.024, .012), (-.64, -.018, .004), (-.735, -.010, 0)], .014, WEB, up=(0, 0, 1), t=.002)
    for x in (-.34, .42): L = [(x, .053, -.142), (x, .053, .142), (x, .208, .146), (x, .260, .100), (x, .262, -.100), (x, .208, -.146)]; strap(m, fillet([Vec(p) for p in L], .02, 3, closed=True), .035, WEB, up=(0, 1, 0), closed=True); buckle(m, T(x, .13, .1445), w=.042)
@gear('storage', 'floor', 'dog bed inside', tints={'b': '#8a8f86', 'c': '#b9a58a'}, proxy=300, top=.12, extra=dict(note='Centred on its footprint; the low front faces +Z, the bowl is at +X.'), same={K: B, RED: B})
def v_dog_bed_80(m):
    w, h, d, t = .80, .22, .55, .012; y0 = .014; zf = .250
    for x in (-.36, .36): [m.box(.05, y0, .04, K, x, 0, z, b=.003, base=True) for z in (-.23, .21)]
    m.box(w - 2 * t, t, zf + d / 2 - t, PLY, 0, y0 + t / 2, (zf - d / 2) / 2, b=.0015, grain='x'); m.box(w - 2 * t, h - y0, t, PLY, 0, (h + y0) / 2, -d / 2 + t / 2, b=.002, grain='x'); side = rpoly([(-d / 2, y0), (zf + t, y0), (zf + t, .115, .03), (.12, h, .10), (-d / 2, h, .006)], 0, 5)
    for x in (-w / 2, w / 2 - t): m.extrude(side, t, PLY, 'x', at=(x, 0, 0), b=.002, grain='z')
    X = .185; m.extrude(side, t, PLY, 'x', at=(X, 0, 0), b=.002, grain='z'); m.extrude(rpoly([(-w / 2 + t, y0), (X, y0), (X, .115, .02), (X - .075, .080, .03), (-w / 2 + t + .075, .080, .03), (-w / 2 + t, .115, .02)], 0, 5), t, PLY, 'z', at=(0, 0, zf), b=.002, grain='x')
    m.box(w / 2 - t - X - t, .115 - y0, t, PLY, (w / 2 - t + X + t) / 2, (.115 + y0) / 2, zf + t / 2, b=.0015, grain='x'); cx = (w / 2 + X) / 2; r = .074; m.extrude(rect(w / 2 - t - X - t, zf + d / 2 - t, 0, 1, cx, -(zf - d / 2 + t) / 2 * -1), t, PLY, 'y', at=(0, .098, 0), holes=[circle(r, 28, cx, .115)], b=.001, grain='z')
    with m.at(T(cx, 0, .115)): m.lathe([(0, .045), (.050, .045), (.060, .052), (r - .004, .108), (r + .007, .112), (r + .008, .115), (r - .004, .1155), (.062, .062), (.050, .053), (0, .052)], BR, 28, ang=50); m.lathe([(.0665, .080), (0, .080)], 'water_bowl', 24)
    bw = X + w / 2 - t - .006; bc = (X - w / 2 + t) / 2; bd = zf + d / 2 - t - .008; bz = (zf - d / 2 + t) / 2; C = 'lib_boucle@c'
    m.cushion(bw, .085, bd, C, bc, y0 + t, bz, r=.030, crown=.012, n=9, pipe=.004, dent=.018)
    for x, z, a, L in ((bc, bz - bd / 2 + .045, 0, bw - .01), (bc - bw / 2 + .042, bz + .01, 90, bd - .10), (bc + bw / 2 - .042, bz + .01, 90, bd - .10)):
        with m.at(T(x, .098, z), R('Y', a)): m.cushion(L, .078, .078, C, 0, 0, 0, r=.036, crown=.0, n=9)
    m.grid(lambda u, v: (bc - .06 + .27 * u + .012 * sin(v * 7), .137 + .007 * sin(u * 9 + v * 3) - .018 * abs(2 * v - 1) ** 3 + .004 * sin(v * 17), bz + .17 - .25 * v), 12, 12, 'lib_knit@b', thick=.007, ang=70)
    hx = cx + .045; zz = zf + t; m.box(.034, .050, .003, B, cx, .082, zz + .0015, b=.001); m.tube(fillet([(cx, .075, zz + .002), (cx, .062, zz + .009), (cx, .070, zz + .012), (cx, .082, zz + .0115)], .006, 3), .003, B, seg=6); strap(m, spline([(cx, .074, zz + .007), (cx + .018, .060, zz + .006), (cx + .030, .035, zz + .005), (cx + .012, .020, zz + .005), (cx - .018, .022, zz + .006), (cx - .030, .042, zz + .007), (cx - .012, .066, zz + .008), (cx, .075, zz + .0075)], 4), .009, RED, up=(0, 1, 0), t=.002); [m.screw(cx + s * .011, .098, zz + .003, .003, .001, BR) for s in (-1, 1)]
@gear('lighting', 'ceiling', 'recessed spot inside', proxy=200, lights=[{'p': [0, -.012, 0], 'lm': 180, 'k': 2900, 'type': 'spot', 'dir': [0, -1, 0], 'cone': 100}])
def v_lantern_puck(m):
    with m.at(R('X', 180)): m.lathe([(.035, 0), (.035, .0025), (.0335, .0055), (.0300, .0078), (.0275, .0080), (.0262, .0060), (.0262, .0035)], BR, 40, ang=50); m.lathe([(.0262, .0045), (.018, .0056), (0, .0062)], 'emit_panel', 32, ang=60)
def camp_chair(m):
    X = .262
    for s in (-1, 1):
        x = s * X; m.tube(fillet([(x, .010, .285), (x, .400, -.105), (x, .835, -.285)], .06, 4), .0100, B, seg=8); xi = s * (X - .022); m.tube([(xi, .010, -.285), (xi, .415, .245)], .0100, B, seg=8); m.tube(fillet([(xi, .405, .235), (x, .575, .215), (x, .592, .170), (x, .600, -.190)], .02, 3), .0085, B, seg=8)
        m.extrude(rpoly([(x - .024, -.215), (x + .024, -.215), (x + .026, .180), (x - .026, .180)], .020, 3), .016, 'lib_oak_light', 'y', at=(0, .603, 0), b=.005, grain='z'); m.cyl(.007, .040, BR, s * X - .020, .1955, .0995, seg=8, axis='x')
        for z, q in ((.285, x), (-.285, xi)): m.cyl(.0145, .022, K, q, 0, z, seg=10, b=.004)
    for y, z, q in ((.012, .285, X), (.012, -.285, X - .022)): m.cyl(.0080, 2 * q, B, -q, y + .012, z, seg=8, axis='x', b=0)
    C = 'lib_cotton@c'; W = 2 * X - .010
    m.grid(lambda u, v: ((u - .5) * W, .4260 - .030 * v - .040 * sin(pi * v) * (1 - .35 * (2 * u - 1) ** 2) + .010 * (2 * u - 1) ** 2 * sin(pi * v), .250 - .365 * v), 10, 10, C, thick=.005, ang=75)
    m.grid(lambda u, v: ((u - .5) * (W + .006), .385 + .445 * v, -.108 - .188 * v ** 1.02 - .036 * sin(pi * v) * (1 - (2 * u - 1) ** 2)), 10, 10, C, thick=.005, ang=75)
    for q in (.250, -.115): m.cyl(.0085, W, B, -W / 2, .421 if q > 0 else .389, q, seg=8, axis='x', b=0)
    m.tube([(-X, .830, -.296), (X, .830, -.296)], .0095, C, seg=8); m.cushion(W * .72, .100, .030, C, 0, .720, -.262, r=.013, crown=.0, n=6)
@gear('outdoor', 'floor', 'camp chair table seat outside', tints={'b': '#e4dfd2', 'c': '#5c6b56'}, proxy=480, top=.41, same={K: B, PB: B})
def v_camp_set(m):
    for s in (-1, 1):
        with m.at(T(s * .470, 0, -.243), R('Y', -s * 13)): camp_chair(m)
    with m.at(T(0, 0, .359)):   # roll-top table
        h = .43; n = 8; p = .48 / n
        for i in range(n): m.extrude(rpoly([(-p / 2 + .002, h - .012), (p / 2 - .002, h - .012), (p / 2 - .002, h, .003), (-p / 2 + .002, h, .003)], 0, 2), .70, BR, 'x', at=(-.35, 0, (i - (n - 1) / 2) * p), ang=40)
        for s in (-1, 1): [m.box(.010, .014, p - .003, PB, s * .350, h - .007, (i - (n - 1) / 2) * p, b=.002) for i in range(n)]; m.box(.020, .020, .46, B, s * .30, h - .022, 0, b=.003); m.tube([(s * .30, h - .03, -.205), (s * .285, .012, .215)], .009, B, seg=8); m.tube([(s * .278, h - .03, .205), (s * .262, .012, -.215)], .009, B, seg=8); [m.cyl(.013, .022, K, s * q, 0, z, seg=10, b=.003) for q, z in ((.285, .215), (.262, -.215))]
        for z, q in ((.205, .278), (-.205, .30)): m.cyl(.0075, 2 * q, B, -q, h - .034, z, seg=8, axis='x', b=0)
        m.cyl(.007, .56, B, -.28, .22, 0, seg=8, axis='x', b=0)
        for x, z, a in ((-.17, .05, 200), (.14, -.06, 20)):
            with m.at(T(x, h, z), R('Y', a)): m.lathe([(0, .002), (.036, 0), (.040, .004), (.041, .080), (.0425, .083), (.0400, .083), (.0385, .078), (.0385, .010), (0, .008)], 'lib_enamel@b', 24, ang=50); m.lathe([(.0385, .066), (0, .066)], 'coffee', 20); m.tube(fillet([(.040, .066, 0), (.066, .066, 0), (.066, .024, 0), (.040, .020, 0)], .014, 4), .0042, 'lib_enamel@b', seg=7)
matdef('coffee', '2a160c', .25)
@gear('water', 'wall', 'shower outside', tints={}, proxy=200)
def v_outdoor_shower(m):
    w, y0, h = .20, .125, .175; cy = y0 + h / 2; dz = .026
    m.extrude(rect(w, h, .016, 4, 0, cy), .012, PW, b=.003, holes=[rect(w - .040, h - .040, .012, 4, 0, cy)]); m.box(w - .035, h - .035, .002, PB, 0, cy, .002, b=0); m.extrude(rect(w - .036, h - .036, .013, 4, 0, cy), .015, PW, at=(0, 0, .001), holes=[rect(w - .042, h - .042, .011, 4, 0, cy)])
    for a in (-1, 1): [m.screw(a * (w / 2 - .010), cy + b * (h / 2 - .010), .012, .0035, .001, BR) for b in (-1, 1)]
    with m.at(T(0, y0 + .004, .014), R('X', -9)):   # the flap hangs open
        m.extrude(rect(w - .010, .120, .012, 4, 0, -.0605), .005, PW, at=(0, 0, 0), b=.0015); m.extrude(rect(w - .040, .092, .008, 3, 0, -.0605), .003, PW, at=(0, 0, .004), b=.001); m.box(.028, .010, .008, PB, 0, -.108, .008, b=.002); [m.cyl(.0045, .030, BR, x - .015, .001, .003, seg=8, axis='x', b=0) for x in (-.06, .06)]
    with m.at(T(-.040, cy + .005, .003), R('X', 90)):   # mixer
        m.lathe([(.030, 0), (.030, .006), (.022, .012), (.020, .034), (.016, .040), (0, .041)], BR, 20, ang=40); m.box(.012, .010, .052, BR, 0, .042, .018, b=.003); m.cyl(.005, .003, RED, 0, .0405, -.010, seg=8, b=0)
    m.cyl(.011, .024, BR, .045, cy - .035, .002, seg=10, axis='z'); P = spline([(.045, cy - .035, .026), (.046, cy - .045, .050), (.052, .110, .072), (.060, .050, .076), (.035, .012, .078), (-.010, .010, .080), (-.045, .040, .080), (-.040, .100, .076), (.0, .135, .070), (.030, .170, .064)], 7); P = dense([Vec((a.x, a.y, a.z + .008 * min(1, max(0, (a.z - .03) / .03)))) for a in P], .0042); m.tube(P, [.0070 if i % 2 else .0060 for i in range(len(P))], BR, seg=7, ang=25)
    with m.at(T(.032, .172, .072), R('Z', -4), R('X', 14)): m.lathe([(.0095, 0), (.0115, .010), (.0110, .060), (.0135, .075)], PB, 12, ang=50); m.at(T(0, .092, .006), R('X', 68)).__enter__(); m.lathe([(.012, -.018), (.026, -.006), (.030, .006), (.030, .012), (.027, .014), (0, .014)], PB, 22, ang=45); m.lathe([(.025, .0142), (0, .0145)], BR, 20); m.stack.pop()
    m.box(.020, .034, .040, PB, .032, .205, .028, b=.004)

# ---- the minimalist van: a saw, a drill and things from the shop
matdef('leather_tan', '8a5a36', .6); matdef('shell_dark', '383c40', .5); matdef('emit_display', 'a9d8dc', .4, emit=.7)
def skin(m, f, nu, nv, mat, inner=0, caps=(1, 0), ang=75):
    """Closed cloth skin: f(u,v), u counter-clockwise seen from above, v upwards. inner: thickness of the cloth where it is open at the top. Box UVs, so no pole pulls the weave together."""
    V = [Vec(f(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu)]; F = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)]; t = nv * nu
    if inner:
        N = [Vec((0, 0, 0)) for _ in V]
        for a, b, c, d in F:
            n = (V[c] - V[a]).cross(V[d] - V[b])
            for q in (a, b, c, d): N[q] += n
        k = len(V); V += [v - n.normalized() * inner for v, n in zip(V, N)]; F += [tuple(k + q for q in reversed(g)) for g in F] + [(t + i, t + (i + 1) % nu, k + t + (i + 1) % nu, k + t + i) for i in range(nu)]
        if caps[0]: F.append(tuple(k + q for q in range(nu)))
    if caps[0]: F.append(tuple(range(nu - 1, -1, -1)))
    if caps[1]: F.append(tuple(t + i for i in range(nu)))
    m.mesh(V, F, mat, ang=ang)
def roll(m, x, y, z, r, L, mat, axis='z'):
    """Rolled cloth lying (axis z, its end to the viewer) or standing."""
    with m.at(T(x, y, z), R('X', 90) if axis == 'z' else Matrix()): m.cyl(r, L, mat, 0, 0, 0, seg=14, b=r * .28); m.tube([((.15 + .72 * k / 18) * r * cos(k * .85), L + .0004, (.15 + .72 * k / 18) * r * sin(k * .85)) for k in range(19)], .0016, mat, seg=3)
def stack(m, x, y, z, w, d, items):
    for mat, h in items: m.cushion(w * m.r.uniform(.94, 1), h, d * m.r.uniform(.95, 1), mat, x + m.r.uniform(-.006, .006), y, z, r=h * .46, crown=.003, n=3); y += h * .97
    return y
# saw lines of the couch in millimetres, the same as in vans/more-cuts.json
TRESTLE = [(0, 0), (80, 0), (80, 262), (108, 290), (572, 290), (600, 262), (600, 0), (680, 0), (680, 382), (659, 382), (659, 342), (640, 342), (640, 382), (39, 382), (39, 342), (20, 342), (20, 382), (0, 382)]
LONG = [(19, 0), (940, 0), (940, 40), (959, 40), (959, 0), (1881, 0), (1881, 40), (1900, 40), (1900, 80), (0, 80), (0, 40), (19, 40)]
@gear('seating', 'floor', 'sofa bed couch convertible simple', tints={'c': '#8d8a7c'}, proxy=400, top=.52, extra=dict(note='Back at z=0. Shown as a couch; the front with every second slat slides out by 0.55 to a bed 1.27 deep, and the seat cushions (0.67) and the unfolded back cushions (2 x 0.30) fill it. Open below (0.29 high) for loose bins.'))
def v_couch_bed_190(m):
    mm = lambda P: [(a / 1000, b / 1000) for a, b in P]; C = 'lib_linen@c'
    for x in (-.950, -.009, .932): m.extrude(mm(TRESTLE), .018, PLY, 'x', at=(x, 0, 0), b=.0015, grain='z')
    for z in (.0205, .6405): m.extrude([(a - .95, b + .302) for a, b in mm(LONG)], .018, PLY, 'z', at=(0, 0, z), b=.0015, grain='x')
    m.hinge('hinge_front', 0, 0, 0); m.extrude(rect(1.90, .100, .004, 1, 0, .332), .018, PLY, 'z', at=(0, 0, .702), b=.002, holes=[circle(.020, 24, 0, .332)], grain='x')   # front rail, moves
    for x in (-.910, 0, .910): m.extrude(rect(.080, .382, 0, 1, x, .191), .018, PLY, 'z', at=(0, 0, .684), b=.0015, holes=[] if x else [circle(.020, 24, 0, .332)], grain='y')
    n = 28; p = (1.90 + .00815) / n
    for i in range(n): x = -.95 + .030 + i * p; m.endhinge() if i % 2 else m.hinge('hinge_front', 0, 0, 0); m.box(.060, .018, .700, PLY, x, .391, .350 if i % 2 else .370, b=.002, grain='z'); [m.cyl(.0035, .0006, BR, x + k * .016, .3998, .711, seg=8, b=0) for k in (-1, 1)] if not i % 2 else None
    for x in (-.632, 0, .632):
        m.hinge('hinge_seat', 0, 0, 0); m.cushion(.630, .120, .668, C, x, .400, .385, r=.034, crown=.014, n=8, pipe=.0035, dent=.006)
        with m.at(T(x, .526, .030), R('X', -5), T(0, .155, 0)):   # one cover, two leaves, the fold on top
            for k in (0, 1):
                m.hinge(f'hinge_back{k}', -x, 0, .062 + .118 * k)
                with m.at(T(m.r.uniform(-.003, .003), 0, .062 + .118 * k), R('X', 90)): m.cushion(.622, .118, .300, C, 0, 0, 0, r=.036, crown=.012, n=7, pipe=.0035, base=False)
            m.hinge('hinge_back0', -x, 0, .062); m.tube([(-.285, .140, .121), (0, .143, .121), (.285, .140, .121)], .024, C, seg=10); m.endhinge()
@gear('storage', 'wall', 'bins cloth hanging simple', tints={'b': '#5d6b66', 'c': '#cbbd9f'}, proxy=350, same={PB: K, G: BR}, extra=dict(note='Six canvas bins on webbing from a rail; the upper row stands 0.36 above the lower one.'))
def v_hang_bins_90(m):
    A, D, W, LE = 'lib_linen@c', 'lib_linen@b', 'lib_towel', 'leather_tan'; yr = .757
    m.extrude(rpoly([(0, yr - .023), (.004, yr - .023), (.011, yr - .012), (.011, yr + .012), (.004, yr + .023), (0, yr + .023)], .001, 1), .90, BR, 'x', at=(-.45, 0, 0), b=.001, ang=30); m.box(.885, .0085, .001, PB, 0, yr, .0110, b=0)
    for i in range(35): m.mesh([(-.4335 + i * .0255 + a, yr + b, .01165) for a, b in circle(.0088, 10)], [tuple(range(10))], PB)
    for x in (-.40, -.15, .15, .40): m.screw(x, yr - .0165, .0085, .004, .002, G)
    for cx in (-.305, 0, .305):
        for s in (-1, 1):
            x = cx + s * .085; m.box(.030, .017, .008, BR, x, yr, .015, b=.003); m.tube([(x + 0.012 * cos(2 * pi * k / 10), yr - .012 + .012 * sin(2 * pi * k / 10), .021) for k in range(10)], .0024, BR, seg=4, closed=True); strap(m, fillet([(x, .085, .004), (x, yr - .032, .004), (x, yr - .021, .020), (x, yr - .034, .023), (x, yr - .080, .007)], .006, 2), .022, K, up=(0, 0, 1))
            for y in (.262, .622): m.box(.026, .018, .004, BR, x, y + .008, .0085, b=.001); m.tube(fillet([(x, y + .008, .010), (x, y + .004, .017), (x, y - .016, .017), (x, y - .016, .008)], .005, 1), .0022, BR, seg=4)
    for i, (cx, y0, h, mat) in enumerate(((-.305, 0, .262, A), (0, 0, .255, A), (.305, 0, .262, D), (-.305, .362, .260, A), (0, .362, .264, D), (.305, .362, .256, A))):
        w = .272 + m.r.uniform(-.006, .004); d = .172 + .008 * (i % 3) * .6; sd = i * 7.3; sag = .020 + .007 * (i % 3)
        def f(u, v):
            a = 2 * pi * u; c, s = cos(a), sin(a); q = lambda k, e: math.copysign(abs(k) ** e, k); t = max(0, (v - .3) / .7); k = .10 + .86 * (v / .3) ** .8 if v < .3 else .96 + .055 * sin(pi * min(1, t * 1.08)) ** .8; fr = max(0, -s)
            o = Vec((cx + q(c, .42) * k * w / 2, y0 + .012 * (v / .3) ** 4 * (v < .3) + (.012 + t * (h - .012) - sag * fr * t ** 2 if v >= .3 else 0), .008 + d / 2 - q(s, .42) * k * d / 2)); r = .0075 * min(1, t * 3 + .1)
            o += Vec((noise.noise(o * 13 + Vec((sd, 0, 0))), .5 * t * noise.noise(o * 9 + Vec((sd, sd, 0))), noise.noise(o * 15 + Vec((0, sd, 0))))) * r * 1.6; o.z = min(.192, max(.0065, o.z)); return o
        skin(m, f, 24, 8, mat, inner=.004); m.tube([Vec(f(k / 24, 1)) + Vec((0, -.007, 0)) for k in range(24)], 1, mat, prof=rect(.0085, .018), up=(0, 1, 0), closed=True, ang=50)
        z1 = Vec(f(.75, .72)).z; strap(m, fillet([(cx, y0 + h * .66, z1 - .001), (cx, y0 + h * .64, z1 + .008), (cx, y0 + h * .40, z1 + .009), (cx, y0 + h * .385, z1 - .001)], .012, 3), .024, LE, up=(0, 0, 1)); [m.cyl(.0035, .002, BR, cx, y0 + h * .62, z1 + .0082, seg=8, axis='z', b=0)]
        zc = .008 + d / 2; yt = y0 + h; o = D if mat == A else A
        if i in (0, 5): [roll(m, cx + (k - 1) * .080, yt - .115 + .012 * (k % 2), zc + .004 * k, .038, .125, W if k != 1 else o, 'y') for k in range(3)]
        elif i == 1: [(m.box(.030, .185, .125, c, cx - .075 + k * .034, yt - .055, zc, b=.002), m.box(.024, .179, .122, W, cx - .075 + k * .034, yt - .0515, zc + .002, b=0)) for k, c in enumerate((LE, D))]; m.cushion(.115, .14, .13, W, cx + .062, yt - .135, zc, r=.045, crown=.015, n=3)
        elif i == 2: m.cushion(.235, .16, .135, W, cx, yt - .155, zc, r=.05, crown=.018, n=4); m.cushion(.12, .05, .12, A, cx - .04, yt - .010, zc, r=.022, crown=.008, n=3)
        elif i == 3: m.lathe([(0, 0), (.034, .002), (.036, .010), (.036, .150), (.030, .180), (.0135, .212), (.0135, .250)], K, 18, at=(cx + .062, yt - .170, zc), ang=50); m.lathe([(.0155, .238), (.0155, .264), (.012, .268), (0, .268)], BR, 14, at=(cx + .062, yt - .170, zc)); roll(m, cx - .055, yt - .105, zc, .050, .115, W, 'y')
        else: m.cushion(.20, .06, .13, W, cx - .015, yt - .075, zc, r=.027, crown=.008, n=3); m.cushion(.19, .05, .125, A, cx - .010, yt - .018, zc, r=.022, crown=.008, n=3)
@gear('storage', 'wall', 'shelf cloth clothes hanging simple', tints={'a': '#8a5f45', 'b': '#4c5f6e', 'c': '#cbbd9f'}, proxy=350, same={G: BR}, extra=dict(note='Hangs from its own short rail, which is screwed to the wall.'))
def v_hang_shelf_35(m):
    C, Q, W, N = 'lib_linen@c', 'lib_cotton@b', 'lib_towel', 'lib_knit@a'; p = .211; X = .1725; d = .318; zc = .008 + d / 2
    for i in range(6): m.grid(lambda u, v: ((u - .5) * 2 * (X - .002), .014 + i * p - (.007 * sin(pi * u) if 0 < i < 5 else 0), .008 + d * (1 - v)), 6, 2, C, thick=.012, ang=50); m.tube([((k / 6 - .5) * 2 * (X - .002), .008 + i * p - (.007 * sin(pi * k / 6) if 0 < i < 5 else 0), .008 + d) for k in range(7)], .0055, C, seg=6)
    bow = lambda y: .013 * abs(sin(pi * y / p)) ** .8
    for s in (-1, 1): m.grid(lambda u, v: (s * (X - bow(v * 5 * p) * (.35 + .65 * u)), .008 + v * 5 * p, .008 + d * (u if s < 0 else u)), 4, 25, C, thick=.003, ang=60); m.tube([(s * (X - .001 - bow(k / 5 * p)), .008 + k / 5 * p, .008 + d) for k in range(26)], .0035, C, seg=5)
    m.grid(lambda u, v: ((u - .5) * 2 * X, .008 + v * 5 * p, .006), 2, 5, C, thick=.002)
    y = [.017 + i * p for i in range(5)]; w = .285; e = zc + .012
    [roll(m, (k - 1) * .096, y[0] + .046, .050, .045, .255, W if k % 2 else N) for k in range(3)]; roll(m, -.046, y[0] + .125, .055, .042, .245, Q); stack(m, 0, y[1], e, w, .27, [(Q, .036), (Q, .034), (N, .036), (Q, .034)]); stack(m, .003, y[2], e, w * .97, .265, [(N, .060), (W, .055)])
    stack(m, 0, y[3], e, w * .98, .262, [(W, .024), (W, .023), (Q, .024), (W, .023), (N, .025), (Q, .023)]); stack(m, -.055, y[4], e, .17, .25, [(W, .045), (W, .042)]); [m.cushion(.075, .060, .085, Q if k else N, .088, y[4], .13 + .09 * k, r=.028, crown=.006, n=3) for k in range(2)]
    yr = 1.186; m.cyl(.0125, .35, BR, -.175, yr, .165, seg=14, axis='x', b=.002)
    for s in (-1, 1):
        x = s * .150; m.tube([(x, yr, .004), (x, yr, .165)], .0085, BR, seg=10); m.box(.040, .028, .005, BR, x, yr, .0025, b=.001); [m.screw(x + k * .0145, yr, .005, .0038, .0015, G) for k in (-1, 1)]
        x = s * .085; strap(m, fillet([(x, 1.064, .150), (x, 1.115, .150), (x, 1.198, .150), (x, 1.198, .180), (x, 1.115, .180), (x, 1.064, .180)], .0135, 4), .030, K, up=(0, 0, 1)); m.box(.034, .030, .036, K, x, 1.098, .165, b=.003); m.box(.060, .004, .070, K, x, 1.0665, .165, b=.001)
def beanskin(m, nu, nv, seams=8):
    C = 'lib_boucle@c'; R0 = .433
    def f(u, v):
        a = 2 * pi * u; lo = v < .4; t = v / .4 if lo else (v - .4) / .6; r = .10 + .90 * sin(t * pi / 2) if lo else .06 + .94 * cos(t * pi / 2); seam = math.exp(-(((u * 8) % 1 - .5) / .10) ** 2) * min(1, r * 1.6); k = R0 * r * (1 - .020 * seam) * (1 + .020 * sin(3 * a + 1) + .012 * sin(5 * a)); x, z = k * cos(a), -k * sin(a); e = .19
        if lo: y = e * (1 - math.sqrt(max(0, 1 - r ** 5)))
        else:
            b = max(0, min(1, (.10 - z) / .36)); b = b * b * (3 - 2 * b); H = .425 + .287 * b * math.exp(-(x / .36) ** 4) - .115 * math.exp(-(x * x + (z - .10) ** 2) / .034) + .03 * math.exp(-((abs(x) - .27) / .10) ** 2) * (1 - b); y = e + (H - e) * math.sqrt(max(0, 1 - r ** 3.2)) - .010 * seam
        q = Vec((x, y, z)); g = min(1, y * 8); fold = .010 * sin(a * 9 + 5 * r) * math.exp(-((r - .62) / .16) ** 2) * (not lo); q.y += (fold + .020 * noise.noise(q * 6)) * g; q += Vec((noise.noise(q * 8 + Vec((9, 0, 0))), 0, noise.noise(q * 8 + Vec((0, 9, 0))))) * .012 * g; return q
    skin(m, f, nu, nv, C, caps=(1, 1), ang=85)
    if not seams: return
    for i in range(seams): m.tube([Vec(f((i + .5) / 8, .22 + .72 * k / 17)) + Vec((0, .002, 0)) for k in range(18)], .0042, C, seg=5)
    P = max((Vec(f(.25, .4 + k / 100)) for k in range(50)), key=lambda q: q.y) + Vec((0, -.004, -.02)); strap(m, spline([P + Vec((-.055, -.010, .0)), P + Vec((-.050, .030, -.012)), P + Vec((0, .050, -.018)), P + Vec((.050, .030, -.012)), P + Vec((.055, -.010, .0))], 4), .030, C, up=(0, 0, 1), t=.005)
@gear('seating', 'floor', 'seat beanbag soft simple', tints={'c': '#9a8f7a'}, proxy=300, top=.36, extra=dict(note='Centred on its footprint; one sits facing +Z.'))
def v_beanbag(m): beanskin(m, 64, 26)
@gear('energy', 'floor', 'power station battery portable simple', proxy=300, same={PB: K}, extra=dict(note='Back at z=0. The cable leaves upwards at x=0.19 and ends 1.0 above the floor. Nothing here is a lamp; the screen only glows.'))
def v_power_station(m):
    S = 'shell_dark'; D = .272; zc = .008 + D / 2; m.box(.46, .015, .300, PLY, 0, .0075, .150, b=.002, grain='x')
    def shell(y, h, name):
        w = .404; q = [rr(w - .020, D - .020, .022, y, 0, zc), rr(w - .004, D - .004, .029, y + .006, 0, zc), rr(w, D, .030, y + .014, 0, zc), rr(w, D, .030, y + h - .014, 0, zc), rr(w - .004, D - .004, .029, y + h - .006, 0, zc), rr(w - .022, D - .022, .021, y + h, 0, zc)]; loft(m, q, S, ang=40)
        for k in (.045, h - .045): loft(m, [rr(w + .0008, D + .0008, .030, y + k, 0, zc), rr(w + .0008, D + .0008, .030, y + k + .003, 0, zc)], PB, caps=(0, 0))
        for s in (-1, 1):   # side handle in a recess
            yh = y + h - .085; m.box(.002, .058, .150, PB, s * w / 2, yh, zc, b=.0005); m.tube(fillet([(s * (w / 2 - .002), yh + .016, zc - .066), (s * (w / 2 + .0055), yh + .016, zc - .060), (s * (w / 2 + .0055), yh + .016, zc + .060), (s * (w / 2 - .002), yh + .016, zc + .066)], .005, 2), 1, PB, prof=rpoly(rect(.011, .020), .003, 2), up=(0, 1, 0)); [m.box(.0022, .004, .10, PB, s * w / 2, y + .070 + k * .011, zc, b=0) for k in range(7)]
    shell(.015, .300, 'b'); shell(.315, .390, 'a'); zf = .008 + D
    m.extrude(rect(.215, .235, .012, 3, 0, .555), .003, PB, 'z', at=(0, 0, zf - .001), b=.001); m.extrude(rect(.120, .052, .005, 2, 0, .630), .001, 'emit_display', 'z', at=(0, 0, zf + .0018)); m.box(.070, .015, .0006, PB, -.012, .636, zf + .0029, b=0); m.box(.050, .004, .0006, PB, -.022, .616, zf + .0029, b=0); [m.cyl(.0075, .003, BR, -.036 + k * .036, .580, zf + .002, seg=14, axis='z', b=.0008) for k in range(3)]
    for k in range(4):   # sockets
        x = -.075 + k * .050; m.extrude(rect(.040, .046, .008, 3, x, .512), .003, S, 'z', at=(0, 0, zf + .0015), b=.001)
        if k < 3: [m.box(.0028, .009, .0006, PB, x + q * .0065, .517, zf + .0045, b=0) for q in (-1, 1)]; m.cyl(.0028, .0006, PB, x, .502, zf + .0042, seg=8, axis='z', b=0)
    [m.box(.022, .009, .003, BR, -.170, .600 - k * .026, zf + .0005, b=.0008) for k in range(4)]; [m.box(.017, .0045, .0006, PB, -.170, .600 - k * .026, zf + .0021, b=0) for k in range(4)]
    with m.at(T(.170, .560, zf), R('X', 90)): m.lathe([(.0165, 0), (.0165, .004), (.0135, .006), (.0115, .0055), (.0115, .001), (0, .001)], BR, 18)
    m.box(.20, .10, .0025, PB, 0, .165, zf, b=.0008); [m.box(.19, .0045, .006, S, 0, .128 + k * .0125, zf + .001, b=.001) for k in range(7)]
    for x in (-.135, .135): strap(m, fillet([(x, .016, zf + .012), (x, .040, zf + .0035), (x, .7075, zf + .0035), (x, .7075, .0045), (x, .016, .0045)], .012, 3), .025, K, up=(0, 0, 1)); buckle(m, T(x, .335, zf + .004)); m.box(.034, .004, .022, BR, x, .017, zf + .010, b=.001)
    m.box(.030, .034, .020, PB, .075, .512, zf + .014, b=.005); cable(m, [(.090, .508, zf + .016), (.118, .500, zf + .021), (.165, .492, zf + .020), (.212, .502, zf - .010), (.2235, .540, .190), (.2225, .610, .080), (.206, .700, .022), (.192, .800, .008), (.190, .900, .0065), (.190, .998, .0065)], .0045, K, 7, 6); [m.box(.022, .008, .012, K, .190, y, .006, b=.002) for y in (.83, .95)]
@gear('kitchen', 'floor', 'cooler fridge box portable simple', tints={'a': '#7d877c'}, proxy=250, top=.40, same={PB: K}, extra=dict(note='Back at z=0, front towards +Z.'))
def v_cool_box(m):
    A = 'lib_paint_satin@a'; w, d, zc = .536, .348, .180; q = lambda e, y, r=.032: rr(w - 2 * e, d - 2 * e, r - e * .6, y, 0, zc); loft(m, [q(.006, .012), q(0, .020), q(0, .292), q(.004, .300)], A, ang=40); loft(m, [q(-.004, .010), q(-.005, .016), q(-.005, .052), q(-.001, .058)], PB, ang=40); loft(m, [q(.008, .300), q(.008, .306)], K, caps=(0, 0))
    loft(m, [q(.002, .306), q(-.004, .312), q(-.004, .366), q(.002, .384), q(.018, .394), q(.040, .397)], PB, ang=50); loft(m, [q(.060, .396, .05), q(.063, .400, .05)], PB); [m.cyl(.014, .012, K, a * .22, 0, zc + b * .13, seg=12) for a in (-1, 1) for b in (-1, 1)]
    zf = zc + d / 2
    for s in (-1, 1):
        x = s * w / 2; [m.box(.018, .040, .022, PB, x + s * .006, .262, zc + k * .088, b=.004) for k in (-1, 1)]; m.tube(fillet([(x + s * .012, .262, zc - .086), (x + s * .023, .240, zc - .080), (x + s * .023, .240, zc + .080), (x + s * .012, .262, zc + .086)], .012, 3), .0088, PB, seg=10); m.cyl(.0112, .118, K, x + s * .023 - 0, .240, zc - .059, seg=12, axis='z', b=.002)
    for k in range(9): m.box(.0024, .0055, .130, PB, w / 2, .085 + k * .0125, zc + .02, b=0)
    m.extrude(rect(.150, .058, .010, 3, -.145, .245), .003, PB, 'z', at=(0, 0, zf - .001), b=.001); m.extrude(rect(.056, .028, .003, 2, -.172, .245), .0008, 'emit_display', 'z', at=(0, 0, zf + .0018)); [m.cyl(.006, .002, BR, -.122 + k * .022, .245, zf + .0015, seg=12, axis='z', b=.0006) for k in range(3)]
    m.box(.075, .050, .006, PB, .075, .285, zf + .001, b=.002); m.box(.060, .070, .006, PB, .075, .312, zf + .003, b=.0025); [m.box(.040, .003, .0015, BR, .075, .298 + k * .008, zf + .006, b=0) for k in range(3)]
    for k in range(3): m.extrude(rect(.42, .006, .003, 2, 0, .100 + k * .034), .0022, A, 'z', at=(0, 0, zf - .0005), b=.0008)
@coarse
def px_v_couch_bed_190(m):
    C = 'lib_linen@c'
    for x in (-.941, 0, .941): [m.box(.018, .382, .08, PLY, x, .191, z, b=0) for z in (.04, .64)]; m.box(.018, .09, .52, PLY, x, .337, .34, b=0)
    for z in (.0295, .6495): m.box(1.90, .08, .018, PLY, 0, .342, z, b=0)
    m.box(1.90, .10, .018, PLY, 0, .332, .711, b=0); m.box(1.90, .018, .72, PLY, 0, .391, .36, b=0)
    for x in (-.632, 0, .632): m.box(.630, .125, .668, C, x, .4625, .385, b=.025); m.box(.626, .315, .235, C, x, .690, .134, b=.03)
@coarse
def px_v_hang_bins_90(m):
    m.box(.90, .046, .012, BR, 0, .757, .006, b=0)
    for i in range(6): x = (i % 3 - 1) * .305; y = .362 * (i // 3); m.box(.272, .245, .180, 'lib_linen@b' if i in (2, 4) else 'lib_linen@c', x, y + .125, .098, b=.02); m.box(.20, .05, .12, 'lib_towel', x, y + .26, .098, b=0)
    for x in (-.39, -.22, -.085, .085, .22, .39): m.box(.022, .68, .003, K, x, .41, .004, b=0)
@coarse
def px_v_hang_shelf_35(m):
    C = 'lib_linen@c'; [m.box(.34, .012, .318, C, 0, .008 + k * .211, .167, b=0) for k in range(6)]; [m.box(.006, 1.06, .318, C, s * .168, .538, .167, b=0) for s in (-1, 1)]; m.box(.34, 1.06, .004, C, 0, .538, .006, b=0); m.box(.35, .025, .025, BR, 0, 1.186, .165, b=0)
    for k, (mat, h) in enumerate((('lib_towel', .13), ('lib_cotton@b', .135), ('lib_knit@a', .11), ('lib_cotton@b', .135), ('lib_towel', .085))): m.box(.28, h, .26, mat, 0, .015 + k * .211 + h / 2, .178, b=0)
    for s in (-1, 1): m.box(.030, .13, .030, K, s * .085, 1.13, .165, b=0); m.box(.017, .017, .165, BR, s * .15, 1.186, .083, b=0)
# ---- bed platform from wall to wall, and the shower at the door
PH, PD, LF, PT = .435, 1.03, .42, .018   # platform: top edge, depth, length of one leaf, sheet
@gear('seating', 'floor', 'sofa bed platform convertible storage simple', tints={'c': '#8d8a7c'}, proxy=420, top=.54, extra=dict(note='Back at z=0, from wall to wall. Shown as a sofa; the double leaf in front swings up to a bed 1.87 long on which one sleeps lengthwise. The uprights stand between the wheel arches; the space below is open to the back and, with the leaf up, to the front.'))
def v_platform_187(m):
    C = 'lib_linen@c'; W = 1.72; U = PH - PT; X = (-.655, 0., .655)
    for x in X: m.extrude([(.010, 0), (PD - .030, 0), (PD - .030, U), (.010, U)], PT, PLY, 'x', at=(x - PT / 2, 0, 0), b=.0015, grain='z', holes=[rpoly([(.20, .10), (PD - .25, .10), (PD - .25, U - .10), (.20, U - .10)], .05, 5)])
    for s in (-1, 1):
        m.box(.022, .045, PD - .02, PLY, s * (W / 2 - .011), U - .0225, PD / 2, b=.002, grain='z')   # cleat on the wall
        m.extrude(rect(W / 2 - .003, PD, .004, 2, s * W / 4, PD / 2), PT, PLY, 'y', at=(0, U, 0), b=.0015, grain='x', holes=[circle(.019, 20, s * W / 4, .32)])
    for y in (.045, U - .045): m.extrude(rect(W - .42, .070, .003, 1, 0, y), PT, PLY, 'z', at=(0, 0, .012), b=.0015, grain='x') if y > .1 else None
    for i, x in enumerate((-.33, .33)):   # canvas crates, seen when the leaf is up
        m.cushion(.50, .27, .36, 'lib_linen@b' if i else C, x, 0, PD - .25, r=.035, crown=.006, n=4); m.box(.44, .012, .30, K, x, .268, PD - .25, b=.004)
        strap(m, fillet([(x - .07, .17, PD - .066), (x - .06, .215, PD - .055), (x + .06, .215, PD - .055), (x + .07, .17, PD - .066)], .02, 3), .025, 'leather_tan', up=(0, 0, 1))
    zA = PD + .002; zB = zA + PT + .002
    for s in (-1, 1):   # the leaf in two panels a side, folded in front of the uprights
        m.hinge('hinge_leaf_a', 0, PH, PD); m.extrude(rect(W / 2 - .006, LF - .004, .012, 4, s * W / 4, PH - PT / 2 - LF / 2 + .007), PT, PLY, 'z', at=(0, 0, zA), b=.0015, grain='x')
        m.hinge('hinge_leaf_b', 0, PH - LF, zB - .001); m.extrude(rect(W / 2 - .006, LF - .004, .012, 4, s * W / 4, PH - PT / 2 - LF / 2 + .007), PT, PLY, 'z', at=(0, 0, zB), b=.0015, grain='x', holes=[rpoly([(s * W / 4 - .055, PH - .100), (s * W / 4 + .055, PH - .100), (s * W / 4 + .055, PH - .066), (s * W / 4 - .055, PH - .066)], .0165, 5)])
    m.hinge('hinge_leaf_a', 0, PH, PD); m.box(W - .05, .003, .012, BR, 0, PH - .008, PD + .001, b=.001); m.endhinge()
    m.hinge('hinge_legs', 0, 0, .70)   # screw-in legs, kept below until the bed is wanted
    for x in (-.80, -.06, .06, .80): m.cyl(.016, PH - PT, K, x, 0, .70, seg=16, b=.002); m.cyl(.024, .010, PB, x, 0, .70, seg=16, b=.002)
    m.endhinge(); D = (PD + 2 * LF - .010)
    for s in (-1, 1):
        x = s * W / 4; m.hinge('hinge_seat', 0, 0, 0); m.cushion(W / 2 - .008, .100, .715, C, x, PH, PD - .3575, r=.030, crown=.012, n=8, pipe=.0035, dent=.005)
        for k in range(3):   # three back cushions one behind the other, which make the rest of the mattress
            y, z = PH + .185, .050 + .101 * k; m.hinge(f'hinge_back{k}', 0, y, z)
            with m.at(T(x, y, z), R('X', 90)): m.cushion(W / 2 - .012, .099, .370, C, 0, 0, 0, r=.030, crown=.009, n=6, pipe=.0035, base=False)
            m.endhinge()
    m.hinge('hinge_pillows', 0, PH + .27, .365)
    for x, mt, a in ((-.62, 'lib_cotton', 8), (.60, 'lib_cotton', -7)):
        with m.at(T(x, PH + .27, .365), R('X', 74), R('Y', a)): m.cushion(.44, .11, .34, mt, 0, 0, 0, r=.05, crown=.03, n=6, base=False)
    m.endhinge()
def squarepath(w, d, r, y, seg=8): return [Vec((a, y, b)) for a, b in rect(w, d, r, seg)]
def curtainpath(w, d, r, n):
    """n points along the track with their outward normals."""
    P = squarepath(w, d, r, 0, 10); L = [0.]; m_ = len(P)
    for i in range(m_): L.append(L[-1] + (P[(i + 1) % m_] - P[i]).length)
    out = []; j = 0
    for k in range(n):
        t = L[-1] * k / n
        while L[j + 1] < t: j += 1
        a, b = P[j], P[(j + 1) % m_]; e = (b - a).normalized(); out.append((a.lerp(b, (t - L[j]) / max(1e-9, L[j + 1] - L[j])), Vec((e.z, 0, -e.x))))
    return out
@gear('bathroom', 'ceiling', 'shower rain curtain simple', tints={'c': '#e9e5da'}, proxy=300, same={PB: K}, extra=dict(note='Hangs from the ceiling: a flat rain head let into it, two taps beside it, a track all round with a curtain that reaches into the basin. Shown with the curtain pushed into one corner.'))
def v_shower_rain(m):
    C = 'lib_cotton@c'; tw, td, tr = .72, .66, .10; hx = -.075
    m.extrude(rect(.340, .340, .012, 3, hx, 0), .003, BR, 'y', at=(0, -.003, 0), b=.001, holes=[rect(.304, .304, .010, 3, hx, 0)]); m.box(.300, .006, .300, BR, hx, -.006, 0, b=.002)   # frame flush with the ceiling, the plate just under it
    for i in range(12):
        for j in range(12): m.cyl(.0028, .0022, K, hx - .1265 + i * .023, -.0110, -.1265 + j * .023, seg=6, b=0)
    kx = .215; m.extrude(rect(.078, .250, .012, 4, kx, 0), .004, BR, 'y', at=(0, -.004, 0), b=.001)
    m.hinge('hinge_taps', kx, 0, 0)
    for z, mat in ((-.066, RED), (.066, 'hose_blue')):   # cross-handled taps, hot and cold
        m.cyl(.021, .014, BR, kx, -.018, z, seg=24, b=.002); m.cyl(.017, .026, BR, kx, -.043, z, seg=24, b=.003); m.cyl(.0085, .0016, mat, kx, -.0445, z, seg=16, b=0)
        for a in (0, 90):
            with m.at(T(kx, -.031, z), R('Y', a + 45)): m.cyl(.0055, .070, BR, -.035, 0, 0, seg=10, axis='x', b=.002)
    m.endhinge()
    P = squarepath(tw, td, tr, -.009); m.tube(P, 1, PW, prof=[(-.009, -.009), (.009, -.009), (.009, .009), (-.009, .009)], up=(0, 1, 0), closed=True, ang=40)
    top, bot = -.030, -1.900; n = 23
    m.hinge('hinge_drawn', -tw / 2 + .05, 0, td / 2 - .05); Q = curtainpath(tw, td, tr, n * 8); N = len(Q)
    def sheet(u, v): i = round(u * N) % N; p, e = Q[i]; a = 2 * pi * n * i / N; k = .006 + .013 * min(1, v * 3) + .004 * sin(i * .37); return p + e * (k * sin(a) + .002 * sin(3.1 * a)) + Vec((0, top + (bot - top) * v, 0))
    m.grid(lambda u, v: sheet(1 - u, v), N, 3, C, thick=.0012, ang=80)
    for i in range(n): p, e = Q[i * 8 + 2]; m.box(.007, .020, .007, PW, p.x, -.026, p.z, b=.001)
    m.hinge('hinge_gathered', -tw / 2 + .05, 0, td / 2 - .05); g = 11; NG = g * 8
    def folds(u, v):   # pushed into the corner: deep folds along the bend of the track
        i = u * NG; t = u * .27; a = 2 * pi * i / 8; p = Vec((-tw / 2, 0, td / 2 - .27 + t * 1.0)) if t < .17 else Vec((-tw / 2 + (t - .17), 0, td / 2 - .10 + min(.10, (t - .17) * 1.1))); e = Vec((1, 0, -.25)).normalized() if t < .17 else Vec((.55, 0, -1)).normalized(); w = .012 + .030 * min(1, v * 4); return p + e * (w * sin(a) + .010) + Vec((0, top + (bot - top) * v, 0))
    m.grid(lambda u, v: folds(u, v), NG, 5, C, thick=.0012, ang=80); m.endhinge()
    m.hinge('hinge_water', hx, 0, 0)   # drops on their way down, a stretch every 0.24
    for i in range(12):
        for j in range(12):
            if (i * 5 + j * 3) % 3: continue
            y = -.05 - .24 * ((i * 7 + j * 11) % 12) / 12; x, z = hx - .1265 + i * .023, -.1265 + j * .023
            while y > -1.62: m.box(.0022, .105, .0022, 'glass_jar', x, y - .05, z, b=0); y -= .24
    m.endhinge()
@coarse
def px_v_shower_rain(m): m.box(.300, .006, .300, BR, -.075, -.006, 0, b=0); m.box(.08, .03, .25, BR, .215, -.02, 0, b=0); m.box(.05, 1.86, .24, 'lib_cotton@c', -.335, -.965, .20, b=0); m.box(.13, 1.86, .05, 'lib_cotton@c', -.26, -.965, .31, b=0)
@gear('bathroom', 'floor', 'shower basin drain simple', proxy=120, extra=dict(note='Let into the floor: the rim lies on the covering, the bottom falls 28 mm to the drain in the middle. The van\'s floor has a hole for it (van.basin in the design).'))
def v_basin_80(m):
    q = [rr(.800, .800, .030, .0004, 0, 0, 6), rr(.796, .796, .030, .003, 0, 0, 6), rr(.752, .752, .030, .003, 0, 0, 6), rr(.744, .744, .032, -.004, 0, 0, 6), rr(.730, .730, .036, -.017, 0, 0, 6), rr(.700, .700, .040, -.020, 0, 0, 6), rr(.110, .110, .050, -.0275, 0, 0, 6)]
    loft(m, q, 'basin', caps=(0, 1), ang=40); m.cyl(.047, .003, BR, 0, -.0275, 0, seg=32, b=.001); m.cyl(.034, .0012, K, 0, -.0250, 0, seg=28, b=0)
    for k in range(5): m.box(.062 - .010 * abs(k - 2), .0016, .004, BR, 0, -.0234, -.022 + k * .011, b=0)
    for a in range(-6, 7):   # raised bars against slipping
        if abs(a) > 1: m.box(.42, .0022, .010, 'basin', 0, -.0205 - .0035 * (1 - abs(a) / 7), a * .045, b=.001)
@gear('water', 'floor', 'water tank pump heater simple', proxy=260, same={PB: K}, extra=dict(note='Back at z=0. A flat tank for 45 litres, a pump and a small 12 V boiler on one board, low enough to stand under the couch.'))
def v_water_box(m):
    m.box(.80, .015, .46, PLY, 0, .0075, .23, b=.002, grain='x'); q = []
    for y, e, r in ((.016, .014, .03), (.024, 0, .04), (.100, 0, .04), (.108, .008, .04), (.118, .008, .04), (.126, 0, .04), (.236, 0, .04), (.252, .010, .035), (.258, .026, .025)): q.append(rr(.50 - 2 * e, .40 - 2 * e, r, y, -.135, .225, 5))
    loft(m, q, 'tank_white', ang=50); m.cyl(.036, .018, PB, -.28, .258, .30, seg=24, b=.003); knurl_at = m.at(T(-.28, .262, .30)); knurl_at.__enter__(); knurl(m, .040, .014, PB, 14); m.stack.pop()
    for x in (-.27, .0): strap(m, fillet([(x, .016, .437), (x, .05, .428), (x, .256, .426), (x, .2615, .40), (x, .2615, .05), (x, .256, .024), (x, .016, .016)], .02, 3), .025, WEB, up=(1, 0, 0))
    m.box(.205, .235, .215, PW, .275, .015 + .1175, .125, b=.022); m.cyl(.018, .010, PB, .275, .132, .2325, seg=20, axis='z', b=.002); m.box(.05, .012, .002, 'emit_led', .275, .185, .2335, b=0)   # boiler with its knob
    m.box(.080, .060, .080, 'device_grey', .235, .046, .330, b=.008); m.cyl(.032, .095, K, .275, .048, .330, seg=20, axis='x', b=.006)   # pump
    m.tube(spline([(.115, .045, .33), (.16, .040, .335), (.195, .046, .33)], 5), .0075, 'hose_blue', seg=8); m.tube(spline([(.235, .076, .33), (.235, .125, .33), (.225, .150, .28), (.225, .150, .233)], 5), .0075, 'hose_blue', seg=8); m.tube(spline([(.325, .150, .233), (.330, .160, .30), (.350, .130, .38), (.380, .10, .43)], 5), .0075, RED, seg=8); m.tube(spline([(.235, .110, .33), (.29, .14, .37), (.345, .08, .41), (.385, .07, .43)], 5), .0075, 'hose_blue', seg=8)
@coarse
def px_v_couch_bed_190(m):
    for x in (-.941, 0, .941): m.box(.018, .382, .66, PLY, x, .191, .34, b=0)
    m.box(1.90, .09, .70, PLY, 0, .355, .36, b=0); m.box(1.89, .12, .668, 'lib_linen@c', 0, .46, .385, b=0)
@coarse
def px_v_platform_187(m):
    C = 'lib_linen@c'; m.box(1.72, .018, 1.03, PLY, 0, .426, .515, b=0); m.box(1.71, .42, .036, PLY, 0, .218, 1.052, b=0); m.box(1.71, .10, .715, C, 0, .487, .672, b=0)   # without the back: its shade would stay on the wall when it is laid down
    for x in (-.655, 0, .655): m.box(.018, .417, 1.0, PLY, x, .2085, .505, b=0)
@coarse
def px_v_beanbag(m): beanskin(m, 18, 10, 0)
if __name__ == '__main__': run()
