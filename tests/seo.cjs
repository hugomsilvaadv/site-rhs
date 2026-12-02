// Search and sharing metadata of every published page (RHS-081), read from the staged site on port 8000:
// - a title and a description per language with the buyer's words, the description at most 160 characters;
// - hreflang links reciprocal on every page, x-default to English, a canonical address to the page itself;
// - Open Graph and Twitter tags complete for WhatsApp and LinkedIn previews (title, description, a 1200×630 image,
//   its alt text, the address, the locale);
// - structured data: Organization (name, address, logo, LinkedIn) and SoftwareApplication (Sentinel, a business
//   application) with no rating, review, price or offer, and the FAQPage;
// - the apple-touch-icon (180×180 PNG) and a web app manifest whose icons exist at their stated sizes.
const assert = require('node:assert/strict');
const site = process.env.SITE_URL || 'http://127.0.0.1:8000/';
const KEYWORDS = {en: /fraud and risk control for (regulated )?betting operators/i, es: /antifraude para operadores de apuestas/i, pt: /antifraude para bets/i};

const attr = (html, pattern) => (html.match(pattern) || [])[1];
const meta = (html, key) => attr(html, new RegExp(`<meta (?:property|name)="${key}" content="([^"]*)"`));
const pngSize = buffer => { assert.equal(buffer.toString('hex', 0, 8), '89504e470d0a1a0a', 'PNG'); return [buffer.readUInt32BE(16), buffer.readUInt32BE(20)]; };
const get = async rel => { const res = await fetch(new URL(rel, site)); assert.equal(res.status, 200, rel); return res; };

(async () => {
 const root = await (await get('/')).text();
 const routes = [...root.matchAll(/<link rel="alternate" hreflang="(?!x-default)([^"]+)" href="([^"]+)"/g)].map(m => [m[1], new URL(m[2], site).pathname]);
 assert.ok(routes.length >= 3, 'EN, ES and PT');
 for (const [tag, route] of routes) {
  const html = await (await get(route)).text();
  const lang = tag.slice(0, 2), where = `(${tag})`;
  const title = attr(html, /<title>([^<]+)<\/title>/), description = meta(html, 'description');
  assert.match(title, KEYWORDS[lang], `title has the buyer's words ${where}`);
  assert.match(description, KEYWORDS[lang], `description has the buyer's words ${where}`);
  assert.ok(description.length <= 160, `description at most 160 characters (${description.length}) ${where}`);
  // Reciprocal hreflang, x-default to English, canonical to itself.
  const alternates = [...html.matchAll(/<link rel="alternate" hreflang="([^"]+)" href="([^"]+)"/g)].map(m => [m[1], new URL(m[2], site).pathname]);
  assert.deepEqual(alternates.filter(([t]) => t !== 'x-default'), routes, `hreflang set ${where}`);
  assert.deepEqual(alternates.find(([t]) => t === 'x-default'), ['x-default', '/'], `x-default is English ${where}`);
  assert.equal(new URL(attr(html, /<link rel="canonical" href="([^"]+)"/), site).pathname, route, `canonical ${where}`);
  // Sharing previews (WhatsApp, LinkedIn): Open Graph and Twitter tags.
  for (const key of ['og:type', 'og:site_name', 'og:title', 'og:description', 'og:image', 'og:image:alt', 'og:url', 'og:locale', 'twitter:card', 'twitter:image']) assert.ok(meta(html, key), `${key} ${where}`);
  assert.equal(meta(html, 'og:image:width'), '1200'); assert.equal(meta(html, 'og:image:height'), '630');
  assert.match(meta(html, 'og:image'), /^https:\/\//, `og:image is an absolute address ${where}`);
  assert.equal(new URL(meta(html, 'og:url')).pathname, route, `og:url ${where}`);
  assert.equal(meta(html, 'og:locale').slice(0, 2), lang, `og:locale ${where}`);
  await get(new URL(meta(html, 'og:image')).pathname);
  // Structured data.
  const blocks = [...html.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)].map(m => JSON.parse(m[1]));
  const graph = blocks.flatMap(b => b['@graph'] || [b]);
  const org = graph.find(n => n['@type'] === 'Organization');
  assert.ok(org, `Organization ${where}`);
  assert.equal(org.name, 'RHS Labs'); assert.equal(org.url, 'https://rhs-labs.com/');
  assert.deepEqual(org.sameAs, ['https://www.linkedin.com/company/145373465'], `LinkedIn ${where}`);
  assert.equal(org.address.addressCountry, 'BR');
  assert.equal(pngSize(Buffer.from(await (await get(new URL(org.logo).pathname)).arrayBuffer())).join('x'), '512x512', `logo ${where}`);
  const app = graph.find(n => n['@type'] === 'SoftwareApplication');
  assert.ok(app, `SoftwareApplication ${where}`);
  assert.equal(app.name, 'Sentinel'); assert.equal(app.applicationCategory, 'BusinessApplication');
  assert.equal(app.publisher['@id'], org['@id'], `the application is published by the organization ${where}`);
  assert.ok(!('inLanguage' in app), `no inLanguage on the application: it would state the software's language ${where}`);
  for (const invented of ['aggregateRating', 'review', 'offers', 'award', 'certification']) assert.ok(!(invented in app) && !(invented in org), `no ${invented} ${where}`);
  assert.ok(graph.some(n => n['@type'] === 'FAQPage'), `FAQPage ${where}`);
  // Icons and manifest.
  assert.equal(attr(html, /<link rel="apple-touch-icon" href="([^"]+)"/), '/assets/apple-touch-icon.png', `apple-touch-icon ${where}`);
  assert.equal(attr(html, /<link rel="manifest" href="([^"]+)"/), '/assets/site.webmanifest', `manifest ${where}`);
 }
 assert.deepEqual(pngSize(Buffer.from(await (await get('/assets/apple-touch-icon.png')).arrayBuffer())), [180, 180], 'apple-touch-icon 180×180');
 const manifest = await (await get('/assets/site.webmanifest')).json();
 assert.equal(manifest.start_url, '/'); assert.ok(manifest.name && manifest.short_name, 'manifest names');
 for (const icon of manifest.icons) assert.equal(pngSize(Buffer.from(await (await get(icon.src)).arrayBuffer())).join('x'), icon.sizes, `manifest icon ${icon.src}`);
 console.log(`PASS: search and sharing metadata in ${routes.length} languages: titles and descriptions with the buyer's words, reciprocal hreflang with x-default to English, Open Graph and Twitter tags, Organization and SoftwareApplication without rating or price, FAQPage, apple-touch-icon and manifest`);
})().catch(e => { console.error(e); process.exitCode = 1; });
