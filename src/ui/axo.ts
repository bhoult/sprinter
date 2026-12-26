// The side of a van as a small drawing, all of them at one scale so that they can be compared by eye.
import { body } from '../van.ts';
import type { Summary } from './summary.ts';
const n = (v: number) => v.toFixed(1), path = (p: number[][]) => `M${p.map(([x, y]) => `${n(x * 100)} ${n(-y * 100)}`).join('L')}z`;
const ink = (hex: string, k: number) => { const v = parseInt(hex.slice(1, 7), 16), f = (s: number) => { const c = (v >> s) & 255; return Math.round(k > 0 ? c + (255 - c) * k : c * (1 + k)); }; return `rgb(${f(16)} ${f(8)} ${f(0)})`; };
/** `u` = pixels (or rem) for a metre. */
export function axo(s: Pick<Summary, 'body' | 'paint'>, u: number, unit = 'px', cls = ''): string {
  const b = body(s.body), r = b.row, R = r.tyre[1] / 2000, wheel = (d: number) => `<circle class="ty" cx="${n(b.x(d) * 100)}" cy="${n(-R * 100)}" r="${n(R * 100)}"/><circle class="rim" cx="${n(b.x(d) * 100)}" cy="${n(-R * 100)}" r="${n(R * 55)}"/>`, w = b.length + 0.1, h = r.height / 1000 + 0.1, line = b.floor + b.drop - 0.06;
  const sill = path([[b.x(0.7), line], [b.x(b.length - 0.46), line], [b.x(b.length - 0.46), line - 0.18], [b.x(0.7), line - 0.18]]);
  return `<svg class="axo side ${cls}" viewBox="${n(-w * 50)} ${n(-h * 100 + 2)} ${n(w * 100)} ${n(h * 100)}" style="width:${(w * u).toFixed(3)}${unit};height:${(h * u).toFixed(3)}${unit}" aria-hidden="true"><g class="bx" style="--i:0"><path d="${path(b.outline)}" fill="${s.paint}" stroke="${ink(s.paint, -0.45)}"/><path d="${sill}" fill="#2b2e30" stroke="none"/><path d="${path(b.cabWindow)}" fill="#2d3a40" stroke="none"/></g><g class="bx" style="--i:1">${wheel(b.front)}${wheel(b.front + b.wheelbase)}</g></svg>`;
}
