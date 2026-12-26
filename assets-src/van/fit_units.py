"""Galleys, tall units, overhead cupboards."""
from fit_kit import *
RIM = {'+y': 'front rim'}
KT = dict(a='#dfe3dc', b='#2f3234')
def drawers(*h): return [('drawer', x) for x in h]
FR85, FR140, FRD = '12 V compressor fridge, 65 L, front loading', '12 V compressor fridge, 140 L', '12 V drawer fridge, 36 L'
def sink_round(s, x, z, r, y=.90, lid=True):
    s.dish(circle(r, 28), [(-.012, 0), (-.0115, .002), (-.001, .0022), (.004, -.002), (.010, -.09), (.030, -.128), (r - .022, -.137), (r - .018, -.140)], STEEL, x, y, z); s.hw(f'Round steel sink {round(r * 2000)} mm with waste')
    s.keep('sink bowl', circle(r - .004, 24, x, z), y - .142, y - TOPT)
    if lid:   # half of the split lid stays on as a draining board
        p = [(x + (r - .004) * cos(a), z + (r - .004) * sin(a)) for a in [pi / 2 + .05 + (pi - .1) * k / 14 for k in range(15)]]; s.ply('Sink lid half', 'y', p, y + .0025, P12, 'ply12', PLY, [{'c': (x - r * .55, z), 'r': .013, 'for': 'finger hole'}], 'y', ['all round'], b=.0015)
        s.record('Sink lid half', 'y', [(2 * x - a, b) for a, b in p], y + .0025, P12, 'ply12', [{'c': (x + r * .55, z), 'r': .013, 'for': 'finger hole'}], 'y', ['all round']); s.step('Saw the sink lid {Sink lid half} in two and oil it.')
def towel_bar(s, x, w):
    """Slim bar on the front, under the overhang of the worktop."""
    f = s.zf + P15; s.tube(fillet([(x, .845, f), (x, .845, f + .037), (x + w, .845, f + .037), (x + w, .845, f)], .008, 3), .005, BLK, 8); s.hw(f'Towel bar {round(w * 1000)} mm, black')
@model
def v_base_60():
    s = Fit('v_base_60', 'kitchen', ['kitchen', 'drawers'], (.60, .90, .50), tints=KT, top=.90, over=RIM); s.unit(.60, .50, .90, [(.60, drawers(.17, .27, None))]); s.worktop(.60, .50); return s
@model
def v_galley_90():
    s = Fit('v_galley_90', 'kitchen', ['kitchen', 'sink', 'induction', 'small'], (.90, .90, .50), tints=KT, top=.90, over={'+y': 'tap; front rim at .909'}); s.unit(.90, .50, .90, [(.42, [('door', None, 'tr')]), (.48, drawers(.33, None))])
    x, z, r = -.235, .262, .148; h = [{'c': (x, z), 'r': r + .003, 'for': 'sink'}, {'c': (x, .058), 'r': .0175, 'for': 'tap'}, {'poly': rect(.272, .332, .006, 2, .225, .237), 'for': 'induction plate'}]; s.worktop(.90, .50, h); sink_round(s, x, z, r); s.tap(x, .058, .90)
    s.box(.29, .005, .35, GLASS, .225, .9018, .237, b=.0015); s.hw('Induction plate 290 x 350 mm, built in'); s.keep('induction plate', rect(.27, .33, 0, 1, .225, .237), .835, .87)
    for q in (.095, .092, .030): s.lathe([(q, 0), (q + .0012, .0004), (q + .0024, 0)], STEEL, 36, at=(.225, .9043, .222))
    for i in range(5): s.cyl(.0035, .0005, STEEL, .225 + (i - 2) * .028, .9043, .383, 8, b=0)
    s.step('Set the sink and the induction plate into their cut-outs with sealant, then fit the tap, waste and wiring.'); return s
