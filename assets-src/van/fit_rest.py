"""Tables, wet bath, toilet box, desk, workbench, cab curtain."""
from fit_kit import *
def steel_post(s, pts, r, mat=BLK, seg=12): s.tube(pts, r, mat, seg)
@model
def v_table_lagun(): return lagun('v_table_lagun', .62, .50)
@model
def v_table_lagun_38(): return lagun('v_table_lagun_38', .38, .54)
def lagun(name, W, D):
    H = .72; s = Fit(name, 'table', ['table', 'swing arm', 'dining', 'desk'], (W, H, D), box=False, tints=dict(b='#e9e6de'), proxy=300, top=H, over={'-y': 'mount on the cabinet side, nothing on the floor'}); t = .018
    s.hinge('hinge_top', 0, H, .006); s.ply('Table top', 'y', rpoly(box4(-W / 2, .006, W / 2, D), .07, 7), H - t, t, 'ply18', TOP, grain='x', edges=['all round'], b=.0016); s.endhinge(); s.step('Saw the top {Table top} with 70 mm corners and round its edges.')
    x = -.255 * W; z = .036; s.box(.10, .13, .008, BLK, x, .30, .004, b=.002)
    for a in (-.036, .036):
        for b in (-.05, .05): s.screw(x + a, .30 + b, .008, .0065, .004, STEEL)
    s.box(.040, .10, .034, BLK, x, .30, .022, b=.006); s.cyl(.0165, .42, BLK, x, .235, z, 16, b=.003); s.cyl(.020, .05, BLK, x, .335, z, 16, b=.003); s.box(.030, .018, .05, BLK, x + .034, .362, z, b=.005); s.cyl(.013, .03, STEEL, x + .052, .347, z + .004, 12)   # post, clamp and its lever
    y = .664; s.cyl(.021, .034, BLK, x, y - .017, z, 16, b=.003); s.hinge('hinge_arm', x, 0, z); p, q = (x, y, z), (.02, y, .255); s.beam(p, q, .034, .020, BLK, b=.006); s.cyl(.021, .034, BLK, .02, y - .017, .255, 16, b=.003); s.cyl(.045, .006, BLK, .02, H - t - .006, .255, 20, b=.002); s.cyl(.012, .030, BLK, .02, H - t - .032, .255, 12); s.cyl(.012, .022, STEEL, .02, y - .036, .255, 12); s.endhinge()
    s.hw('Swing-arm table leg with side mount and two clamp levers'); s.hw('Screw 5 x 16 mm', 6); s.step('Bolt the mount through the cabinet side with a backing plate, set the post in it and screw the arm plate under the top.'); return s
@model
def v_table_post():
    W, D, H = .70, .62, .72; s = Fit('v_table_post', 'table', ['table', 'dining', 'post'], (W, H, D), wall=False, box=False, tints=dict(b='#e9e6de'), proxy=300, top=H); t = .018
    s.ply('Table top', 'y', rpoly(box4(-W / 2, -D / 2, W / 2, D / 2), .11, 9), H - t, t, 'ply18', TOP, grain='x', edges=['all round'], b=.0016); s.step('Saw the top {Table top} with 110 mm corners and round its edges.')
    s.lathe([(.088, 0), (.088, .004), (.080, .008), (.040, .011), (.034, .022), (.0305, .024)], BLK, 32); s.cyl(.030, .655, STEEL, 0, .020, 0, 24, b=0); s.lathe([(.0305, 0), (.034, .002), (.036, .020), (.080, .030), (.085, .034)], BLK, 32, at=(0, H - t - .034, 0))
    for i in range(6): a = i * pi / 3; s.screw(.066 * cos(a), .0085, .066 * sin(a), .006, .003, STEEL, 'y')
    s.hw('Table post 60 mm with recessed floor socket and top plate'); s.hw('Screw 5 x 16 mm', 6); s.step('Bolt the floor socket through the van floor, screw the top plate under the table top and push the post in.'); return s

