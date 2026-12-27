"""Beds, benches, seats."""
from fit_kit import *
BT = dict(a='#dfe3dc', b='#d8cdb8', c='#8f9a8b')
def duffel(s, x, y, z, c='#5a5f4c', L=.46, r=.115):
    """Canvas bag lying along x."""
    V = lambda u, v: (x + (u - .5) * L * (1 - .10 * abs(cos(2 * pi * v)) * (abs(2 * u - 1) ** 6)), y + r * .92 + r * (.92 if sin(2 * pi * v) < 0 else 1) * sin(2 * pi * v) * (1 - .22 * abs(2 * u - 1) ** 3) + .006 * noise.noise(Vec((u * 7, v * 5, 1))), z + r * 1.05 * cos(2 * pi * v) * (1 - .18 * abs(2 * u - 1) ** 3))
    s.grid(V, 10, 14, c, ang=80)
    for k in (-1, 1): s.cyl(r * .80, .004, c, x + k * L * .495 - .002, y + r * .92, z, 14, axis='x'); s.tube([(x + k * L * .2, y + r * .92 + r * 1.02 * sin(a), z + r * 1.08 * cos(a)) for a in np.linspace(-.6, pi + .6, 12)], .011, '#3a2c20', 4, prof=[(-1, -.15), (1, -.15), (1, .15), (-1, .15)])
    s.tube(fillet([(x - L * .2, y + r * 1.85, z + .02), (x - L * .16, y + r * 2.25, z + .05), (x + L * .16, y + r * 2.25, z + .05), (x + L * .2, y + r * 1.85, z + .02)], .04, 4), .006, '#3a2c20', 6)
def frame_hw(s, n): s.hw('Corner bracket for 30 x 30 profile', n); s.hw('T-nut and M6 bolt', n * 2); s.hw('L-foot bolted to a floor rivet nut', 4)

def cross_bedding(s, h, x0=-.675, x1=.675): 
    with s.at(T((x0 + x1) / 2, 0, 0)): s.bed(x1 - x0, 1.69, h, .12, pillows=(-.335, .335), pw=.60, pd=.42, pmat=('lib_cotton', 'lib_linen@c'), yf=.34, flap=.30, side=.035, foot=.02, th=.040, tris=3600, seed=3, halves=2, lean=58, sim=.98)
@model
def v_bed_cross_135():
    s = Fit('v_bed_cross_135', 'bed', ['bed', 'garage', 'rear', 'storage'], (1.35, .98, 1.70), wall=False, tints=BT, proxy=700, top=.98, over={'+y': 'duvet and pillows'}); xf = .645; yr = .827; e = 1.70 / 2
    for x in (-.66, xf): s.alu('Rail across the van', (x, yr, -e), (x, yr, e))
    s.alu('Middle rail', (-.0075, yr, -e + .03), (-.0075, yr, e - .03))
    for z in (-e + .015, e - .015):
        s.alu('Side rail', (-.645, yr, z), (xf - .015, yr, z))
        for x in (-.66, xf): s.alu('Leg', (x, 0, z), (x, yr - .015, z))
    for x, k in ((-.66, 1), (xf, -1)):   # brackets seen from the garage
        for z, q in ((-e + .015, 1), (e - .015, -1)): s.extrude([(0, 0), (q * .055, 0), (0, -.055)], .004, '#2b2c2e', 'x', at=(x - .002, yr - .015, z + q * .015)); s.extrude([(0, 0), (k * .055, 0), (0, -.055)], .004, '#2b2c2e', 'z', at=(x + k * .015, yr - .015, z - .002))
    s.slats('Slat', [-e + .06 + i * (1.70 - .12) / 11 for i in range(12)], -.675, .660, yr + .015, along='x'); frame_hw(s, 16)
    hw_, y0, y1 = .66, .27, .73; H = [{'poly': rect(hw_, y1 - y0, .04, 4, c, (y0 + y1) / 2), 'for': 'cubby'} for c in (-.40, .40)]
    s.ply('End panel', 'x', rpoly([(-e, 0, 0), (e, 0, 0), (e, .90, .03), (-e, .90, .03)], 0, 4), .660, P15, 'hpl', FR, H, 'x', ['all round', 'cubbies'])
    for c in (-.40, .40):
        a, b = c - hw_ / 2 - P12, c + hw_ / 2 + P12; x0 = .36
        for y in (y0 - P12, y1): s.ply('Cubby top and bottom', 'y', box4(x0 + P6, a, .660, b), y, P12, 'ply12', grain='y', show=y < y1)
        for z in (a, b - P12): s.ply('Cubby side', 'z', box4(x0 + P6, y0, .660, y1), z, P12, 'ply12', grain='x')
        s.ply('Cubby back', 'x', box4(a, y0 - P12, b, y1 + P12), x0, P6, 'ply6', grain='x')
    with s.at(T(.52, y0, .40), R('Y', 90)): s.pile(.15, 0, 0, .28, .22, ('lib_linen@c', '#d9d0be', 'lib_linen@c', '#6c7672')); s.dish(rect(.25, .20, .03, 4), [(.02, 0), (.008, .05), (.001, .13), (-.003, .150), (.004, .153), (.010, .146), (.016, .03)], '#a88350', -.16, 0, 0); s.cushion(.21, .07, .16, '#cdbfa5', -.16, .09, 0, r=.03, crown=.014, n=4, wrinkle=.006)
    with s.at(T(.52, y0, -.40), R('Y', 90)):
        duffel(s, -.05, 0, 0)
        for i, (t, h, c) in enumerate(((.03, .21, '#7b3f33'), (.022, .19, '#31475a'), (.034, .22, '#d8cfbb'), (.02, .18, '#4d5d49'))): s.box(t, h, .15, c, .22 + .031 * i, h / 2, .03, b=.0015)
    cross_bedding(s, .98, -.675, .658); s.step('Cut the profiles, bolt the legs {Leg} to the rails {Rail across the van} and {Side rail} with corner brackets, then add the middle rail {Middle rail}.'); s.step('Bolt the frame to the floor and to the van walls.'); s.step('Screw the slats {Slat} across the rails, 70 mm apart.'); s.step('Glue the cubby boxes {Cubby top and bottom} {Cubby side} {Cubby back} behind the cut-outs of the end panel {End panel}.'); s.step('Screw the end panel to the frame and lay the mattress halves {Mattress half} in.'); return s