@model
def v_galley_120():
    s = Fit('v_galley_120', 'kitchen', ['kitchen', 'sink', 'gas', 'drawers'], (1.20, .90, .50), tints=KT, top=.90, over={'+y': 'tap; front rim at .909'}, proxy=550); s.unit(1.20, .50, .90, [(.45, [('door', None, 'tr')]), (.75, drawers(.20, .27, None))], nose=.043)
    x, z, r = -.365, .225, .152; h = [{'c': (x, z), 'r': r + .003, 'for': 'sink'}, {'c': (x + .115, .058), 'r': .0175, 'for': 'tap'}, {'poly': rect(.455, .295, .02, 3, .235, .225), 'for': 'cooktop'}]; s.worktop(1.20, .50, h); sink_round(s, x, z, r); s.tap(x + .115, .058, .90, .23, .15, fold=True); s.cooktop(.235, .225, .90)
    towel_bar(s, -.55, .35); s.step('Set the sink and the cooktop into their cut-outs with sealant, then fit the tap, waste, gas and the towel bar.'); return s
@model
def v_galley_160():
    s = Fit('v_galley_160', 'kitchen', ['kitchen', 'sink', 'gas', 'fridge', 'large'], (1.60, .90, .52), tints=KT, top=.90, over={'+y': 'tap; upstand at .98, front rim at .909'}, proxy=600); s.unit(1.60, .52, .90, [(.48, [('door', None, 'tr')]), (.58, drawers(.17, .27, None)), (.54, [('dfridge', .45, FRD), ('drawer', None)])], nose=.043)
    x, z = -.555, .235; p = rect(.36, .30, .045, 5); h = [{'poly': rect(.366, .306, .045, 4, x, z), 'for': 'sink'}, {'c': (x, .046), 'r': .0175, 'for': 'tap'}, {'poly': rect(.455, .295, .02, 3, -.03, .235), 'for': 'cooktop'}]; s.worktop(1.60, .52, h, upstand=.08)
    s.dish(p, [(-.014, 0), (-.0135, .002), (-.001, .0022), (.004, -.002), (.010, -.13), (.026, -.150), (.12, -.156)], STEEL, x, .90, z); s.lathe([(.032, 0), (.030, .003), (.020, .003), (.018, .001), (0, .001)], STEEL, 16, at=(x, .744, z)); s.hw('Steel sink 360 x 300 mm with waste'); s.keep('sink bowl', rect(.35, .29, .045, 4, x, z), .744, .87); s.tap(x, .046, .90, .24, .17, fold=True); s.cooktop(-.03, .235, .90); towel_bar(s, -.74, .35)
    s.step('Slide the drawer fridge into its bay and screw it to the divider.'); s.step('Set the sink and the cooktop into their cut-outs with sealant, then fit the tap, waste, gas and the towel bar.'); return s
@model
def v_fridge_55():
    s = Fit('v_fridge_55', 'kitchen', ['kitchen', 'fridge'], (.55, .90, .52), tints=KT, top=.90, over=RIM); s.unit(.55, .52, .90, [(.55, [('drawer', .16), ('fridge', None, FR85)])]); s.worktop(.55, .52); s.step('Slide the fridge in, leave 20 mm of air behind it and screw it to the sides.'); return s
@model
def v_tall_fridge_60():
    s = Fit('v_tall_fridge_60', 'kitchen', ['kitchen', 'fridge', 'tall'], (.60, 1.90, .55), tints=KT, proxy=450); s.unit(.60, .55, 1.90, [(.60, [('door', None, 'br'), ('fridge', 1.24, FR140)])], tall=True); s.step('Slide the fridge in, leave 20 mm of air behind it and screw it to the sides.'); return s

TINS = ('#8a3b2e', '#c79a3d', '#3f5a4a', '#d8cfbb', '#35506b', '#b56a3c'); GRAIN = ('#d9c08a', '#8f5b34', '#e6dcc4', '#5a3a26', '#a8803f', '#7d8f55', '#c6703c')
matdef('glass_jar', 'e6efec', rough=.06, alpha=.22)
def jar(s, x, y, z, r, h, c, lid='#2b2b2c', seg=12):
    s.lathe([(r * .92, 0), (r, .006), (r, h * .78), (r * .80, h * .90), (r * .80, h * .93)], 'glass_jar', seg, at=(x, y, z)); s.lathe([(0, .004), (r * .90, .005), (r * .93, h * s.r.uniform(.5, .74)), (0, h * .74)], c, seg, at=(x, y, z)); s.cyl(r * .86, h * .12, lid, x, y + h * .89, z, seg, b=.002)
