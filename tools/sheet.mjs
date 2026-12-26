// Several pictures on one sheet, to look at them together: node tools/sheet.mjs out.jpg columns width a.jpg b.jpg ...
import sharp from 'sharp';
const [out, cols, w, ...files] = process.argv.slice(2), C = +cols, W = +w, tiles = await Promise.all(files.map(f => sharp(f).resize(W).toBuffer({ resolveWithObject: true }))), H = Math.max(...tiles.map(t => t.info.height));
await sharp({ create: { width: C * (W + 4), height: Math.ceil(files.length / C) * (H + 4), channels: 3, background: '#fff' } }).composite(tiles.map((t, i) => ({ input: t.data, left: (i % C) * (W + 4), top: Math.floor(i / C) * (H + 4) }))).jpeg({ quality: 88 }).toFile(out);