def ell(w, d, n=28, p=2.4, cx=0, cy=0): return [(cx + w / 2 * abs(cos(a)) ** (2 / p) * (1 if cos(a) > 0 else -1), cy + d / 2 * abs(sin(a)) ** (2 / p) * (1 if sin(a) > 0 else -1)) for a in [2 * pi * (k + .5) / n for k in range(n)]]
@model
def v_bath_80():
    W, D, H = .80, .60, 1.90; t = P12; s = Fit('v_bath_80', 'bathroom', ['bathroom', 'shower', 'toilet', 'wet room'], (W, H, D), tints=dict(a='#eceae4'), proxy=700, lights=[dict(p=[0, 1.865, .38], lm=350, k=3000, type='spot', dir=[0, -1, 0], cone=140)]); zf = D - P15; i = W / 2 - t
    for x in (-W / 2, W / 2 - t): s.ply('Side wall', 'x', [(0, 0), (zf, 0), (zf, H), (zb(H), H), (0, 1.)], x, t, 'ply12', FR, grain='y', edges=['top'], note='laminate on both faces, back edge slanted 10 degrees above 1000 mm')
    s.ply('Lower back wall', 'z', box4(-i, 0, i, 1.), 0, t, 'ply12', FR, note='laminate on the inside')
    with s.at(T(0, 1, 0), R('X', math.degrees(SLANT))): s.ply('Upper back wall', 'z', box4(-i, .0025, i, (H - 1) / cos(SLANT) - .012), 0, t, 'ply12', FR, note='laminate on the inside, leans 10 degrees')
    s.ply('Ceiling', 'y', box4(-i, zb(H) + .001, i, zf), H - t, t, 'ply12', FR, [{'c': (0, .38), 'r': .034, 'for': 'ceiling light'}], 'x', note='laminate on the inside'); dw, d0, d1 = .60, .115, 1.80
    s.ply('Door frame', 'z', box4(-W / 2, 0, W / 2, H), zf, P15, 'hpl', FR, [{'poly': rect(dw, d1 - d0, .05, 5, 0, (d0 + d1) / 2), 'for': 'door opening'}], edges=['all round', 'opening'], b=.0012)
    for z in (t, zf - .018): s.ply('Tray frame, front and back', 'z', box4(-i, 0, i, .06), z, .018, 'ply18', grain='x', show=False)
    for x in (-i, -.009, i - .018): s.ply('Tray frame, crosswise', 'x', box4(t + .018, 0, zf - .018, .06), x, .018, 'ply18', grain='x', show=False)
    a, b = t + .001, zf - .001; cz = -(a + b) / 2; s.dish(rect(2 * i - .002, b - a, .03, 3, 0, cz), [(0, .150), (.004, .152), (.012, .150), (.016, .075), (.03, .066), (.20, .063)], WHITE); s.hw('Shower tray 775 x 570 mm, glass fibre, with 25 mm waste')
    n = 10; z0, z1 = .135, zf - .035   # wooden grate lying in the tray
    for k in range(n): x = -.315 + k * .63 / (n - 1); s.slats('Grate slat' if x > .02 else 'Short grate slat', [x], z0 if x > .02 else .450, z1, .088, w=.045, t=.018)
    for z, x in ((.45, -.335), (.505, -.335), (.18, .02)): s.ply('Grate bearer' if x < 0 else 'Short grate bearer', 'y', box4(x, z, .335, z + .04), .070, .018, 'ply18', grain='x')
    # tambour, shut: slats on canvas in a groove behind the frame; the program pushes it together at the right (src/house/moves.ts)
    m = 23; p = .0262; s.hinge('hinge_tambour', dw / 2 + .012, 0, 0)
    for k in range(m): s.box(p - .0022, d1 - d0 + .03, .009, PLY, dw / 2 + .012 - p * (k + .5), (d0 + d1) / 2, zf - .008, b=.003, grain='y')
    bar = dw / 2 + .012 - p * m - .008; s.hinge('hinge_bar', bar, 0, 0); s.box(.030, d1 - d0 + .03, .016, BLK, bar, (d0 + d1) / 2, zf - .010, b=.004); s.box(.016, .34, .014, BLK, bar + .002, 1.02, D - .0085, b=.004); s.endhinge()
    for y in (d0 - .012, d1 + .006): s.box(2 * i - .02, .014, .022, BLK, 0, y, zf - .013, b=.002)
    s.hw('Tambour door 640 x 1715 mm, birch slats on canvas, with handle bar'); s.hw('Tambour track, curved, 1.2 m', 2)
    # toilet: small cassette toilet at the back on the left
    tx, tz = -.175, .235; B = lambda w, d, dz=0: ell(w, d, 28, 3.2, 0, -dz)
    s.dish(B(.33, .38), [(B(.29, .34), .064), (B(.30, .35), .075), (B(.32, .37), .22), (B(.345, .395), .36), (B(.352, .402), .374), (B(.352, .402), .392), (B(.342, .392), .397)], WHITE, tx, 0, tz); s.dish(B(.345, .39), [(B(.335, .38), .3985), (B(.348, .392), .402), (B(.348, .392), .412), (B(.33, .374), .420), (B(.22, .26), .4225)], WHITE, tx, 0, tz); s.box(.10, .012, .012, BLK, tx, .33, tz + .197, b=.004); s.hw('Cassette toilet 350 x 400 mm')
    # corner basin, tap, shelf
    c = .285; bx, bz = i, t; q = [(bx, -bz - .0), (bx, -bz - c), (bx - .09, -bz - c), (bx - c, -bz - .09), (bx - c, -bz)]; P_ = rpoly([(*q[0], .01), (*q[1], .02), (*q[2], .10), (*q[3], .10), (*q[4], .02)], 0, 6); s.dish(P_, [(.055, .735), (.012, .775), (0, .80), (0, .845), (.004, .850), (.016, .850), (.022, .845), (.040, .775), (.085, .758)], WHITE); s.tap(i - .055, t + .050, .850, .105, .085); s.hw('Corner basin 285 mm')
    # shower on the left wall
    X = -i; s.tube(fillet([(X, 1.02, .46), (X + .035, 1.02, .46), (X + .035, 1.72, .46), (X, 1.72, .46)], .02, 4), .0085, BLK, 10); s.box(.034, .05, .15, BLK, X + .017, .98, .46, b=.006); s.cyl(.019, .03, BLK, X + .017, .98, .535, 14, b=.003, axis='z'); s.box(.030, .036, .030, BLK, X + .045, 1.60, .46, b=.005)
    with s.at(T(X + .115, 1.655, .46), R('Z', -152)): s.lathe([(.010, -.03), (.014, 0), (.050, .012), (.052, .020), (0, .021)], BLK, 20)
    s.tube([(X + .045, 1.60, .46), (X + .080, 1.635, .46), (X + .112, 1.662, .46)], .010, BLK, 8); s.tube(spline([(X + .048, 1.585, .46), (X + .060, 1.45, .43), (X + .055, 1.18, .38), (X + .050, .82, .4), (X + .052, .74, .45), (X + .040, .85, .475), (X + .020, .955, .47)], 5), .0055, BLK, 6); s.hw('Shower rail set with mixer and hose, black')
    s.lathe([(.030, -.004), (.038, -.003), (.038, 0)], BLK, 20, at=(0, H - t, .38)); s.lathe([(0, -.0035), (.030, -.0035)][::-1], 'emit_led', 20, at=(0, H - t, .38)); s.quad(-.04, .04, H - .013, H - .001, .47, BLK) if 0 else None; s.hw('Recessed ceiling light 12 V, splash proof')
    s.step('Bolt the tray frame {Tray frame, front and back} {Tray frame, crosswise} to the van floor over the waste and bed the tray on it.'); s.step('Laminate the walls, then screw the back walls {Lower back wall} {Upper back wall} between the side walls {Side wall}.'); s.step('Add the ceiling {Ceiling} and the door frame {Door frame}, and seal every inner corner.'); s.step('Run the tambour into its tracks before the frame is closed.'); s.step('Fit toilet, basin, shower and light, then lay the grate of slats {Grate slat} {Short grate slat} on bearers {Grate bearer} {Short grate bearer} round the toilet.'); return s
