// The Sprinter bodies and what follows from them, in metres: the same numbers and the same sums as crates/core/src/van.rs. World: nose to +x, sliding door to +z, middle of the van over the origin.
import table from '../vans/bodies.json' with { type: 'json' };
import shape from '../vans/shape.json' with { type: 'json' };
import type { DContainer, DOpening, Rect, Side } from './ui/summary.ts';

export type Roof = 'standard' | 'high' | 'super high';
/** One row of vans/bodies.json: millimetres and kilograms, all from one of the maker's sheets. */
export interface Row { id: string; gen: 1 | 2 | 3; sheet: string; years: string; size: string; roof: Roof; length: number; wheelbase: number; height: number; sill: number; load: number; clear: number; gvw: number; note: string; about: string[]; payload?: number; curb?: number; slider: number[]; rear: number[]; width: number; mirrors: number; inner: number; arches: number; front: number; track: number[]; tyre: number[]; drive: 'rear' | 'front' | 'all' | 'electric'; dual: boolean; overhang: number; floor: number; skin: number; start: number }
export interface DWindow { side: 'north' | 'south'; span: [number, number]; y: [number, number] }
export interface DVan { body: string; paint: string; windows: DWindow[]; door_glass?: boolean; rear_open?: boolean; rear_glass?: boolean; trim?: string; /** the hole in the floor for a shower basin */ basin?: [number, number, number, number] }
export const ROWS = table.bodies as unknown as Row[], GENS = table.generations as unknown as Record<'1' | '2' | '3', { name: string; code: string; years: string }>, SHEETS = table.sheets as unknown as Record<string, { name: string; years: string; about?: string }>, SHAPE = shape as unknown as Record<'nose' | 'top' | 'side' | 'plan' | 'window', Record<string, number[][]>>;
export const DECK = 0.030, LID = 0.035, SKIN = 0.022, UPRIGHT = 0.70, LEAN = 0.15, DOOR_AT = 0.09;
const roofKey = { standard: 's', high: 'h', 'super high': 'x' } as const;

