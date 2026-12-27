// What a visitor can move by hand: the van's doors, seats that turn, beds that fold into sofas, tables that fold away; and where one can sit or lie down.
// A model that moves has nodes called `hinge_...`, each with its origin at its pivot (assets-src). SPECS says for every state of a piece how far each node is from the way it was built;
// the doors of a van say it themselves (`doors` in the model's data, van.py). Distances in metres and angles in degrees, in the space of the model.
import * as THREE from 'three';
import type { ItemInfo } from './types';

type V3 = [number, number, number];
/** Moved by p, then turned round the pivot by r (x, y, z). `p2`: a place it goes through halfway. */
export interface Shift { p?: V3; r?: V3; via?: V3; /** size, 1 as built; 0: put away */ s?: V3 }
export interface MoveState { id: string; /** what one does to get there */ act: string; /** nodes that are not as they were built. '*': the whole piece, round `pivot`. */ at: Record<string, Shift> }
/** Eyes at `eye`, looking along yaw (0: the model's front, +Z) and pitch, in degrees. */
export interface Seat { act: 'Sit here' | 'Lie down'; name: string; eye: V3; yaw?: number; pitch?: number; /** only in this state of the piece */ when?: string; /** gets the piece into this state first */ make?: string; /** the same, but only when chosen from the list */ prefer?: string }
export interface Spec { name: string; states: MoveState[]; seats: Seat[]; /** nodes one points at; all of it otherwise */ on?: string[]; /** a second thing in the same model */ also?: Spec; /** a click into this box (min, max in the model's metres) means it as well, when nothing else that moves is there */ zone?: [V3, V3]; /** falls by itself in one state, repeating every `step` metres */ runs?: { node: string; state: string; step: number; speed: number }; pivot?: V3; /** seconds */ time?: number; door?: boolean }

