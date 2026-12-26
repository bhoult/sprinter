#!/usr/bin/env python3
"""Writes vans/bodies.json: factory panel-van bodies of the three Sprinter generations, one row each, in millimetres and kilograms.
Every row is taken from ONE of the maker's own sheets (`sheet`), as printed there; inches are turned into millimetres here. Numbers of two markets are never mixed in a row: the same van stands
up to 110 mm higher on its springs in one market's sheet than in another's. `about` names the numbers a sheet leaves out and which are measured from its drawing or carried over from the sister body.
The core (crates/core/src/van.rs), the body script (assets-src/van/van.py) and the program (src/ui) all read vans/bodies.json. Sources and checks: docs/VANS.md."""
import json, os, sys
I = lambda v: round(v * 25.4)
LB = lambda v: round(v * .45359237)
SHEETS = {
 'us2006': dict(name='Dodge Sprinter 2006, American specification sheet', years='2003 to 2006'),
 'uk2011': dict(name='Sprinter panel van 2011, British brochure', years='2006 to 2013'),
 'us2016': dict(name='Sprinter cargo van 2016, American brochure', years='2014 to 2018'),
 'us2021': dict(name='Sprinter 2021, American brochure', years='2019 to 2022'),
 'uk2023': dict(name='Sprinter panel van 2023, British brochure', years='2018 to today'),
}
GENS = {1: dict(name='First generation', code='T1N', years='1995 to 2006'), 2: dict(name='Second generation', code='NCV3', years='2006 to 2018'), 3: dict(name='Third generation', code='VS30', years='2018 to today')}
R = []
def row(id, gen, sheet, size, roof, length, wheelbase, height, sill, load, clear, gvw, note='', about=(), **k):
    R.append(dict(id=id, gen=gen, sheet=sheet, years=k.pop('years', SHEETS[sheet]['years']), size=size, roof=roof, length=length, wheelbase=wheelbase, height=height, sill=sill, load=load, clear=clear, gvw=gvw, note=note, about=sorted(about), **k))

# --- first generation, 2006 sheet. The sheet's 59.8 in. inside height of the standard roof is under the bows; 1631 mm between them (it then agrees with the outside height, as on the high roof)
T = dict(width=I(76.1), mirrors=2330, inner=1735, arches=I(50), front=950, track=[I(65), I(64.8)], tyre=[225, 746], rear=[I(61.4), 1540], drive='rear')
Ta = ('front', 'mirrors', 'slider', 'rear', 'inner', 'clear')
row('t1n-118-s', 1, 'us2006', '118', 'standard', I(197), I(118), I(93.1), I(26), I(99), 1631, LB(8550), 'The shortest Sprinter of all', Ta, **{**T, 'tyre': [225, 696], 'slider': [I(41.1), 1500]})
row('t1n-118-h', 1, 'us2006', '118', 'high', I(197), I(118), I(102), I(26), I(99), I(73), LB(8550), 'Short, and tall enough to stand in', Ta, **{**T, 'tyre': [225, 696], 'slider': [I(41.1), 1720], 'rear': [I(61.4), 1740]})
row('t1n-140-s', 1, 'us2006', '140', 'standard', I(225), I(140), I(94.7), I(28), I(128.6), 1631, LB(8550), '', Ta, **{**T, 'slider': [I(41.1), 1500]})
row('t1n-140-h', 1, 'us2006', '140', 'high', I(225), I(140), I(103.6), I(28), I(128.6), I(73), LB(8550), 'The classic first camper van', Ta, **{**T, 'slider': [I(41.1), 1720], 'rear': [I(61.4), 1740]})
row('t1n-158-h', 1, 'us2006', '158', 'high', I(263), I(158), I(103.6), I(28), I(165.9), I(73), LB(8550), 'The long one', Ta, **{**T, 'slider': [I(41.1), 1720], 'rear': [I(61.4), 1740]})
row('t1n-158-hd', 1, 'us2006', '158', 'high', I(263), I(158), I(102.7), I(27), I(165.9), I(73), LB(9990), 'The 3500, with two wheels on each side at the back', Ta, **{**T, 'width': I(78.3), 'arches': I(40.2), 'track': [I(64.8), I(61.1)], 'slider': [I(41.1), 1720], 'rear': [I(61.4), 1740], 'dual': True})