def tin(s, x, y, z, r, h, c, seg=12): s.lathe([(r * .97, 0), (r, .003), (r, h - .003), (r * .97, h), (r * .93, h - .003), (0, h - .003)], '#b9bcbe', seg, at=(x, y, z)); s.lathe([(r + .0006, h * .08), (r + .0006, h * .92)], c, seg, at=(x, y, z))
def packet(s, x, y, z, w, h, d, c):
    with s.at(T(x, y, z), R('Y', s.r.uniform(-5, 5))): s.box(w, h, d, c, 0, h / 2, 0, b=.003); s.box(w * .72, h * .22, d + .001, '#efe9db', 0, h * .62, 0, b=0)
def groceries(s, a, b, y, z, hmax, back=True):
    """A shelf's worth: jars and tins in front, taller packets behind."""
    for zz, tall in ((z - .115, 1), (z, 0)) if back else ((z, 0),):
        x = a
        while True:
            k = s.r.random(); r = s.r.uniform(.034, .046); h = min(hmax * (.92 if tall else .74), s.r.uniform(.15, .24) if tall else s.r.uniform(.10, .165)); wd = 2 * r + .006
            if x + wd > b: break
            cx = x + wd / 2
            if tall and k < .5: packet(s, cx, y, zz, wd - .01, h, .055, s.r.choice(TINS))
            elif k < .72: jar(s, cx, y, zz, r, h, s.r.choice(GRAIN), s.r.choice(('#2b2b2c', '#c9a878', '#b9bcbe')))
            else: tin(s, cx, y, zz, r * .95, min(h, .115), s.r.choice(TINS))
            x += wd + s.r.uniform(.001, .008)
@model
def v_pantry_45():
    s = Fit('v_pantry_45', 'storage', ['pantry', 'kitchen', 'tall', 'food'], (.45, 1.90, .50), tints=dict(a='#dfe3dc'), proxy=600); W = .45; hs = .325; s.unit(W, .50, 1.90, [(W, [('open', hs), ('open', hs), ('open', hs), ('open', hs), ('drawer', None)])], tall=True)
    y1 = 1.90; y0 = y1 - 4 * hs; ww = W - .10; h = [{'poly': rect(ww, hs - .095, .028, 4, 0, y1 - hs * i - .045 - (hs - .095) / 2), 'for': 'window'} for i in range(4)] + [{'c': (0, y0 + .027), 'r': .0135, 'for': 'finger hole'}]
    s.front('Pull-out front', -W / 2, W / 2, y0, y1, s.zf, holes=h, dark=False); b = y1 - 4 * hs
    for i in range(4):   # the front's cross pieces hold the jars; each shelf stands 25 mm below the window
        ys = y1 - hs * (i + 1) + P15 / 2; dz = zb(ys + .2); s.tube([(-W / 2 + .02, ys + .115, .474), (W / 2 - .02, ys + .115, .474)], .003, BLK, 6); s.hw('Steel rod 6 mm x 420 mm, shelf rail'); groceries(s, -W / 2 + .022, W / 2 - .022, ys, .425, hs - P15 - .03, back=True)
    s.hw('Full-extension pantry slide 450 mm, locking', 2); s.step('Rout the windows of the pull-out front {Pull-out front}, screw it to the shelf frame on its slides and add the shelf rails.'); return s

def garment(s, x, y, z, hw, ln, mat, seed=0, th=.020):
    """Something on a hanger, its shoulders along z: a flattened sleeve of cloth with folds that open towards the hem."""
    ph = s.r.uniform(0, 6); k = s.r.choice((3, 4, 5)); fl = s.r.uniform(1.0, 1.14); rows = [(.05, 0), (.10, .012), (hw * .8, .045), (hw, .085), (hw * .97, .17)] + [(hw * (.97 + (fl - .97) * q), .17 + (ln - .17) * q) for q in (.25, .5, .75, .96, 1)]
    def f(u, v):
        i = min(int(round(v * (len(rows) - 1))), len(rows) - 1); w, d = rows[i]; q = d / ln; a = -2 * pi * u; c = cos(a); t = th * min(1, .35 + 3 * q) * (1 if i < len(rows) - 1 else .9); fo = .010 * min(1, q * 2.2) * sin(c * k * 1.7 + ph + q * 1.2); return (x + sin(a) * t + fo, y - d - .006 * q * cos(c * 7 + ph), z + c * w)
    s.grid(f, 18, len(rows) - 1, mat, ang=80); s.tube([(x, y - .002, z - hw * .3), (x, y + .008, z), (x, y + .03, z), (x, y + .045, z + .012), (x, y + .055, z), (x, y + .047, z - .010)], .0016, BLK, 4)
