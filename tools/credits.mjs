// Writes docs/CREDITS.md from the notes in docs/credits (one file for every download).   node tools/credits.mjs
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
const kinds = { model: 'Models', texture: 'Surfaces', atlas: 'Leaves and flowers', hdri: 'Skies' }, by = {}, other = [];
for (const f of readdirSync('docs/credits').sort((a, b) => a.localeCompare(b, 'en', { sensitivity: 'base' }))) {
  const line = readFileSync(`docs/credits/${f}`, 'utf8').trim().split('\n')[0], p = line.split('|').map(s => s.trim());
  if (p.length >= 5) (by[kinds[p[1]] || p[1]] ??= []).push(`- [${p[0]}](${p[3]}), ${p[2]}, ${p[4]}`); else other.push(`- ${line}`);
}
const n = Object.values(by).flat().length;
writeFileSync('docs/CREDITS.md', `# Credits\n\nThe collection that this program shares with container was made with ${n} models, surfaces and skies from Poly Haven and ambientCG; not every one of them appears here. All of them are CC0: free to use, no credit required. Thank you to the people who made them.\n\nThe two people who show the scale are made of MakeHuman's body, skins, clothes, shoes and hair: [body and shapes](https://github.com/makehumancommunity/mpfb2) and [system assets](https://files2.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip), MakeHuman team, CC0. Shapes, poses and colours were changed. They show nobody in particular.\n\nEverything else (the vans, the dog, most of the furniture, trees, grass, rocks, landscapes) was made for this program.\n\n${Object.entries(by).sort().map(([k, v]) => `## ${k}\n\n${v.join('\n')}\n`).join('\n')}\n## Other\n\n${other.join('\n')}\n\n## Libraries\n\n- three.js, MIT\n- postprocessing, Zlib\n- N8AO, CC0\n- wasm-bindgen, glam, serde, rayon, flate2, MIT or Apache 2.0\n- Basis Universal transcoder (public/lib/basis, as it comes with three.js), Copyright Binomial LLC, Apache 2.0\n`);
console.log(n, 'downloads credited');
