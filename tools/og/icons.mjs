// App icons from assets/favicon.svg (RHS-081): the 180×180 apple-touch-icon and the 192 and 512 icons of the web app
// manifest (assets/site.webmanifest). They are full-bleed squares, because iOS and Android round the corners
// themselves, with the mark inside the central safe zone. The 512 icon is also the logo of the Organization
// structured data.
//   node tools/og/icons.mjs
import { readFile, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import { launch } from '../capture/lib.mjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const favicon = await readFile(path.join(root, 'assets/favicon.svg'), 'utf8');
const ROUNDED = '<rect width="40" height="40" rx="8" fill="#0a1426"/>';
if (!favicon.includes(ROUNDED)) throw new Error('assets/favicon.svg changed: update tools/og/icons.mjs');
// The same mark on a square background with room around it: the mark stays inside the central 80% circle.
const mark = favicon.replace(ROUNDED, '').replace(/^<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '');
const square = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 -6 52 52"><rect x="-6" y="-6" width="52" height="52" fill="#0a1426"/>${mark}</svg>`;
const src = 'data:image/svg+xml;base64,' + Buffer.from(square).toString('base64');

const browser = await launch();
try {
  for (const [file, size] of [['apple-touch-icon.png', 180], ['icon-192.png', 192], ['icon-512.png', 512]]) {
    const tab = await browser.newPage({ viewport: { width: size, height: size }, deviceScaleFactor: 1 });
    await tab.setContent(`<!DOCTYPE html><html><body style="margin:0;background:#0a1426"><img src="${src}" width="${size}" height="${size}" style="display:block" alt=""></body></html>`, { waitUntil: 'load' });
    await tab.evaluate(() => Promise.all([...document.images].map(i => i.decode())));
    await writeFile(path.join(root, 'assets', file), await tab.screenshot({ type: 'png' }));
    await tab.close();
    console.log(`Icon: assets/${file} (${size}×${size})`);
  }
} finally { await browser.close(); }