@model
def v_bed_cross_135_low():
    s = Fit('v_bed_cross_135_low', 'bed', ['bed', 'rear', 'drawers', 'low'], (1.35, .62, 1.70), wall=False, tints=BT, proxy=700, top=.62, over={'+y': 'duvet and pillows'}); e = .85; yr = .467; D = .62; x0 = .675 - D
    with s.at(T(x0, 0, 0), R('Y', 90)): s.unit(1.70, D, .482, [(.566, [('drawer', None)]), (.568, [('drawer', None)]), (.566, [('drawer', None)])], topped=False)
    s.alu('Rail across the van', (-.66, yr, -e), (-.66, yr, e))
    for z in (-e + .015, e - .015): s.alu('Side rail', (-.645, yr, z), (x0, yr, z)); s.alu('Leg', (-.66, 0, z), (-.66, yr - .015, z)); s.extrude([(0, 0), (.055, 0), (0, -.055)], .004, BLK, 'z', at=(-.645, yr - .015, z - .002))
    s.alu('Leg', (-.66, 0, 0), (-.66, yr - .015, 0)); frame_hw(s, 8); s.slats('Slat', [-e + .06 + i * 1.58 / 11 for i in range(12)], -.675, .675, .482, along='x')
    cross_bedding(s, .62); s.step('Bolt the frame of legs {Leg} and rails {Rail across the van} {Side rail} to the back of the drawer box and to the floor.'); s.step('Screw the slats {Slat} down, 70 mm apart, and lay the mattress halves {Mattress half} on.'); return s
@model
def v_bed_side_70(): return bed_side('v_bed_side_70', .70)
@model
def v_bed_side_64(): return bed_side('v_bed_side_64', .64)   # two of them leave a way between them, and one leaves more floor in the narrow body of 1995
def bed_side(name, D):
    W = 1.90; s = Fit(name, 'bed', ['bed', 'single', 'drawers', 'daybed'], (W, .62, D), tints=BT, proxy=500, top=.62, over={'+y': 'pillow and blanket'}); s.unit(W, D, .482, [(.633, [('drawer', None)]), (.634, [('drawer', None)]), (.633, [('drawer', None)])], topped=False)
    s.slats('Slat', [-W / 2 + .05 + i * (W - .10) / 13 for i in range(14)], .006, D, .482)
    with s.at(T(0, 0, D / 2), R('Y', 90)): s.bed(D - .006, W - .006, .62, .12, mat='lib_linen@c', duvet='lib_knit@b', pillows=(0,), pw=D - .12, pd=.40, yf=-.10, flap=.22, side=.03, foot=.02, th=.022, tris=3600, seed=5, lean=40)
    s.step('Screw the slats {Slat} on, 70 mm apart, and lay the mattress {Mattress} on.'); return s