@model
def v_toilet_box():
    W, D, H = .46, .44, .46; s = Fit('v_toilet_box', 'bathroom', ['toilet', 'composting', 'box'], (W, H, D), tints=dict(a='#dfe3dc'), proxy=400, top=H, over={'+y': 'lid, up'}); hs = [{'poly': ell(.25, .30, 26, 2.3, 0, .225), 'for': 'seat opening'}]; y = H - P15; b = 0
    for x in (-W / 2, W / 2 - P15): s.ply('Side', 'x', box4(b, 0, D - P15 - .001, y), x, holes=[{'poly': slot(.22, y - .075, .10, .030, 6), 'for': 'hand hole'}], edges=['front'])
    s.ply('Back', 'z', box4(-W / 2 + P15, 0, W / 2 - P15, y), b, P12, 'ply12'); s.ply('Bottom', 'y', box4(-W / 2 + P15, b + P12, W / 2 - P15, D - P15 - .001), .02, P12, 'ply12', grain='x', show=False)
    s.front('Front', -W / 2, W / 2, 0, y, D - P15, holes=[], dark=False); s.ply('Seat', 'y', rpoly([(-W / 2, b, 0), (W / 2, b, 0), (W / 2, D, .02), (-W / 2, D, .02)], 0, 4), y, holes=hs, grain='x', edges=['all round', 'opening'], b=.003)
    s.hinge('hinge_lid', 0, H, .010)
    with s.at(T(0, H + .004, .022), R('X', -86)): s.ply('Lid', 'y', rpoly([(-W / 2, 0, 0), (W / 2, 0, 0), (W / 2, D - .018, .02), (-W / 2, D - .018, .02)], 0, 4), 0, P12, 'ply12', FR, [{'c': (0, D - .055), 'r': .0135, 'for': 'finger hole'}], 'x', ['all round'], b=.002, rec=False)
    s.endhinge(); s.record('Lid', 'y', rpoly([(-W / 2, b, 0), (W / 2, b, 0), (W / 2, D, .02), (-W / 2, D, .02)], 0, 4), H, P12, 'ply12', [{'c': (0, D - .037), 'r': .0135, 'for': 'finger hole'}], 'x', ['all round'])
    for x in (-.14, .14): s.cyl(.005, .05, STEEL, x - .025, H + .004, .014, 10, axis='x')
    # separating insert: bowl in front, chute behind
    E = lambda w, d, c: ell(w, d, 26, 2.3, 0, -c); s.dish(E(.262, .312, .225), [(E(.246, .296, .225), y - .012), (E(.243, .293, .225), y - .006), (E(.232, .282, .225), y - .010), (E(.205, .245, .225), y - .07), (E(.190, .225, .225), y - .10)], WHITE, cap=False)
    s.dish(E(.19, .12, .28), [(E(.196, .125, .282), y - .098), (E(.150, .10, .285), y - .125), (E(.05, .04, .30), y - .150), (E(.02, .02, .30), y - .152)], WHITE); s.box(.186, .050, .010, WHITE, 0, y - .118, .212, b=.004); s.dish(E(.19, .13, .15), [(E(.194, .118, .155), y - .098), (E(.180, .11, .152), y - .26)], WHITE, cap=False); s.quad(-.2, .2, .03, .031, .1, BLK); s.mesh([(-.10, y - .26, .08), (-.10, y - .26, .22), (.10, y - .26, .22), (.10, y - .26, .08)], [(0, 1, 2, 3)], BLK)
    s.hw('Separating toilet insert with 5 L bottle and bucket'); s.hw('Lid hinge', 2); s.step('Glue and screw the box from the sides {Side}, back {Back}, bottom {Bottom} and front {Front}.'); s.step('Rout the opening of the seat {Seat}, round its edge, varnish it three times and screw it on.'); s.step('Hang the insert under the opening and hinge the lid {Lid} at the back.'); return s
