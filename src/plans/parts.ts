// The parts of the fitted furniture as they are to be cut for one van: the pieces of vans/cuts.json trimmed to this body's height and width, numbered by module, and laid out on real sheets. Pure, so that Node (tools/plans.mts, the estimate) counts with it too.
import cutsA from '../../vans/cuts.json' with { type: 'json' };
import cutsB from '../../vans/more-cuts.json' with { type: 'json' };
import type { Design, DItem } from '../ui/summary.ts';

export type P2 = [number, number];
export type Mat = 'ply6' | 'ply12' | 'ply15' | 'ply18' | 'hpl' | 'top30' | 'foam' | 'alu30' | 'slat' | 'cloth' | 'clear';
export interface Hole { c?: P2; r?: number; poly?: P2[]; for?: string }
export interface Part { id: string; name: string; mat: Mat; t: number; qty: number; outline: P2[]; holes: Hole[]; grain?: string; edges?: string[]; note?: string; /** cut shorter or longer than the drawing it comes from */ fitted?: boolean }
export interface Piece { size: [number, number, number]; parts: Part[]; hardware: { name: string; qty: number }[]; steps: string[] }
export const CUTS = { ...cutsA, ...cutsB } as unknown as Record<string, Piece>;

/** Name; density kg/m³; sheet mm, or null for what is bought by length or made to order. */
export const MATS: Record<Mat, { name: string; rho: number; sheet: [number, number] | null; bar?: number; say: string }> = {
  ply15: { name: 'Birch plywood 15 mm (5⁄8 in)', rho: 640, sheet: [2440, 1220], say: 'bodies, shelves, supports' }, ply12: { name: 'Birch plywood 12 mm (1⁄2 in)', rho: 640, sheet: [2440, 1220], say: 'drawer boxes, small shelves' }, ply6: { name: 'Birch plywood 6 mm (1⁄4 in)', rho: 640, sheet: [2440, 1220], say: 'backs, drawer bottoms' }, ply18: { name: 'Birch plywood 18 mm (3⁄4 in)', rho: 640, sheet: [2440, 1220], say: 'table tops, rails' },
  hpl: { name: 'Front board: 15 mm plywood with coloured laminate', rho: 740, sheet: [2440, 1220], say: 'doors, drawer fronts, visible panels' }, top30: { name: 'Worktop: glued oak or beech 30 mm (1 3⁄16 in)', rho: 700, sheet: [2440, 635], say: 'worktops, rims' }, clear: { name: 'Clear polycarbonate 4 mm (5⁄32 in)', rho: 1200, sheet: null, say: 'front of the electric cabinet' },
  slat: { name: 'Ash or beech slat 18 mm (3⁄4 in)', rho: 700, sheet: null, bar: 2440, say: 'bed slats, by the length' }, alu30: { name: 'Slotted aluminium profile 30 × 30 mm', rho: 1080, sheet: null, bar: 3000, say: 'bed frames, by the length' }, foam: { name: 'Cold foam with zipped covers', rho: 45, sheet: null, say: 'mattresses and cushions, made to size' }, cloth: { name: 'Lined blackout cloth', rho: 250, sheet: null, say: 'curtains' } };
export const NAMES: Record<string, string> = { v_galley_90: 'Small galley with induction', v_galley_120: 'Galley with sink and gas', v_galley_160: 'Long galley with drawer fridge', v_base_60: 'Drawer cupboard', v_fridge_55: 'Fridge under a worktop', v_tall_fridge_60: 'Tall cupboard with fridge', v_pantry_45: 'Pull-out pantry', v_wardrobe_60: 'Wardrobe', v_bath_80: 'Bath with shower and toilet', v_bed_cross_135: 'High bed across the van', v_bed_cross_135_low: 'Bed across with drawers', v_bed_side_70: 'Single bed along the side', v_bed_side_64: 'Narrow single bed along the side', v_table_lagun_38: 'Small table on a swing arm', v_bench_belt: 'Two seats with belts', v_bench_side_180: 'Long bench with stores', v_bench_work_150: 'Workbench', v_bunks_70: 'Two bunks', v_curtain_cab: 'Curtain to the cab', v_desk_110: 'Folding desk', v_over_60: 'Overhead cupboard 60', v_over_90: 'Overhead cupboard 90', v_over_120: 'Overhead cupboard 120', v_over_open_90: 'Open overhead shelf 90', v_sofa_bed_120: 'Sofa that becomes the bed', v_table_lagun: 'Swinging table', v_table_post: 'Table on a post', v_toilet_box: 'Toilet in a box seat', v_electric_80: 'Electric cabinet', v_tank_80: 'Board for tank and pump', v_garage_slide: 'Sliding tray in the garage', v_dog_bed_80: 'Dog bed', v_couch_bed_190: 'Couch that becomes the bed', v_hang_bins_90: 'Canvas bins on a rail', v_platform_187: 'Platform: sofa and bed', v_water_box: 'Water for the shower' };