def readlamp(s, x, y, z):
    """Small black reading light on an end panel facing +X."""
    s.cyl(.022, .012, BLK, x, y, z, 14, axis='x', b=.002); s.tube(spline([(x + .01, y, z), (x + .05, y + .035, z), (x + .09, y + .02, z)], 5), .004, BLK, 8)
    with s.at(T(x + .088, y + .024, z), R('Z', 40)): s.lathe([(.016, -.045), (.018, -.043), (.018, -.004), (.012, 0), (0, 0)], BLK, 14); s.lathe([(0, -.0435), (.0155, -.0435)], 'emit_bulb', 12)
    s.hw('Reading light, 12 V, with switch'); return dict(p=[round(x + .118, 3), round(y - .012, 3), round(z, 3)], lm=120, k=2700, type='spot', dir=[.64, -.77, 0], cone=90)
@model
def v_bunks_70():
    W, D, H = 1.80, .70, 1.75; s = Fit('v_bunks_70', 'bed', ['bed', 'bunk', 'children', 'drawers'], (W, H, D), tints=BT, proxy=700, top=.45); BD = D - P15 - .002; b = P6
    so = rpoly([(.046, 0, 0), (BD - KICKZ, 0, 0), (BD - KICKZ, KICK, 0), (BD, KICK, 0), (BD, .335, 0), (D, .335, 0), (D, H, .12), (b + zb(H), H, .03), (b, 1., 0), (b, .05, 0), (.046, .05, 0)], 0, 6)
    s.unit(W, D, .332, [(.90, [('drawer', None)]), (.90, [('drawer', None)])], topped=False, sides=so, sholes=[{'poly': rect(.30, .20, .08, 5, .40, .84), 'for': 'air and light'}]); i0, i1 = -W / 2 + P15, W / 2 - P15
    s.slats('Lower slat', [i0 + .05 + i * (i1 - i0 - .10) / 12 for i in range(13)], b, .650, .332, show=False)
    g = rpoly([(i0, 1.10, 0), (i1, 1.10, 0), (i1, 1.25, 0), (.44, 1.25, .06), (.32, 1.41, .06), (i0, 1.41, 0)], 0, 6); s.ply('Guard rail', 'z', g, D - .018, .018, 'ply18', FR, [{'poly': slot(-.28, 1.355, .30, .036, 6), 'for': 'hand hole'}], 'x', ['top', 'bottom'], b=.0015)
    yc = 1.162; s.ply('Slat cleat', 'z', box4(i0, yc - .045, i1, yc), b + zb(yc), .018, 'ply18', grain='x'); s.ply('Slat cleat', 'z', box4(i0, yc - .045, i1, yc), D - .036, .018, 'ply18', grain='x')
    s.slats('Upper slat', [i0 + .05 + i * (i1 - i0 - .10) / 12 for i in range(13)], b + zb(yc + .02), D - .018, yc)
    s.alu('Ladder post', (.47, .332, .6675), (.47, 1.10, .6675), mat=BLK)
    for y in (.55, .76, .97): s.cyl(.014, i1 - .485, BLK, .485, y, .6675, 12, axis='x')
    s.hw('Ladder rung, steel tube 28 mm x 400 mm', 3); L = [readlamp(s, i0, .87, .20), readlamp(s, i0, 1.60, .32)]; s.meta['lights'] = L
    for z0, h, sd in ((.335, .45, 7), (.3685, 1.28, 7)):
        with s.at(T(0, 0, z0), R('Y', 90)): s.bed(.62, W - .035, h, .10, pillows=(0,), pw=.54, pd=.36, yf=.42, flap=0, side=.03, foot=.02, th=.032, tris=2300, seed=sd, lean=52, sim=.62, res=.026)
    s.step('Screw the slat cleats {Slat cleat} to the wall side and to the guard rail {Guard rail}, then fix the guard rail between the end panels {Side}.'); s.step('Screw the slats {Lower slat} and {Upper slat} on, 70 mm apart.'); s.step('Set the ladder post {Ladder post}, push the rungs in and bolt both end panels to the van wall.'); return s

def throwpillow(s, x, yb, h, mat, w=.42, d=.42, seed=0, lean=24, rz=0):
    """yb: how far back it leans, in the frame's -Z."""
    s.soft(C.prop(C.fill(w, d, .011, seed=seed, mat=mat, tris=560), x, yb, h, lean=lean, rz=rz, chop=.02, squash=1.2))