@model
def v_wardrobe_60():
    s = Fit('v_wardrobe_60', 'storage', ['wardrobe', 'clothes', 'tall'], (.60, 1.90, .50), tints=dict(a='#dfe3dc', c='#8d7a62'), proxy=600, over={'+z': 'open door'}); W = .60; o = s.unit(W, .50, 1.90, [(W, [('open', None), ('drawer', .235), ('drawer', .235)])], tall=True); _, a, b, y0, y1, *_ = o[0]; y0 += P15 / 2 - .009; zf = s.zf
    s.front('Door', -W / 2, 0, y0, y1, zf, 'r'); s.quad(-W / 2 + .002, -.03, y0, y1, zf - .003, BLK); s.hinge('hinge_door', W / 2 - .002, 0, zf + .002)
    with s.at(T(W / 2 - .002, 0, zf + .002), R('Y', 62), T(-W / 2 + .002, 0, -zf - .002)): s.front('Door', 0, W / 2, y0, y1, zf, 'l', dark=False, rec=False)
    s.endhinge(); s.front('Door', 0, W / 2, y0, y1, zf, 'l', dark=False, show=False); s.hw('Concealed hinge, 110 degrees', 6); s.hw('Push latch for a finger hole, 15 mm front', 2); s.hw('Clothes rail 570 mm with end sockets')
    yr = 1.60; zr = .30; s.cyl(.0125, b - a, BLK, a, yr, zr, 12, axis='x'); x = a + .04; i = 0; M_ = ['lib_linen@c', '#3c4a58', '#cfc6b4', '#6d7358', 'lib_linen@c', '#26292d', '#a65f3e', '#8fa0a8', '#e3ddd0', '#50443a']
    while x < b - .03: garment(s, x, yr - .052, zr, s.r.uniform(.148, .166), (.62, .78, .70, .88, .66)[i % 5], M_[i % len(M_)], th=s.r.uniform(.016, .024)); x += s.r.uniform(.048, .062); i += 1
    s.pile(.15, y0 + .012, .30, .23, .27, ('#d6cdbb', '#5b6b72', '#9a5b41'), .046)   # folded jumpers on the floor of the hanging space
    s.step('Fit the clothes rail 300 mm below the top and hang the two doors {Door}.'); return s

# ---- overhead cupboards: wall anchor, origin at the lower back edge
def over_body(s, W, D, n, H=.34, fronts=True):
    zf = D - P15 if fronts else D; BD = zf - .002 if fronts else D; b = P6 + .0002; yb = .010; xs = [-W / 2 + W * i / n for i in range(n + 1)]; w = lambda y: b + y * LEAN
    for x in (-W / 2, W / 2 - P12): s.ply('Side', 'x', [(w(0), 0), (BD, 0), (BD, H), (w(H), H)] if fronts else rpoly([(w(0), 0, 0), (BD, 0, .02), (BD, .10, .05), (BD - .05, H, .02), (w(H), H, 0)], 0, 4), x, P12, 'ply12', edges=['front'], note='back edge slanted 10 degrees with the van wall')
    i0, i1 = -W / 2 + P12, W / 2 - P12; fr = BD - (0 if fronts else .052); s.ply('Bottom', 'y', box4(i0, w(yb + P12), i1, BD), yb, P12, 'ply12', grain='x', edges=['front']); s.ply('Top', 'y', box4(i0, w(H), i1, fr), H - P12, P12, 'ply12', grain='x', edges=['front'])
    for x in xs[1:-1]:
        q = yb + P12; t = H - P12; s.ply('Divider', 'x', [(w(q), q), (BD, q), (BD, t), (w(t), t)] if fronts else [(w(q), q), (BD - .02, q), (fr + .002, t), (w(t), t)], x - P12 / 2, P12, 'ply12', edges=['front'], note='back edge slanted 10 degrees')
    with s.at(R('X', math.degrees(SLANT))): s.ply('Back', 'z', box4(-W / 2, 0, W / 2, H / cos(SLANT) - .001), 0, P6, 'ply6', grain='x', note='leans 10 degrees with the van wall')
    s.step('Saw the slanted back edges of the sides {Side} at 10 degrees, then glue and screw bottom {Bottom} and top {Top} between them.')
    if n > 1: s.step('Slide in the divider {Divider} and screw it from above and below.')
    s.step('Fix the back {Back}; it is the face that bolts to the van wall.')
    if fronts:
        for i in range(n): s.front('Lift-up door', xs[i], xs[i + 1], 0, H, zf, 'bottom')
        s.hw('Lift-up hinge', 2 * n); s.hw('Gas strut 60 N', 2 * n); s.hw('Push latch for a finger hole, 15 mm front', n); s.step('Hang the lift-up doors {Lift-up door} with 3 mm gaps, then fit struts and latches.')
    z = BD - .03; s.box(W - .06, .006, .018, BLK, 0, .0068, z, b=.001); s.box(W - .064, .002, .012, 'emit_led', 0, .0032, z, b=0); s.hw(f'LED strip in aluminium channel, 12 V, {round(W * 1000 - 60)} mm'); s.hw('M6 bolt with rivet nut in the van wall', 4 if W < .8 else 6); s.step('Screw the light strip under the bottom, 30 mm behind the front edge, and bolt the cupboard to the van wall.'); return z