const still = (id: string, act: string): MoveState => ({ id, act, at: {} }), only = (name: string, seats: Seat[]): Spec => ({ name, states: [still('as', '')], seats });
const sit = (name: string, eye: V3, more: Partial<Seat> = {}): Seat => ({ act: 'Sit here', name, eye, pitch: -5, ...more }), lie = (name: string, eye: V3, yaw: number, more: Partial<Seat> = {}): Seat => ({ act: 'Lie down', name, eye, yaw, pitch: 3, ...more });
/** By the name of the model; a function gets the piece, for things that depend on how it stands in the van. */
export const SPECS: Record<string, Spec | ((it: ItemInfo) => Spec)> = {
  v_seat_cab: it => {
    const driver = it.mat[14] < 0, faces = Math.atan2(it.mat[8], it.mat[10]) * 180 / Math.PI; /* 90: to the road */ const turn = ((90 - faces) % 360 + 540) % 360 - 180, way = driver ? (turn > 0 ? turn : turn + 360) : (turn < 0 ? turn : turn - 360); const t = Math.abs(way) > 200 ? way - Math.sign(way) * 360 : way;
    return { name: driver ? 'Driver’s seat' : 'Passenger’s seat', pivot: [0, 0, -0.02], time: 1.6, states: [still('room', 'Turn to the room'), { id: 'road', act: 'Turn to the road', at: { '*': { r: [0, t, 0] } } }], seats: [{ act: 'Sit here', name: driver ? 'Driver’s seat' : 'Passenger’s seat', eye: [0, 1.17, 0.02], pitch: -4, prefer: 'road' }] };
  },
  // the front slides out with every second slat, the seats go with it, the doubled back opens like a book and fills the rest
  v_couch_bed_190: { name: 'Couch', time: 1.8, states: [still('sofa', 'Fold it up into a couch'), { id: 'bed', act: 'Pull it out into a bed', at: { hinge_front: { p: [0, 0, 0.55] }, hinge_seat: { p: [0, 0, 0.55] }, hinge_back0: { p: [0, -0.2268, 0.0717], r: [95, 0, 0] }, hinge_back1: { p: [0, -0.2371, 0.2542], r: [-85, 0, 0], via: [0, 0.1, 0.5] } } }],
    seats: [sit('Couch', [0.45, 1.2, 0.42], { when: 'sofa', make: 'sofa' }), lie('Couch, as a bed', [-0.72, 0.74, 0.64], 90, { when: 'bed', make: 'bed' })] },
  v_sofa_bed_120: { name: 'Sofa', time: 1.7, states: [{ id: 'sofa', act: 'Push it together into a sofa', at: { hinge_front: { p: [-0.309, 0, 0] } } }, { id: 'bed', act: 'Pull it out into a bed', at: { hinge_back: { p: [0.358, -0.209, 0], r: [0, 0, 84], via: [0.25, 0.15, 0] } } }],
    seats: [sit('Sofa', [-0.06, 1.14, 0.4], { yaw: 90, when: 'sofa', make: 'sofa' }), lie('Sofa, as a bed', [0.05, 0.68, -0.56], 0, { when: 'bed', make: 'bed' })] },
  // the double leaf swings up on its hinge, the seats go forward and the three layers of the back lie down behind them
  v_platform_187: { name: 'Bed platform', time: 2, states: [still('sofa', 'Fold it down into a sofa'), { id: 'bed', act: 'Fold it up into a bed', at: { hinge_leaf_a: { p: [0, -0.02, 0], r: [-90, 0, 0] }, hinge_leaf_b: { p: [0, 0.42, 0.40], r: [90, 0, 0], via: [0, 0, 0.44] }, hinge_legs: { p: [0, 0, 1.11] }, hinge_seat: { p: [0, 0, 0.835], via: [0, 0.02, 0.5] },
    hinge_back0: { p: [0, -0.1355, 0.142], r: [-90, 0, 0] }, hinge_back1: { p: [0, -0.1355, 0.424], r: [-90, 0, 0], via: [0, 0.1, 0.4] }, hinge_back2: { p: [0, -0.1355, 0.706], r: [-90, 0, 0], via: [0, 0.2, 0.6] }, hinge_pillows: { p: [0, -0.1, -0.11], r: [-62, 0, 0], via: [0, 0.35, 0] } } }],
    seats: [sit('Sofa', [0.42, 1.2, 0.62], { when: 'sofa', make: 'sofa' }), lie('Bed', [-0.4, 0.78, 0.3], 0, { when: 'bed', make: 'bed' })] },
  // the tambour goes together at the right, the handle bar goes with it
  v_bath_80: { name: 'Bathroom door', on: ['hinge_tambour', 'hinge_bar'], time: 1, zone: [[-0.4, 0, 0.3], [0.4, 1.9, 0.7]], states: [{ id: 'wide', act: 'Open the door', at: { hinge_tambour: { s: [0.12, 1, 1] }, hinge_bar: { p: [0.53, 0, 0] } } }, still('shut', 'Close the door')], seats: [] },
  v_shower_rain: { name: 'Shower curtain', zone: [[-0.37, -1.95, -0.34], [0.37, 0, 0.34]], on: ['hinge_drawn', 'hinge_gathered'], time: 1.6, states: [{ id: 'open', act: 'Push the curtain aside', at: { hinge_drawn: { s: [0, 1, 0] } } }, { id: 'drawn', act: 'Draw the curtain', at: { hinge_gathered: { s: [0, 1, 0] } } }], seats: [],
    also: { name: 'Shower', time: 0.7, states: [{ id: 'off', act: 'Turn the water off', at: { hinge_water: { s: [1, 0, 1] } } }, { id: 'on', act: 'Turn the water on', at: { hinge_taps: { p: [0, 0.0001, 0] } } }], seats: [], runs: { node: 'hinge_water', state: 'on', step: 0.24, speed: 3.1 } } },
  v_desk_110: { name: 'Folding desk', states: [still('up', 'Fold the desk up'), { id: 'down', act: 'Clear the desk and fold it down', at: { hinge_top: { r: [90, 0, 0] }, hinge_strut: { r: [-46, 0, 0] }, hinge_things: { s: [0, 0, 0] } } }], seats: [] },
  v_table_lagun: { name: 'Folding table', states: [still('up', 'Fold the table up'), { id: 'down', act: 'Fold the table down', at: { hinge_top: { p: [0, -0.03, 0.062], r: [90, 0, 0] }, hinge_arm: { r: [0, 45, 0] } } }], seats: [] },
  v_table_lagun_38: { name: 'Folding table', states: [still('up', 'Fold the table up'), { id: 'down', act: 'Fold the table down', at: { hinge_top: { p: [0, -0.03, 0.062], r: [90, 0, 0] }, hinge_arm: { r: [0, 45, 0] } } }], seats: [] },
  v_table_post: { name: 'Table on a post', states: [still('up', 'Put the table up'), { id: 'away', act: 'Put the table away', at: { '*': { s: [1, 0, 1] } } }], seats: [] },
  v_wardrobe_60: { name: 'Wardrobe', states: [still('shut', 'Close the door'), { id: 'wide', act: 'Open the door', at: { hinge_door: { r: [0, 100, 0] } } }], seats: [] },
  v_toilet_box: { name: 'Toilet', states: [still('up', 'Lift the lid'), { id: 'down', act: 'Close the lid', at: { hinge_lid: { p: [0, 0.016, 0], r: [86, 0, 0] } } }], seats: [] },
  v_beanbag: only('Bean bag', [sit('Bean bag', [0, 0.98, -0.06], { pitch: 2 })]),
  v_bench_belt: only('Bench with belts', [sit('Bench, left', [0.208, 1.2, 0.02]), sit('Bench, right', [-0.208, 1.2, 0.02])]),
  v_bench_side_180: only('Side bench', [sit('Side bench', [0, 1.17, 0.34]), lie('Side bench', [-0.72, 0.66, 0.3], 90)]),
  v_camp_set: only('Camp chairs', [sit('Camp chair, left', [-0.47, 1.12, -0.2], { yaw: 8 }), sit('Camp chair, right', [0.47, 1.12, -0.2], { yaw: -8 })]),
  v_bed_cross_135: only('Bed', [lie('Bed', [-0.33, 1.24, -0.56], 0)]), v_bed_cross_135_low: only('Bed', [lie('Bed', [-0.33, 0.88, -0.56], 0)]),
  v_bed_side_70: only('Bed', [lie('Bed', [-0.66, 0.88, 0.35], 90)]), v_bed_side_64: only('Bed', [lie('Bed', [-0.66, 0.88, 0.32], 90)]), v_bunks_70: only('Bunks', [lie('Lower bunk', [-0.6, 0.72, 0.36], 90), lie('Upper bunk', [-0.6, 1.55, 0.37], 90)]),
  hammock: only('Hammock', [lie('Hammock', [-0.62, 0.86, 0], 90)]),
};
/** The doors of a van from its model's data. */
const DOORS: Record<string, [name: string, open: string, close: string]> = { hinge_slider: ['Sliding door', 'Open the door', 'Close the door'], hinge_door_l: ['Driver’s door', 'Open the door', 'Close the door'], hinge_door_r: ['Passenger’s door', 'Open the door', 'Close the door'], hinge_rear_l: ['Rear doors', 'Open the doors', 'Close the doors'] };
const D = Math.PI / 180, ease = (t: number) => t * t * (3 - 2 * t);