# --- second generation before its new face, British sheet of 2011 (heights are the sheet's unladen "up to")
N = dict(width=1993, mirrors=2426, inner=1780, arches=1350, front=1005, track=[1708, 1711], tyre=[235, 703], drive='rear'); Na = ('track',)
row('ncv3-128-s', 2, 'uk2011', '128', 'standard', 5245, 3250, 2435, 687, 2600, 1650, 3500, 'Compact; not sold in the United States', Na, slider=[1040, 1520], rear=[1565, 1540], **N)
row('ncv3-128-h', 2, 'uk2011', '128', 'high', 5245, 3250, 2720, 690, 2600, 1940, 3500, 'Compact with a high roof; not sold in the United States', Na, slider=[1040, 1820], rear=[1565, 1840], **N)
row('ncv3-144-sx', 2, 'uk2011', '144', 'super high', 5910, 3665, 3050, 790, 3265, 2140, 3500, 'Not sold in the United States', Na, slider=[1300, 1820], rear=[1565, 1840], **N)
# --- second generation with its new face, American sheet of 2016
M = dict(width=1993, mirrors=2426, inner=I(70.1), arches=I(53.1), front=I(40.2), track=[1708, 1711], tyre=[245, 774], drive='rear'); Ma = ('width', 'mirrors', 'track')
S, H = dict(slider=[I(51.2), I(59.8)], rear=[I(61.6), I(60.6)]), dict(slider=[I(51.2), I(71.7)], rear=[I(61.6), I(72.4)])
row('ncv3-144-s', 2, 'us2016', '144', 'standard', I(233.3), I(144.3), I(96.3), I(27.6), I(128.6), I(65), LB(8550), '', Ma, curb=LB(5037), **S, **M)
row('ncv3-144-h', 2, 'us2016', '144', 'high', I(233.3), I(144.3), I(107.5), I(27.6), I(128.6), I(78.2), LB(8550), '', Ma, curb=LB(5103), **H, **M)
row('ncv3-144-h4', 2, 'us2016', '144', 'high', I(233.3), I(144.3), I(108.6), I(28.7), I(128.6), I(78.2), LB(8550), 'The first Sprinter with four-wheel drive sold in America', Ma + ('sill',), years='2015 to 2018', **H, **{**M, 'drive': 'all'})
row('ncv3-170-h', 2, 'us2016', '170', 'high', I(274.2), I(170.3), I(107.5), I(27.4), I(169.3), I(78.2), LB(8550), '', Ma, curb=LB(5433), **H, **M)
row('ncv3-170-x', 2, 'us2016', '170', 'super high', I(274.2), I(170.3), 2960, I(27.4), I(169.3), I(84.3), LB(8550), 'Seven feet of standing height', Ma + ('height',), curb=LB(5456), **H, **M)
row('ncv3-170e-h', 2, 'us2016', '170 extended', 'high', I(289.8), I(170.3), I(107.5), I(27.2), I(185.1), I(78.2), LB(8550), '', Ma, curb=LB(5555), **H, **M)
row('ncv3-170e-xd', 2, 'us2016', '170 extended', 'super high', I(289.8), I(170.3), I(120.1), I(30.9), I(185.1), I(84.3), LB(11030), 'The 3500, with two wheels on each side at the back', Ma, curb=LB(6084), **H, **{**M, 'arches': I(38.5), 'dual': True, 'track': [1708, 1541], 'tyre': [215, 751]})

