// What is said about a van: its body in words, the maker's figures and where they come from, room for people and things.
import { body, bodyName, DRIVE, GENS, SHEETS, type Row } from '../van.ts';
import { lies, longest, SHORT, stands, TALL } from '../figures.ts';
import { ft2, ftin, m2, type Design, type Summary } from './summary.ts';
export const lb = (kg: number) => `${Math.round(kg / 0.45359237 / 10) * 10}`.replace(/(\d)(?=(\d{3})+$)/g, '$1,') + ' lb', mm = (v: number) => `${ftin(v / 1000)} (${v.toLocaleString('en-US')} mm)`;
export const genName = (g: number) => { const e = GENS[String(g) as '1']; return `${e.name}, ${e.years}`; };
/** "144 in, high roof" */
export const short = (s: { row: Row }) => { const r = s.row; return `${r.size.replace(/^(\d+)/, '$1 in')}, ${r.roof} roof`; };
export const makeup = (s: { row: Row }) => { const r = s.row; return `Sprinter ${bodyName(r).replace(',', ' in,').replace(' extended in,', ' in extended,')}, ${r.years}`; };
export const sleepsText = (s: { sleeps: number; seats: number }) => `Sleeps ${s.sleeps}, seats ${s.seats}`;
const has = (d: Design, r: RegExp) => (d.items ?? []).some(i => r.test(i.m));
/** How two people of 5 ft 4 in and 6 ft 1 in get on in it, barefoot. */
export const who = (d: Design, head: number): [string, string][] => { const bed = longest(d.items ?? []); return [['5 ft 4 in', SHORT], ['6 ft 1 in', TALL]].map(([n, t]) => { const v = `${stands(head, t as number)}; ${lies(bed, t as number)}`; return [`Someone ${n} tall`, v[0].toUpperCase() + v.slice(1)]; }); };
/** The rows of "About this van" and of the printed page. */
export function vanRows(s: Summary, d: Design): [string, string][] {
  const r = s.row, b = body(s.body), note = (k: string, v: string) => r.about.includes(k) ? `${v}, approximate` : v, tanks = has(d, /^v_water_box/) ? 'Two cans to drink from, 12 gallons for the shower' : has(d, /^v_power_station/) ? 'Two cans, about 10 gallons' : has(d, /^v_tank/) ? 'About 25 gallons under the bed' : 'About 10 gallons in the kitchen';
  return [['Van', `${short(s)}, ${DRIVE[r.drive].toLowerCase()}${r.dual ? ', twin rear wheels' : ''}`], ['Built', `${GENS[r.gen].name} (${GENS[r.gen].code}); these figures ${r.years}`], ['Sleeps', String(s.sleeps)], ['Seats with belts', String(s.seats)], ['Standing height', `${ftin(s.head)}, finished`], ...who(d, s.head), ['Floor inside', `${ft2(s.area)}, ${m2(s.area)}`],
    ['Length', note('length', mm(r.length))], ['Height', note('height', mm(r.height))], ['Width', `${note('width', mm(r.width))}, ${ftin(r.mirrors / 1000)} with mirrors`], ['Wheelbase', mm(r.wheelbase)], ['Bare inside height', note('clear', mm(r.clear))], ['Between wheel arches', note('arches', mm(r.arches))], ['Largest total weight', note('gvw', `${lb(r.gvw)} (${r.gvw.toLocaleString('en-US')} kg)`)], ...(r.payload ? [['Load the bare van may carry', `${lb(r.payload)} (${r.payload.toLocaleString('en-US')} kg)`] as [string, string]] : []),
    ['Toilet and shower', has(d, /^v_bath/) ? 'Both, in a closed bath' : has(d, /^v_toilet/) ? 'A toilet in a box seat' : has(d, /^v_shower/) ? 'A rain shower at the door, no toilet' : 'None'], ['Fresh water', tanks], ['Figures from', SHEETS[r.sheet].name]].filter(([, v]) => v) as [string, string][]; void b;
}
export const tall = (d: Design) => body(d.van.body).head;
/** What to settle before buying and building. */
export function askAbout(d: Design): string[] {
  const b = body(d.van.body), r = b.row, solar = (d.items ?? []).filter(i => /^v_solar/.test(i.m)).length, belts = (d.items ?? []).filter(i => i.m === 'v_bench_belt').length, q: string[] = [];
  q.push(`Measure the van you buy. These figures are for ${r.years}; other years and options differ by a few centimetres.`); q.push('Look for rust at the sills, the wheel arches and the sliding door rail before you glue anything over it.');
  if (r.gen === 1) q.push('First generation vans rust from the seams outwards. Have one looked over on a lift.'); if (belts) q.push('The bench with belts needs a frame that has been crash-tested for this van, bolted as its maker says. Do not build one of wood.');
  q.push('Turn the front seat only with a swivel made for this seat base, and check the hand brake clears it.'); if (d.van.windows?.length) q.push(`${d.van.windows.length + (d.van.door_glass ? 1 : 0)} windows are cut into the sides. Cut between the ribs, never through one.`); q.push('Weigh the van full and empty on a public scale. Water, people and batteries add up faster than wood.');
  if (solar) q.push(`${solar} solar panels ride on the rack. Ask what the roof may carry at speed, not only standing still.`); if ((d.items ?? []).some(i => /galley/.test(i.m))) q.push('Gas needs a locker that is sealed to the inside and vented through the floor, a leak test, and a gas alarm. Induction needs none of that but a larger battery.'); if ((d.items ?? []).some(i => /power_station/.test(i.m))) q.push('Before you order panels, read the power station\'s label: volts, amps and watts it takes from the sun.', 'There is no heater, no tank and no gas. In frost you need a fuel heater, which means one more hole.'); if (r.drive === 'electric') q.push('No screw may go into the floor of an electric van without the maker\'s drawing of the battery below it.'); if (/not sold in the United States/i.test(r.note)) q.push('This body was not sold in the United States. An imported one must be 25 years old.');
  return q;
}
