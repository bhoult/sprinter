#!/usr/bin/env python3
"""Which models and textures no van uses.   python3 tools/unused.py            lists them with their sizes
                                          python3 tools/unused.py --move DIR   moves them out of public/assets into DIR; then run node tools/index-assets.mjs"""
import glob, json, os, re, shutil, struct, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); A = 'public/assets'
models = json.load(open(f'{A}/models/index.json')); sets = json.load(open(f'{A}/textures/index.json')); designs = [json.load(open(f)) for f in glob.glob('designs/*.json') if not f.endswith('index.json')]
keep = {i['m'] for d in designs for i in d['items']} | {'jetty', 'downlight'} | {m for m in models if re.match(r'v_|van_|xmas_|string_pole|p_(short|tall|lab)$', m)}     # the last ones are asked for by the program itself
gone = sorted(m for m in models if m not in keep)
def mats(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return {m.get('name', '') for m in json.loads(b[20:20 + n]).get('materials', [])}
text = json.dumps(designs) + json.dumps({m: models[m] for m in keep if m in models}) + ''.join(open(p).read() for p in glob.glob('src/**/*.ts', recursive=True) + glob.glob('crates/*/src/**/*.rs', recursive=True)); words = set(re.findall(r'[A-Za-z][A-Za-z0-9_]*', text)) | {w[4:] for w in re.findall(r'lib_[A-Za-z0-9_]+', text)}
for m in keep:
    for p in glob.glob(f'{A}/models/{m}.glb'): words |= {re.sub(r'^lib_|@.*$', '', x) for x in mats(p)} | {re.sub(r'@.*$', '', x) for x in mats(p)}
idle = sorted(s for s in sets if s not in words)
files = [p for m in gone for p in glob.glob(f'{A}/models/{m}.*')] + [p for s in idle for p in glob.glob(f'{A}/textures/{s}') + glob.glob(f'{A}/textures/{s}[_.]*') if not any(o != s and o not in idle and os.path.basename(p).startswith(o) for o in sets)]
size = lambda p: sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(p) for f in fs) if os.path.isdir(p) else os.path.getsize(p)
print(len(gone), 'models,', len(idle), 'texture sets,', round(sum(map(size, files)) / 1e6), 'MB'); print('models:', ' '.join(gone)); print('sets:', ' '.join(idle))
if '--move' in sys.argv:
    to = sys.argv[sys.argv.index('--move') + 1]
    for p in files: q = os.path.join(to, os.path.relpath(p, A)); os.makedirs(os.path.dirname(q), exist_ok=True); shutil.move(p, q)
    print('moved to', to)