@model
def v_desk_110():
    W, D, H = 1.10, .46, .74; t = .018; s = Fit('v_desk_110', 'desk', ['desk', 'office', 'folding', 'monitor', 'light'], (W, H, D), box=False, tints=dict(b='#e9e6de'), proxy=500, top=H, over={'+y': 'monitor and lamp', '-y': 'hangs on the wall'}, lights=[dict(p=[.40, 1.075, .20], lm=300, k=3000, type='spot', dir=[0, -1, .1], cone=110)])
    s.ply('Wall cleat', 'z', box4(-W / 2 + .03, H - t - .09, W / 2 - .03, H - t), 0, t, 'ply18', grain='x', edges=['ends', 'bottom']); s.hinge('hinge_top', 0, H - t, t); s.ply('Desk top', 'y', rpoly([(-W / 2, .002, 0), (W / 2, .002, 0), (W / 2, D, .05), (-W / 2, D, .05)], 0, 7), H - t, t, 'ply18', TOP, [{'poly': slot(-.05, .045, .09, .034, 6), 'for': 'cable slot'}], 'x', ['all round'], b=.0016)
    for x in (-.40, .40):   # folding brackets
        s.endhinge(); s.box(.028, .27, .005, BLK, x, H - t - .137, t + .003, b=.001); s.hinge('hinge_top', 0, H - t, t); s.box(.028, .005, .34, BLK, x, H - t - .003, t + .172, b=.001); s.hinge('hinge_strut', 0, H - t - .245, t + .010); s.beam((x, H - t - .245, t + .010), (x, H - t - .012, t + .285), .020, .008, BLK, b=.002); s.endhinge()
        for y in (.03, .245): s.screw(x, H - t - y, t + .005, .005, .002, BLK)
    s.hw('Folding bracket 350 mm, 40 kg', 2); s.hw('Piano hinge 1000 mm'); s.step('Bolt the wall cleat {Wall cleat} to rivet nuts in the van wall.'); s.step('Hinge the top {Desk top} to it and screw on the folding brackets; folded down it stands out 60 mm.')
    # monitor on an arm that clamps to the back edge
    s.hinge('hinge_things', 0, H, .034); mx, my, mz = -.05, 1.045, .165; s.box(.055, .05, .060, BLK, mx, H + .012, .034, b=.004); s.cyl(.013, .30, BLK, mx, H, .034, 14); s.cyl(.021, .04, BLK, mx, my - .04, .034, 14, b=.003); s.beam((mx, my - .02, .034), (mx + .05, my - .02, .085), .030, .022, BLK, b=.006); s.beam((mx + .05, my, .085), (mx, my, mz - .022), .030, .022, BLK, b=.006); s.cyl(.018, .05, BLK, mx + .05, my - .035, .085, 14, b=.003); s.box(.10, .10, .014, BLK, mx, my, mz - .020, b=.003)
    with s.at(T(mx, my, mz), R('X', -4)): s.box(.545, .325, .014, BLK, 0, 0, -.004, b=.004); s.box(.30, .16, .020, BLK, 0, -.02, -.014, b=.008); s.mesh([(-.266, -.150, .0034), (.266, -.150, .0034), (.266, .156, .0034), (-.266, .156, .0034)], [(0, 1, 2, 3)], 'screen_monitor', uv=[[(0, 0), (1, 0), (1, 1), (0, 1)]])
    s.hw('Monitor arm with clamp'); kx, kz = -.06, .335   # keyboard and mouse
    s.box(.31, .010, .115, '#2c2e31', kx, H + .0065, kz, b=.003)
    for r in range(4):
        n = 14
        for k in range(n):
            if r == 3 and 3 < k < 9: continue
            s.box(.0182, .005, .0205, '#e6e4de' if (r, k) not in ((0, 0), (2, 13), (1, 13)) else '#c98d4e', kx - .1365 + k * .021, H + .0135, kz - .036 + r * .0245, b=.0012)
    s.box(.102, .005, .0205, '#e6e4de', kx - .0105, H + .0135, kz + .0375, b=.0012); s.cushion(.058, .030, .095, '#2c2e31', .175, H + .001, kz, r=.014, crown=.006, n=3, wrinkle=0)
    # lamp: round foot, stem, flat head
    lx, lz = .43, .085; s.cyl(.055, .012, BLK, lx, H, lz, 24, b=.003); s.tube(fillet([(lx, H + .01, lz), (lx, H + .345, lz), (lx, H + .345, lz + .20)], .05, 6), .006, BLK, 8); s.box(.036, .010, .20, BLK, lx, H + .344, lz + .13, b=.004); s.box(.026, .002, .185, 'emit_led', lx, H + .3385, lz + .13, b=0); s.meta['lights'][0]['p'] = [lx, round(H + .325, 3), round(lz + .13, 3)]; s.endhinge(); return s
