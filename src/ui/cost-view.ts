// The estimate on screen and on paper: the price on a card, the block in "About this home", the rows of the comparison, the pages for a builder. The numbers come from cost.ts.
import type { Extras } from './setting';
import { h, kept, type Kid } from './dom';
import { about, EST_NOTE, estimate, HOW, NOT_SELF, PRICED, REGION, REGIONS, span, type Estimate, type Line, type Region } from './cost';
/** What was chosen besides the van. */
export type Chosen = Extras & { place?: string };
import type { Design, Summary } from './summary';

/* who does the work: one choice for the whole program, kept in the browser */ const store = kept<Region>('region', 'self'), heard = new Set<() => void>();
export const region = (): Region => REGIONS.includes(store.get()) ? store.get() : 'self';
/** Calls f whenever another region is chosen; the answer ends it. */
export const onRegion = (f: () => void) => { heard.add(f); return () => { heard.delete(f); }; };
/** The choice of a region. All of them on the page say the same. */
export function regionPicker() { const s = h('select', { class: 'tool', 'aria-label': 'Who builds it', onchange: () => { store.set(s.value as Region); heard.forEach(f => f()); } }, REGIONS.map(r => h('option', { value: r }, REGION[r]))); const show = () => { s.value = region(); }; show(); return { el: s, show }; }

export const priceOf = (s: Summary): [number, number] | null => s.est?.[region()] ?? null;
export const priceText = (s: Summary) => { const p = priceOf(s); return p ? span(p) : ''; };
export const priceTitle = () => `An estimate, not a quote, van and conversion together. ${REGION[region()]}`;
/** Budgets of the gallery: up to so many dollars, by the middle of the range. */
export const BUDGETS = [75000, 100000, 150000, 200000];
export const within = (s: Summary, budget: number) => { const p = priceOf(s); return !budget || !!p && (p[0] + p[1]) / 2 <= budget; };

const total = (e: { low: number; high: number }): [number, number] => [about(e.low), about(e.high)], few = (v: number) => Math.round(v / 10) * 10, work = (e: Estimate) => `About ${few(e.hours)} hours of work for a practised hand, ${few(e.first)} for people who do it for the first time`;
const buildText = (e: Estimate) => `Of this the conversion alone: ${span([about(e.build[0]), about(e.build[1])])}. ${work(e)}.`;

/** The block in "About this home". */
export function costBlock(d: Design, extras: Chosen) {
  const body = h('div'), pick = regionPicker(), open = new Set<string>(); let now = extras;
  const lines = (L: Line[]) => h('ul', null, L.map(l => h('li', null, h('span', null, l.label), h('span', null, span(l)), h('small', null, l.detail)))), fold = (id: string, label: string, right: Kid, ...kids: Kid[]) => h('details', { open: open.has(id), ontoggle: (e: Event) => { (e.target as HTMLDetailsElement).open ? open.add(id) : open.delete(id); } }, h('summary', null, h('span', null, label), h('span', null, right)), kids);
  const draw = () => {
    const e = estimate(d, { region: region(), ...now }); body.replaceChildren(h('p', { class: 'total' }, span(total(e))), h('p', { class: 'note' }, `${buildText(e)} ${EST_NOTE}`), h('div', { class: 'folds' }, e.groups.map(g => fold(g.id, g.label, span(g), lines(g.lines)))),
      ...(e.choices.length ? [h('p', { class: 'also' }, 'You could also'), h('div', { class: 'cost-extras' }, lines(e.choices))] : []), h('p', { class: 'say' }, NOT_SELF), h('div', { class: 'folds' }, fold('outside', 'What comes on top', '', h('p', { class: 'note' }, 'Not in the price above. Usual ranges, not worked out from this van.'), lines(e.outside)), fold('how', 'How we worked this out', '', h('p', { class: 'say' }, HOW))));
  };
  draw(); const el = h('section', { class: 'cost', 'aria-label': 'What it might cost' }, h('h3', null, 'What it might cost'), h('label', { class: 'where' }, h('span', null, 'Who builds it'), pick.el), body);
  /* Space opens a fold; the viewer would take it for the tour */ el.addEventListener('keydown', e => { if (e.key === ' ' && (e.target as HTMLElement).closest('summary')) e.stopPropagation(); });
  const off = onRegion(() => { pick.show(); draw(); }); return { el, off, show(x: Chosen) { now = { ...x }; draw(); } };
}

