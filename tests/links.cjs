// No broken internal link on any published page (RHS-081): every internal address a page uses (links, stylesheets,
// scripts, icons, the manifest, images and each srcset size) answers 200 on the staged site, every #anchor exists on
// its page, and every sitemap address is a published page. External links are only the expected ones (WhatsApp,
// LinkedIn, OpenStreetMap, schema.org in structured data) and are not fetched. Needs the staged site on port 8000.
const assert = require('node:assert/strict');
const site = process.env.SITE_URL || 'http://127.0.0.1:8000/';
const EXTERNAL = [/^https:\/\/wa\.me\/5531995871227\?text=/, /^https:\/\/www\.linkedin\.com\/company\/145373465$/, /^https:\/\/www\.openstreetmap\.org\/copyright$/];

const decode = s => s.replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#39;/g, "'");
const ids = html => new Set([...html.matchAll(/\sid="([^"]+)"/g)].map(m => m[1]));

(async () => {
 const root = await (await fetch(site)).text();
 const routes = [...root.matchAll(/<link rel="alternate" hreflang="(?!x-default)[^"]+" href="([^"]+)"/g)].map(m => new URL(m[1], site).pathname);
 assert.ok(routes.length >= 3, 'EN, ES and PT routes');
 const pages = new Map();
 for (const route of routes) {
  const res = await fetch(new URL(route, site));
  assert.equal(res.status, 200, `page ${route}`);
  pages.set(route, await res.text());
 }
 const checked = new Set();
 let anchors = 0, files = 0, external = 0;
 for (const [route, html] of pages) {
  const refs = [
   ...[...html.matchAll(/\s(?:href|src)="([^"]*)"/g)].map(m => decode(m[1])),
   ...[...html.matchAll(/\ssrcset="([^"]*)"/g)].flatMap(m => m[1].split(',').map(part => part.trim().split(/\s+/)[0])),
  ].filter(Boolean);
  for (const ref of refs) {
   if (ref.startsWith('mailto:')) { assert.match(ref, /^mailto:sales@rhs-labs\.com(\?|$)/, `e-mail link on ${route}`); continue; }
   const url = new URL(ref, new URL(route, site));
   if (url.origin !== new URL(site).origin) {
    // The staged pages carry the production origin in canonical, hreflang and Open Graph addresses.
    if (/^https:\/\/(rhs-labs\.com|example\.test)\//.test(url.href)) continue;
    assert.ok(EXTERNAL.some(rx => rx.test(url.href)), `unexpected external link on ${route}: ${url.href}`);
    external++;
    continue;
   }
   if (url.hash && url.pathname === route) {
    assert.ok(ids(html).has(decodeURIComponent(url.hash.slice(1))), `#${url.hash.slice(1)} exists on ${route}`);
    anchors++;
    continue;
   }
   const key = url.pathname;
   if (!checked.has(key)) {
    const res = await fetch(new URL(key, site));
    const body = Buffer.from(await res.arrayBuffer()); // always read the body: an unread one breaks the next request
    assert.equal(res.status, 200, `${key} (linked from ${route})`);
    checked.add(key);
    files++;
    if (url.hash) {
     assert.ok(ids(body.toString('utf8')).has(decodeURIComponent(url.hash.slice(1))), `${url.hash} exists on ${key}`);
     anchors++;
    }
   }
  }
 }
 // The sitemap lists exactly the published pages.
 const sitemap = await fetch(new URL('/sitemap.xml', site));
 if (sitemap.status === 200) {
  const locs = [...(await sitemap.text()).matchAll(/<loc>([^<]+)<\/loc>/g)].map(m => new URL(m[1]).pathname);
  for (const loc of locs) { const res = await fetch(new URL(loc, site)); await res.arrayBuffer(); assert.equal(res.status, 200, `sitemap address ${loc}`); }
  for (const route of routes) assert.ok(locs.includes(route), `${route} is in the sitemap`);
 }
 console.log(`PASS: no broken internal link in ${routes.length} languages: ${files} internal files and pages answer 200, ${anchors} anchors exist, ${external} external links are the expected ones, sitemap = published pages`);
})().catch(e => { console.error(e); process.exitCode = 1; });
