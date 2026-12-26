"""The figures for scale: p_short, p_tall (shape.py) and p_lab (dog.py), as models without a baking proxy: they are extras (src/extras/people.ts), no part of any design.
Each file holds one node per pose.   tools/blender.sh assets-src/people/people.py -- p_short p_tall p_lab; assets-src/exterior/pack.sh p_short p_tall p_lab"""
import os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../exterior'), HERE]
from kit import *
C = os.path.join(CACHE, 'people')
def person(name, tris):
    d = np.load(os.path.join(C, name + '.npz')); s = Model(name, 'people', noproxy=True, tex=1024, ratio=tris); t = lambda q: os.path.join(C, f'{name}_{q}.png'); n = lambda q: t(q + '_n') if os.path.exists(t(q + '_n')) else None
    M = dict(skin=matdef(name + '_skin', 'c9a08a', .55, tex=t('skin')), eye=matdef(name + '_eye', 'ffffff', .12, tex=t('eye')), brow=matdef(name + '_brow', '4a3626', .8, tex=t('brow'), blend='MASK', double=True), hair=matdef(name + '_hair', '4a3626', .62, tex=t('hair'), blend='MASK', double=True),
      cloth0=matdef(name + '_cloth', '6a6a6a', .88, tex=t('cloth0'), normal=n('cloth0'), double=True), shoes=matdef(name + '_shoes', '5a4030', .6, tex=t('shoes'), normal=n('shoes')))
    for pose in ('stand', 'sit'):
        s.hinge(pose, 0, 0, 0)
        for q, mat in M.items(): uv = d[q + '/uv']; s.mesh(d[f'{pose}/{q}/v'].tolist(), [tuple(f) for f in d[q + '/f'].tolist()], mat, ang=180, uv=[[tuple(uv[i]) for i in f] for f in d[q + '/ft'].tolist()])
    return s
@model
def p_short(): return person('p_short', .5)
@model
def p_tall(): return person('p_tall', .5)
import dog
@model
def p_lab(): return dog.lab()
if __name__ == '__main__': run()