/** Which parts give way when a piece is made lower (y) or narrower across the van (z): along which side of the drawing, and by what share of the difference. `top`: the slanted side panel, sawn off at the top; `lean`: grows deeper there. */
const TRIM: Record<string, { axis: 'y' | 'z'; parts: Record<string, ['x' | 'y' | 'top' | 'lean', number]> }> = {
  v_tall_fridge_60: { axis: 'y', parts: { A: ['top', 1], C: ['lean', 1], F: ['y', 1.015], H: ['y', 1] } }, v_pantry_45: { axis: 'y', parts: { A: ['top', 1], C: ['lean', 1], H: ['y', 1.015], N: ['y', 1] } }, v_wardrobe_60: { axis: 'y', parts: { A: ['top', 1], C: ['lean', 1], F: ['y', 1.015], L: ['y', 1], M: ['y', 1] } }, v_bath_80: { axis: 'y', parts: { A: ['top', 1], C: ['y', 1.015], D: ['lean', 1], E: ['y', 1] } }, v_bunks_70: { axis: 'y', parts: { A: ['top', 1], P: ['x', 0.44] } },
  v_bed_cross_135: { axis: 'z', parts: { A: ['x', 1], B: ['x', 1], F: ['x', 1], G: ['y', 0.5], I: ['x', 0.5], J: ['y', 0.5] } }, v_bed_cross_135_low: { axis: 'z', parts: { B: ['x', 1], C: ['x', 1], D: ['x', 1], F: ['x', 1], G: ['x', 1], O: ['x', 1], H: ['x', 1 / 3], J: ['x', 1 / 3], K: ['x', 1 / 3], L: ['x', 1 / 3], M: ['x', 1 / 3], N: ['x', 1 / 3], S: ['y', 0.5] } }, v_table_post: { axis: 'z', parts: { A: ['y', 1] } } };
