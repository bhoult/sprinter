// Views of a van's body as line drawings, all in one frame: x along the van (nose towards growing x), heights over the bare load floor, so that every hole can be measured from metal one can touch.
import { body, DECK, type Body } from '../van.ts';
import type { Design } from '../ui/summary.ts';
import { Draw, fit, scaleText, type Scale, pxPerM } from './base.ts';
import { holes, type Opening } from './systems.ts';

/** A drawing seen from one side. `flip`: the nose points to the left (driver's side from outside, door side from inside). */
export class Side extends Draw { constructor(w: number, h: number, k: number, x0: number, y0: number, public flip: boolean) { super(w, h, k, x0, y0, 1); } X(v: number) { return this.x0 + (this.flip ? -v : v) * this.k; } }
export const rear = (b: Body) => -b.length / 2;
/** height over the bare floor from a height over the ground */ export const up = (b: Body, y: number) => y - b.floor;
export function roundBox(D: Draw, x0: number, y0: number, x1: number, y1: number, r: number, c: string) { const [a, e] = [D.X(x0), D.X(x1)].sort((p, q) => p - q), [t, u] = [D.Y(y0), D.Y(y1)].sort((p, q) => p - q), k = Math.min(r * D.k, (e - a) / 2, (u - t) / 2); return D.raw(`<rect class="${c}" x="${a.toFixed(1)}" y="${t.toFixed(1)}" width="${(e - a).toFixed(1)}" height="${(u - t).toFixed(1)}" rx="${k.toFixed(1)}"/>`); }
/** The body from outside with its wheels and doors, and the holes of that side. */
export function outside(d: Design, side: 'north' | 'south', room: readonly number[], o: { holes?: boolean; pad?: number; /** px below for figures */ foot?: number } = {}): { D: Side; s: Scale } {
  const b = body(d.van.body), pad = o.pad ?? 0.5, s = fit(b.length + 0.3, b.row.height / 1000 + 0.3 + (o.foot ? 0 : pad), o.foot ? [room[0], room[1] - o.foot] : room, 16), k = pxPerM(s), W = (b.length + 0.3) * k + 70, H = (b.row.height / 1000 + 0.3) * k + (o.foot ?? pad * k), D = new Side(W, H, k, W / 2 + 20, (b.row.height / 1000 + 0.12 - b.floor) * k, side === 'north'), y = (v: number) => up(b, v);
  D.poly(b.outline.map(([x, h]) => [D.X(x), D.Y(y(h))]), 'main', true); D.poly(b.cabWindow.map(([x, h]) => [D.X(x), D.Y(y(h))]), 'thin', true); const R = b.row.tyre[1] / 2000; for (const f of [b.front, b.front + b.wheelbase]) { D.ring(D.X(b.x(f)), D.Y(y(R)), R * k, 'main'); D.ring(D.X(b.x(f)), D.Y(y(R)), R * 0.56 * k, 'thin'); }
  D.l(rear(b) - 0.1, y(0), b.length / 2 + 0.1, y(0), 'far'); D.l(rear(b) + 0.1, 0, b.x(1.3), 0, 'hid'); const g = b.row.slider[0] / 1000; if (side === 'south') { D.r(b.door[0], 0, b.door[1], b.door[2] + DECK, 'thin'); D.l(b.door[0] - g, b.door[2] * 0.55, b.door[0], b.door[2] * 0.55, 'far'); } D.l(b.x(1.24), 0.05, b.x(1.24), 1.4, 'far');
  if (o.holes !== false) for (const h of holes(d)) if (h.face === side || side === 'south' && h.face === 'door') { roundBox(D, h.x - h.w / 2000, y(h.y) - h.h / 2000, h.x + h.w / 2000, y(h.y) + h.h / 2000, h.r / 1000, 'cut'); D.tag(D.X(h.x), D.Y(y(h.y)), h.n); } return { D, s };
}
/** Roof or floor from above, nose to the right, driver's side at the top. */
export function above(d: Design, which: 'roof' | 'floor', room: readonly number[], o: { foot?: number; tags?: boolean } = {}): { D: Draw; s: Scale } {
  const b = body(d.van.body), w = b.width / 2, s = fit(b.length + 0.5, b.width + 0.95, [room[0], room[1] - (o.foot ?? 0)], 16), k = pxPerM(s), W = (b.length + 0.5) * k + 60, H = (b.width + 0.95) * k + (o.foot ?? 0), D = new Draw(W, H, k, W / 2 + 18, (w + 0.42) * k, -1), t = which === 'roof' ? b.skin(b.head) - 0.04 : b.inner / 2;
  if (which === 'roof') { D.r(rear(b) + 0.2, -t, b.x(2.3), t, 'main'); D.poly([[b.x(2.3), -t], [b.x(1.75), -t + 0.12], [b.x(1.55), -t + 0.4], [b.x(1.55), t - 0.4], [b.x(1.75), t - 0.12], [b.x(2.3), t]].map(([x, z]) => [D.X(x), D.Y(z)]), 'main'); for (const x of bows(b)) { D.l(x - 0.02, -t + 0.03, x - 0.02, t - 0.03, 'hid'); D.l(x + 0.02, -t + 0.03, x + 0.02, t - 0.03, 'hid'); } }
  else { D.r(b.plan[1][0], -t, b.plan[1][2], t, 'thin'); D.t(b.plan[1][2] - 0.1, t - 0.12, 'cab', { size: 8, at: 'end' }); D.r(b.plan[0][0] - 0.03, -t, b.plan[0][2], t, 'main'); for (const [x0, z0, x1, z1] of b.humps) D.r(x0, z0 < 0 ? -t : z0, x1, z0 < 0 ? z1 : t, 'thin'); D.l(b.door[0], t, b.door[1], t, 'cut'); D.t((b.door[0] + b.door[1]) / 2, t + 0.1, 'sliding door', { size: 8 }); }
  D.l(rear(b) - 0.05, 0, b.x(1.5), 0, 'far'); for (const h of holes(d)) if (h.face === which) { if (h.r * 2 >= Math.min(h.w, h.h) - 1) D.ring(D.X(h.x), D.Y(h.z), Math.max(2.5, h.w / 2000 * k), 'cut'); else roundBox(D, h.x - h.w / 2000, h.z - h.h / 2000, h.x + h.w / 2000, h.z + h.h / 2000, h.r / 1000, 'cut'); if (o.tags !== false) D.tag(D.X(h.x) + 15, D.Y(h.z) - 11, h.n); } return { D, s };
}
/** The roof bows: their number by the maker's body builder book (5 for the middle wheelbase, 6 for the long one), spaced evenly. Where each one is has to be felt on the van. */
export function bows(b: Body): number[] { const n = b.wheelbase < 3.5 ? 4 : b.wheelbase < 4 ? 5 : 6, a = rear(b) + 0.35, e = b.x(2.35); return Array.from({ length: n }, (_, i) => a + (e - a) * i / (n - 1)); }
export { scaleText };