/** One thing that moves or that one can sit on. */
export class Movable {
  state = 0; /** 0 to 1 on the way from `from` */ private t = 1; private from = new Map<string, { p: THREE.Vector3; q: THREE.Quaternion; s: THREE.Vector3 }>(); private rest = new Map<string, { p: THREE.Vector3; q: THREE.Quaternion; s: THREE.Vector3 }>(); private nodes = new Map<string, THREE.Object3D>(); /** goes up as it moves: 0 closed, 1 open, for what follows it */ onmove: ((share: number) => void) | null = null; onrest: (() => void) | null = null;
  constructor(readonly id: string, readonly spec: Spec, readonly item: ItemInfo, /** the space the poses are in */ readonly root: THREE.Object3D, /** what one points at */ readonly parts: THREE.Object3D[], readonly first = 0) {
    this.state = first; const names = new Set(spec.states.flatMap(s => Object.keys(s.at))); for (const n of names) { const o = n === '*' ? root : root.getObjectByName(n); if (!o) continue; if (n === '*') o.userData.turns = true; this.nodes.set(n, o); this.rest.set(n, { p: o.position.clone(), q: o.quaternion.clone(), s: o.scale.clone() }); o.matrixAutoUpdate = o.matrixWorldAutoUpdate = true; o.traverse(q => { q.matrixWorldAutoUpdate = true; }); }
    this.pose(1);
  }
  /** The wireframe draws with the same matrices and has no pass of its own that renews them. */
  private set(o: THREE.Object3D) { o.updateMatrix(); if (o.parent) o.updateMatrixWorld(true); }
  get moving() { return this.t < 1; }
  private want(n: string, s: MoveState) {
    const r = this.rest.get(n)!, a = s.at[n], p = r.p.clone(), q = r.q.clone(), z = r.s.clone(); if (!a) return { p, q, s: z }; if (a.s) z.set(...a.s.map((v, i) => Math.max(v, 1e-4) * r.s.getComponent(i)) as V3); const turn = new THREE.Quaternion().setFromEuler(new THREE.Euler(...(a.r ?? [0, 0, 0]).map(v => v * D) as V3)); if (n === '*') { const c = new THREE.Vector3(...(this.spec.pivot ?? [0, 0, 0])); p.add(c).sub(c.clone().applyQuaternion(turn)); } if (a.p) p.add(new THREE.Vector3(...a.p)); return { p, q: turn.multiply(q), s: z };
  }
  /** Turns of more than half a circle and paths with a corner are done by share, not between two ends. */
  private pose(k: number) {
    const s = this.spec.states[this.state]; for (const [n, o] of this.nodes) {
      const to = this.want(n, s), f = this.from.get(n); if (!f || k >= 1) { o.position.copy(to.p); o.quaternion.copy(to.q); o.scale.copy(to.s); o.visible = Math.min(to.s.x, to.s.y) > 2e-4; o.userData.hid = !o.visible; this.set(o); continue; }
      if (n === '*' && this.turn !== null) { const a = this.turn[0] + (this.turn[1] - this.turn[0]) * k, r = this.rest.get(n)!, c = new THREE.Vector3(...(this.spec.pivot ?? [0, 0, 0])), q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), a * D); o.position.copy(r.p).add(c).sub(c.clone().applyQuaternion(q)); o.quaternion.copy(q).multiply(r.q); this.set(o); continue; }
      const via = s.at[n]?.via ?? this.spec.states[this.before].at[n]?.via; if (via) { const v = this.rest.get(n)!.p.clone().add(new THREE.Vector3(...via)), u = 1 - k; o.position.copy(f.p).multiplyScalar(u * u).addScaledVector(v, 2 * u * k).addScaledVector(to.p, k * k); } else o.position.lerpVectors(f.p, to.p, k); o.quaternion.slerpQuaternions(f.q, to.q, k); o.scale.lerpVectors(f.s, to.s, k); o.visible = true; this.set(o);
    }
  }
  private turn: [number, number] | null = null; private angle = 0; private before = 0;
  go(state: number, snap = false) {
    if (state === this.state && !this.moving) return; for (const [n, o] of this.nodes) this.from.set(n, { p: o.position.clone(), q: o.quaternion.clone(), s: o.scale.clone() }); const a = this.spec.states[state].at['*']?.r?.[1] ?? 0; this.turn = this.nodes.has('*') ? [this.angle, a] : null; this.before = this.state; this.state = state; this.t = snap ? 1 : 0; if (snap) { this.angle = a; this.pose(1); this.onmove?.(this.share); this.onrest?.(); }
  }
  /** Goes along with another door: this far open. */
  follow(v: number) { for (const [n, o] of this.nodes) { const a = this.want(n, this.spec.states[0]), b = this.want(n, this.spec.states[1]); o.position.lerpVectors(a.p, b.p, v); o.quaternion.slerpQuaternions(a.q, b.q, v); this.set(o); } }
  /** For doors: how far open. */
  get share() { const k = ease(this.t); return this.spec.states[this.state].id === 'open' ? (this.before === this.state ? 1 : k) : this.before === this.state ? 0 : 1 - k; }
  private fell = 0;
  update(dt: number) {
    const f = this.spec.runs, o = f && f.state === this.spec.states[this.state].id ? this.nodes.get(f.node) : undefined; if (f && o && this.t >= 1) { this.fell = (this.fell + dt * f.speed) % f.step; o.position.y = this.rest.get(f.node)!.p.y - this.fell; this.set(o); return true; }
    if (this.t >= 1) return false; this.t = Math.min(1, this.t + dt / (this.spec.time ?? 1.1)); const k = ease(this.t); if (this.turn) this.angle = this.turn[0] + (this.turn[1] - this.turn[0]) * (this.t >= 1 ? 1 : k); this.pose(this.t >= 1 ? 1 : k); this.onmove?.(this.share); if (this.t >= 1) { this.before = this.state; this.onrest?.(); } return true; }
  /** The seats one can take now. */
  seats() { const s = this.spec.states[this.state].id; return this.spec.seats.filter(q => !q.when || q.when === s || q.make); }
  /** Where the eyes are and where they look, in the world. */
  view(s: Seat) { this.root.updateWorldMatrix(true, false); const m = this.root.matrixWorld, e = new THREE.Vector3(...s.eye).applyMatrix4(m), y = (s.yaw ?? 0) * D, d = new THREE.Vector3(Math.sin(y), 0, Math.cos(y)).transformDirection(m); return { x: e.x, y: e.y, z: e.z, yaw: Math.atan2(-d.x, -d.z), pitch: (s.pitch ?? 0) * D }; }
}
/** Does this piece move or carry somebody? Asked before its meshes are joined with others. */
export const movable = (it: ItemInfo, meta: any) => !!meta.doors || it.m in SPECS;
/** Is this node, or one above it, a part that moves? */
export function loose(o: THREE.Object3D, it: ItemInfo, meta: any) {
  const s = SPECS[it.m], spec = typeof s === 'function' ? s(it) : s, names = new Set([...Object.keys(meta.doors ?? {}), ...([spec, spec?.also].flatMap(p => p?.states.flatMap(q => Object.keys(q.at)) ?? []))]); if (names.has('*')) return true; for (let q: THREE.Object3D | null = o; q; q = q.parent) if (names.has(q.name)) return true; return false;
}
export function movables(it: ItemInfo, index: number, root: THREE.Object3D, meta: any): Movable[] {
  if (meta.doors) return Object.entries(DOORS).flatMap(([n, [name, open, close]]) => {
    const d = meta.doors[n]; if (!d) return []; const pair = n === 'hinge_rear_l' ? [n, 'hinge_rear_r'] : [n], at = (o: boolean) => Object.fromEntries(pair.map(k => { const q = meta.doors[k]; return [k, q.kind === 'slide' ? { p: o ? [0, 0, 0] : q.move, via: [0, 0, q.move[2]] } : { r: [0, o ? q.deg : 0, 0] }]; })) as Record<string, Shift>;
    const spec: Spec = { name, door: true, time: d.kind === 'slide' ? 1.5 : 1.2, states: [{ id: 'closed', act: close, at: at(false) }, { id: 'open', act: open, at: at(true) }], seats: [] }; const parts = pair.map(k => root.getObjectByName(k)).filter(Boolean) as THREE.Object3D[]; return parts.length ? [new Movable(`${index}:${n}`, spec, it, root, parts, d.rest ? 1 : 0)] : [];
  });
  const s = SPECS[it.m]; if (!s) return []; const out: Movable[] = []; for (let q: Spec | undefined = typeof s === 'function' ? s(it) : s, i = 0; q; q = q.also, i++) { const on = q.on?.map(n => root.getObjectByName(n)).filter(Boolean) as THREE.Object3D[] | undefined; out.push(new Movable(`${index}:${it.m}${i ? `:${i}` : ''}`, q, it, root, on ?? [root])); } return out;
}