const LEAN = Math.tan(10 * Math.PI / 180), r1 = (v: number) => Math.round(v * 2) / 2;
export const extent = (p: { outline: P2[] }) => { const x = p.outline.map(q => q[0]), y = p.outline.map(q => q[1]); return [Math.max(...x) - Math.min(...x), Math.max(...y) - Math.min(...y)] as P2; };
function trimmed(p: Part, how: ['x' | 'y' | 'top' | 'lean', number], less: number): Part {
  const [w, h] = extent(p), cut = less * how[1], o = p.outline, f = (q: P2): P2 => q; let F = f;
  if (how[0] === 'x') F = q => q[0] > w / 2 ? [q[0] - cut, q[1]] : q; if (how[0] === 'y') F = q => q[1] > h / 2 ? [q[0], q[1] - cut] : q; if (how[0] === 'lean') F = q => q[1] > h / 2 ? [q[0], q[1] + cut * LEAN] : q;
  if (how[0] === 'top') { const T = Math.max(...o.map(q => q[1])), tops = o.filter(q => q[1] > T - 1), back = o.find(q => Math.abs(q[1] - 1000) < 2 && !tops.some(t => Math.abs(t[0] - q[0]) < 1)), side = back && tops.length ? tops.reduce((a, t) => Math.abs(t[0] - back[0]) < Math.abs(a[0] - back[0]) ? t : a) : null; F = q => q[1] > T - 1 ? [q === side && back ? q[0] + Math.sign(back[0] - q[0]) * cut * LEAN : q[0], q[1] - cut] : q; }
  const O = o.map(q => F(q).map(r1) as P2), holes = p.holes.map(k => k.c ? { ...k, c: how[0] === 'top' ? k.c : F(k.c).map(r1) as P2 } : k.poly ? { ...k, poly: (() => { const m: P2 = [k.poly.reduce((s, q) => s + q[0], 0) / k.poly.length, k.poly.reduce((s, q) => s + q[1], 0) / k.poly.length], n = how[0] === 'top' ? m : F(m); return k.poly.map(q => [r1(q[0] + n[0] - m[0]), r1(q[1] + n[1] - m[1])] as P2); })() } : k); return { ...p, outline: O, holes, fitted: true };
}
export interface Module { no: number; m: string; name: string; n: number; /** as built in this van, mm: width, depth, height */ size: [number, number, number]; /** how much less than drawn, mm (negative: more) */ less: number; axis: 'y' | 'z' | null; parts: Part[]; hardware: Piece['hardware']; steps: string[]; at: DItem[] }
/** The furniture of a van as modules, each kind and size once with its number. */
export function modules(d: Pick<Design, 'items'>): Module[] {
  const by = new Map<string, Module>(); for (const i of d.items ?? []) {
    const c = CUTS[i.m]; if (!c) continue; const T = TRIM[i.m], s = T ? i.s?.[T.axis === 'y' ? 1 : 2] ?? 1 : 1, H = c.size[T?.axis === 'z' ? 1 : 2], less = T ? r1((1 - s) * H) : 0, key = `${i.m} ${less}`, have = by.get(key); if (have) { have.n++; have.at.push(i); continue; }
    const size = [...c.size] as Module['size']; if (T) size[T.axis === 'z' ? 1 : 2] = r1(H - less); by.set(key, { no: by.size + 1, m: i.m, name: NAMES[i.m] ?? i.m, n: 1, size, less, axis: T?.axis ?? null, parts: c.parts.map(p => less && T.parts[p.id] ? trimmed(p, T.parts[p.id], less) : p), hardware: c.hardware, steps: c.steps, at: [i] });
  } return [...by.values()];
}
/** Area of an outline without its holes, mm². */
export function areaOf(p: Part): number { const poly = (o: P2[]) => Math.abs(o.reduce((s, q, i) => { const n = o[(i + 1) % o.length]; return s + q[0] * n[1] - n[0] * q[1]; }, 0)) / 2; return poly(p.outline) - p.holes.reduce((s, k) => s + (k.r ? Math.PI * k.r * k.r : k.poly ? poly(k.poly) : 0), 0); }
export const kg = (p: Part) => areaOf(p) * p.t * 1e-9 * MATS[p.mat].rho;