def backcush(s, x, y, z, w, h, t, lean=9, seed=0, name='Back cushion', mat=SEAT, crown=.02):
    """Upright cushion: its lower back edge rests at (y, z), the top leans back."""
    with s.at(T(x, y, z), R('X', 90 - lean), T(0, 0, -h / 2)): s.cush(name, w, h, t, mat, r=.035, n=(6, 4, 1), crown=(.003, .004, crown), seed=seed, corner=.05)
@model
def v_sofa_bed_120():
    s = Fit('v_sofa_bed_120', 'seating', ['sofa', 'bed', 'convertible', 'rear'], (1.20, .765, 1.60), wall=False, tints=dict(a='#dfe3dc', b='#c98d4e', c='#7f8a80'), proxy=600, top=.45); W, D = 1.60, 1.20; F, B = D / 2, -D / 2; U = .332
    with s.at(R('Y', 90)):
        toe = [(B + P15, 0), (F - P15 - KICKZ, 0), (F - P15 - KICKZ, KICK), (F - P15, KICK), (F - P15, U), (B + P15, U)]
        for x in (-W / 2, W / 2 - P15): s.ply('Side', 'x', toe, x, edges=['front'], note='toe notch 60 x 80')
        s.ply('Middle support', 'x', toe, -P15 / 2, note='toe notch 60 x 80'); s.ply('Backrest', 'z', rpoly([(-W / 2, 0, 0), (W / 2, 0, 0), (W / 2, .72, .05), (-W / 2, .72, .05)], 0, 5), B, grain='x', edges=['top', 'ends'])
        s.hinge('hinge_front', 0, 0, 0); s.ply('Pull-out front', 'z', rpoly(box4(-W / 2 + .0015, KICK + .003, W / 2 - .0015, U), .003, 1), F - P15, P15, 'hpl', FR, [{'poly': slot(x, U - .075, .13, .034, 6), 'for': 'hand hole'} for x in (-.40, .40)], 'x', ['all round'], b=.001); s.quad(-W / 2 + .003, W / 2 - .003, KICK + .004, U - .002, F - P15 - .0012, BLK); s.endhinge()
        s.ply('Kick board', 'z', box4(-W / 2 + P15, 0, -P15 / 2, KICK), F - P15 - KICKZ - P12, P12, 'ply12', BLK, grain='x', rim=BLK); s.ply('Kick board', 'z', box4(P15 / 2, 0, W / 2 - P15, KICK), F - P15 - KICKZ - P12, P12, 'ply12', BLK, grain='x', rim=BLK)
        n = 24; p = W / n   # the two combs of slats slide through each other
        for i in range(n): s.endhinge() if i % 2 else s.hinge('hinge_front', 0, 0, 0); s.slats('Fixed slat' if i % 2 else 'Sliding slat', [-W / 2 + p * (i + .5)], B + P15, F - (.03 if i % 2 else 0), U, w=.06, show=True)
        for i, x in enumerate((-.40, .40)):
            s.hinge('hinge_front', 0, 0, 0)
            with s.at(T(x, .35, .295)): s.cush('Front seat cushion', .795, .585, .10, seed=i, n=(7, 6, 2), crown=(.003, .006, .010))
            s.endhinge()
            with s.at(T(x, .35, -.4455)): s.cush('Rear seat cushion', .795, .274, .10, seed=i + 4, n=(6, 3, 1), crown=(.003, .002, .006))
            s.hinge('hinge_back', 0, .6089, B + P15 + .0738); backcush(s, x, .452, B + P15 + .040, .785, .305, .10, 6, i + 8); s.endhinge()   # stands on the rear cushion, lies in the gap of the bed
        s.hinge('hinge_front', 0, 0, 0); throwpillow(s, -.52, .17, .455, 'lib_knit@b', .37, .37, seed=1, rz=7, lean=32); throwpillow(s, .56, .175, .455, 'lib_cotton', .36, .36, seed=2, rz=-9, lean=34); s.endhinge()
    s.hw('Sofa bed runner with stop', 2); s.hw('Folding leg 330 mm for the pull-out front', 2); s.step('Glue and screw the sides {Side} and the middle support {Middle support} to the backrest {Backrest}, add the kick boards {Kick board}.'); s.step('Screw every second slat {Fixed slat} to the box, 6 mm clear of its neighbours.'); s.step('Screw the other slats {Sliding slat} to the pull-out front {Pull-out front}; the two combs slide through each other.'); s.step('Lay on the cushions; pulled out, the back cushions fill the gap of the bed.'); return s
