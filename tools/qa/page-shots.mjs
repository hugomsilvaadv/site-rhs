// Full-page screenshots of the published language routes, for before/after evidence. JPEG keeps the repository
// light (RHS-048); reduced motion keeps the hero still, and the page is scrolled to the end first so that lazy
// images load. One file per language and width: <OUT>/<lang>-<width>.jpg.
//   SITE_URL=http://127.0.0.1:8002/ OUT=docs/web-studio/evidence/conversion/before LANGS=en,es WIDTHS=1440,390 node tools/qa/page-shots.mjs
import { mkdir, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { launch } from '../capture/lib.mjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const site = process.env.SITE_URL ?? 'http://127.0.0.1:8000/';
const out = path.resolve(root, process.env.OUT ?? 'docs/web-studio/evidence/conversion/after');
const langs = (process.env.LANGS ?? 'en,es,pt').split(',').filter(Boolean);
const widths = (process.env.WIDTHS ?? '1440,768,390').split(',').map(Number);
const ROUTES = { en: '', es: 'es/', pt: 'pt/' };

await mkdir(out, { recursive: true });
const browser = await launch();
try {
  for (const lang of langs) {
    if (!(lang in ROUTES)) throw new Error(`unknown language ${lang}`);
    for (const width of widths) {
      const page = await browser.newPage({ viewport: { width, height: 900 }, deviceScaleFactor: 1, reducedMotion: 'reduce', ...(width < 600 ? { isMobile: true, hasTouch: true } : {}) });
      await page.goto(new URL(ROUTES[lang], site).href, { waitUntil: 'networkidle' });
      await page.evaluate(() => document.fonts.ready);
      await page.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { scrollTo(0, y); await new Promise(r => setTimeout(r, 30)); } scrollTo(0, 0); });
      await page.waitForLoadState('networkidle');
      // Images in hidden tour panels never load (lazy): wait only for the visible ones, and never more than 5 s.
      await page.evaluate(() => Promise.race([
        Promise.all([...document.images].filter(img => img.checkVisibility()).map(img => img.decode().catch(() => {}))),
        new Promise(resolve => setTimeout(resolve, 5000)),
      ]));
      const file = path.join(out, `${lang}-${width}.jpg`);
      await writeFile(file, await page.screenshot({ fullPage: true, type: 'jpeg', quality: 60 }));
      const height = await page.evaluate(() => document.documentElement.scrollHeight);
      console.log(`${lang} @${width}: ${path.relative(root, file)} (${height}px tall)`);
      await page.close();
    }
  }
} finally { await browser.close(); }