@model
def v_bench_work_150():
    W, D, H = 1.50, .50, .92; WD = 'lib_butcher_block'; s = Fit('v_bench_work_150', 'storage', ['workbench', 'tools', 'garage', 'drawers'], (W, H, D), tints=dict(a='#4b5a5e'), proxy=600, top=H, over={'+y': 'vice; front rim at .929'})
    o = s.unit(W, D, H, [(.50, [('drawer', x) for x in (.15, .17, .22, None)]), (.50, [('open', None), ('open', .26), ('open', .26)]), (.50, [('door', None, 'tl')])]); s.worktop(W, D, face=WD, name='Bench top', holes=[{'c': (.10 + .09 * k, .40), 'r': .0095, 'for': 'bench dog'} for k in range(6)])
    cols = ('#b4532f', '#3f6076', '#c79a3d', '#5b6468'); k_ = 0
    for kind, a, b, y0, y1, *_ in o:   # open-fronted bins
        if kind != 'open': continue
        n = 3 if y1 - y0 < .27 else 2; w = (b - a - .012) / n; y = (y0 + P15 / 2 if y0 > .1 else .095) + .001; h = .155 if n == 3 else .175
        for q in range(n):
            x = a + .006 + w * (q + .5); c = cols[(k_ * 2 + q) % 4]; ww = w - .010; z0, z1 = .12, s.BD - .012; e = .003; sp = [(z0, y), (z1 - .02, y), (z1, y + .055), (z1 - .055, y + h * .62), (z1 - .085, y + h), (z0, y + h)]
            for xx in (x - ww / 2, x + ww / 2 - e): s.extrude(sp, e, c, 'x', at=(xx, 0, 0), b=.0008)
            s.extrude([(z0, y), (z1 - .02, y), (z1 - .02, y + e), (z0, y + e)], ww - 2 * e, c, 'x', at=(x - ww / 2 + e, 0, 0)); s.beam((x, y + .001, z1 - .021), (x, y + .055, z1 - .001), ww - 2 * e, e, c, b=.0005); s.box(.052, .024, .002, '#efe9db', x, y + .031, z1 - .0075, b=0) if 0 else None; s.box(ww, .010, .008, c, x, y + .056, z1 - .003, b=.002)
            for g in range(5): s.box(s.r.uniform(.02, .05), s.r.uniform(.02, .06), .05, s.r.choice(('#b9bcbe', '#26282b', '#c9a878', '#8a3b2e')), x + s.r.uniform(-.3, .3) * ww, y + s.r.uniform(.04, .085), s.r.uniform(.28, z1 - .07), b=.003)
        k_ += 1
    # vice at the left end, jaws across the front
    V = '#2f4a5c'; vx, vz, y = -.58, .33, H; s.cyl(.062, .014, V, vx, y, vz - .04, 20, b=.003); s.cyl(.050, .012, V, vx, y + .014, vz - .04, 20, b=.002); s.extrude([(vz - .115, y + .026), (vz + .015, y + .026), (vz + .015, y + .118), (vz - .020, y + .118), (vz - .032, y + .075), (vz - .095, y + .070), (vz - .115, y + .055)], .060, V, 'x', at=(vx - .030, 0, 0), b=.005); s.box(.10, .034, .020, V, vx, y + .104, vz + .004, b=.003); s.box(.104, .024, .007, STEEL, vx, y + .108, vz + .017, b=.001)
    s.box(.104, .024, .007, STEEL, vx, y + .108, vz + .043, b=.001); s.extrude([(vz + .046, y + .034), (vz + .085, y + .034), (vz + .085, y + .078), (vz + .068, y + .120), (vz + .046, y + .120)], .060, V, 'x', at=(vx - .030, 0, 0), b=.005); s.box(.10, .034, .018, V, vx, y + .104, vz + .056, b=.003); s.box(.036, .030, .16, STEEL, vx, y + .050, vz + .010, b=.003); s.cyl(.012, .055, STEEL, vx, y + .050, vz + .083, 14, axis='z', b=.003); s.cyl(.0055, .14, STEEL, vx - .062, y + .050, vz + .126, 10, axis='x')
    for k in (-1, 1): s.cyl(.009, .012, STEEL, vx + k * .078 - .006 - .0, y + .050, vz + .126, 10, axis='x', b=.003)
    for i in range(3): a = i * 2 * pi / 3 + .5; s.screw(vx + .052 * cos(a), y + .014, vz - .04 + .052 * sin(a), .007, .006, STEEL, 'y')
    s.hw('Bench vice, 100 mm jaws'); s.hw('Open-fronted storage bin', 8); s.step('Bolt the vice through the top over the drawer column.'); return s
