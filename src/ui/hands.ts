// What one does by hand in a van: a click on a door opens or closes it, a click on a seat, a bed or a table shows what can be done with it; and a list of all of it for the keyboard and for phones.
// What moves, and how, is in house/moves.ts; sitting and lying is the camera's part (camera/director.ts).
import * as THREE from 'three';
import type { App } from '../app';
import type { Movable, Seat } from '../house/moves';
import { h } from './dom';

const SKIP = /^(batch|shadow|veil|glow|flames|smoke|sparks|embers)/;
interface Deed { label: string; run: () => void }
export class Hands {
  /** the bubble by the thing one clicked, and the bar while one sits */ el = h('div', { class: 'bubble', role: 'menu', hidden: true }); bar = h('section', { class: 'seatbar', 'aria-label': 'Where you sit', hidden: true }); list = h('div', { class: 'things' }); /** what a click here would do */ tip = h('div', { class: 'tip', role: 'status', hidden: true });
  private at: Movable | null = null; private seat: { of: Movable; seat: Seat } | null = null; private ray = new THREE.Raycaster(); private hovered = 0;
  constructor(private app: App) {
    const c = app.director.controls; c.onPick = (x, y) => this.pick(x, y); app.director.onseat = sat => { if (!sat) this.seat = null; this.sync(); }; this.ray.layers.enableAll(); this.ray.near = 0.05; this.ray.far = 30;
    app.canvas.addEventListener('pointerdown', () => { this.close(); this.say(null, 0, 0); }); app.canvas.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse' || e.buttons || c.onTap) return; clearTimeout(this.hovered); this.hovered = window.setTimeout(() => { const t = this.under(e.offsetX, e.offsetY); app.canvas.style.cursor = t ? 'pointer' : ''; this.say(t, e.offsetX, e.offsetY); }, 60); if (!this.tip.hidden) { this.tip.style.left = `${e.offsetX + 16}px`; this.tip.style.top = `${e.offsetY + 18}px`; } });
    app.canvas.addEventListener('pointerleave', () => { clearTimeout(this.hovered); this.say(null, 0, 0); });
  }
  private hint(t: Movable) { const d = this.deeds(t); return d.length === 1 ? `${t.spec.name}: ${d[0].label.toLowerCase()}` : t.spec.name; }
  private say(t: Movable | null, x: number, y: number) { this.tip.hidden = !t || !this.el.hidden; if (!t) return; this.tip.textContent = this.hint(t); this.tip.style.left = `${Math.min(x + 16, innerWidth - 190)}px`; this.tip.style.top = `${y + 18}px`; }
  /** The R key: what is straight ahead. */
  use() { const e = this.app.canvas; this.pick(e.clientWidth / 2, e.clientHeight / 2); }
  private things() { return this.app.home?.things ?? []; }
  /** The thing at a point of the canvas, if nothing stands before it. A near miss counts for small things such as a tap or a curtain that is pushed aside, and so does a click into the space that a curtain or a door closes. */
  private under(x: number, y: number, coarse = false): Movable | null {
    const home = this.app.home, all = this.things(); if (!home || !all.length || this.app.state.wire) return null; const cam = this.app.camera, e = this.app.canvas, W = e.clientWidth, H = e.clientHeight; cam.updateMatrixWorld(); const aim = (px: number, py: number) => this.ray.setFromCamera(new THREE.Vector2(px / W * 2 - 1, 1 - py / H * 2), cam);
    const of = new Map<THREE.Object3D, Movable>(); for (const t of all) for (const p of t.parts) if (!of.has(p)) of.set(p, t); const rear = all.find(t => t.id.endsWith('hinge_rear_l')); home.movers.forEach((m, i) => { if (rear && home.info.movers[i].kind === 'leaf') of.set(m.node, rear); });
    const list: THREE.Object3D[] = [], seen = (o: THREE.Object3D) => { if (!o.visible) return; if ((o as THREE.Mesh).isMesh && !SKIP.test(o.name) && o.userData.cat !== 'veil') list.push(o); o.children.forEach(seen); }; seen(home.group); let far = Infinity;
    const cast = (px: number, py: number) => { aim(px, py); far = Infinity; for (const f of this.ray.intersectObjects(list, false)) { let t: Movable | undefined; for (let o: THREE.Object3D | null = f.object; o && !t; o = o.parent) t = of.get(o); if (t) return t; const m = (f.object as THREE.Mesh).material as THREE.Material | THREE.Material[]; if (/^glass/.test((Array.isArray(m) ? m[f.face?.materialIndex ?? 0] : m)?.name ?? '')) continue; far = f.distance; return null; } return null; };
    const hit = cast(x, y); if (hit) return hit; const reach = far, R = coarse ? 34 : 22, v = new THREE.Vector3(), box = new THREE.Box3();
    const small = all.filter(t => { let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const p of t.parts) { if (!p.visible) continue; box.setFromObject(p); if (box.isEmpty()) continue; for (let i = 0; i < 8; i++) { v.set(i & 1 ? box.max.x : box.min.x, i & 2 ? box.max.y : box.min.y, i & 4 ? box.max.z : box.min.z).project(cam); if (v.z > 1) return false; const a = (v.x + 1) / 2 * W, b = (1 - v.y) / 2 * H; x0 = Math.min(x0, a); x1 = Math.max(x1, a); y0 = Math.min(y0, b); y1 = Math.max(y1, b); } } return Math.min(x1 - x0, y1 - y0) < 90 && x > x0 - R && x < x1 + R && y > y0 - R && y < y1 + R; });
    if (small.length) for (const r of [R / 2, R]) for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, t = cast(x + r * Math.cos(a), y + r * Math.sin(a)); if (t && small.includes(t)) return t; }
    aim(x, y); let best: Movable | null = null, near = Math.min(reach, 4); for (const t of all) { const z = t.spec.zone; if (!z) continue; t.root.updateWorldMatrix(true, false); const q = this.ray.ray.clone().applyMatrix4(t.root.matrixWorld.clone().invert()); box.min.set(...z[0]); box.max.set(...z[1]); if (box.containsPoint(q.origin)) continue; const p = q.intersectBox(box, v); if (!p) continue; const d = p.distanceTo(q.origin); if (d < near) { near = d; best = t; } } return best;
  }
  /** Everything one can do with it now. */
  private deeds(t: Movable, sitting = false): Deed[] {
    const s = t.spec, out: Deed[] = s.states.flatMap((q, i) => i === t.state ? [] : [{ label: q.act, run: () => this.move(t, i) }]); if (!sitting) for (const q of t.seats()) out.push({ label: s.seats.filter(k => k.act === q.act).length > 1 ? `${q.act}: ${q.name.toLowerCase()}` : q.act, run: () => this.sit(t, q) }); return out;
  }
  private move(t: Movable, i: number) { const s = this.seat; if (s?.of === t && s.seat.when && t.spec.states[i].id !== s.seat.when) this.app.director.getUp(); t.go(i); this.close(); this.sync(); }
  /** `list`: chosen from the list, where a seat in the cab means the view of the road. */
  sit(t: Movable, q: Seat, list = false) { const make = q.make ?? (list ? q.prefer : undefined), i = make ? t.spec.states.findIndex(s => s.id === make) : -1; if (i >= 0 && i !== t.state) t.go(i, list); this.close(); const go = () => { this.seat = { of: t, seat: q }; this.app.director.sit(() => t.view(q), q.act === 'Lie down'); this.sync(); }; if (this.app.state.mode === 'gallery') return; go(); }
  private pick(x: number, y: number) {
    const t = this.under(x, y, matchMedia('(pointer: coarse)').matches); if (!t) return; this.say(null, 0, 0); const d = this.deeds(t); if (d.length === 1) { d[0].run(); return; } if (!d.length) return; this.at = t; this.el.replaceChildren(h('b', null, t.spec.name), ...d.map(q => h('button', { type: 'button', class: 'text', role: 'menuitem', onclick: q.run }, q.label))); this.el.hidden = false;
    const W = innerWidth, H = innerHeight, r = this.el.getBoundingClientRect(); this.el.style.left = `${Math.max(8, Math.min(W - r.width - 8, x - r.width / 2))}px`; this.el.style.top = `${y + r.height + 24 > H - 70 ? Math.max(60, y - r.height - 18) : y + 18}px`;
  }
  close() { this.at = null; this.el.hidden = true; }
  /** Esc: first the bubble, then the seat. True when there was something. */
  back() { if (this.at) { this.close(); return true; } if (this.app.director.seated) { this.app.director.getUp(); return true; } return false; }
  sync() {
    const s = this.seat; this.bar.hidden = !s; if (s) this.bar.replaceChildren(h('b', null, s.seat.name), ...this.deeds(s.of, true).filter(d => !s.of.spec.door).map(d => h('button', { type: 'button', class: 'text', onclick: d.run }, d.label)), h('button', { type: 'button', class: 'text', onclick: () => this.app.director.getUp() }, 'Get up')); this.fill();
  }
  /** The list: first the places to see the van from, then what opens, folds and turns. */
  fill() {
    const all = this.things(), count = new Map<string, number>(), named = (n: string, many: number) => { const k = (count.get(n) ?? 0) + 1; count.set(n, k); return many > 1 ? `${n} ${k}` : n; };
    const seats = all.flatMap(t => t.spec.seats.map(q => ({ t, q }))), moves = all.filter(t => t.spec.states.length > 1); const same = (n: string) => seats.filter(s => s.q.name === n).length;
    const row = (name: string, now: string, label: string, run: () => void) => h('li', null, h('span', null, name, now && h('small', null, now)), h('button', { type: 'button', class: 'text', onclick: run }, label));
    this.list.replaceChildren(...(seats.length ? [h('h3', null, 'Sit or lie down'), h('ul', null, seats.map(({ t, q }) => { const n = named(q.name, same(q.name)); return row(n, this.seat?.of === t && this.seat.seat === q ? 'You are here' : '', q.act === 'Lie down' ? 'Lie down' : 'Sit', () => this.sit(t, q, true)); }))] : []),
      ...(moves.length ? [h('h3', null, 'Open, fold and turn'), h('ul', null, moves.map(t => { const i = (t.state + 1) % t.spec.states.length; return row(t.spec.name, '', t.spec.states[i].act, () => this.move(t, i)); }))] : []), h('p', { class: 'note' }, 'In the van itself, click a door, a seat, a bed or a table, or press R for what is straight ahead. A key to walk, or Esc, gets you up again.'));
  }
}
