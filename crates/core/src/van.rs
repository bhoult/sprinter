//! The van. Its body is a row of vans/bodies.json (the maker's numbers), its skin a model made in Blender (assets-src/van/van.py). This file makes what lies between them:
//! the finished inside with its leaning walls, the openings, the wheel arches, and a coarse hull that light and walkers meet.
//! The nose points to +X, the sliding door faces +Z, the origin is on the ground at mid-length. Two "containers" stand for the van: `V`, the living space from the rear doors to the back of the seats, and `C`, the cab.
use crate::{house::*, mesh::*, spec::*};
use glam::{Mat4, Vec2, Vec3, Vec4};
use serde::{Deserialize, Serialize};
use std::{collections::HashMap, sync::OnceLock};

/// What a design says about its van.
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Van {
    pub body: String, // a row of vans/bodies.json
    pub paint: String,
    #[serde(default)] pub windows: Vec<VanWindow>, // cut into the living space's walls
    #[serde(default)] pub door_glass: bool, // a window in the sliding door
    #[serde(default)] pub rear_open: bool, // the rear doors stand open
    #[serde(default)] pub basin: Option<[f32; 4]>, // a hole in the floor for a shower basin, world x and z
    #[serde(default)] pub rear_glass: bool, // the rear doors have windows
    #[serde(default)] pub trim: Option<String>, // colour of the frames round the openings inside
}
#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct VanWindow { pub side: Side, pub span: [f32; 2], pub y: [f32; 2] } // south: the sliding door's side; span in world x; y above the finished floor

