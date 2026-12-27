// The people and the dog that show the scale, in metres and kilograms. They are drawn at these sizes and never changed to fit (assets-src/people).
/** 5 ft 4 in and 6 ft 1 in, crown to bare sole. */ export const SHORT = 64 * 0.0254, TALL = 73 * 0.0254;
/** A black Labrador of 110 lb, 25 in at the shoulder: the tallest that the breed standard allows, and heavier than it wants. */ export const DOG = { shoulder: 25 * 0.0254, head: 0.80, length: 1.12, kg: 49.9, /** lying, as on the floor of the van */ lying: [1.08, 0.50] as [number, number] };
/** Shoes add this much. */ export const SHOE = 0.025;

/** Length of the place to sleep that each kind of bed gives, metres. Beds across the van end at its walls; `s` is how much a design shortens them. */
const BEDS: [RegExp, (s: number) => number, string][] = [[/^v_couch_bed/, () => 1.90, 'along the van'], [/^v_platform/, () => 1.87, 'along the van'], [/^v_bed_side/, () => 1.89, 'along the van'], [/^v_bench_side/, () => 1.79, 'along the van'], [/^v_bunks/, () => 1.765, 'bunks along the van'], [/^v_bed_cross/, s => 1.69 * s, 'across the van'], [/^v_sofa_bed/, () => 1.59, 'across the van']];
export interface Bed { length: number; way: string }
/** The longest bed of a design. */
export function longest(items: { m: string; s?: number[] }[]): Bed | null { let best: Bed | null = null; for (const i of items) for (const [r, l, way] of BEDS) if (r.test(i.m)) { const length = l(i.s?.[2] ?? 1); if (!best || length > best.length) best = { length, way }; } return best; }
const half = (m: number) => { const q = Math.round(Math.abs(m) / 0.0254 * 2), w = Math.floor(q / 2); return `${w || ''}${q % 2 ? (w ? ' ' : '') + '1⁄2' : ''}` || '0'; };
/** "3 1/2 in to spare" */
export const stands = (head: number, tall: number) => head - tall >= 0.006 ? `stands, ${half(head - tall)} in to spare` : `cannot stand up straight, ${half(tall - head)} in too low`;
export const lies = (bed: Bed | null, tall: number) => !bed ? '' : bed.length - tall >= 0 ? bed.length - tall < 0.013 ? 'can just lie straight' : `can lie straight, ${half(bed.length - tall)} in to spare` : `lies bent or aslant, bed ${half(tall - bed.length)} in too short`;