@model
def v_bench_side_180():
    W, D = 1.80, .55; s = Fit('v_bench_side_180', 'seating', ['bench', 'sofa', 'storage'], (W, .82, D), wall=False, tints=dict(a='#dfe3dc', b='#c98d4e', c='#7f8a80'), proxy=500, top=.46)
    with s.at(T(0, 0, -D / 2)):
        s.unit(W, D, .345, [(.60, [('drawer', None)]), (.60, [('blank', None)]), (.60, [('blank', None)])], topped=False); s.ply('Seat panel', 'y', box4(-W / 2, 0, -.301, D - .012), .345, grain='x', edges=['front'])
        for x in (-.299, .3015): s.ply('Seat lid', 'y', box4(x, .10, x + .598, D - .012), .345, holes=[{'c': (x + .299, D - .06), 'r': .0175, 'for': 'finger hole'}], grain='x', edges=['front'])
        s.ply('Lid rail', 'y', box4(-.299, 0, W / 2, .098), .345, grain='x'); s.hw('Lid hinge', 4); s.hw('Lid stay', 2)
        for i in range(3):
            with s.at(T((i - 1) * .60, .36, D / 2)): s.cush('Seat cushion', .597, D - .004, .10, seed=i, n=(5, 5, 1), crown=(.002, .001, .010))
            backcush(s, (i - 1) * .60, .463, .066, .590, .345, .115, 8, i + 5, crown=.014)
        with s.at(T(0, 0, .20)): throwpillow(s, .66, .02, .465, 'lib_knit@b', seed=0, rz=-10)
    s.step('Screw the seat panel {Seat panel} and the lid rail {Lid rail} down, then hinge the lids {Seat lid} to the rail.'); return s
WEB = '#26282b'
@model
def v_bench_belt():
    s = Fit('v_bench_belt', 'seating', ['bench', 'seat belts', 'travel', 'storage'], (.90, 1.18, .58), wall=False, box=False, tints=dict(a='#dfe3dc', b='#3b3f42', c='#6f7a74'), proxy=600, top=.47); B, F = -.29, .29
    with s.at(T(0, 0, B + .06)): s.unit(.82, .52, .355, [(.82, [('door', None, 'top')])], topped=False)
    for k in (-1, 1):   # welded steel frame
        x = k * .432; s.tube(fillet([(x, .345, F - .03), (x, .345, B + .055), (x, 1.02, B + .018), (x * .80, 1.02, B + .018)], .05, 5), .0175, BLK, 8, prof=rpoly(box4(-1, -1, 1, 1), .25, 1)); s.box(.034, .345, .036, BLK, x, .1725, F - .06, b=.003); s.box(.034, .345, .036, BLK, x, .1725, B + .09, b=.003); s.box(.034, .008, .50, BLK, x, .004, 0, b=.002)
        for z in (-.17, .19): s.screw(x, .008, z, .009, .007, STEEL, 'y')
    for y in (.60, 1.02): s.tube([(-.432, y, B + .055 - .037 * (y - .345) / .675), (.432, y, B + .055 - .037 * (y - .345) / .675)], .0155, BLK, 8, prof=rpoly(box4(-1, -1, 1, 1), .25, 1))
    for i, x in enumerate((-.208, .208)):
        with s.at(T(x, .365, .045)): s.cush('Seat cushion', .407, .485, .105, seed=i, n=(6, 6, 2), crown=(.003, .006, .012), corner=.05)
        backcush(s, x, .474, B + .088, .407, .535, .085, 4, i + 3, crown=.018); s.box(.37, .50, .010, BLK, x, .74, B + .064, b=.004)
        for q in (-.055, .055): s.cyl(.006, .10, STEEL, x + q, .985, B + .062, 8)
        with s.at(T(x, 1.03, B + .092), R('X', 87), T(0, 0, -.072)): s.cush('Head rest', .27, .142, .075, r=.032, n=(4, 3, 2), crown=(.004, .004, .010), seed=i + 7, corner=.05)
        k = -1 if x < 0 else 1; xo = k * .422; w = .023; q = [(-w, -.0011), (w, -.0011), (w, .0011), (-w, .0011)]; pr = [(a / .023, b / .023) for a, b in q]
        s.box(.060, .075, .055, WEB, xo - k * .012, 1.045, B + .050, b=.010)   # reel at the shoulder, webbing hanging down to the floor anchor, tongue on it
        s.tube(spline([(xo - k * .020, 1.03, B + .082), (xo - k * .010, .95, B + .150), (xo - k * .004, .78, B + .166), (xo, .60, B + .172), (xo, .47, B + .168), (xo + k * .002, .39, B + .11)], 4), .023, WEB, prof=pr, up=(0, 0, 1)); s.box(.052, .030, .008, STEEL, xo - k * .004, .705, B + .172, b=.003); s.box(.050, .036, .013, WEB, xo - k * .004, .735, B + .172, b=.004)
        with s.at(T(k * .030, .455, .02 + B + .15), R('X', 24), R('Z', -4 * k)): s.box(.030, .085, .020, WEB, 0, .03, 0, b=.005); s.box(.022, .020, .004, '#b3271e', 0, .056, .0105, b=.0015)
    s.hw('Seat bench frame of welded steel, tested for two seats, with floor plates'); s.hw('Three-point belt with reel and buckle', 2); s.hw('M10 bolt, class 8.8, with spreader plate under the van floor', 6); s.step('Have the steel frame and the belts fitted and approved by a workshop; the storage box carries no load.'); s.step('Slide the box under the frame and lay on the cushions.'); return s
