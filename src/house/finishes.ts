// Colours and materials that people change while they walk through a home. A slot is one thing they would discuss (the steel, the floor, the kitchen fronts); its choices are paints and texture sets of the library.
//   In a State and in addresses: "paint-blue,floor-walnut". '' is the home as designed. Slots that a home does not have, and names nobody knows, are dropped (`clean`).
// How a change gets on the screen: while a home is built, every surface of a slot gets a material of its own (lighting.ts makes a copy per key, here "#<slot>@<home>"), so that nothing else in the house and
// no other home shares it. `wear` then changes those copies in place: meshes, batches and shaders stay what they are. A paint fades, another texture set is switched once its pictures are there.
// The baked light knows the original colours. What bounces about a room depends on how much its surfaces throw back: `bounce` of each room is the correction (see `balance`).
import * as THREE from 'three';
import { albedo, libMaterial, libraryReady } from '../engine/library';
import { redress, refreshMaterials, type RoomLight } from '../engine/lighting';
import type { HomeInfo, ItemInfo, PartInfo } from './types';

export type SlotId = 'paint' | 'wheels' | 'wall' | 'ceiling' | 'floor' | 'fronts' | 'wood' | 'linen' | 'accent';
/** `set` absent: the surface keeps its own set and only takes the paint. */
export interface Choice { id: string; name: string; set?: string; tint?: string }
const LINING: Choice[] = [
  { id: 'white', name: 'White paint', set: 'plaster', tint: '#f1efe9' }, { id: 'cream', name: 'Cream paint', set: 'plaster', tint: '#eadfca' }, { id: 'stone', name: 'Stone paint', set: 'plaster', tint: '#c9bfae' }, { id: 'sage', name: 'Sage paint', set: 'plaster', tint: '#a3ac97' }, { id: 'blue', name: 'Grey blue paint', set: 'plaster', tint: '#8a989f' }, { id: 'clay', name: 'Clay paint', set: 'plaster', tint: '#b69079' }, { id: 'green', name: 'Dark green paint', set: 'plaster', tint: '#414f45' }, { id: 'charcoal', name: 'Charcoal paint', set: 'plaster', tint: '#484742' },
  { id: 'shiplap', name: 'White shiplap', set: 'shiplap', tint: '#f0ede6' }, { id: 'shipgrey', name: 'Grey shiplap', set: 'shiplap', tint: '#9aa09d' }, { id: 'shipblue', name: 'Blue shiplap', set: 'shiplap', tint: '#54697a' }, { id: 'birch', name: 'Birch plywood', set: 'plywood_birch' }, { id: 'oak', name: 'Oak', set: 'oak_light' }, { id: 'walnut', name: 'Walnut', set: 'walnut' }, { id: 'pine', name: 'Pine boards', set: 'pine_boards' }, { id: 'cedar', name: 'Cedar boards', set: 'cedar_clad' },
  { id: 'cloth', name: 'Natural cloth', set: 'linen', tint: '#cdc1aa' }, { id: 'clothgrey', name: 'Grey cloth', set: 'boucle', tint: '#8d8f8e' }, { id: 'clothdark', name: 'Charcoal cloth', set: 'boucle', tint: '#46484a' }, { id: 'clothblue', name: 'Blue cloth', set: 'linen', tint: '#52687a' } ];
