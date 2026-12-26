// Two people and a dog who show how big things are: 5 ft 4 in, 6 ft 1 in and a black Labrador of 110 lb. They are never made to fit: who cannot stand upright inside sits down, and who finds no room stays outside.
// The models (assets-src/people) hold one node per pose. They are extras like the Christmas lights: no part of a design, not in its baked light, not in the way of the visitor, who walks through them.
import * as THREE from 'three';
import type { Home } from '../house/home';
import type { Ctx, ExtraLike, People, State, WorldLike, Conditions } from '../state';
import { forgetMaterials, lit, own, refreshMaterials, type Owner } from '../engine/lighting';
import { applyLibrary, libraryReady } from '../engine/library';
import { loadGLB } from '../engine-assets';
import { body } from '../van';
import { DOG, SHORT, TALL } from '../figures';
import { Places, Plan } from './xmas-route';

type Who = 'p_short' | 'p_tall' | 'p_lab'; type Pose = 'stand' | 'sit' | 'down';
export interface Figure { who: Who; pose: Pose; p: THREE.Vector3; yaw: number; inside: boolean }
interface Way { ready: Promise<unknown>; tour?: unknown }
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z), FILES: Who[] = ['p_short', 'p_tall', 'p_lab'];
const PATIENCE = (q => q.has('noui') && !q.has('stream'))(new URLSearchParams(location.search)) ? 30000 : 30;
/** Half the breadth and half the depth of each standing figure, and the dog's half length and half width, metres. */ const SIZE = { p_short: [0.24, 0.16], p_tall: [0.31, 0.18], stand: [0.55, 0.17], down: [0.53, 0.25] } as const;

/** Free of furniture all along a line of points? */
const free = (at: Places, x: number, z: number, yaw: number, half: number, r: number, y: number, h: number) => { let near = 9; for (const k of [-1, -0.5, 0, 0.5, 1]) near = Math.min(near, at.gap(x + Math.sin(yaw) * half * k, z + Math.cos(yaw) * half * k, y + 0.03, y + h) - r); return near; };
function path(w: Way | null): number[][] { const t = w?.tour as { duration: number; at(s: number, p: object): { x: number; y: number; z: number } } | undefined, out: number[][] = []; if (t) for (let s = 0; s < t.duration; s += 0.2) { const p = t.at(s, { x: 0, y: 0, z: 0, yaw: 0, pitch: 0, fov: 50, inside: 0 }); out.push([p.x, p.y, p.z]); } return out; }