@model
def v_curtain_cab():
    W, H = 1.55, 1.45; s = Fit('v_curtain_cab', 'textile', ['curtain', 'cab', 'insulated', 'divider'], (W, H, .08), wall=False, box=False, tints=dict(c='#8b8577'), proxy=400); w = .262; yt = H - .022; drop = yt - .008; m = 'lib_linen@c'
    s.box(W, .016, .030, BLK, 0, H - .008, 0, b=.003); s.box(W - .01, .004, .010, STEEL, 0, H - .017, 0, b=0); s.hw('Ceiling curtain track 1550 mm with 24 gliders')
    for k in (-1, 1):
        cx = k * (W / 2 - w / 2 - .012); nf = 4; ph = s.r.uniform(0, 6); depth = [s.r.uniform(.72, 1.05) for _ in range(12)]; yb = .78   # quilted cloth in deep folds, gathered by a strap at 0.78 m
        def f(u, v, k=k, cx=cx):
            y = yt - drop * v; q = math.exp(-((y - yb) / .16) ** 2); a = u * nf * 2 * pi; i = min(int(u * nf * 2 + .5), 11); wd = w * (1 - .40 * q); x = cx + k * .040 * q + (u - .5) * wd + .010 * sin(2 * a + ph) * (1 - q) * min(1, v * 6); puff = .0032 * abs(sin(y / .115 * pi)) ** .5
            z = (.0285 * depth[i] * (.70 + .30 * min(1, v * 4)) * (1 - .30 * q) + puff) * cos(a + .5 * sin(3 * y + ph) * (1 - q)); return (x, y, max(-.034, min(.034, z)))
        s.grid(f, nf * 9, 26, m, ang=75, thick=.0035); xs = cx + k * .040; s.tube([(xs + (w * .275) * cos(a), yb + .004 * sin(2 * a), min(.036, max(-.036, .06 * sin(a)))) for a in np.linspace(0, 2 * pi, 24, endpoint=False)], .024, '#4a4338', prof=[(-1, -.06), (1, -.06), (1, .06), (-1, .06)], closed=True, up=(1, 0, 0)); s.cyl(.009, .006, '#c0a46a', xs - k * .03, yb, .0360 - .003, 12, axis='z')
        for i in range(8): s.box(.010, .012, .008, WHITE, cx - w / 2 + (i + .5) * w / 8, yt + .003, 0, b=.002)
        s.record('Curtain panel, outer cloth', 'z', box4(0, 0, .95, 1.51), 0, .002, 'cloth', grain='y', note='40 mm hems top and bottom, 20 mm at the sides; line with insulation and quilt every 115 mm'); s.record('Curtain panel, lining', 'z', box4(0, 0, .91, 1.45), 0, .002, 'cloth', grain='y'); s.record('Tie-back strap', 'z', box4(0, 0, .42, .11), 0, .002, 'cloth', grain='x', note='folded lengthwise and sewn to 48 mm')
    s.hw('Insulating wadding 0.95 x 1.45 m', 2); s.hw('Snap button for the tie-back', 2); s.step('Lay outer cloth {Curtain panel, outer cloth}, wadding and lining {Curtain panel, lining} together and quilt them every 115 mm.'); s.step('Turn the hems, sew on the gliders and add the tie-back straps {Tie-back strap}.'); s.step('Screw the track to the ceiling ribs behind the cab and hang the panels, one to each side.'); return s