export const SLOTS: { id: SlotId; name: string; choices: Choice[] }[] = [
  { id: 'paint', name: 'Paint outside', choices: [
    { id: 'white', name: 'White', tint: '#e7e7e3' }, { id: 'silver', name: 'Silver', tint: '#a6abad' }, { id: 'grey', name: 'Grey', tint: '#6c7274' }, { id: 'anthracite', name: 'Anthracite', tint: '#303538' }, { id: 'black', name: 'Black', tint: '#121314' }, { id: 'stone', name: 'Stone', tint: '#b3ab99' }, { id: 'sand', name: 'Sand', tint: '#c2ad83' },
    { id: 'green', name: 'Forest green', tint: '#26392c' }, { id: 'sage', name: 'Sage', tint: '#8b987f' }, { id: 'blue', name: 'Deep blue', tint: '#1f3a5a' }, { id: 'sky', name: 'Sky blue', tint: '#7fa0b4' }, { id: 'red', name: 'Red', tint: '#8a1f1a' }, { id: 'orange', name: 'Burnt orange', tint: '#b0561f' }, { id: 'yellow', name: 'Yellow', tint: '#d19a2a' }] },
  // models of their own (assets-src/van/wheels.py), not materials: Home.shoe puts them on
  { id: 'wheels', name: 'Wheels and tires', choices: [{ id: 'road', name: '4x2, road tires, cast wheels', set: 'wheel_road' }, { id: 'steel', name: '4x2, road tires, steel wheels', set: 'wheel_steel' }, { id: 'trail', name: '4x4, all-terrain tires', set: 'wheel_trail' }, { id: 'mud', name: '4x4, mud tires, clamping rings', set: 'wheel_mud' }] },
  { id: 'wall', name: 'Walls inside', choices: LINING }, { id: 'ceiling', name: 'Ceiling', choices: LINING.filter(c => /^(white|cream|charcoal|shiplap|birch|oak|walnut|pine|cedar|cloth|clothgrey|clothdark)$/.test(c.id)) },
  { id: 'floor', name: 'Floor', choices: [{ id: 'oak', name: 'Oak', set: 'floor_oak' }, { id: 'walnut', name: 'Walnut', set: 'floor_walnut' }, { id: 'cork', name: 'Cork', set: 'floor_cork' }, { id: 'rubber', name: 'Black rubber', set: 'rubber_black', tint: '#232425' }, { id: 'concrete', name: 'Vinyl, concrete look', set: 'floor_concrete' }, { id: 'terrazzo', name: 'Vinyl, terrazzo look', set: 'floor_terrazzo' }, { id: 'slate', name: 'Vinyl, slate look', set: 'floor_slate' }, { id: 'hex', name: 'Vinyl, hexagons', set: 'floor_hex' }] },
  { id: 'fronts', name: 'Cabinets and fronts', choices: [
    { id: 'white', name: 'White', set: 'paint_satin', tint: '#ebe8e0' }, { id: 'cream', name: 'Cream', set: 'paint_satin', tint: '#dccfb6' }, { id: 'sage', name: 'Sage', set: 'paint_satin', tint: '#8f9c86' }, { id: 'green', name: 'Dark green', set: 'paint_satin', tint: '#2f4744' }, { id: 'navy', name: 'Navy blue', set: 'paint_satin', tint: '#2c3d4c' }, { id: 'black', name: 'Soft black', set: 'paint_satin', tint: '#2b2d2e' }, { id: 'terracotta', name: 'Terracotta', set: 'paint_satin', tint: '#9c5a45' },
    { id: 'birch', name: 'Birch plywood', set: 'plywood_birch' }, { id: 'oak', name: 'Oak', set: 'oak_light' }, { id: 'walnut', name: 'Walnut', set: 'walnut' }] },
  { id: 'wood', name: 'Woodwork', choices: [{ id: 'birch', name: 'Birch plywood', set: 'plywood_birch' }, { id: 'oak', name: 'Oak', set: 'oak_light' }, { id: 'walnut', name: 'Walnut', set: 'walnut' }, { id: 'white', name: 'Painted white', set: 'paint_satin', tint: '#e9e6de' }, { id: 'black', name: 'Painted black', set: 'paint_satin', tint: '#2b2d2e' }] },
  { id: 'linen', name: 'Bed linen', choices: [{ id: 'white', name: 'White', tint: '#f0ede6' }, { id: 'natural', name: 'Natural', tint: '#d3c5ab' }, { id: 'grey', name: 'Grey', tint: '#9fa19f' }, { id: 'sage', name: 'Sage', tint: '#9aa48e' }, { id: 'blue', name: 'Grey blue', tint: '#7b8f9e' }, { id: 'clay', name: 'Clay', tint: '#b29381' }, { id: 'charcoal', name: 'Charcoal', tint: '#474a4c' }] },
  { id: 'accent', name: 'Cushions and fabrics', choices: [{ id: 'rust', name: 'Rust', tint: '#a5492c' }, { id: 'ochre', name: 'Ochre', tint: '#c4892f' }, { id: 'olive', name: 'Olive', tint: '#6b6f49' }, { id: 'petrol', name: 'Petrol', tint: '#2f5d5a' }, { id: 'navy', name: 'Navy blue', tint: '#2c3d4c' }, { id: 'rose', name: 'Dusty rose', tint: '#b47f72' }, { id: 'natural', name: 'Natural', tint: '#d3c5ab' }, { id: 'grey', name: 'Grey', tint: '#7d8183' }, { id: 'charcoal', name: 'Charcoal', tint: '#3f4244' }] },
];
const ORDER = new Map(SLOTS.map((s, i) => [s.id, i]));
const WOODY = /^floor_(oak|walnut|cork)$/, WET = /^(bath|sauna|deck|porch|court)$/, CLOTH = /^lib_(linen|cotton|knit|velvet|boucle|towel|rug_wool|leather)$/;
const FADE = 0.35; // seconds
const lum = (c: THREE.Color) => 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b;