def lamp(z, y=-.012, lm=250): return [dict(p=[0, y, round(z, 3)], lm=lm, k=2900, type='spot', dir=[0, -1, 0], cone=120)]
def over(w, n):
    name = f'v_over_{round(w * 100)}'
    def f(): s = Fit(name, 'storage', ['overhead', 'cupboard', 'light'], (w, .34, .30), tints=dict(a='#dfe3dc'), anchor='wall', lights=lamp(.253), proxy=300); over_body(s, w, .30, n); return s
    REG[name] = f
for w, n in ((.60, 1), (.90, 2), (1.20, 2)): over(w, n)
@model
def v_over_open_90():
    W, D = .90, .26; s = Fit('v_over_open_90', 'storage', ['overhead', 'shelf', 'light', 'books', 'blankets'], (W, .34, D), tints=dict(c='#9c6b4a'), anchor='wall', lights=lamp(.23), proxy=500); over_body(s, W, D, 2, fronts=False); y = .022
    s.ply('Front lip', 'z', rpoly([(-W / 2 + P12, y, 0), (W / 2 - P12, y, 0), (W / 2 - P12, y + .035, .004), (-W / 2 + P12, y + .035, .004)]), D - .016, P12, 'ply12', grain='x', edges=['top'], b=.0015); s.tube([(-W / 2 + .006, y + .075, D - .012), (W / 2 - .006, y + .075, D - .012)], .004, BLK, 8); s.hw('Steel rod 8 mm x 880 mm, shelf rail'); s.step('Glue the front lip {Front lip} on the bottom and push the rail through its holes.')
    s.pile(-.33, y, .142, .19, .165, ('lib_knit@c', '#d9d0be', 'lib_knit@c', '#6c7672'), .053); s.pile(-.115, y, .142, .19, .165, ('#efe9dc', '#9aa79a', 'lib_knit@c'), .050)   # folded blankets
    x = .018
    for i in range(9):   # books, the last ones leaning
        t = s.r.uniform(.016, .034); h = s.r.uniform(.17, .225); d = s.r.uniform(.125, .15); c = s.r.choice(('#7b3f33', '#d8cfbb', '#31475a', '#4d5d49', '#c39a4a', '#26282b', '#b9b2a2', '#8c5a3a'))
        with s.at(T(x, y, .20 - d / 2), R('Z', -9 if i > 6 else 0)): s.box(t, h, d, c, t / 2, h / 2, 0, b=.0015); s.box(t - .005, h - .006, .002, '#e9e2d0', t / 2, h / 2, -d / 2, b=0); s.box(t * .86, .010, .0012, '#e9e2d0', t / 2, h * .8, d / 2 + .0003, b=0)
        x += t + (.006 if i > 5 else .001)
    p = rect(.165, .15, .03, 4); s.dish(p, [(.014, 0), (.006, .03), (.001, .09), (-.001, .125), (-.004, .132), (.004, .135), (.008, .130), (.012, .02)], 'lib_wicker', .345, y, .148); s.cushion(.135, .06, .12, '#cdbfa5', .345, y + .075, .148, r=.028, crown=.012, n=4, wrinkle=.006)
    return s