@model
def v_seat_cab():
    s = Fit('v_seat_cab', 'seating', ['seat', 'cab', 'swivel', 'captain'], (.54, 1.20, .60), wall=False, box=False, tints=dict(b='#2e3133', c='#7b8079'), proxy=500, top=.52); M2 = 'lib_leather@b'; f = -.02
    s.box(.36, .012, .40, BLK, 0, .006, f, b=.003); s.extrude([(-.17, .012), (.17, .012), (.14, .25), (-.14, .25)], .30, BLK, 'z', at=(0, 0, f - .15), b=.006); s.box(.11, .10, .004, '#4b4f52', 0, .13, f + .151, b=.001); s.lathe([(.150, .25), (.156, .254), (.156, .268), (.150, .272)], STEEL, 28, at=(0, 0, f)); s.box(.36, .016, .38, BLK, 0, .280, f, b=.004); s.box(.40, .085, .44, BLK, 0, .330, f + .01, b=.03)
    with s.at(T(.13, .30, f + .20)): s.tube([(0, 0, 0), (0, .004, .05), (.03, .004, .06)], .005, BLK, 6)
    with s.at(T(0, .372, .052)): s.cush('', .335, .476, .138, r=.045, n=(6, 7, 2), crown=(.002, .012, .010), corner=.06, rec=False, seed=1)
    for k in (-1, 1):
        with s.at(T(k * .200, .368, .045), R('Z', 7 * k), R('X', -2)): s.cush('', .080, .49, .146, M2, r=.036, n=(2, 7, 2), crown=(.006, .010, .010), corner=.036, rec=False, seed=2)
    with s.at(T(0, .43, -.160), R('X', -8)):   # the back, leaning
        s.box(.42, .58, .056, BLK, 0, .27, -.036, b=.024)
        with s.at(T(0, .02, -.010), R('X', 90), T(0, 0, -.28)): s.cush('', .315, .56, .098, r=.042, n=(5, 7, 2), crown=(.002, .006, .020), corner=.07, rec=False, seed=3)
        for k in (-1, 1):
            with s.at(T(k * .190, .02, -.012), R('Y', -12 * k), R('X', 90), T(0, 0, -.27)): s.cush('', .100, .54, .130, M2, r=.045, n=(2, 7, 2), crown=(.004, .010, .010), corner=.05, rec=False, seed=4)
            s.cyl(.0065, .12, STEEL, k * .055, .56, .012, 8)
        with s.at(T(0, .600, -.022), R('X', 90), T(0, 0, -.0775)): s.cush('', .275, .158, .100, r=.044, n=(5, 4, 2), crown=(.006, .006, .014), corner=.065, rec=False, seed=5)
    for k in (-1, 1):   # arm rests, folded down
        x = k * .238; s.cyl(.026, .034, BLK, x - .017, .672, -.150, 16, axis='x', b=.004); s.beam((x, .668, -.150), (x, .662, .150), .024, .022, BLK, b=.006)
        with s.at(T(x, .668, .020)): s.cush('', .062, .34, .052, M2, r=.024, n=(1, 6, 1), crown=(.001, .004, .005), corner=.028, rec=False, seam=False, seed=6)
    return s