/** Where each of them is. Outside they stand in front of the sliding door, where the van is easiest to compare with them. */
export function arrange(home: Home, where: People, way: number[][], ground: (x: number, z: number) => number): Figure[] {
  if (where === 'off' || !home.design.van) return []; const b = body(home.design.van.body), at = new Places(new Plan(home), home), out: Figure[] = [], taken: [number, number, number][] = [];
  const hero = home.design.hero?.eye ?? [5, 1.5, 5], clear = (x: number, z: number, r: number) => taken.every(q => Math.hypot(q[0] - x, q[1] - z) > q[2] + r), passed = (x: number, z: number, r: number) => way.some(w => w[1] > 0.4 && Math.hypot(w[0] - x, w[2] - z) < r + 0.42);
  const side = b.width / 2, [d0, d1] = b.door, to = hero[0] < -1 ? -1 : 1, edge = to > 0 ? d1 : d0; /* on the side of the door from which the van is first seen */
  /** The best place outside: close to the van, a step beside the sliding door. */
  const outside = (who: Who, dx: number, dz: number) => {
    const dog = who === 'p_lab', half = dog ? SIZE.stand[0] : 0, r = dog ? SIZE.stand[1] : SIZE[who][0], yaw0 = dog ? to * (-Math.PI / 2 + 0.35) : 0; let best: { x: number; z: number; c: number } | null = null;
    for (let x = -b.length / 2 - 0.4; x <= b.length / 2 + 0.6; x += 0.1) for (let z = side + r + 0.12; z < side + 3.2; z += 0.1) {
      if (x > d0 - 0.15 && x < d1 + 0.1 + r && z < side + 1.6 || !clear(x, z, dog ? 0.62 : r + 0.04) || passed(x, z, dog ? 0.5 : r) || free(at, x, z, yaw0, half, r, ground(x, z), dog ? 0.8 : 1.9) < 0.06) continue;
      const c = Math.abs(x - (edge + to * dx)) + Math.abs(z - side - dz) * 1.4; if (!best || c < best.c) best = { x, z, c };
    }
    if (!best) return; taken.push([best.x, best.z, dog ? 0.62 : r + 0.04]); const look = Math.atan2(hero[0] - best.x, hero[2] - best.z); out.push({ who, pose: 'stand', p: V(best.x, ground(best.x, best.z), best.z), yaw: dog ? yaw0 : look * 0.75, inside: false });
  };
  if (where === 'outside') { outside('p_tall', 1.0, 0.42); outside('p_short', 1.62, 0.42); outside('p_lab', 2.45, 0.6); return out; }
  // inside: the shorter one on the turned front seat, the taller one on their feet if the ceiling allows it, the dog on the floor
  const seats = home.info.items.filter(i => i.m === 'v_seat_cab').map(i => { const M = new THREE.Matrix4().fromArray(i.mat); return { M, z: i.mat[14], yaw: Math.atan2(i.mat[8], i.mat[10]) }; }).sort((p, q) => q.z - p.z);
  const sit = (who: Who, s: (typeof seats)[0] | undefined) => { if (s) out.push({ who, pose: 'sit', p: V(0, 0.505, -0.045).applyMatrix4(s.M), yaw: s.yaw, inside: true }); };
  at.things = at.things.filter(t => t.hi[0] - t.lo[0] < 2.4 && t.hi[2] - t.lo[2] < 2.4); /* not the van itself */ const [room] = b.plan, y = b.deck, spots = (test: (x: number, z: number) => number) => { let best: { x: number; z: number; c: number } | null = null; for (let x = room[0] + 0.2; x < room[2] - 0.1; x += 0.04) for (let z = -0.6; z <= 0.6; z += 0.04) { const c = test(x, z); if (c > 0 && (!best || c > best.c)) best = { x, z, c }; } return best as { x: number; z: number; c: number } | null; };
  sit('p_short', seats[0]);
  if (b.head > TALL + 0.012) { const s = spots((x, z) => { const g = Math.min(free(at, x, z, Math.PI / 2, 0.16, 0.16, y, 1.8), b.wall(1.7) - Math.abs(z) - 0.12); return g < 0.005 ? 0 : 1 + Math.min(g, 0.12) * 2 - Math.abs(x - (d0 - 0.35)) * 0.5; }); if (s) { const left = at.gap(s.x, s.z - 0.35, y + 0.6, y + 1), right = at.gap(s.x, s.z + 0.35, y + 0.6, y + 1); out.push({ who: 'p_tall', pose: 'stand', p: V(s.x, y, s.z), yaw: left < right ? Math.PI : 0, inside: true }); taken.push([s.x, s.z, 0.26]); } else sit('p_tall', seats[1]); } else sit('p_tall', seats[1]);
  for (const pose of ['down', 'stand'] as const) { const [half, r] = SIZE[pose], h = pose === 'down' ? 0.5 : 0.78, s = spots((x, z) => { if (x + half > room[2] + 0.1 || x - half < room[0] || ![-0.4, 0, 0.4].every(k => clear(x + k, z, r - 0.03))) return 0; const g = free(at, x, z, Math.PI / 2, half - r * 0.7, r - 0.04, y, h); return g < 0 ? 0 : 1 + Math.min(g, 0.1) + (x - room[0]) * 0.05; }); if (s) { out.push({ who: 'p_lab', pose, p: V(s.x, y, s.z), yaw: Math.PI / 2, inside: true }); break; } }
  if (!out.some(f => f.who === 'p_lab')) outside('p_lab', 0.3, 0.7); return out;
}