#[derive(Deserialize)]
struct Row { id: String, #[serde(rename = "gen")] era: u8, length: f32, wheelbase: f32, height: f32, clear: f32, width: f32, inner: f32, arches: f32, front: f32, floor: f32, start: f32, roof: String, slider: [f32; 2], rear: [f32; 2], tyre: [f32; 2], drive: String }
#[derive(Deserialize)]
struct Table { bodies: Vec<Row> }
/// One van body in metres. Heights are above the ground, `clear` is between bare floor and bare roof.
#[derive(Clone, Debug)]
pub struct Body { pub id: String, pub era: u8, pub length: f32, pub wheelbase: f32, pub height: f32, pub clear: f32, pub width: f32, pub inner: f32, pub arches: f32, pub front: f32, pub floor: f32, pub start: f32, pub tail: f32, pub roof: String, pub slider: [f32; 2], pub rear: [f32; 2], pub tyre: f32, /** how far the load floor lies under that of the vans with driven rear wheels, in the same body */ pub drop: f32 }
pub fn bodies() -> &'static HashMap<String, Body> {
    static T: OnceLock<HashMap<String, Body>> = OnceLock::new();
    T.get_or_init(|| { let t: Table = serde_json::from_str(include_str!("../../../vans/bodies.json")).expect("vans/bodies.json"); let m = |v: f32| v / 1000.0;
        t.bodies.into_iter().map(|r| (r.id.clone(), Body { era: r.era, length: m(r.length), wheelbase: m(r.wheelbase), height: m(r.height), clear: m(r.clear), width: m(r.width), inner: m(r.inner), arches: m(r.arches), front: m(r.front), floor: m(r.floor), start: m(r.start), tail: m(match r.era { 1 => 130.0, 2 => 200.0, _ => 210.0 }), slider: r.slider.map(m), rear: r.rear.map(m), tyre: m(r.tyre[1]), drop: if r.drive == "front" { 0.07 } else { 0.0 }, roof: r.roof, id: r.id })).collect() })
}
pub const DECK: f32 = 0.030; // insulation and boards on the van's floor
pub const LID: f32 = 0.035; // and under its roof
pub const SKIN: f32 = 0.022; // lining in front of the frame
pub const UPRIGHT: f32 = 0.70; // height above the finished floor up to which the walls stand upright
pub const LEAN: f32 = 0.15; // from there they lean in by this much per metre
pub const SILL: f32 = 0.77; // of the cab's windows, above the finished floor
/// The living space's sliding door begins this far behind the back of the front seats.
pub const DOOR_AT: f32 = 0.09;
impl Body {
    /// World x of a place `d` metres behind the front bumper.
    pub fn x(&self, d: f32) -> f32 { self.length / 2.0 - d }
    pub fn deck(&self) -> f32 { self.floor + DECK }
    pub fn head(&self) -> f32 { self.clear - DECK - LID }
    pub fn half(&self) -> f32 { self.inner / 2.0 - SKIN }
    /// Half of the lining's cross-section from the floor up: distance from the middle, height above the finished floor. A super high roof steps in where its cap begins.
    pub fn section(&self) -> Vec<[f32; 2]> { let (w, h) = (self.half(), self.head()); let at = |y: f32| w - LEAN * (y - UPRIGHT); if self.roof == "super high" { let k = h - 0.27; vec![[w, 0.0], [w, UPRIGHT], [at(k), k], [at(k) - 0.10, k + 0.035], [at(k) - 0.15, h - 0.07], [at(k) - 0.22, h]] } else { let k = h - 0.08; vec![[w, 0.0], [w, UPRIGHT], [at(k), k], [at(k) - 0.075, h]] } }
    /// Half the finished width at a height above the finished floor.
    pub fn wall(&self, y: f32) -> f32 { let s = self.section(); for w in s.windows(2) { if y <= w[1][1] { let t = ((y - w[0][1]) / (w[1][1] - w[0][1])).clamp(0.0, 1.0); return w[0][0] + (w[1][0] - w[0][0]) * t; } } s.last().unwrap()[0] }
    /// Half the outside width at a height above the finished floor (measured from the maker's front and rear views).
    pub fn skin(&self, y: f32) -> f32 { let w = self.width / 2.0; let y = y + DECK - self.drop; if y < 0.55 { w - 0.02 } else { (w - 0.02 - 0.146 * (y - 0.55)).max(0.5) } }
    /// World span of the sliding door's opening, and its height above the finished floor.
    pub fn door(&self) -> ([f32; 2], f32) { let b = self.x(self.start + DOOR_AT); ([b - self.slider[0], b], (self.slider[1] - DECK).min(self.head() - 0.05)) }
    /// Half width and height of the opening of the rear doors.
    pub fn back(&self) -> [f32; 2] { [self.rear[0] / 2.0, (self.rear[1] - DECK).min(self.head() - 0.03)] }
    pub fn rear_axle(&self) -> f32 { self.x(self.front + self.wheelbase) }
    /// The inside in plan: living space, cab.
    pub fn plan(&self) -> [[f32; 4]; 2] { let w = self.half(); let m = self.x(self.start); [[-self.length / 2.0 + self.tail + 0.03, -w, m, w], [m, -w, self.x(1.22), w]] }
}
/// Marks a container as part of a van: height from floor to ceiling.
#[derive(Clone, Copy, Debug)]
pub struct Part { pub head: f32, pub cab: bool }
/// The two containers of a van.
pub fn parts(b: &Body) -> [Container; 2] {
    let p = b.plan(); [("V", false), ("C", true)].map(|(id, cab)| { let q = p[cab as usize]; let size = [q[2] - q[0], q[3] - q[1]];
        Container { id: id.into(), size: 0, x: q[0], z: q[1], y: b.deck() - FLOOR, dir: Dir::X, color: None, doors: None, doors_open: false, clad: vec![], open_air: false, store: false, skirt: None, stand: None, cell: None, link: Some(size), crown: false, tall: false, van: Some(Part { head: if cab { 1.40 } else { b.head() }, cab }) } })
}
/// The model of the cab's inside that a body has: one for each generation and kind of roof.
pub fn cab_of(b: &Body) -> String { format!("{}_{}", b.era, match b.roof.as_str() { "standard" => "s", "high" => "h", _ => "x" }) }
/// From the space of the van models (nose to +Z, left to +X) to the world.
pub fn turn() -> Mat4 { Mat4::from_cols(Vec4::new(0.0, 0.0, -1.0, 0.0), Vec4::Y, Vec4::X, Vec4::W) }