type Row = (label: string, x: string, y: string) => HTMLElement;
/** The rows of the comparison: total, the conversion alone, and the three groups in which the two differ most. */
export function costRows(D: Design[], row: Row) {
  const pick = regionPicker(), rows = h('div', { role: 'rowgroup' }), draw = () => {
    const [a, b] = D.map(d => estimate(d, { region: region() })), none = (g: Estimate['groups'][number]) => ({ ...g, low: 0, high: 0 }), ids = [...new Set([...a.groups, ...b.groups].map(g => g.id))], far = ids.map(id => { const p = a.groups.find(g => g.id === id), q = b.groups.find(g => g.id === id), A = p ?? none(q!), B = q ?? none(p!); return { a: A, b: B, by: Math.abs(A.low + A.high - B.low - B.high) }; }).sort((x, y) => y.by - x.by).slice(0, 3);
    rows.replaceChildren(row('What it might cost', span(total(a)), span(total(b))), row('The conversion alone', span([about(a.build[0]), about(a.build[1])]), span([about(b.build[0]), about(b.build[1])])), row('Hours, first time', String(few(a.first)), String(few(b.first))), h('div', { class: 'row note', role: 'row' }, h('span', { role: 'cell', 'aria-colspan': '3' }, `${EST_NOTE} They differ most in`)), ...far.map(g => row(g.a.label, span(g.a), span(g.b))));
  }; draw(); const off = onRegion(() => { pick.show(); draw(); });
  return { el: h('div', { class: 'costs', role: 'presentation' }, h('label', { class: 'where' }, h('span', null, 'Who builds it'), pick.el), rows), off };
}

/** Pages to take along: every line with its quantity and an empty column for the bid. */
export function costPages(d: Design, s: Summary, extras: Chosen, page: (sub: string, right: string, up: boolean, ...kids: (Node | null)[]) => HTMLElement): HTMLElement[] {
  const e = estimate(d, { region: region(), ...extras }), right = `${REGION[e.region]}, ${PRICED}`, ROOM = 38; /* lines of small print on an upright page, A4 too */ const pages: HTMLElement[][] = [[]]; let used = 0;
  const cells = (l: Line, bid = true) => h('tr', null, h('td', null, l.label, h('small', null, l.detail)), h('td', null, span(l)), bid ? h('td') : null), high = (l: Line) => l.label.length + l.detail.length * 0.86 > 66 ? 1.75 : 1, table = (kids: HTMLElement[], bid = true) => h('table', { class: 'bids' }, bid ? h('thead', null, h('tr', null, h('th', null, 'Work'), h('th', null, 'Our estimate'), h('th', null, 'Your price'))) : null, kids);
  const put = (rows: number, el: HTMLElement) => { if (used + rows > ROOM) { pages.push([]); used = 0; } pages.at(-1)!.push(el); used += rows; };
  for (const g of e.groups) put(1.5 + g.lines.reduce((n, l) => n + high(l), 0), h('tbody', null, h('tr', { class: 'g' }, h('th', { scope: 'rowgroup' }, g.label), h('td', null, span(g)), h('td')), g.lines.map(l => cells(l))));
  put(1.6, h('tbody', null, h('tr', { class: 'g sum' }, h('th', null, `${s.name}, van and conversion`), h('td', null, span(e)), h('td'))));
  const out = pages.map((k, i) => page(pages.length > 1 ? `What it might cost, ${i + 1} of ${pages.length}` : 'What it might cost', right, true, table(k), h('footer', null, `${EST_NOTE} Quantities are counted in the plan and its cut list.`)));
  out.push(page('What it might cost: what else to know', right, true, h('h2', null, 'All in all'), h('p', null, `${span(total(e))}. ${buildText(e)}`), h('h2', null, 'What comes on top'), h('p', null, 'Not in the price above. Usual ranges, not worked out from this van.'), table([h('tbody', null, e.outside.map(l => cells(l, false)))], false), ...(e.choices.length ? [h('h2', null, 'You could also'), table([h('tbody', null, e.choices.map(l => cells(l, false)))], false)] : []), h('h2', null, 'What to leave to others'), h('p', null, NOT_SELF), h('h2', null, 'How we worked this out'), h('p', null, HOW), h('footer', null, EST_NOTE))); return out;
}
