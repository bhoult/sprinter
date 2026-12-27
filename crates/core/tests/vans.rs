//! Every van in designs/ is built and looked over with rays from inside: light and glances leave the living space only where the body has an opening.
use container_core::{bvh::Bvh, gi::Rng, house::*, spec::*, van::*};
use glam::Vec3;
use std::{collections::BTreeMap, fs, path::Path};

fn vans() -> Vec<(String, Design)> {
    let only = std::env::var("VAN").unwrap_or_default(); let dir = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../designs"); let mut out: Vec<_> = fs::read_dir(dir).unwrap().filter_map(|e| Some(e.ok()?.path())).filter(|p| p.extension().is_some_and(|x| x == "json") && p.file_stem().unwrap() != "index")
        .map(|p| (p.file_stem().unwrap().to_string_lossy().to_string(), Design::parse(&fs::read_to_string(&p).unwrap()).unwrap())).filter(|(n, d)| d.van.is_some() && n.contains(&only)).collect(); out.sort_by(|a, b| a.0.cmp(&b.0)); assert!(!out.is_empty()); out
}
fn library() -> Library { let a = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../public/assets"); let read = |p: &str, own: &str| fs::read_to_string(a.join(p)).unwrap_or(own.into()); Library::parse(&read("textures/index.json", include_str!("textures.json")), &read("models/index.json", include_str!("models.json"))).unwrap() }

/// Where a ray from inside leaves the lined space, and whether the body is open there. The cab end always is.
fn leaves(v: &Van, b: &Body, o: Vec3, d: Vec3) -> Result<(), (&'static str, Vec3)> {
    let q = b.plan()[0]; let fy = b.deck(); let (door, dh) = b.door(); let back = b.back(); let m = 0.05; let mut t = 0.0; let mut p = o;
    while t < 12.0 { p = o + d * t; let y = p.y - fy; if p.x > q[2] - 0.03 { return Ok(()); }
        if p.x < q[0] + 0.02 { let z = p.z.abs(); let open = v.rear_open && z < back[0] + m && y < back[1] + m || v.rear_glass && rear_glass(b).iter().any(|g| p.z > g[0] - 0.12 && p.z < g[2] + 0.12 && y > g[1] - 0.12 && y < g[3] + 0.12); return if open { Ok(()) } else { Err(("the tail", p)) }; }
        if y > b.head() - 0.005 { return Err(("the ceiling", p)); } if y < 0.0 { return if v.basin.is_some_and(|r| p.x > r[0] - m && p.x < r[2] + m && p.z > r[1] - m && p.z < r[3] + m) || p.z > b.half() - m && p.x > door[0] - m && p.x < door[1] + m { Ok(()) } else { Err(("the floor", p)) }; }
        if p.z.abs() > b.wall(y) - 0.005 { let south = p.z > 0.0; let into = |x0: f32, x1: f32, y0: f32, y1: f32| p.x > x0 - m && p.x < x1 + m && y > y0 - m && y < y1 + m;
            let open = south && into(door[0], door[1], 0.0, dh) || v.windows.iter().any(|w| (w.side == Side::South) == south && into(w.span[0].min(w.span[1]), w.span[0].max(w.span[1]), w.y[0], w.y[1])); return if open { Ok(()) } else { Err((if south { "the wall with the sliding door" } else { "the driver's side wall" }, p)) }; }
        t += 0.004; } Err(("nowhere", p))
}
fn look(name: &str, v: &Van, b: &Body, tris: &[[Vec3; 3]], bad: &mut Vec<String>) {
    let bvh = Bvh::build(tris); let q = b.plan()[0]; let mut rng = Rng::new(7); let mut count: BTreeMap<&str, (usize, Vec3)> = BTreeMap::new(); let mut all = 0usize;
    for i in 0..8 { for z in [-0.3f32, 0.3] { for h in [0.35, 1.0, b.head() - 0.25] { let o = Vec3::new(q[0] + (q[2] - q[0]) * (i as f32 + 0.5) / 8.0, b.deck() + h, z);
        for _ in 0..4000 { all += 1; let y = rng.f() * 2.0 - 1.0; let a = rng.f() * std::f32::consts::TAU; let s = (1.0 - y * y).sqrt(); let d = Vec3::new(s * a.cos(), y, s * a.sin()); if bvh.closest(o, d, 60.0).is_some() { continue; } if let Err((at, p)) = leaves(v, b, o, d) { let e = count.entry(at).or_insert((0, p)); e.0 += 1; } } } } }
    for (k, (n, p)) in count { if n > all / 25_000 { bad.push(format!("{name}: {n} of {all} rays leave through {k}, one at {p:.2}, {:.2} above the floor", p.y - b.deck())); } }
}
#[test] fn light_comes_in_only_through_openings() {
    let lib = library(); let mut bad = vec![]; for (n, d) in vans() { let h = build(&d, &lib); let v = d.van.as_ref().unwrap(); let tris: Vec<[Vec3; 3]> = h.b.occ.iter().map(|o| o.p).collect(); look(&n, v, &bodies()[&v.body], &tris, &mut bad); }
    assert!(bad.is_empty(), "\n{}", bad.join("\n"));
}
#[test] fn the_lining_has_no_gaps() {
    let lib = library(); let mut bad = vec![]; for (n, d) in vans() { let h = build(&d, &lib); let v = d.van.as_ref().unwrap(); let mut tris = vec![]; for (_, b) in &h.b.parts { for t in b.idx.chunks(3) { tris.push([0, 1, 2].map(|j| Vec3::from_slice(&b.pos[t[j] as usize * 3..]))); } } look(&n, v, &bodies()[&v.body], &tris, &mut bad); }
    assert!(bad.is_empty(), "\n{}", bad.join("\n"));
}
/// The mesh is as large inside as the maker's figures leave it, less the lining: length at the floor, width between the arches, height.
#[test] fn the_inside_has_the_makers_size() {
    let lib = library(); for (n, d) in vans() { let h = build(&d, &lib); let b = &bodies()[&d.van.as_ref().unwrap().body]; let q = b.plan()[0]; let (mut top, mut wide) = (0.0f32, 0.0f32); for (k, p) in &h.b.parts { if k.cat != "wall" && k.cat != "ceiling" { continue; } for v in p.pos.chunks(3) { if v[0] > q[0] - 0.01 && v[0] < q[2] + 0.01 { top = top.max(v[1]); wide = wide.max(v[2].abs()); } } }
        assert!((top - b.deck() - (b.clear - DECK - LID)).abs() < 0.012, "{n}: {} high inside", top - b.deck()); assert!((wide - (b.inner / 2.0 - SKIN)).abs() < 0.035, "{n}: {} wide inside", 2.0 * wide); }
}
#[test] fn a_van_is_no_container_home() { for (n, d) in vans() { assert!(d.containers.iter().all(|c| c.van.is_some()), "{n}"); assert!(d.decks.is_empty() && d.roofs.is_empty(), "{n}"); } }