# --- third generation, American sheet of 2021: every body it lists for one or two wheels a side
V = dict(width=2020, mirrors=I(92.3), inner=I(70.4), arches=I(53.1), front=I(40.2), track=[I(67.2), I(68.2)], tyre=[245, 774], drive='rear')
V4 = {**V, 'track': [I(67.8), I(68.2)], 'drive': 'all'}
S, H = dict(slider=[I(51), I(59.8)], rear=[I(61.2), I(61)]), dict(slider=[I(51), I(71.6)], rear=[I(61.2), I(72.7)])
L144, L170, L170E = (I(233.5), I(144.3)), (I(274.3), I(170.3)), (I(290), I(170.3))
row('vs30-144-s', 3, 'us2021', '144', 'standard', *L144, I(96.3), I(27.7), I(132.9), I(67.7), LB(9050), '', payload=LB(4442), **S, **V)
row('vs30-144-s4', 3, 'us2021', '144', 'standard', *L144, I(100.1), I(31.5), I(132.9), I(67.7), LB(9050), 'Four-wheel drive under the low roof', payload=LB(3825), **S, **V4)
row('vs30-144-h', 3, 'us2021', '144', 'high', *L144, I(107.5), I(27.6), I(132.9), I(79.1), LB(9050), 'The size most campers are built in', payload=LB(4365), **{**H, 'slider': [I(49.6), I(71.6)]}, **V)
row('vs30-144-h4', 3, 'us2021', '144', 'high', *L144, I(111.3), I(31.4), I(132.9), I(79.1), LB(9050), 'Four-wheel drive, 97 mm higher off the ground', payload=LB(3748), **{**H, 'slider': [I(49.6), I(71.6)]}, **V4)
row('vs30-170-h', 3, 'us2021', '170', 'high', *L170, I(107.3), I(27.4), I(173.6), I(79.1), LB(9050), '', payload=LB(4034), **H, **V)
row('vs30-170-h4', 3, 'us2021', '170', 'high', *L170, I(110.9), I(31.1), I(173.6), I(79.1), LB(9050), 'Four-wheel drive, 91 mm higher off the ground', payload=LB(3417), **H, **V4)
row('vs30-170e-h', 3, 'us2021', '170 extended', 'high', *L170E, I(107), I(27.2), I(189.4), I(79.1), LB(9050), 'The longest on single rear wheels', payload=LB(3726), **H, **V)
row('vs30-170e-h4', 3, 'us2021', '170 extended', 'high', *L170E, I(110.5), I(30.6), I(189.4), I(79.1), LB(9050), 'Four-wheel drive in the longest body', payload=LB(3318), **H, **V4)
row('vs30-170e-hd', 3, 'us2021', '170 extended', 'high', *L170E, I(108.4), I(27.7), I(189.4), I(79.1), LB(9900), 'The 3500, with two wheels on each side at the back', payload=LB(4113), **H, **{**V, 'arches': I(38.5), 'dual': True, 'track': [I(66.5), I(60.7)], 'tyre': [215, 751]})
row('vs30-170-e', 3, 'us2021', '170', 'high', *L170, I(107.3), I(27.4), I(173.6), I(79.1), LB(9370), 'Electric: the battery lies under the floor. Body as the diesel of the same size', ('height', 'sill', 'gvw'), years='2023 to today', **H, **{**V, 'drive': 'electric'})
# --- third generation, British sheet of 2023: the bodies America does not get
U = dict(width=2020, mirrors=2345, inner=1787, front=1021)
F = dict(arches=1412, track=[1759, 1770], tyre=[235, 703], drive='front', **U); W = dict(arches=1350, track=[1726, 1732], tyre=[235, 703], drive='rear', **U)
row('vs30-128-s', 3, 'uk2023', '128', 'standard', 5267, 3259, 2356, 576, 2732, 1789, 3500, 'Compact, front-wheel drive; not sold in the United States', slider=[1009, 1599], rear=[1555, 1631], **F)
row('vs30-154-s', 3, 'uk2023', '154', 'standard', 5932, 3924, 2351, 569, 3397, 1789, 3500, 'Front-wheel drive with a low floor; not sold in the United States', slider=[1260, 1599], rear=[1555, 1631], **F)
row('vs30-154-h', 3, 'uk2023', '154', 'high', 5932, 3924, 2638, 566, 3397, 2079, 3500, 'Front-wheel drive: low floor, low roof line, full standing height; not sold in the United States', slider=[1260, 1818], rear=[1555, 1927], **F)
row('vs30-170-x', 3, 'uk2023', '170', 'super high', 6967, 4325, 2831, 621, 4410, 2243, 3500, 'Not sold in the United States', slider=[1260, 1818], rear=[1555, 1846], **W)
row('vs30-170-x4', 3, 'uk2023', '170', 'super high', 6967, 4325, 2995, 782, 4410, 2243, 3500, 'All-wheel drive under the tallest roof; not sold in the United States', slider=[1260, 1818], rear=[1555, 1846], **{**W, 'drive': 'all'})
row('vs30-170e-x', 3, 'uk2023', '170 extended', 'super high', 7367, 4325, 2825, 617, 4810, 2243, 3500, 'The biggest factory body of all; not sold in the United States', slider=[1260, 1818], rear=[1555, 1846], **W)

# checks: what a sheet says must fit together
bad = 0
for r in R:
    r.setdefault('dual', False); r['overhang'] = r['length'] - r['wheelbase'] - r['front']
    skin = {1: 70, 2: 90, 3: 20}[r['gen']]                                  # what lies between the measured inside height and the top of the roof, as each generation's sheets have it
    r['floor'] = r['height'] - r['clear'] - skin; r['skin'] = skin; d = r['sill'] - r['floor']   # the body is drawn level; an empty van stands a little higher at the back, where the sill is measured
    if r['gen'] == 2 and abs(d) > 25: r['floor'] = r['sill']; r['skin'] = r['height'] - r['clear'] - r['sill']   # the 2016 sheet measures under the lining of some roofs
    r['start'] = r['length'] - {1: 130, 2: 200, 3: 210}[r['gen']] - (r['load'] if r['gen'] != 2 or r['sheet'] == 'uk2011' else r['load'] + 98)   # behind the front bumper: where the load floor begins (behind the seats)
    ok = abs(r['sill'] - r['floor']) <= 55 and 2200 < r['start'] < 2480 and 900 < r['overhang'] < 2060; bad += not ok
    print(f"{r['id']:13} {r['sheet']} {r['length']:5} {r['height']:5} floor {r['floor']:4} sill {r['sill']:4} ({r['sill']-r['floor']:+3}) roof {r['skin']:3} seats end {r['start']} behind the axle {r['overhang']}{'' if ok else '   <-- CHECK'}")
if bad: sys.exit(f'{bad} rows do not fit together')
json.dump(dict(generations=GENS, sheets=SHEETS, bodies=R), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../vans/bodies.json'), 'w'), indent=1)
print(len(R), 'bodies')