/** "steel-rust,floor-walnut" as slot and choice. */
export const parse = (t: string | null | undefined) => new Map((t ?? '').split(',').map(p => p.split('-')).filter(p => p.length === 2 && ORDER.has(p[0] as SlotId)) as [SlotId, string][]);
/** What was chosen, in words: ["Walls", "Sage"]. */
export const inWords = (t: string): [string, string][] => [...parse(t)].flatMap(([s, c]) => { const o = SLOTS.find(x => x.id === s), k = o?.choices.find(x => x.id === c); return o && k ? [[o.name, k.name] as [string, string]] : []; });
export const format = (m: Map<SlotId, string>) => [...m].sort((a, b) => ORDER.get(a[0])! - ORDER.get(b[0])!).map(p => p.join('-')).join(',');

/** One material of a slot: what it was designed as, and the fade it is in. */
interface Coat { slot: SlotId; m: THREE.MeshPhysicalMaterial; base: THREE.MeshPhysicalMaterial; set: string; tint?: string; /** lettering on the steel: dark on pale paint, pale on dark */ text?: boolean; from: THREE.Color; to: THREE.Color; sheenFrom: THREE.Color; sheenTo: THREE.Color }
/** A slot as the open home has it. `designed`: its own colours. */
export interface Offer { id: SlotId; name: string; choices: Choice[]; designed: { set: string; tint?: string }[] }
let serial = 0;

export class Finishes {
  private coats = new Map<THREE.Material, Coat>(); private id = ++serial; private areas: { room: number; area: number; slot: SlotId | null; set: string; tint?: string }[] = [];
  private worn = new Map<SlotId, Choice>(); private t = 1; private from: THREE.Color[] = []; private to: THREE.Color[] = []; private turn = 0; /** goes up with every change */ version = 0;
  constructor(private design: any, private info: HomeInfo, private rooms: RoomLight[]) {
    for (const r of rooms) { this.from.push(r.bounce.value.clone()); this.to.push(new THREE.Color(1, 1, 1)); }
  }

