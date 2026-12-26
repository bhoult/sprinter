"""MakeHuman data reader (CC0 base mesh, shapes, rig and clothes; see docs/CREDITS.md). Pure numpy, no Blender.
The data lives in assets-src/cache/mh (not in the repository; get.sh fetches it). Units here: decimetres, y up, figure faces +z."""
import gzip, json, os, glob, functools
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[_v] = "1"
import numpy as np
DL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../cache/mh/")
D = DL + "mpfb/src/mpfb/data/"

def read_obj(path):
    v, vt, f, ft, g, cur = [], [], [], [], [], ""
    for l in open(path, errors="ignore"):
        p = l.split()
        if not p: continue
        if p[0] == "v": v.append([float(x) for x in p[1:4]])
        elif p[0] == "vt": vt.append([float(x) for x in p[1:3]])
        elif p[0] in ("g", "o"): cur = p[1] if len(p) > 1 else ""
        elif p[0] == "f":
            q = [x.split("/") for x in p[1:]]
            a = [int(x[0]) - 1 for x in q]; b = [int(x[1]) - 1 if len(x) > 1 and x[1] else -1 for x in q]
            for k in range(1, len(a) - 1): f.append([a[0], a[k], a[k + 1]]); ft.append([b[0], b[k], b[k + 1]]); g.append(cur)
    return np.array(v, np.float64), np.array(vt if vt else [[0, 0]], np.float64), np.array(f, np.int64), np.array(ft, np.int64), np.array(g)

@functools.lru_cache(None)
def base(): return read_obj(D + "3dobjs/base.obj")
@functools.lru_cache(None)
def groups():
    g = json.load(open(D + "mesh_metadata/basemesh_vertex_groups.json"))
    return {k: np.concatenate([np.arange(a, b + 1) for a, b in v]) for k, v in g.items()}
NV = 19158
@functools.lru_cache(None)
def target(name):
    """name: path under targets/ without extension, or absolute path"""
    p = name if name.startswith("/") else D + "targets/" + name + ".target.gz"
    if not os.path.exists(p): raise FileNotFoundError(p)
    o = gzip.open(p, "rt") if p.endswith("gz") else open(p)
    idx, d = [], []
    for l in o:
        q = l.split()
        if len(q) == 4 and q[0][0] != "#": idx.append(int(q[0])); d.append([float(x) for x in q[1:]])
    return np.array(idx, np.int64), np.array(d, np.float64).reshape(-1, 3)
def add(V, name, w):
    if abs(w) < 1e-6: return
    i, d = target(name); V[i] += d * w

def _parts(val, names, stops):
    r = {}
    for k in range(len(stops) - 1):
        if stops[k] <= val <= stops[k + 1]:
            t = (val - stops[k]) / (stops[k + 1] - stops[k]); r[names[k]] = 1 - t; r[names[k + 1]] = t; break
    return {k: v for k, v in r.items() if v > 1e-5}

def make(p):
    """p: gender age muscle weight height proportions cup firm race{caucasian,african,asian} mods{path: value}. Returns posed-at-rest vertices of the whole base mesh with helpers."""
    V = base()[0].copy()
    G = _parts(p.get("gender", .5), ["female", "male"], [0, 1]); A = _parts(p.get("age", .5), ["baby", "child", "young", "old"], [0, .1875, .5, 1])
    M = _parts(p.get("muscle", .5), ["minmuscle", "averagemuscle", "maxmuscle"], [0, .5, 1]); W = _parts(p.get("weight", .5), ["minweight", "averageweight", "maxweight"], [0, .5, 1])
    h = p.get("height", .5); pr = p.get("proportions", .6); C = _parts(p.get("cup", .5), ["mincup", "averagecup", "maxcup"], [0, .5, 1]); F = _parts(p.get("firm", .5), ["minfirmness", "averagefirmness", "maxfirmness"], [0, .5, 1])
    race = p.get("race", {"caucasian": 1.0}); s = sum(race.values())
    for r, rw in race.items():
        for g, gw in G.items():
            for a, aw in A.items(): add(V, f"macrodetails/{r}-{g}-{a}", rw / s * gw * aw)
    for g, gw in G.items():
        for a, aw in A.items():
            for m, mw in M.items():
                for w, ww in W.items():
                    k = gw * aw * mw * ww; n = f"{g}-{a}-{m}-{w}"
                    add(V, f"macrodetails/universal-{n}", k)
                    if h != .5: add(V, f"macrodetails/height/{n}-{'maxheight' if h > .5 else 'minheight'}", k * abs(h - .5) * 2)
                    if pr != .5: add(V, f"macrodetails/proportions/{n}-{'idealproportions' if pr > .5 else 'uncommonproportions'}", k * abs(pr - .5) * 2)
                    for c, cw in C.items():
                        for f, fw in F.items():
                            t = f"breast/{n}-{c}-{f}"
                            if os.path.exists(D + "targets/" + t + ".target.gz"): add(V, t, k * cw * fw)
    for n, x in p.get("mods", {}).items(): mod(V, n, x)
    return V

