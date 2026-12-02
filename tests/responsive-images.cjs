// Responsive product images (RHS-077, RHS-078). On phones (360 and 390 px) every visible product image is shown at
// least at 0.69 of its own size, so the screen's 13 px text stays at 9 px or more, and nothing is blown up beyond
// 1.3 times. On desktop the browser fetches a size close to what it shows (srcset works), never the 3200 px file
// for a column of 740 px. Removing srcset, sizes or a phone image must fail.
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const site = process.env.SITE_URL || 'http://127.0.0.1:8000/';
const READABLE = 9 / 13;

(async () => {
 const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH || '/usr/bin/chromium',args:['--no-sandbox']});
 try {
  const probe = await browser.newPage();
  await probe.goto(site, {waitUntil:'domcontentloaded'});
  const routes = await probe.locator('link[rel="alternate"][hreflang]:not([hreflang="x-default"])').evaluateAll(ls => ls.map(l => [l.hreflang, new URL(l.href).pathname]));
  await probe.close();
  let checked = 0;
  for (const [lang, route] of routes) for (const [width, dpr] of [[360, 3], [390, 3], [1440, 1], [1440, 2]]) {
   const ctx = await browser.newContext({viewport:{width, height:900}, deviceScaleFactor:dpr, ...(width < 768 ? {isMobile:true, hasTouch:true} : {})});
   const p = await ctx.newPage();
   await p.goto(new URL(route, site).href, {waitUntil:'networkidle'});
   const where = `${lang} @${width}×${dpr}`;
   // Every image a visitor can reach: scroll the page, then open each tour area.
   await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += innerHeight / 2) { scrollTo(0, y); await new Promise(r => setTimeout(r, 30)); } });
   const seen = [];
   const tabs = await p.locator('#platform [role="tab"]').count();
   for (let i = 0; i < tabs; i++) {
    await p.locator('#platform [role="tab"]').nth(i).click();
    seen.push(...await p.evaluate(async () => {
     const out = [];
     for (const img of [...document.querySelectorAll('.rhs-content img')].filter(i => i.checkVisibility())) {
      img.scrollIntoView({block:'center'}); await img.decode().catch(() => {});
      // The file the browser chose and every size of its family (img and picture sources).
      const sets = [img.getAttribute('srcset') || '', ...[...img.parentElement.querySelectorAll('source')].map(s => s.getAttribute('srcset') || '')]
       .flatMap(set => set.split(',').map(s => s.trim().split(/\s+/))).filter(([url]) => url).map(([url, w]) => ({url, w:parseInt(w, 10)}));
      const file = new URL(img.currentSrc).pathname;
      const chosen = sets.find(s => s.url === file);
      const base = url => url.replace(/(-\d+)?\.webp$/, '');
      const family = sets.filter(s => base(s.url) === base(file));
      const largest = Math.max(...family.map(s => s.w));
      out.push({file, chosen:chosen ? chosen.w : null, largest, shown:img.getBoundingClientRect().width, srcset:!!img.getAttribute('srcset'), sizes:!!img.getAttribute('sizes')});
     }
     return out;
    }));
   }
   const images = [...new Map(seen.map(i => [i.file, i])).values()];
   assert.ok(images.length > 0, `product images shown ${where}`);
   for (const img of images) {
    assert.ok(img.srcset && img.sizes && img.chosen, `srcset and sizes, and the chosen file is one of its sizes: ${img.file} ${where}`);
    const scale = img.shown / (img.largest / 2); // captures and crops are 2× pixels
    assert.ok(scale <= 1.3 + 1e-6, `not blown up beyond 1.3×: ${img.file} at ${scale.toFixed(2)} ${where}`);
    if (width < 768) assert.ok(scale >= READABLE - 1e-6, `readable on a phone (text at least 9 px): ${img.file} at ${scale.toFixed(2)} ${where}`);
    else assert.ok(img.chosen <= Math.max(img.shown * dpr * 2.2, 800), `srcset brings a size close to what is shown: ${img.file} (${img.chosen} px for ${Math.round(img.shown)} px at ${dpr}×) ${where}`);
    checked++;
   }
   await ctx.close();
  }
  console.log(`PASS: ${checked} product images in ${routes.length} languages: readable on phones (360 and 390 px, text at least 9 px), never blown up beyond 1.3×, and srcset sized to what desktop screens show`);
 } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