export class Body {
  length: number; wheelbase: number; height: number; clear: number; width: number; inner: number; arches: number; front: number; floor: number; start: number; tail: number; /** how far the load floor lies under that of the vans with driven rear wheels */ drop: number;
  row: Row;
  constructor(row: Row) { this.row = row; const m = (k: keyof Row) => (row[k] as number) / 1000; this.length = m('length'); this.wheelbase = m('wheelbase'); this.height = m('height'); this.clear = m('clear'); this.width = m('width'); this.inner = m('inner'); this.arches = m('arches'); this.front = m('front'); this.floor = m('floor'); this.start = m('start'); this.tail = row.gen === 1 ? 0.13 : row.gen === 2 ? 0.2 : 0.21; this.drop = row.drive === 'front' ? 0.07 : 0; }
  /** World x of a place `d` metres behind the front bumper. */
  x(d: number) { return this.length / 2 - d; }
  /** finished floor over the ground */ get deck() { return this.floor + DECK; }
  /** finished floor to finished ceiling */ get head() { return this.clear - DECK - LID; }
  /** half the finished width between the upright parts of the walls */ get half() { return this.inner / 2 - SKIN; }
  /** Half the outside width at a height above the finished floor. */ skin(y: number) { const w = this.width / 2, v = y + DECK - this.drop; return v < 0.55 ? w - 0.02 : Math.max(0.5, w - 0.02 - 0.146 * (v - 0.55)); }
  get high() { return this.row.roof === 'super high'; }
  /** Half the finished width at a height above the finished floor. */
  wall(y: number) { const S = this.section; for (let i = 0; i + 1 < S.length; i++) if (y <= S[i + 1][1]) { const [a, b] = [S[i], S[i + 1]]; return a[0] + (b[0] - a[0]) * Math.min(1, Math.max(0, (y - a[1]) / (b[1] - a[1]))); } return S.at(-1)![0]; }
  /** Half of the lining's cross-section from the floor up: distance from the middle, height over the finished floor. */
  get section(): [number, number][] { const w = this.half, h = this.head, at = (y: number) => w - LEAN * (y - UPRIGHT); if (this.high) { const k = h - 0.27, a = at(k); return [[w, 0], [w, UPRIGHT], [a, k], [a - 0.10, k + 0.035], [a - 0.15, h - 0.07], [a - 0.22, h]]; } const k = h - 0.08; return [[w, 0], [w, UPRIGHT], [at(k), k], [at(k) - 0.075, h]]; }
  /** The opening of the sliding door: world x from and to, height over the finished floor. */
  get door(): [number, number, number] { const b = this.x(this.start + DOOR_AT); return [b - this.row.slider[0] / 1000, b, Math.min(this.row.slider[1] / 1000 - DECK, this.head - 0.05)]; }
  /** Half width and height of the opening of the rear doors. */ get back(): [number, number] { return [this.row.rear[0] / 2000, Math.min(this.row.rear[1] / 1000 - DECK, this.head - 0.03)]; }
  get axle() { return this.x(this.front + this.wheelbase); }
  /** The inside in plan: living space, cab. */
  get plan(): [Rect, Rect] { const w = this.half, m = this.x(this.start); return [[-this.length / 2 + this.tail + 0.03, -w, m, w], [m, -w, this.x(1.22), w]]; }
  /** The wheel arches in the living space. */
  get humps(): Rect[] { const a = this.axle, x = Math.max(a - 0.46, this.plan[0][0]); return [[x, -this.half, a + 0.46, -this.arches / 2], [x, this.arches / 2, a + 0.46, this.half]]; }
  /** Side view without wheels: x from the tail towards the nose, height over the ground. */
  get outline(): [number, number][] {
    const g = this.row.gen, L = this.length, Y = this.floor + this.drop, top = SHAPE.top[`${g}${roofKey[this.row.roof]}`], h = top.at(-1)![1], k = g === 1 ? 0.075 : 0;
    return [...SHAPE.nose[g], ...top, [L - 0.6, h], [L - 0.32, h - 0.012], [L - 0.215 + k, h - 0.065], [L - 0.185 + k, h - 0.17], [L - 0.145 + k, 1.2], [L - 0.118 + k, 0.6], [L - 0.105 + k, 0.16], [L - 0.015, 0.135], [L, 0.06], [L, -0.1], [L - 0.03, -0.2], [L - 0.6, -0.26], [L - 0.9, -0.36]].map(([d, y]) => [L / 2 - d, y + Y]);
  }
  /** The window of the front door in the same view. */ get cabWindow(): [number, number][] { return SHAPE.window[this.row.gen].map(([d, y]) => [this.x(d), y + this.floor + this.drop]); }
}
const made = new Map(ROWS.map(r => [r.id, new Body(r)]));
export function body(id: string): Body { const b = made.get(id); if (!b) throw new Error(`there is no van body called "${id}" in vans/bodies.json`); return b; }
/** The living space and the cab as the rest of the program knows rooms: two boxes with a size of their own, and the sliding door as the way in. */
export function parts(v: DVan): { containers: DContainer[]; openings: DOpening[] } {
  const b = body(v.body), [q, c] = b.plan, box = (id: string, r: Rect): DContainer => ({ id, size: 0, link: [r[2] - r[0], r[3] - r[1]], x: r[0], z: r[1], y: b.deck - 0.17, dir: 'x' }), [a, e, h] = b.door;
  const O: DOpening[] = [{ c: 'V', side: 'south', type: 'slider', span: [a, e], sill: 0, head: h, entry: true }]; for (const w of v.windows ?? []) O.push({ c: 'V', side: w.side as Side, type: 'window', span: w.span, sill: w.y[0], head: w.y[1] }); if (v.rear_open) O.push({ c: 'V', side: 'west', type: 'slider', span: [-b.back[0], b.back[0]], sill: 0, head: b.back[1] }); else if (v.rear_glass) for (const s of [-1, 1]) O.push({ c: 'V', side: 'west', type: 'window', span: s < 0 ? [-b.back[0] + 0.13, -0.09] : [0.09, b.back[0] - 0.13], sill: 0.78, head: 1.42 });
  return { containers: [box('V', q), box('C', c)], openings: O };
}
export const DRIVE = { rear: 'Rear-wheel drive', front: 'Front-wheel drive', all: 'All-wheel drive', electric: 'Electric' } as const;
/** "144 in wheelbase, high roof" */
export const bodyName = (r: Row) => `${r.size.replace(/E$/i, ' extended')}, ${r.roof} roof${r.drive === 'all' ? ', all-wheel drive' : r.drive === 'front' ? ', front-wheel drive' : r.drive === 'electric' ? ', electric' : ''}${r.dual ? ', twin rear wheels' : ''}`;