PAIRS = [("decr", "incr"), ("down", "up"), ("in", "out"), ("backward", "forward"), ("concave", "convex"), ("compress", "uncompress")]
def mod(V, n, x):
    """n like 'nose/nose-hump' (signed) or 'head/head-square' (0..1); 'eyes/*-eye-scale' does both sides"""
    if "*" in n:
        for s in "lr": mod(V, n.replace("*", s), x)
        return
    if os.path.exists(D + "targets/" + n + ".target.gz"): return add(V, n, x)
    for a, b in PAIRS:
        q = f"{n}-{b if x > 0 else a}"
        if os.path.exists(D + "targets/" + q + ".target.gz"): return add(V, q, abs(x))
    raise FileNotFoundError(n)

# ---- rig ----
BONES = ["pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "head", "eye_l", "eye_r"]
for _s in "lr":
    BONES += [f"clavicle_{_s}", f"upperarm_{_s}", f"lowerarm_{_s}", f"hand_{_s}"] + [f"{f}_0{k}_{_s}" for f in ("thumb", "index", "middle", "ring", "pinky") for k in (1, 2, 3)]
for _s in "lr": BONES += [f"thigh_{_s}", f"calf_{_s}", f"foot_{_s}", f"ball_{_s}"]
PARENT = {"pelvis": None, "eye_l": "head", "eye_r": "head"}
@functools.lru_cache(None)
def rig():
    r = json.load(open(D + "rigs/standard/rig.game_engine.json")); b = r.get("bones", r)
    for n in BONES:
        if n in b and n != "pelvis": PARENT[n] = b[n]["parent"]
    return b
@functools.lru_cache(None)
def base_weights():
    rig(); W = np.zeros((NV, len(BONES)))
    w = json.load(open(D + "rigs/standard/weights.game_engine.json"))["weights"]
    for n, l in w.items():
        if n in BONES and l: a = np.array(l); W[a[:, 0].astype(int), BONES.index(n)] += a[:, 1]
    g = groups()
    for s in "lr": W[g[f"helper-{s}-eye"]] = 0; W[g[f"helper-{s}-eye"], BONES.index(f"eye_{s}")] = 1
    t = W.sum(1); t[t == 0] = 1
    return W / t[:, None]
def joint(V, cube): return V[groups()[cube]].mean(0)
def joints(V):
    b = rig(); J = {}
    for n in BONES:
        if n.startswith("eye"): J[n] = V[groups()[f"helper-{n[-1]}-eye"]].mean(0)
        else: J[n] = joint(V, b[n]["head"]["cube_name"])
    for s in "lr":
        for k, f in enumerate(("thumb", "index", "middle", "ring", "pinky"), 1): J[f"{f}_04_{s}"] = joint(V, f"joint-{s}-finger-{k}-4")
    J["head_top"] = joint(V, "joint-head-2"); J["ground"] = joint(V, "joint-ground")
    return J

# ---- proxies (clothes, hair, eyes, teeth) ----
class Proxy:
    def __init__(s, path):
        s.path = path; s.dir = os.path.dirname(path); s.name = os.path.basename(path)[:-6]
        s.scale = {}; s.delete = []; idx, bar, off = [], [], []; mode = ""; objf = None; s.mat = None
        for l in open(path, errors="ignore"):
            q = l.split()
            if not q or q[0].startswith("#"): continue
            if q[0] == "verts": mode = "v"; continue
            if q[0] == "delete_verts": mode = "d"; continue
            if q[0] == "weights": mode = ""; continue
            if mode == "v" and (q[0].lstrip("-").isdigit()):
                if len(q) == 1: idx.append([int(q[0])] * 3); bar.append([1, 0, 0]); off.append([0, 0, 0])
                else: idx.append([int(x) for x in q[:3]]); bar.append([float(x) for x in q[3:6]]); off.append([float(x) for x in q[6:9]] if len(q) >= 9 else [0, 0, 0])
                continue
            if mode == "d" and (q[0].isdigit()):
                k = 0
                while k < len(q):
                    if k + 2 < len(q) and q[k + 1] == "-": s.delete += range(int(q[k]), int(q[k + 2]) + 1); k += 3
                    else: s.delete.append(int(q[k])); k += 1
                continue
            if q[0] in ("x_scale", "y_scale", "z_scale"): s.scale["xyz".index(q[0][0])] = (int(q[1]), int(q[2]), float(q[3]))
            if q[0] == "obj_file": objf = l.split(None, 1)[1].strip()
            if q[0] == "material": s.mat = l.split(None, 1)[1].strip()
        s.idx = np.array(idx); s.bar = np.array(bar, float); s.off = np.array(off, float)
        s.v0, s.vt, s.f, s.ft, s.g = read_obj(os.path.join(s.dir, objf) if objf else glob.glob(s.dir + "/*.obj")[0])
        assert len(s.v0) == len(s.idx), (path, len(s.v0), len(s.idx))
    def fit(s, V):
        P = (V[s.idx] * s.bar[:, :, None]).sum(1); o = s.off.copy()
        for a, (i, j, d) in s.scale.items(): o[:, a] *= abs(V[i, a] - V[j, a]) / d
        return P + o
    def weights(s, W=None):
        w = np.clip((( base_weights() if W is None else W)[s.idx] * s.bar[:, :, None]).sum(1), 0, None); t = w.sum(1); t[t == 0] = 1
        return w / t[:, None]
@functools.lru_cache(None)
def proxy(name):
    h = [p for p in glob.glob(DL + "*/**/*.mhclo", recursive=True) if os.path.basename(os.path.dirname(p)) == name or os.path.basename(p)[:-6] == name]
    if not h: raise FileNotFoundError(name)
    return Proxy(h[0])

# ---- mesh helpers ----
def vnormals(P, F):
    n = np.zeros_like(P); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    for k in range(3): np.add.at(n, F[:, k], fn)
    l = np.linalg.norm(n, axis=1); l[l == 0] = 1
    return n / l[:, None]
def components(n, F):
    p = np.arange(n)
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]]])
    while True:
        m = np.minimum(p[e[:, 0]], p[e[:, 1]]); q = p.copy(); np.minimum.at(q, e[:, 0], m); np.minimum.at(q, e[:, 1], m); q = q[q]
        if (q == p).all(): return p
        p = q
def rot(axis, a):
    a = float(a); c, s = np.cos(a), np.sin(a)
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis])
def align(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); c = a @ b
    if c < -.99999: return rot("x", np.pi)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)
def nearest(Q, P, chunk=400):
    """index of and squared distance to the closest point of P for every point of Q"""
    Q = np.asarray(Q, np.float32); P = np.asarray(P, np.float32); pp = (P * P).sum(1); k = np.zeros(len(Q), np.int64); d = np.zeros(len(Q)); buf = np.zeros((chunk, len(P)), np.float32)
    for a in range(0, len(Q), chunk):
        q = Q[a:a + chunk]; b = buf[:len(q)]; np.dot(q, P.T, out=b); b *= -2; b += pp; i = b.argmin(1); k[a:a + chunk] = i; d[a:a + chunk] = ((q - P[i]) ** 2).sum(1)
    return k, d