  // ---- while the home is built
  /** The slot of a piece of the building. */
  part(p: PartInfo): SlotId | null {
    if (!p.mat.startsWith('lib_')) return null; const set = p.mat.slice(4), pal = this.design.palette, room = this.info.rooms[p.room]; if (!room || room.outdoor) return null;
    if (room.kind !== 'cab' && (p.cat === 'wall' || p.cat === 'ceiling')) return p.cat; return p.cat === 'floor' && !WET.test(room.kind) && (set === pal.floor.set || WOODY.test(set)) ? 'floor' : null;
  }
  /** The slot of a material of a piece of furniture, by the name it has in the model. */
  item(it: ItemInfo, name: string): SlotId | null {
    const [kind, at] = name.replace(/\.\d+$/, '').split('@'); if (/^van_/.test(it.m)) return kind === 'car_paint' ? 'paint' : null; if (!/^v_/.test(it.m) || /^v_(awning|camp|solar|rack|carrier|surf|ski|dish|deck|ladder)/.test(it.m)) return null;
    if (kind === 'lib_paint_satin' && at === 'a') return 'fronts'; if (kind === 'lib_plywood_birch') return 'wood'; if (/^v_(bed|bunk|sofa_bed)/.test(it.m) && kind === 'lib_cotton' && !at) return 'linen'; return at === 'c' && CLOTH.test(kind) ? 'accent' : null;
  }
  /** For the key of `lit`: gives this slot of this home its own copies. */
  key(slot: SlotId | null) { return slot ? `#${slot}@${this.id}` : ''; }
  add(slot: SlotId | null, m: THREE.Material, base: THREE.Material, set: string, tint?: string | null) {
    if (!slot || this.coats.has(m) || !(m instanceof THREE.MeshPhysicalMaterial || m instanceof THREE.MeshStandardMaterial)) return; const c = m as THREE.MeshPhysicalMaterial; m.userData.slot = slot;
    this.coats.set(m, { slot, m: c, base: base as THREE.MeshPhysicalMaterial, set: set.replace(/^lib_/, ''), tint: tint ?? undefined, text: set.startsWith('stencil'), from: c.color.clone(), to: c.color.clone(), sheenFrom: c.sheenColor?.clone() ?? new THREE.Color(), sheenTo: c.sheenColor?.clone() ?? new THREE.Color() });
    const o = this.worn.get(slot); if (o) { const q = this.coats.get(m)!, to = this.look(q, o); redress(c, to); c.color.copy(to.color); q.from.copy(to.color); q.to.copy(to.color); }
  }
  /** A surface that takes part in a room's light: its size in square metres. */
  surface(room: number, area: number, slot: SlotId | null, mat: string, tint?: string | null) { if (room < 0) return; const set = mat.replace(/^lib_/, ''); this.areas.push({ room, area, slot, set, tint: tint ?? undefined }); if (/^(floor|tile|wood)/.test(set) && slot === 'floor') this.areas.push({ room, area: area * 0.6, slot: null, set: 'things' }); /* furniture, roughly: it swallows light too */ }

  // ---- what there is to choose
  private of(slot: SlotId) { return [...this.coats.values()].filter(c => c.slot === slot && !c.text); }
  private offered?: Offer[]; /** the kind of wheels the van was designed with; null: it has none */ wheels: string | null = null; /** puts other wheels on; '' the designed ones */ onwheels: ((id: string) => Promise<void>) | null = null;
  /** What this home really has, without the choices that it is designed with already. */
  offers(): Offer[] {
    return this.offered ??= SLOTS.flatMap((s): Offer[] => { if (s.id === 'wheels') return this.wheels === null ? [] : [{ id: s.id, name: s.name, choices: s.choices.filter(c => c.id !== this.wheels), designed: [{ set: `wheel_${this.wheels}` }] }]; const own = this.of(s.id); if (!own.length) return []; const near = (c: Coat, o: Choice) => { const a = albedo(c.set, c.tint).convertLinearToSRGB(), b = albedo(o.set ?? c.set, o.tint).convertLinearToSRGB(); return (o.set ?? c.set) === c.set && Math.hypot(a.r - b.r, a.g - b.g, a.b - b.b) < 0.05; };
      const seen = new Map(own.map(c => [`${c.set}|${c.tint}`, { set: c.set, tint: c.tint }])); return [{ id: s.id, name: s.name, choices: s.choices.filter(o => !own.every(c => near(c, o))), designed: [...seen.values()] }]; });
  }
  /** The same without what this home does not have. */
  clean(t: string | null | undefined) { const m = parse(t); for (const [k, v] of m) if (!this.offers().find(o => o.id === k)?.choices.some(c => c.id === v)) m.delete(k); return format(m); }