impl Gen<'_> {
    pub fn van(&mut self) {
        let Some((v, b)) = self.d.van.clone().and_then(|v| bodies().get(&v.body).map(|b| (v, b))) else { return };
        let [q, cab] = b.plan(); let fy = b.deck(); let sec = b.section(); let (door, dh) = b.door(); let back = b.back(); let trim = v.trim.clone().unwrap_or("#17191a".into());
        let point = |s: f32, x: f32, p: [f32; 2]| Vec3::new(x, fy + p[1], s * p[0]);
        // 1. the leaning walls, each stretch of each room a flat panel with its own light
        for s in [1.0f32, -1.0] { let side = if s > 0.0 { Side::South } else { Side::North };
            let mut holes: Vec<[f32; 4]> = v.windows.iter().filter(|w| w.side == side).map(|w| [w.span[0].min(w.span[1]), w.y[0], w.span[0].max(w.span[1]), w.y[1]]).collect(); if s > 0.0 { holes.push([door[0], -0.1, door[1], dh]); }
            for (a, room) in self.by_room([q[0], q[2]], fy + 0.5, |t| Vec3::new(t, 0.0, s * (q[3] - 0.1))) { let fin = self.room_finish(room, 1, Some(side)); let al = self.lib.albedo(&fin); let ri = room.map_or(-1, |r| r as i32); let k = self.key(&fin, ri, if ri < 0 { LIGHT_ENV } else { LIGHT_MAP }, "wall");
                for w in sec.windows(2) { let (lo, hi) = (point(s, 0.0, w[0]), point(s, 0.0, w[1])); let up = hi - lo; let l = up.length(); let up = up / l; let rise = w[1][1] - w[0][1]; let (o, u) = if s > 0.0 { (Vec3::new(a[1], lo.y, lo.z), -Vec3::X) } else { (Vec3::new(a[0], lo.y, lo.z), Vec3::X) };
                    let hs: Vec<[f32; 4]> = holes.iter().map(|h| { let (p, r) = if s > 0.0 { (a[1] - h[2], a[1] - h[0]) } else { (h[0] - a[0], h[2] - a[0]) }; let f = |y: f32| (y - w[0][1]) / rise * l; [p, f(h[1]), r, f(h[3])] }).collect();
                    let cells = cut([0.0, 0.0, a[1] - a[0], l], &hs); if cells.is_empty() { continue; } self.b.panel(&k, Chart { o, u, v: up, w: a[1] - a[0], h: l, room: ri, outside: false, cells, texel: 0.04, tw: 0, th: 0, ax: 0, ay: 0, albedo: al }, al, false); } } }
        // 2. the ceiling
        let top = *sec.last().unwrap(); for (a, room) in self.by_room([q[0], q[2]], fy + 0.5, |t| Vec3::new(t, 0.0, 0.0)) { let fin = self.room_finish(room, 2, None); let al = self.lib.albedo(&fin); let ri = room.map_or(-1, |r| r as i32); let k = self.key(&fin, ri, if ri < 0 { LIGHT_ENV } else { LIGHT_MAP }, "ceiling");
            self.b.panel(&k, Chart { o: Vec3::new(a[0], fy + top[1], -top[0]), u: Vec3::X, v: Vec3::Z, w: a[1] - a[0], h: 2.0 * top[0], room: ri, outside: false, cells: vec![[0.0, 0.0, a[1] - a[0], 2.0 * top[0]]], texel: 0.04, tw: 0, th: 0, ax: 0, ay: 0, albedo: al }, al, false); }
        // 3. the lining of the rear doors, or the opening they leave
        let last = self.d.room_at(q[0] + 0.1, fy + 0.5, 0.0); let ri = last.map_or(-1, |r| r as i32); { let fin = self.room_finish(last, 1, Some(Side::West)); let al = self.lib.albedo(&fin); let k = self.key(&fin, ri, if ri < 0 { LIGHT_ENV } else { LIGHT_MAP }, "wall"); let w = b.half(); let mut hs = vec![]; if v.rear_open { hs.push([w - back[0], -0.1, w + back[0], back[1]]); } else if v.rear_glass { for g in rear_glass(b) { hs.push([w - g[2], g[1], w - g[0], g[3]]); } }
            let lining = |g: &mut Self, k: &Key, cells: Vec<[f32; 4]>| { g.b.panel(k, Chart { o: Vec3::new(q[0], fy, w), u: -Vec3::Z, v: Vec3::Y, w: 2.0 * w, h: top[1], room: ri, outside: false, cells, texel: 0.04, tw: 0, th: 0, ax: 0, ay: 0, albedo: al }, al, false); }; let all = [0.0, 0.0, 2.0 * w, top[1]];
            if v.rear_open { lining(self, &k, cut(all, &hs)); } else { // each door carries its half of the lining and takes it along when it is opened (src/house/moves.ts); pivots and angle as in van.py
                lining(self, &k, cut(all, &[[w - back[0], -0.1, w + back[0], back[1]]]));
                for s in [1.0f32, -1.0] { let id = self.b.movers.len() as i32; self.b.movers.push(Mover { kind: "leaf", origin: [-b.length / 2.0 + 0.115, 0.0, s * (back[0] + 0.02)], axis: [0.0, 1.0, 0.0], amount: s * 104f32.to_radians(), rest: 0.0, center: [q[0], fy + 1.0, s * back[0] / 2.0], auto: false }); let c = if s > 0.0 { [w - back[0] + 0.003, 0.0, w - 0.002, back[1] - 0.003] } else { [w + 0.002, 0.0, w + back[0] - 0.003, back[1] - 0.003] }; lining(self, &Key { mover: id, ..k.clone() }, cut(c, &hs));
                    // the rubber seal behind the edges of the leaf: over the frame, and on one leaf over the other
                    let seal = Key { mover: id, ..self.mat("lib_paint_satin", Some(&trim), ri, LIGHT_VOLUME, "trim") }; let x = q[0] - 0.004; let inner = if s > 0.0 { -0.02 } else { 0.004 }; let mut strips = vec![[inner, back[1] - 0.02, back[0] + 0.015, back[1] + 0.015], [back[0] - 0.02, 0.0, back[0] + 0.015, back[1] + 0.015]]; if s > 0.0 { strips.push([-0.02, 0.0, 0.02, back[1]]); }
                    for r in strips { let (z0, z1) = if s > 0.0 { (r[0], r[2]) } else { (-r[2], -r[0]) }; let at = |z: f32, y: f32| Vec3::new(x, fy + y, z); let p = [at(z1, r[1]), at(z0, r[1]), at(z0, r[3]), at(z1, r[3])]; self.b.quad(&seal, p, [Vec2::ZERO; 4], None); self.b.occ_quad(p, Vec3::splat(0.05), -1); } } } }
        // 4. hoops where the lining ends: at the cab, and round open rear doors
        let hoop = self.mat("lib_paint_satin", Some(&trim), ri, LIGHT_VOLUME, "trim"); let front = self.d.room_at(q[2] - 0.1, fy + 0.5, 0.0).map_or(-1, |r| r as i32); let hoop_f = self.mat("lib_paint_satin", Some(&trim), front, LIGHT_VOLUME, "trim");
        for (x, k, w) in [(q[2] - 0.012, &hoop_f, 0.05f32), (q[0] + 0.02, &hoop, 0.04)] { let mut line: Vec<Vec3> = sec.iter().map(|p| point(1.0, x, *p)).collect(); line.extend(sec.iter().rev().map(|p| point(-1.0, x, *p))); self.strap(k, &line, w, 0.012); }
        // 5. wheel arches: 0.92 m long and 0.32 m high (the maker's drawing of 2016)
        let ax = b.rear_axle(); let hump = 0.32 - DECK; for s in [1.0f32, -1.0] { let (z0, z1) = (b.arches / 2.0, b.half() + 0.01); let r = self.d.room_at(ax, fy + 0.5, s * (z0 - 0.05)); let fin = self.room_finish(r, 1, None); let k = self.key(&fin, r.map_or(-1, |r| r as i32), LIGHT_VOLUME, "wall"); let al = self.lib.albedo(&fin); let (lo, hi) = (Vec3::new((ax - 0.46).max(q[0]), fy, (s * z0).min(s * z1)), Vec3::new((ax + 0.46).min(q[2]), fy + hump, (s * z0).max(s * z1))); self.b.block_m(&k, &Mat4::IDENTITY, lo, hi, 0.03, Uv::default(), None, Some(al)); }
        // 6. windows: a deep frame from the lining to the skin, glass comes with the skin
        for w in &v.windows { let s = if w.side == Side::South { 1.0f32 } else { -1.0 }; let (x0, x1) = (w.span[0].min(w.span[1]), w.span[0].max(w.span[1])); let r = self.d.room_at((x0 + x1) / 2.0, fy + 0.5, 0.0).map_or(-1, |r| r as i32); let k = self.mat("lib_paint_satin", Some(&trim), r, LIGHT_VOLUME, "trim");
            let c = |x: f32, y: f32, d: f32| { let i = b.wall(y); let o = b.skin(y) - 0.01; Vec3::new(x, fy + y, s * (i + (o - i) * d)) }; let ring = [(x0, w.y[0]), (x1, w.y[0]), (x1, w.y[1]), (x0, w.y[1])]; let mid = c((x0 + x1) / 2.0, (w.y[0] + w.y[1]) / 2.0, 0.5);
            for i in 0..4 { let (a, e) = (ring[i], ring[(i + 1) % 4]); let p = [c(a.0, a.1, -0.08), c(e.0, e.1, -0.08), c(e.0, e.1, 1.0), c(a.0, a.1, 1.0)]; let m = (p[0] + p[2]) / 2.0; let n = (p[1] - p[0]).cross(p[2] - p[0]).normalize(); let n = if n.dot(mid - m) < 0.0 { -n } else { n }; self.b.quad_n(&k, p, [n; 4], [Vec2::ZERO; 4], n, None); self.b.occ_quad(p, Vec3::splat(0.1), -1);
                // a flat frame on the lining, 3 cm wide
                let cx = Vec3::new((x0 + x1) / 2.0, mid.y, 0.0); let grow = |q: (f32, f32), g: f32| { let y = q.1 + if q.1 > w.y[0] + 0.01 { g } else { -g }; let x = q.0 + if q.0 > cx.x { g } else { -g }; Vec3::new(x, fy + y, s * (b.wall(y) - 0.010)) }; let f = [grow(a, 0.0), grow(e, 0.0), grow(e, 0.030), grow(a, 0.030)]; let nn = Vec3::new(0.0, -LEAN * 0.9, -s).normalize(); self.b.quad_n(&k, f, [nn; 4], [Vec2::ZERO; 4], nn, None);
                let g = [grow(a, 0.030), grow(e, 0.030), grow(e, 0.030) + Vec3::Z * s * 0.012, grow(a, 0.030) + Vec3::Z * s * 0.012]; let gm = (g[0] + g[1]) / 2.0 - Vec3::new(cx.x, mid.y, (g[0].z + g[1].z) / 2.0); self.b.quad_n(&k, g, [gm.normalize(); 4], [Vec2::ZERO; 4], gm, None); }
            let z = s * (b.skin((w.y[0] + w.y[1]) / 2.0) - 0.03); self.panes.push(Pane { a: [x0, fy + w.y[0], z], b: [x1, fy + w.y[1], z], n: [0.0, 0.0, s], room: r, kind: "window".into(), entry: false, top: None }); }
        // 7. the reveals of the sliding door and the rear doors, the sill between floor and skin
        let di = self.d.room_at((door[0] + door[1]) / 2.0, fy + 0.5, 0.0).map_or(-1, |r| r as i32); let jamb = self.mat("lib_paint_satin", Some(&trim), di, LIGHT_VOLUME, "trim"); let sill = self.mat("lib_steel_brushed", None, di, LIGHT_VOLUME, "trim");
        let step = 6; for (x, n) in [(door[0], Vec3::X), (door[1], -Vec3::X)] { for i in 0..step { let (y0, y1) = (dh * i as f32 / step as f32, dh * (i + 1) as f32 / step as f32); let p = [Vec3::new(x, fy + y0, b.wall(y0) - 0.012), Vec3::new(x, fy + y0, b.skin(y0) - 0.02), Vec3::new(x, fy + y1, b.skin(y1) - 0.02), Vec3::new(x, fy + y1, b.wall(y1) - 0.012)]; self.b.quad_n(&jamb, p, [n; 4], [Vec2::ZERO; 4], n, None); self.b.occ_quad(p, Vec3::splat(0.1), -1); } let o = -n * 0.035; let f = |y: f32, e: Vec3| Vec3::new(x, fy + y, b.wall(y) - 0.012) + e; let nn = -Vec3::Z; for (y0, y1) in [(0.0, UPRIGHT.min(dh)), (UPRIGHT.min(dh), dh + 0.035)] { self.b.quad_n(&jamb, [f(y0, Vec3::ZERO), f(y0, o), f(y1, o), f(y1, Vec3::ZERO)], [nn; 4], [Vec2::ZERO; 4], nn, None); } }
        { let (zi, zo) = (b.wall(dh) - 0.012, b.skin(dh) - 0.02); let p = [Vec3::new(door[0], fy + dh, zi), Vec3::new(door[1], fy + dh, zi), Vec3::new(door[1], fy + dh, zo), Vec3::new(door[0], fy + dh, zo)]; self.b.quad_n(&jamb, p, [-Vec3::Y; 4], [Vec2::ZERO; 4], -Vec3::Y, None); self.b.occ_quad(p, Vec3::splat(0.1), -1); let f = [Vec3::new(door[0], fy + dh, zi), Vec3::new(door[1], fy + dh, zi), Vec3::new(door[1], fy + dh + 0.035, zi - 0.005), Vec3::new(door[0], fy + dh + 0.035, zi - 0.005)]; self.b.quad_n(&jamb, f, [-Vec3::Z; 4], [Vec2::ZERO; 4], -Vec3::Z, None); }
        let edge = b.skin(0.0) - 0.035; self.b.block_m(&sill, &Mat4::IDENTITY, Vec3::new(door[0], fy - 0.05, b.half() - 0.004), Vec3::new(door[1], fy + 0.001, edge), 0.004, Uv::default(), None, Some(Vec3::splat(0.4)));
        self.panes.push(Pane { a: [door[0], fy, b.half() + 0.05], b: [door[1], fy + dh, b.half() + 0.05], n: [0.0, 0.0, 1.0], room: di, kind: "slider".into(), entry: true, top: None });
        let xr = -b.length / 2.0 + 0.05; { let kb = self.mat("lib_steel_brushed", None, ri, LIGHT_VOLUME, "trim"); self.b.block_m(&kb, &Mat4::IDENTITY, Vec3::new(xr + 0.03, fy - 0.05, -back[0]), Vec3::new(q[0] + 0.004, fy + 0.001, back[0]), 0.004, Uv::default(), None, Some(Vec3::splat(0.4))); let kj = self.mat("lib_paint_satin", Some(&trim), ri, LIGHT_VOLUME, "trim");
            // the skin leans forward towards the roof, and the jamb with it (outline() in van.py)
            let lean = |y: f32| { let y = y + DECK; let t = [(0.0f32, 0.105f32), (0.16, 0.105), (0.60, 0.118), (1.20, 0.145), (b.height - b.floor - 0.17, 0.185), (b.height - b.floor, 0.25)]; let i = t.windows(2).position(|w| y <= w[1].0).unwrap_or(4); let k = ((y - t[i].0) / (t[i + 1].0 - t[i].0)).clamp(0.0, 1.0); (-b.length / 2.0 + t[i].1 + (t[i + 1].1 - t[i].1) * k - if b.era == 1 { 0.075 } else { 0.0 } + 0.032).min(q[0]) };
            for s in [1.0f32, -1.0] { for i in 0..5 { let (y0, y1) = (back[1] * i as f32 / 5.0, back[1] * (i + 1) as f32 / 5.0); let p = [Vec3::new(q[0], fy + y0, s * back[0]), Vec3::new(lean(y0), fy + y0, s * back[0]), Vec3::new(lean(y1), fy + y1, s * back[0]), Vec3::new(q[0], fy + y1, s * back[0])]; self.b.quad_n(&kj, p, [Vec3::Z * -s; 4], [Vec2::ZERO; 4], Vec3::Z * -s, None); if v.rear_open { self.b.occ_quad(p, Vec3::splat(0.1), -1); } } } let xr = lean(back[1]); let p = [Vec3::new(q[0], fy + back[1], -back[0]), Vec3::new(xr, fy + back[1], -back[0]), Vec3::new(xr, fy + back[1], back[0]), Vec3::new(q[0], fy + back[1], back[0])]; self.b.quad_n(&kj, p, [-Vec3::Y; 4], [Vec2::ZERO; 4], -Vec3::Y, None); if v.rear_open { self.b.occ_quad(p, Vec3::splat(0.1), -1); } }
        if v.rear_open { self.panes.push(Pane { a: [xr, fy, -back[0]], b: [xr, fy + back[1], back[0]], n: [-1.0, 0.0, 0.0], room: ri, kind: "slider".into(), entry: false, top: None }); }
        else if v.rear_glass { for g in rear_glass(b) { self.panes.push(Pane { a: [xr, fy + g[1], g[0]], b: [xr, fy + g[3], g[2]], n: [-1.0, 0.0, 0.0], room: ri, kind: "window".into(), entry: false, top: None }); } }
        // 8. the hull, for light and walkers: sides with their openings, roof, belly, tail, nose, bulkhead under the windscreen
        let grey = Vec3::splat(0.25); let occ = |g: &mut Self, p: [Vec3; 4]| g.b.occ_quad(p, grey, -1); let (tail, nose) = (-b.length / 2.0 + 0.06, b.length / 2.0 - 0.06); let y0 = 0.36 - fy; let roof = b.height - fy - 0.02; let screen = [b.x(1.52), 1.50]; let cowl = b.x(0.82); let wt = roof - 0.06;
        for s in [1.0f32, -1.0] { let side = if s > 0.0 { Side::South } else { Side::North }; let mut hs: Vec<[f32; 4]> = v.windows.iter().filter(|w| w.side == side).map(|w| [w.span[0].min(w.span[1]), w.y[0], w.span[0].max(w.span[1]), w.y[1]]).collect(); if s > 0.0 { hs.push([door[0], 0.0, door[1], dh]); }
            let at = |x: f32, y: f32| Vec3::new(x, fy + y, s * b.skin(y)); for (r0, r1) in [(y0, 0.5), (0.5, wt)] { for c in cut([tail, r0, q[2], r1], &hs) { occ(self, [at(c[0], c[1]), at(c[2], c[1]), at(c[2], c[3]), at(c[0], c[3])]); } }
            occ(self, [at(q[2], y0), at(nose, y0), at(nose, SILL - 0.25), at(q[2], SILL)]); occ(self, [at(q[2], screen[1] - 0.10), at(screen[0], screen[1] - 0.10), at(screen[0], screen[1]), at(q[2], wt)]); occ(self, [at(cowl, SILL), at(cowl - 0.12, SILL), at(screen[0] - 0.10, screen[1]), at(screen[0], screen[1])]); // door, header over its window, windscreen pillar
            let (g0, g1) = (at(q[2] + 0.02, SILL + 0.02), at(b.x(1.35), screen[1] - 0.12)); self.panes.push(Pane { a: [g0.x, g0.y, s * b.skin(SILL)], b: [g1.x, g1.y, s * b.skin(SILL)], n: [0.0, 0.0, s], room: self.d.room_at((cab[0] + cab[2]) / 2.0, fy + 0.5, 0.0).map_or(-1, |r| r as i32), kind: "window".into(), entry: false, top: None }); }
        let across = |x0: f32, h0: f32, x1: f32, h1: f32| { let (a, e) = (b.skin(h0), b.skin(h1)); [Vec3::new(x0, fy + h0, -a), Vec3::new(x0, fy + h0, a), Vec3::new(x1, fy + h1, e), Vec3::new(x1, fy + h1, -e)] };
        if let Some(r) = v.basin { let y = fy - 0.02; self.b.occ_quad([Vec3::new(r[0], y, r[3]), Vec3::new(r[2], y, r[3]), Vec3::new(r[2], y, r[1]), Vec3::new(r[0], y, r[1])], Vec3::splat(0.6), -1); } // one stands in the basin
        for p in [across(tail, wt + 0.03, q[2] - 0.2, wt + 0.03), across(q[2] - 0.2, wt + 0.03, screen[0], screen[1]), across(tail, y0, nose, y0), across(nose, y0, nose, SILL - 0.25), across(nose, SILL - 0.25, cowl, SILL + 0.02), across(b.x(1.0), y0, b.x(1.0), SILL + 0.02)] { occ(self, p); }
        let zb = b.skin(0.3); let mut hs = vec![]; if v.rear_open { hs.push([-back[0], 0.0, back[0], back[1]]); } else if v.rear_glass { hs.extend(rear_glass(b).map(|g| [g[0], g[1], g[2], g[3]])); } for c in cut([-zb, y0, zb, wt], &hs) { occ(self, [Vec3::new(tail, fy + c[1], c[0]), Vec3::new(tail, fy + c[1], c[2]), Vec3::new(tail, fy + c[3], c[2]), Vec3::new(tail, fy + c[3], c[0])]); }
        let rc = self.d.room_at((cab[0] + cab[2]) / 2.0, fy + 0.5, 0.0).map_or(-1, |r| r as i32); let mid = (cowl + screen[0]) / 2.0; self.panes.push(Pane { a: [mid, fy + SILL + 0.02, -0.72], b: [mid, fy + screen[1], 0.72], n: [1.0, 0.0, 0.0], room: rc, kind: "window".into(), entry: false, top: None });
    }
    /// A flat band standing 12 mm proud, bent along a line in a plane across the van.
    fn strap(&mut self, k: &Key, line: &[Vec3], wide: f32, deep: f32) {
        let mid = line.iter().sum::<Vec3>() / line.len() as f32; let n = line.len(); let norm: Vec<Vec3> = line.windows(2).map(|w| { let d = (w[1] - w[0]).normalize_or(Vec3::Y); let m = Vec3::X.cross(d); if m.dot(mid - w[0]) < 0.0 { -m } else { m } }).collect();
        let inn: Vec<Vec3> = (0..n).map(|i| { let a = norm[i.saturating_sub(1).min(n - 2)]; let b = norm[i.min(n - 2)]; let m = (a + b).normalize(); line[i] + m * deep / m.dot(b).max(0.4) }).collect(); let h = Vec3::X * wide / 2.0;
        for i in 0..n - 1 { let m = norm[i]; self.b.quad_n(k, [inn[i] - h, inn[i] + h, inn[i + 1] + h, inn[i + 1] - h], [m; 4], [Vec2::ZERO; 4], m, None); for s in [1.0f32, -1.0] { self.b.quad_n(k, [line[i] + h * s, inn[i] + h * s, inn[i + 1] + h * s, line[i + 1] + h * s], [Vec3::X * s; 4], [Vec2::ZERO; 4], Vec3::X * s, None); } }
    }
}
/// The windows of the two rear doors: z0, y0, z1, y1 (above the finished floor).
pub fn rear_glass(b: &Body) -> [[f32; 4]; 2] { let (w, y0, y1) = (b.back()[0] - 0.13, 0.78, (b.back()[1] - 0.16).min(1.42)); [[-w, y0, -0.09, y1], [0.09, y0, w, y1]] }

#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn every_body_makes_sense() {
        assert!(bodies().len() >= 30); for b in bodies().values() { let [v, c] = b.plan(); let (door, dh) = b.door(); assert!(v[2] - v[0] > 2.4 && v[2] - v[0] < 4.9, "{}: {} m long inside", b.id, v[2] - v[0]); assert!(c[2] > c[0] + 0.9); assert!(door[0] > v[0] && door[1] < v[2] && dh > 1.4, "{}", b.id);
            assert!(b.head() > 1.55 && b.head() < 2.25, "{}: {}", b.id, b.head()); for y in [0.0, 0.7, 1.0, 1.5] { assert!(b.skin(y) > b.wall(y) + 0.05, "{} at {y}: {} {}", b.id, b.skin(y), b.wall(y)); } assert!(b.deck() + b.head() < b.height, "{}", b.id); }
    }
}