export class Scale implements ExtraLike {
  group = new THREE.Group(); figures: Figure[] = []; /** others stand here than when the wireframe last looked */ changed = false; private home: Home | null = null; private world: WorldLike | null = null; private mats: Owner = new Set(); private turn = 0; private made: People = 'off'; private tmp = new THREE.Vector3();
  constructor(private ctx: Ctx, private way: Way | null) { this.group.name = 'people'; }
  setHome(home: Home | null, world: WorldLike | null) { this.world = world; this.home = home; this.clear(); }
  private clear() { this.turn++; if (this.group.children.length) { this.changed = true; if (this.home) this.home.shadowVersion++; } this.group.clear(); this.figures = []; this.made = 'off'; forgetMaterials(this.mats); this.mats = new Set(); }
  async show(state: State, snap: boolean) {
    const want = state.people, h = this.home; if (want === this.made) return; this.clear(); this.made = want; const turn = this.turn; if (want === 'off' || !h) return;
    const have = JSON.parse(h.source.models), files = await Promise.all(FILES.map(async n => have[n] ? (await loadGLB(`models/${n}.glb`)).scene : null)); await libraryReady(); if (turn !== this.turn) return;
    const put = async () => {
      this.figures = arrange(h, want, path(this.way), (x, z) => this.world?.heightAt(x, z) ?? 0); own(this.mats); const add = new THREE.Group();
      for (const f of this.figures) { const src = files[FILES.indexOf(f.who)]?.getObjectByName(f.pose); if (!src) continue; const o = new THREE.Group(); /* the packed node has a place and a size of its own */ o.add(src.clone(true)); o.position.copy(f.p); o.rotation.set(0, f.yaw, 0); o.userData.figure = f; applyLibrary(o, {}); const room = f.inside ? h.rooms[h.roomAt(f.p.clone().setY(f.p.y + 0.4))] : undefined;
        o.traverse(n => { if (!(n instanceof THREE.Mesh)) return; n.castShadow = n.receiveShadow = true; const m = n.material as THREE.MeshStandardMaterial; if (m.alphaTest > 0) m.alphaTest = 0.4; n.material = lit(m, room ? 2 : 3, room, { key: 'people' } as never); }); add.add(o); }
      own(null); refreshMaterials(); if (!snap) { add.updateMatrixWorld(true); await this.ctx.renderer.compileAsync(add, this.ctx.camera, this.ctx.scene); if (turn !== this.turn) return; } this.group.add(add); this.changed = true; h.shadowVersion++;
    };
    const planned = !this.way || await Promise.race([this.way.ready.then(() => true), new Promise<boolean>(f => setTimeout(() => f(false), PATIENCE))]); if (turn !== this.turn) return; if (planned) await put(); else void this.way!.ready.then(() => { if (turn === this.turn) void put(); });
  }
  /** Nobody looks through the inside of a head: who stands nearer than an arm's length to the lens is not drawn. */
  update(_dt: number, _c: Conditions) { const e = this.ctx.camera.position; for (const o of this.group.children[0]?.children ?? []) { const f = o.userData.figure as Figure; this.tmp.copy(f.p); if (f.who === 'p_lab') this.tmp.addScaledVector(V(Math.sin(f.yaw), 0, Math.cos(f.yaw)), Math.max(-0.4, Math.min(0.4, (e.x - f.p.x) * Math.sin(f.yaw) + (e.z - f.p.z) * Math.cos(f.yaw)))); const up = e.y - f.p.y, top = f.who === 'p_lab' ? DOG.head : f.pose === 'sit' ? 1 : f.who === 'p_tall' ? TALL : SHORT; o.visible = up > top + 0.3 || Math.hypot(this.tmp.x - e.x, this.tmp.z - e.z) > 0.45; } }
}