export interface Placed { code: string; w: number; h: number; x: number; y: number; turned: boolean; part: Part }
export interface SheetOf { mat: Mat; no: number; w: number; h: number; parts: Placed[]; /** share used */ used: number }
export const KERF = 4, EDGE = 10;
/** Lays the parts of one material on sheets. Pieces with a grain keep it along the sheet's length; the others may be turned. Each goes into the free corner it fits best; free space is kept as overlapping rectangles. Tried in many orders, always the same ones: the fewest sheets win, then the emptiest last sheet. */
const laid = new WeakMap<Module[], Map<Mat, SheetOf[]>>();
export function nest(M: Module[], mat: Mat): SheetOf[] {
  const S = MATS[mat].sheet; if (!S) return []; let kept = laid.get(M); if (!kept) laid.set(M, kept = new Map()); const had = kept.get(mat); if (had) return had;
  const list: Cut[] = []; for (const m of M) for (const p of m.parts) if (p.mat === mat) { const [a, b] = extent(p), along = p.grain === 'y', w = along ? b : a, h = along ? a : b; for (let i = 0; i < p.qty * m.n; i++) list.push({ code: `${m.no}${p.id}`, part: p, w, h, free: !p.grain || p.grain === 'any' || mat === 'ply6' }); }
  const by = (f: (q: Cut) => number) => [...list].sort((a, b) => f(b) - f(a)), orders = [by(q => Math.max(q.w, q.h) * 1e4 + Math.min(q.w, q.h)), by(q => q.w * q.h), by(q => q.h * 1e4 + q.w), by(q => q.w * 1e4 + q.h), by(q => q.w + q.h)]; let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
  const area = list.reduce((s, q) => s + q.w * q.h, 0), least = Math.ceil(area / (S[0] - 2 * EDGE) / (S[1] - 2 * EDGE)); let best: SheetOf[] | null = null; const cost = (o: SheetOf[]) => o.length + (o.at(-1)?.used ?? 0); for (let t = 0; t < 45; t++) { const L = orders[t] ?? [...orders[t % 2]].map((q, i) => [q, i + rnd() * (4 + t / 4)] as const).sort((a, b) => a[1] - b[1]).map(q => q[0]), o = lay(L, S, mat, t % 3 === 2 ? 1 : 0); if (!best || cost(o) < cost(best) - 1e-6) best = o; if (best.length === 1 || best.length <= least && t > 20) break; } kept.set(mat, best!); return best!;
}
interface Cut { code: string; part: Part; w: number; h: number; free: boolean }
function lay(list: Cut[], S: [number, number], mat: Mat, how: number): SheetOf[] {
  const [W, H] = [S[0] - 2 * EDGE + KERF, S[1] - 2 * EDGE + KERF], out: (SheetOf & { space: [number, number, number, number][] })[] = [];
  for (const q of list) {
    type Spot = { s: (typeof out)[number]; x: number; y: number; w: number; h: number; cost: number }; let best: Spot | null = null; const forms = [[q.w, q.h], ...(q.free || q.w > W ? [[q.h, q.w]] : [])], look = (s: (typeof out)[number]) => { for (const [w, h] of forms) for (const [x, y, fw, fh] of s.space) if (w + KERF <= fw + 0.01 && h + KERF <= fh + 0.01) { const cost = (how ? (x + w) * 0.4 + (y + h) * 0.1 : Math.min(fw - w, fh - h) + (x + y) * 1e-3) + s.no * 1e4; if (!best || cost < best.cost) best = { s, x, y, w, h, cost }; } };
    out.forEach(look); if (!best) { const s = { mat, no: out.length + 1, w: S[0], h: S[1], parts: [], used: 0, space: [[0, 0, W, H]] as [number, number, number, number][] }; look(s); if (!best) { console.warn(`plans: part ${q.code} (${q.w} x ${q.h}) is larger than a sheet of ${mat}`); continue; } out.push(s); }
    const b = best as Spot, [bw, bh] = [b.w + KERF, b.h + KERF]; b.s.parts.push({ code: q.code, w: b.w, h: b.h, x: b.x + EDGE, y: b.y + EDGE, turned: b.w !== q.w, part: q.part });
    const cut: [number, number, number, number][] = []; for (const [x, y, w, h] of b.s.space) { if (b.x >= x + w || b.x + bw <= x || b.y >= y + h || b.y + bh <= y) { cut.push([x, y, w, h]); continue; } if (b.x > x) cut.push([x, y, b.x - x, h]); if (b.x + bw < x + w) cut.push([b.x + bw, y, x + w - b.x - bw, h]); if (b.y > y) cut.push([x, y, w, b.y - y]); if (b.y + bh < y + h) cut.push([x, b.y + bh, w, y + h - b.y - bh]); }
    b.s.space = cut.filter((a, i) => a[2] > 30 && a[3] > 30 && !cut.some((c, j) => j !== i && c[0] <= a[0] && c[1] <= a[1] && c[0] + c[2] >= a[0] + a[2] && c[1] + c[3] >= a[1] + a[3] && (j < i || c[2] * c[3] > a[2] * a[3])));
  }
  return out.map(({ space, ...s }) => ({ ...s, used: s.parts.reduce((t, p) => t + p.w * p.h, 0) / s.w / s.h }));
}
/** Slats and profiles: which lengths come out of which bar. */
export function bars(M: Module[], mat: Mat): { bar: number; cuts: { code: string; len: number }[]; left: number; wide: number }[] {
  const B = MATS[mat].bar; if (!B) return []; const list: { code: string; len: number; wide: number }[] = []; for (const m of M) for (const p of m.parts) if (p.mat === mat) { const [a, b] = extent(p); for (let i = 0; i < p.qty * m.n; i++) list.push({ code: `${m.no}${p.id}`, len: Math.max(a, b), wide: Math.min(a, b) }); }
  list.sort((a, b) => b.wide - a.wide || b.len - a.len); const out: { bar: number; cuts: { code: string; len: number }[]; left: number; wide: number }[] = []; for (const q of list) { let s = out.filter(o => o.wide === q.wide && o.left >= q.len + KERF).sort((a, b) => a.left - b.left)[0]; if (!s) out.push(s = { bar: B, cuts: [], left: B, wide: q.wide }); s.cuts.push({ code: q.code, len: q.len }); s.left -= q.len + KERF; } return out;
}
