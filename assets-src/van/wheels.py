"""Wheels for the vans, as models of their own so that they can be changed: an axle's end at the origin, the outer face to +X. Made for a tyre 774 mm high and 245 mm wide; the program stretches them to each van's tyre.
Nothing on them is any maker's design, and there is no lettering.   blender --background --python wheels.py -- van_wheel_road ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from van import *
R0, W0 = .387, .245; AX = R('Z', -90)   # lathes turn round X
def tyre(m, tread, round_=.030, ribs=(), rim=.222):
    """Tyre: side walls with their rings, and the tread. ribs: grooves right round, as (centre, width) across the tread."""
    w = W0 / 2; R1 = R0 - (.009 if tread != 'road' else 0); side = [(rim - .012, w - .034), (rim, w - .024), (rim + .010, w - .012), (rim + .022, w - .003), (rim + .026, w - .0005), (rim + .030, w - .002), (rim + .062, w + .001), (rim + .092, w - .001), (R1 - .046, w - .003), (R1 - .043, w - .0005), (R1 - .038, w - .0015), (R1 - .020, w - .008), (R1 - .008, w - .017), (R1 - .002, w - round_)]
    top = []
    for c, g in sorted(ribs, reverse=True): top += [(R1, c + g / 2 + .0015), (R1 - .0085, c + g / 2), (R1 - .0085, c - g / 2), (R1, c - g / 2 - .0015)]
    with m.at(AX): m.lathe((side + top + [(r, -x) for r, x in reversed(side)])[::-1], 'car_tyre', 96, ang=38)
    def block(a, x0, x1, da, h, skew=0., over=0.):
        """A block of tread: from x0 to x1 across, da long (radians); over: how far it runs down the shoulder."""
        V = []; n = 2
        for r, k in ((R1 - .012, 1.), (R1 + h, .90)):
            for i in range(n + 1):
                u = a + da * k * (i / n - .5)
                for x, q in ((x0, 0), (x1, 1)): d = u + skew * (q - .5); rr_ = r - (over if abs(x) > .10 else 0) * (1 if k < 1 else .6); xx = x * (1 if k == 1. else .985); V.append((xx, rr_ * cos(d), rr_ * sin(d)))
        F = []; b = 2 * (n + 1)
        for i in range(n): F += [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2)]; F += [(2 * i, b + 2 * i, b + 2 * i + 2, 2 * i + 2), (2 * i + 1, 2 * i + 3, b + 2 * i + 3, b + 2 * i + 1)]
        F += [(0, 1, b + 1, b), (2 * n, b + 2 * n, b + 2 * n + 1, 2 * n + 1)]; c = Vec((0, cos(a), sin(a)))
        f0 = F[0]; nn = (Vec(V[f0[1]]) - Vec(V[f0[0]])).cross(Vec(V[f0[2]]) - Vec(V[f0[0]])); F = F if nn.dot(c) > 0 else [f[::-1] for f in F]; m.mesh(V, F, 'car_tyre', ang=30)
    if tread == 'road':
        for i in range(72): [block(2 * pi * (i + (.5 if s > 0 else 0)) / 72, s * .074, s * .1105, 2 * pi / 72 * .80, .0005, over=.005) for s in (-1, 1)]
    if tread == 'at':
        n = 44; p = 2 * pi / n
        for i in range(n):
            for s in (-1, 1): block(p * (i + .25 * s), s * .080, s * (.1215 if i % 2 else .1165), p * .70, .009, s * .03, over=.010); block(p * (i + .5 + .2 * s), s * .030, s * .073, p * .74, .009, -s * .05)
            block(p * i, -.022, .022, p * .66, .009, .05)
        for i in range(n // 2): [m_side(m, p * 2 * (i + .25), s, R1, p * .9, w) for s in (-1, 1)]
    if tread == 'mt':
        n = 22; p = 2 * pi / n
        for i in range(n):
            for s in (-1, 1): block(p * (i + .25 * s), s * .070, s * .1265, p * .56, .015, s * .02, over=.010); block(p * (i + .5 + .25 * s), s * .070, s * .1180, p * .24, .015, 0, over=.010); block(p * (i + .5 * (s > 0)), s * .006, s * .062, p * .52, .015, s * .10)
            [m_side(m, p * (i + .25 * s), s, R1, p * .50, w) for s in (-1, 1)]
def m_side(m, a, s, R1, da, w):
    """A lug on the side wall."""
    V = []; q = [(R1 - .012, .010), (R1 - .034, .0035), (R1 - .060, .0)]
    for r, out in q:
        for u in (-.5, .5): d = a + da * u * (1 if r > R1 - .05 else .7); V.append((s * (w - .010 if r > R1 - .02 else w - .001) + s * (out * .4 + .004), r * cos(d), r * sin(d)))
    for r, out in q:
        for u in (-.5, .5): d = a + da * u * 1.06; V.append((s * (w - .014), r * cos(d), r * sin(d)))
    F = [(0, 1, 3, 2), (2, 3, 5, 4), (0, 2, 8, 6), (2, 4, 10, 8), (1, 7, 9, 3), (3, 9, 11, 5), (4, 5, 11, 10)]; n = (Vec(V[1]) - Vec(V[0])).cross(Vec(V[3]) - Vec(V[0])); F = F if n.x * s > 0 else [f[::-1] for f in F]; m.mesh(V, F, 'car_tyre', ang=40)
def spokes(m, n, sect, mat, turn=0., twin=0.):
    """Cast spokes from hub to rim. sect: (radius, half width, height of the face along X, depth, lean of the flanks)."""
    for k in range(n):
        for tw in ((-1, 1) if twin else (0,)):
            a = 2 * pi * k / n + turn; V = []; ring = 8
            for r, hw, x, dp in sect:
                off = tw * twin * (r - sect[0][0]) / (sect[-1][0] - sect[0][0]) ** 1.; q = [(-hw, x - dp), (-hw * 1.0, x - .012), (-hw * .82, x - .003), (-hw * .5, x), (hw * .5, x), (hw * .82, x - .003), (hw, x - .012), (hw, x - dp)]
                for u, h in q: V.append((h, r * cos(a) - (u + off) * sin(a), r * sin(a) + (u + off) * cos(a)))
            F = [(ring * i + j, ring * i + j + 1, ring * i + ring + j + 1, ring * i + ring + j) for i in range(len(sect) - 1) for j in range(ring - 1)]; f = F[3]; nn = (Vec(V[f[1]]) - Vec(V[f[0]])).cross(Vec(V[f[2]]) - Vec(V[f[0]])); m.mesh(V, F if nn.x > 0 else [f[::-1] for f in F], mat, ang=42)
def barrel(m, mat, face=.092, lip=.222, seg=72):
    with m.at(AX): m.lathe([(lip - .014, -.100), (lip, -.108), (lip + .002, -.100), (lip - .010, -.088), (.196, -.070), (.186, .0), (.190, .050), (.200, face - .022), (.204, face - .010), (lip - .006, face - .004), (lip + .001, face + .002), (lip + .003, face + .008), (lip, face + .012), (lip - .006, face + .010)][::1], mat, seg, ang=40)
def hub(m, mat, x, r=.070, nuts=6, cap='car_dark', nr=.056):
    with m.at(AX):
        m.lathe([(r + .012, x - .05), (r + .010, x - .012), (r, x - .002), (r * .60, x), (r * .56, x - .004), (r * .54, x + .003), (r * .40, x + .008), (0, x + .009)], mat, 40, ang=35); m.lathe([(r * .50, x + .0045), (r * .42, x + .0095), (0, x + .0105)], cap, 32, ang=40)
        for k in range(nuts): a = 2 * pi * (k + .5) / nuts; m.stack.append(m.stack[-1] @ T(nr * cos(a), x - .010, nr * sin(a))); m.lathe([(.012, 0), (.012, .010), (.0095, .015), (0, .016)], 'car_steel', 6, ang=20); m.stack.pop()
def brake(m, x=-.012):
    with m.at(AX): m.lathe([(.075, x - .022), (.150, x - .022), (.150, x), (.078, x), (.074, x + .030), (0, x + .032)], 'car_disc', 48, ang=30)
    with m.at(R('X', 60)): m.cushion(.052, .062, .130, 'car_steel', x - .010, .142, 0, r=.012, crown=.002, n=3, wrinkle=0)
def W(name, note): return Model(f'van_wheel_{name}', 'van', 'floor', ['wheel'], noproxy=True, extra=dict(note=note))
@model
def van_wheel_road():
    m = W('road', 'Road tyre on a cast wheel'); tyre(m, 'road', ribs=[(-.060, .008), (-.022, .009), (.022, .009), (.060, .008)]); barrel(m, 'car_rim')
    spokes(m, 5, [(.050, .024, .070, .040), (.085, .017, .071, .034), (.130, .0145, .077, .030), (.170, .015, .083, .026), (.200, .021, .086, .020)], 'car_rim', turn=pi / 2, twin=.034); hub(m, 'car_rim', .072, .066, 5); brake(m); return m
@model
def van_wheel_steel():
    m = W('steel', 'Road tyre on a steel wheel'); tyre(m, 'road', ribs=[(-.060, .008), (-.022, .009), (.022, .009), (.060, .008)]); barrel(m, 'car_rimsteel'); n = 14; seg = n * 6
    # the dished disc with its holes: rings of points, left open where a hole is
    prof = [(.196, .030), (.186, .046), (.176, .052), (.160, .054), (.148, .052), (.128, .044), (.112, .050), (.095, .062), (.075, .064)]; V = []; F = []
    for r, x in prof:
        for k in range(seg): a = 2 * pi * k / seg; V.append((x, r * cos(a), r * sin(a)))
    for i in range(len(prof) - 1):
        for k in range(seg):
            if i in (2, 3) and k % 6 in (1, 2, 3): continue
            k1 = (k + 1) % seg; F.append((seg * i + k, seg * i + k1, seg * (i + 1) + k1, seg * (i + 1) + k))
    f = F[0]; nn = (Vec(V[f[1]]) - Vec(V[f[0]])).cross(Vec(V[f[2]]) - Vec(V[f[0]])); m.mesh(V, F if nn.x > 0 else [f[::-1] for f in F], 'car_rimsteel', ang=50)
    for k in range(n): a = 2 * pi * (6 * k + 2.5) / seg; m.stack.append(R('X', math.degrees(a)) @ T(.046, .162, 0)); m.stack[-1] = m.stack[-1] @ AX; m.lathe([(.0165, -.016), (.0150, .000), (.0152, .008), (.0185, .0095), (.0205, .007)], 'car_rimsteel', 14, ang=60); m.stack.pop()
    with m.at(AX): m.lathe([(.090, .058), (.088, .070), (.080, .078), (.050, .084), (0, .086)], 'car_trim', 40, ang=40)
    for k in range(6): a = 2 * pi * k / 6; m.stack.append(AX @ T(.066 * cos(a), .076, .066 * sin(a))); m.lathe([(.011, 0), (.011, .008), (.008, .012), (0, .013)], 'car_steel', 6, ang=20); m.stack.pop()
    brake(m, -.030); return m
@model
def van_wheel_trail():
    m = W('trail', 'All-terrain tyre on a dark cast wheel'); tyre(m, 'at', round_=.024); barrel(m, 'car_rimdark'); spokes(m, 6, [(.050, .030, .064, .040), (.080, .027, .068, .036), (.120, .021, .078, .032), (.165, .023, .087, .028), (.202, .032, .090, .020)], 'car_rimdark', turn=pi / 2); hub(m, 'car_rimdark', .068, .064, 6)
    for k in range(6):
        for u in (-.055, .055): a = 2 * pi * k / 6 + pi / 2 + u; m.stack.append(AX @ T(0, 0, 0)); m.stack[-1] = m.stack[-1] @ T(.203 * cos(a), .090, -.203 * sin(a)); m.lathe([(.0052, 0), (.0052, .004), (0, .0055)], 'car_steel', 8, ang=30); m.stack.pop()
    with m.at(AX): m.lathe([(.2235, .1005), (.2250, .1035), (.2235, .1060), (.2170, .1035)], 'car_rim', 72, ang=40)
    brake(m); return m
@model
def van_wheel_mud():
    m = W('mud', 'Mud tyre on a wheel with a clamping ring'); tyre(m, 'mt', round_=.022); barrel(m, 'car_rimdark', face=.080); spokes(m, 8, [(.050, .018, .050, .036), (.090, .015, .053, .032), (.140, .014, .060, .028), (.185, .017, .068, .024), (.200, .021, .070, .020)], 'car_rimbronze', turn=pi / 8); hub(m, 'car_rimbronze', .054, .064, 6)
    with m.at(AX):
        m.lathe([(.188, .078), (.190, .092), (.196, .098), (.224, .098), (.231, .094), (.233, .084)], 'car_rimbronze', 72, ang=35)
        for k in range(24): a = 2 * pi * k / 24; m.stack.append(m.stack[-1] @ T(.211 * cos(a), .097, .211 * sin(a))); m.lathe([(.0072, 0), (.0072, .005), (.0050, .0072), (0, .0075)], 'car_steel', 6, ang=20); m.stack.pop()
    brake(m); return m
if __name__ == '__main__': run()
