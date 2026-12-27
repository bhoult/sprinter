//! Walks a van from the grass through the sliding door: between the front seats with the slim shoulders that the program gives a person (`Solid::walk`), and to every bed, seat, bath and kitchen with the shoulders of somebody who does not turn sideways.
use super::{solid::{SLENDER, Solid, STEP}, tour::Nav};
use glam::Vec3;
use std::collections::VecDeque;
const C: f32 = 0.04;
/// Half the way that a person walking upright and straight ahead needs: inside a van everything but the gap between the front seats has to leave this much.
const UPRIGHT: f32 = 0.24;

/// Can one stand here, or is one pushed away?
fn stands(s: &Solid, p: Vec3, r: f32) -> bool { let mut q = p; let tall = s.tall(p); s.shove(&mut q, r, tall); (q - p).length() < 0.012 }
/// What cannot be reached on foot in this van, in words. Empty for anything else than a van.
pub fn on_foot(n: &Nav) -> Vec<String> {
    let d = &n.h.design; let Some(b) = d.van.as_ref().and_then(|v| crate::van::bodies().get(&v.body)) else { return vec![] }; let (door, _) = b.door(); let [v, cab] = b.plan(); let (x0, z0) = (v[0], -b.half()); let (nx, nz) = (((cab[2] - x0) / C) as i32, ((2.0 * b.half() + 1.6) / C) as i32);
    let at = |i: i32, j: i32| Vec3::new(x0 + (i as f32 + 0.5) * C, 0.0, z0 + (j as f32 + 0.5) * C); let walk = |r: f32| -> Vec<Vec3> { let mut feet: Vec<Option<f32>> = vec![None; (nx * nz) as usize]; let start = ((((door[0] + door[1]) / 2.0 - x0) / C) as i32, nz - 1); feet[(start.1 * nx + start.0) as usize] = Some(0.0);
    let mut todo = VecDeque::from([start]); while let Some((i, j)) = todo.pop_front() { let y = feet[(j * nx + i) as usize].unwrap(); for (di, dj) in [(1, 0), (-1, 0), (0, 1), (0, -1)] { let (a, c) = (i + di, j + dj); if a < 0 || c < 0 || a >= nx || c >= nz || feet[(c * nx + a) as usize].is_some() { continue; }
        let mut p = at(a, c); p.y = y; p.y = n.s.under(p, 0.0, 3.0); if p.y - y > STEP || !stands(&n.s, p, r) { continue; } p.y = n.s.under(p, 0.0, 3.0); feet[(c * nx + a) as usize] = Some(p.y); todo.push_back((a, c)); } }
    (0..nx * nz).filter_map(|k| feet[k as usize].filter(|y| *y > b.deck() - 0.1).map(|y| { let mut p = at(k % nx, k / nx); p.y = y; p })).collect() }; let been = walk(SLENDER); if been.is_empty() { return vec!["nobody gets in through the sliding door".into()]; }
    let mut out = vec![]; let seats: Vec<Vec3> = d.items.iter().filter(|i| i.m == "v_seat_cab").map(|i| Vec3::from(i.p)).collect(); if let [p, q] = seats[..] { let m = (p + q) / 2.0; if !been.iter().any(|b| (b.x - m.x).abs() < 0.08 && b.z.abs() < 0.2) { out.push(format!("nobody gets between the front seats; {:.2} m short of them", been.iter().filter(|b| b.z.abs() < 0.3).map(|b| m.x - b.x).fold(9.0, f32::min))); } }
    let been = walk(UPRIGHT); if been.is_empty() { out.push("one has to squeeze in through the sliding door".into()); return out; }
    for (i, it) in d.items.iter().enumerate() { if !["v_bed", "v_bunks", "v_bench", "v_seat_belt", "v_couch", "v_platform", "v_sofa", "v_galley", "v_bath", "v_tall", "v_wardrobe", "v_pantry", "v_desk", "v_toilet", "v_fridge", "v_base"].iter().any(|k| it.m.starts_with(k)) || it.on.as_deref() == Some("ground") { continue; }
        let m = glam::Mat4::from_cols_array(&n.h.items[i].mat); let (mut lo, mut hi) = (Vec3::MAX, Vec3::MIN); for (k, t) in n.s.tris.iter().enumerate() { if n.s.owner[k] == i as i32 { for p in t { lo = lo.min(*p); hi = hi.max(*p); } } } if lo.x > hi.x { let p = m.w_axis.truncate(); (lo, hi) = (p, p); }
        let gap = been.iter().map(|p| Vec3::new((lo.x - p.x).max(p.x - hi.x).max(0.0), 0.0, (lo.z - p.z).max(p.z - hi.z).max(0.0)).length()).fold(9.0, f32::min); if gap > UPRIGHT + 0.12 { out.push(format!("nobody gets to {} walking upright at ({:.2}, {:.2}); {:.2} m away is the nearest", it.m, it.p[0], it.p[2], gap)); } }
    out
}