  // ---- changing it
  private look(c: Coat, o: Choice | undefined) { if (!o || c.text) return c.base; if (c.slot !== 'paint') return libMaterial(o.set ?? c.set, o.tint); let m = this.lacquer.get(o.id); if (!m) { this.lacquer.set(o.id, m = c.base.clone()); m.color.set(o.tint!); } return m; }
  private lacquer = new Map<string, THREE.MeshPhysicalMaterial>();
  /** Have the pictures of a choice loaded, before somebody picks it. */
  fetch(slot: SlotId, choice: string) { const o = SLOTS.find(s => s.id === slot)?.choices.find(c => c.id === choice); if (o?.set) for (const c of this.of(slot)) this.look(c, o); }
  /** Wear these. Returns the cleaned text once everything is there; `snap`: without a fade. */
  async wear(text: string, snap: boolean): Promise<string> {
    const clean = this.clean(text), turn = ++this.turn; const now = new Map([...parse(clean)].map(([k, v]) => [k, SLOTS[ORDER.get(k)!].choices.find(c => c.id === v)!])); const shoes = now.get('wheels')?.id ?? '', other = shoes !== (this.worn.get('wheels')?.id ?? ''); if (other) await this.onwheels?.(shoes); if (turn !== this.turn) return clean; if (other) this.version++; const to = [...this.coats.values()].filter(c => now.get(c.slot) !== this.worn.get(c.slot)).map(c => ({ c, base: this.look(c, now.get(c.slot)) })); if (!to.length) { this.worn = now; return clean; }
    await libraryReady(); if (turn !== this.turn) return clean; for (const c of this.coats.values()) { c.from.copy(c.m.color); c.sheenFrom.copy(c.m.sheenColor ?? c.sheenFrom); } /* also those still on their way from the change before */ this.rooms.forEach((r, i) => this.from[i].copy(r.bounce.value));
    for (const { c, base } of to) { const other = redress(c.m, base); const o = now.get(c.slot); c.to.copy(base.color); if (c.text && o) c.to.set(lum(albedo(o.set ?? 'steel_painted', o.tint)) > 0.17 ? '#1c1e20' : '#e9e9e6'); c.sheenTo.copy(base.sheenColor ?? c.sheenTo); if (other) { c.from.copy(c.to); c.sheenFrom.copy(c.sheenTo); } }
    refreshMaterials(); this.worn = now; this.balance(); this.version++; this.t = 0; this.update(snap ? 1e3 : 0); return clean;
  }
  /** True while colours are still moving. */
  update(dt: number): boolean {
    if (this.t >= 1) return false; this.t = Math.min(1, this.t + dt / FADE); const k = this.t * this.t * (3 - 2 * this.t); for (const c of this.coats.values()) { c.m.color.lerpColors(c.from, c.to, k); if (c.m.sheen) c.m.sheenColor.lerpColors(c.sheenFrom, c.sheenTo, k); }
    this.rooms.forEach((r, i) => { r.bounce.value.lerpColors(this.from[i], this.to[i], k); r.probeLum.value = r.probeRaw.value * lum(r.bounce.value); }); return true;
  }
  /** Light goes round a room until it is swallowed: with a mean reflectance q there is 1 / (1 - q) of what comes in. The baked light has that for the design's colours; the room is scaled by the change of it, for red, green and blue. (In a plain box room traced both ways the light is then 6 to 13 % off instead of 18 to 63 %, and its red to blue 2 to 8 % instead of 10 to 27 %; one grey factor would leave the second as it is.) */
  private balance() {
    const before = new Map<RoomLight, [THREE.Color, THREE.Color, number]>(), c = new THREE.Color(); for (const a of this.areas) {
      const lead = this.rooms[a.room]?.peers[0]; if (!lead) continue; let s = before.get(lead); if (!s) before.set(lead, s = [new THREE.Color(0, 0, 0), new THREE.Color(0, 0, 0), 0]); const o = a.slot ? this.worn.get(a.slot) : undefined, was = a.set === 'glass' ? c.setScalar(0.06) : a.set === 'things' ? c.setScalar(0.3) : c.copy(albedo(a.set, a.tint)); s[0].add(was.clone().multiplyScalar(a.area));
      s[1].add((o ? albedo(o.set ?? a.set, o.tint) : was.clone()).multiplyScalar(a.area)); s[2] += a.area; }
    this.rooms.forEach((r, i) => { const s = before.get(r.peers[0]); this.to[i].setRGB(1, 1, 1); if (s && !r.outdoor) for (const k of ['r', 'g', 'b'] as const) this.to[i][k] = (1 - s[0][k] / s[2]) / (1 - s[1][k] / s[2]); });
  }
  /** The colour that a slot has been given, for the wireframe; null: as designed. */
  wash(slot: SlotId): THREE.Color | null { const o = this.worn.get(slot); return o ? albedo(o.set ?? this.of(slot)[0].set, o.tint).convertLinearToSRGB() : null; }
}
