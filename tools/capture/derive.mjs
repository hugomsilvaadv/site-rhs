// Derives from the imported captures the smaller copies and the readable crops listed in
// tools/capture/derived.config.mjs (RHS-077) and writes tools/capture/derived.json. The captures themselves are
// never touched; a derived file that is no longer listed is removed. Same encoder as the import: run it with
// CAPTURE_CHANNEL=msedge so the bytes come out the same on every run.
//   node tools/capture/derive.mjs
import { readFile, readdir, rm, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { launch, sha256, siteRoot, stamp, webpSize } from './lib.mjs';
import { BAND, CALLOUTS, SIZES, VARIANTS } from './derived.config.mjs';

const QUALITY = 0.82;
const dir = path.join(siteRoot, 'assets/product');
const rel = name => `assets/product/${name}`;
// A derived file: a smaller copy (sentinel-<screen>-<width>.webp) or a crop (callout-<name>-<width>.webp).
const DERIVED = /^(?:sentinel-.+-\d+|callout-.+-\d+)\.webp$/;

// Re-encodes an image (PNG or WebP) to WebP at the given size inside the page, like the import's encoder.
async function encode(page, buffer, mime, { width, height }) {
  const base64 = await page.evaluate(async ({ source, mime, width, height, quality }) => {
    const image = new Image();
    image.src = `data:${mime};base64,${source}`;
    await image.decode();
    const canvas = document.createElement('canvas');
    canvas.width = width; canvas.height = height;
    const context = canvas.getContext('2d');
    context.imageSmoothingEnabled = true;
    context.imageSmoothingQuality = 'high';
    context.drawImage(image, 0, 0, width, height);
    const blob = await new Promise(resolve => canvas.toBlob(resolve, 'image/webp', quality));
    if (!blob || blob.type !== 'image/webp') throw new Error('this browser cannot encode WebP');
    const bytes = new Uint8Array(await blob.arrayBuffer());
    let binary = '';
    for (let i = 0; i < bytes.length; i += 0x8000) binary += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
    return btoa(binary);
  }, { source: buffer.toString('base64'), mime, width, height, quality: QUALITY });
  return Buffer.from(base64, 'base64');
}

const files = {};
const add = async (name, buffer, entry) => {
  await writeFile(path.join(dir, name), buffer);
  const size = webpSize(buffer);
  files[rel(name)] = { ...entry, width: size.width, height: size.height, bytes: buffer.length, quality: QUALITY, sha256: sha256(buffer) };
};

const browser = await launch();
try {
  const page = await browser.newPage({ deviceScaleFactor: 2 });
  await page.setContent('<!doctype html><title>derive</title>');
  for (const [screen, widths] of VARIANTS) {
    const source = await readFile(path.join(dir, `${screen}.webp`));
    const full = webpSize(source);
    for (const width of widths) {
      if (width >= full.width) throw new Error(`${screen}: ${width} is not below the file's ${full.width}`);
      const height = Math.round(full.height * width / full.width);
      await add(`${screen}-${width}.webp`, await encode(page, source, 'image/webp', { width, height }), { source: rel(`${screen}.webp`), sourceSha256: sha256(source) });
    }
    console.log(`${screen}: ${widths.join(', ')} + ${full.width}`);
  }
  for (const { name, screen, rect } of CALLOUTS) {
    const source = await readFile(path.join(dir, `${screen}.webp`));
    const full = webpSize(source);
    const [x, y, w, h] = rect;
    const cssWidth = full.width / 2;
    if (x < 0 || y < 0 || x + w > cssWidth || y + h > full.height / 2) throw new Error(`${name}: the rectangle leaves the capture`);
    // The capture at its 2× pixels, moved so that only the rectangle shows; a band below it carries the badge.
    await page.setViewportSize({ width: w, height: h + BAND });
    await page.setContent(`<!doctype html><html><head><style>html,body{margin:0;background:#0a1426;overflow:hidden}.crop{position:relative;width:${w}px;height:${h}px;overflow:hidden}.crop img{position:absolute;left:${-x}px;top:${-y}px;width:${cssWidth}px;height:auto;display:block}</style></head><body><div class="crop"><img alt="" src="data:image/webp;base64,${source.toString('base64')}"></div></body></html>`);
    await page.evaluate(() => document.images[0].decode());
    await stamp(page, { small: true });
    const png = await page.screenshot({ type: 'png', animations: 'disabled' });
    const natural = { width: w * 2, height: (h + BAND) * 2 };
    // Smaller steps only where they save real bytes (at most 80% of the natural width).
    const widths = [...SIZES.filter(size => size <= natural.width * 0.8), natural.width];
    for (const width of widths) {
      const height = Math.round(natural.height * width / natural.width);
      await add(`${name}-${width}.webp`, await encode(page, png, 'image/png', { width, height }), { source: rel(`${screen}.webp`), sourceSha256: sha256(source), rect });
    }
    console.log(`${name}: ${widths.join(', ')}`);
  }
} finally { await browser.close(); }

// Derived files that are no longer listed go away, so the repository holds only what the manifest describes.
for (const name of await readdir(dir)) {
  if (DERIVED.test(name) && !files[rel(name)]) { await rm(path.join(dir, name)); console.log(`removed ${name}`); }
}
const sorted = Object.fromEntries(Object.entries(files).sort(([a], [b]) => a.localeCompare(b)));
await writeFile(path.join(siteRoot, 'tools/capture/derived.json'), JSON.stringify({ version: 1, files: sorted }, null, 2) + '\n');
console.log(`${Object.keys(files).length} derived images; manifest tools/capture/derived.json`);
