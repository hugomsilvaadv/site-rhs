// Contact and conversion (RHS-076): in every published language, WhatsApp is in the contact card, the phone menu and a
// floating button on phones only, with the owner's number, the greeting in the page's language and no script of its
// own; the floating button never covers the hero's controls or badge; Copy email puts the address on the clipboard and
// says so (aria-live); on a phone, a contact channel is one tap away from any point of the page; the privacy note
// names WhatsApp as a third-party service. Removing or breaking any of these must fail.
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const site = process.env.SITE_URL || 'http://127.0.0.1:8000/';
const NUMBER = '5531995871227';
const GREETING = {
 en: "Hello RHS Labs, I'd like to learn about Sentinel for my operation.",
 es: 'Hola, RHS Labs. Me gustaría conocer Sentinel para mi operación.',
 pt: 'Olá, RHS Labs. Gostaria de conhecer o Sentinel para a minha operação.',
};
const checkWhatsApp = (href, code, where) => {
 const url = new URL(href);
 assert.equal(url.origin + url.pathname, `https://wa.me/${NUMBER}`, `${where}: the owner's number (${code})`);
 assert.equal(url.searchParams.get('text'), GREETING[code], `${where}: the greeting in the page's language (${code})`);
};
const visibleIn = (page, selector) => page.locator(selector).evaluateAll(els => els.filter(el => {
 const r = el.getBoundingClientRect(), s = getComputedStyle(el);
 if (!r.width || !r.height || s.visibility === 'hidden' || s.display === 'none' || +s.opacity === 0) return false;
 if (r.bottom <= 0 || r.top >= innerHeight || r.right <= 0 || r.left >= innerWidth) return false;
 const hit = document.elementFromPoint(Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2)), Math.min(innerHeight - 1, Math.max(0, r.top + r.height / 2)));
 return !!hit && (el === hit || el.contains(hit));
}).length);

(async () => {
 const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH || '/usr/bin/chromium',args:['--no-sandbox']});
 try {
  // The published languages come from the page itself, so a language is covered as soon as it is published.
  const probe = await browser.newPage();
  await probe.goto(site, {waitUntil:'domcontentloaded'});
  const routes = await probe.locator('link[rel="alternate"][hreflang]:not([hreflang="x-default"])').evaluateAll(ls => ls.map(l => [l.hreflang, new URL(l.href).pathname]));
  await probe.close();
  assert.ok(routes.length >= 2, 'published languages found');
  const labels = new Set();
  for (const [lang, route] of routes) {
   const code = lang.slice(0, 2);
   assert.ok(GREETING[code], `a greeting is expected for ${lang}`);
   const url = new URL(route, site).href;

   // No-script page: the copy buttons are hidden until site.js runs; WhatsApp links are plain links.
   const html = await (await fetch(url)).text();
   assert.ok(/<button[^>]*class="rhs-copy"[^>]*hidden/.test(html), `copy buttons hidden without the script (${code})`);
   assert.ok(!/<script[^>]+src="(?:https?:)?\/\//.test(html), `no third-party script (${code})`);

   // Desktop: WhatsApp next to "Request a demo" in the contact card; no floating button; not in the desktop header.
   const desk = await browser.newContext({viewport:{width:1440,height:900}, permissions:['clipboard-read','clipboard-write']});
   const page = await desk.newPage();
   const errors = []; page.on('pageerror', e => errors.push(e.message)); page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
   await page.goto(url, {waitUntil:'networkidle'});
   const card = page.locator('#contact .rhs-cta-group a');
   assert.deepEqual(await card.evaluateAll(as => as.map(a => a.dataset.cta)), ['demo', 'whatsapp', 'pilot'], `contact card: demo, then WhatsApp, then pilot (${code})`);
   const wa = page.locator('#contact a[data-cta="whatsapp"]');
   checkWhatsApp(await wa.getAttribute('href'), code, 'contact card');
   assert.equal(await wa.getAttribute('target'), '_blank', `WhatsApp opens apart (${code})`);
   assert.match(await wa.getAttribute('rel'), /noopener/, `WhatsApp link has rel=noopener (${code})`);
   assert.equal(await page.locator('.rhs-wa-float').isVisible(), false, `no floating button on desktop (${code})`);
   assert.equal(await page.locator('#main-nav .rhs-nav-whatsapp').isVisible(), false, `WhatsApp not in the desktop header (${code})`);
   assert.equal(await page.locator('header .nav-actions [data-cta="demo"]').count(), 1, `the header keeps Request a demo (${code})`);
   const privacy = await page.locator('#privacy').textContent();
   assert.ok(/WhatsApp/.test(privacy) && /Meta/.test(privacy), `the privacy note names WhatsApp as a Meta service (${code})`);

   // Copy email: clipboard, visible confirmation and the aria-live status line; then the label comes back.
   const copy = page.locator('#contact button[data-copy]');
   assert.equal(await copy.isVisible(), true, `Copy email shown with the script (${code})`);
   assert.equal(await page.locator('#pilot button[data-copy]').count(), 1, `Copy email next to the pilot e-mail button (${code})`);
   const label = await copy.textContent();
   await copy.click();
   await page.waitForTimeout(300);
   assert.equal(await page.evaluate(() => navigator.clipboard.readText()), 'sales@rhs-labs.com', `the address is on the clipboard (${code})`);
   const status = page.locator('#rhs-copy-status');
   assert.equal(await status.getAttribute('aria-live'), 'polite', `status line is aria-live (${code})`);
   assert.equal(await status.textContent(), await status.getAttribute('data-done'), `status says the address was copied (${code})`);
   assert.notEqual(await copy.textContent(), label, `the button confirms visibly (${code})`);
   await page.waitForTimeout(2700);
   assert.equal(await copy.textContent(), label, `the button label comes back (${code})`);
   assert.deepEqual(errors, [], `no browser errors on desktop (${code})`);
   await desk.close();

   // The floating button shows below 768 px only.
   for (const [width, shown] of [[767, true], [768, false]]) {
    const ctx = await browser.newContext({viewport:{width,height:900}});
    const p = await ctx.newPage();
    await p.goto(url + '#contact', {waitUntil:'networkidle'});
    assert.equal(await p.locator('.rhs-wa-float').isVisible(), shown, `floating button ${shown ? 'shown' : 'hidden'} at ${width} px (${code})`);
    await ctx.close();
   }

   // Phone: the menu has WhatsApp; the floating button has a translated label, the site's colours and the safe area;
   // it never covers the hero's controls or badge; a contact channel is always one tap away.
   const phone = await browser.newContext({viewport:{width:390,height:844}, isMobile:true, hasTouch:true});
   const m = await phone.newPage();
   await m.goto(url, {waitUntil:'networkidle'});
   await m.locator('#menu-toggle').click();
   await m.waitForTimeout(300); // the button fades out (0.2 s) when the menu opens
   const menuWa = m.locator('#main-nav .rhs-nav-whatsapp');
   assert.equal(await menuWa.isVisible(), true, `WhatsApp in the phone menu (${code})`);
   checkWhatsApp(await menuWa.getAttribute('href'), code, 'phone menu');
   assert.equal(await m.locator('.rhs-wa-float').isVisible(), false, `the floating button steps aside while the menu is open (${code})`);
   await m.locator('#menu-toggle').click();
   const float = m.locator('.rhs-wa-float');
   checkWhatsApp(await float.getAttribute('href'), code, 'floating button');
   const aria = await float.getAttribute('aria-label');
   assert.ok(aria && aria.includes('WhatsApp'), `floating button has a label (${code})`);
   labels.add(aria);
   const look = await float.evaluate(el => {
    const s = getComputedStyle(el);
    let bottom = '';
    for (const sheet of document.styleSheets) { try { for (const rule of sheet.cssRules) for (const inner of rule.cssRules || []) if (inner.selectorText === '.rhs-wa-float') bottom = inner.style.getPropertyValue('bottom') || bottom; } catch {} }
    return { background: s.backgroundColor, bottom };
   });
   assert.notEqual(look.background, 'rgb(37, 211, 102)', `the site's colours, not WhatsApp green (${code})`);
   assert.match(look.bottom, /safe-area-inset-bottom/, `respects the iOS safe area (${code})`);
   const height = await m.evaluate(() => document.documentElement.scrollHeight);
   for (let y = 0; y < height; y += 211) {
    await m.evaluate(top => scrollTo(0, top), y);
    await m.waitForTimeout(120);
    const overlap = await m.evaluate(() => {
     const f = document.querySelector('.rhs-wa-float');
     const s = getComputedStyle(f);
     if (s.visibility === 'hidden' || +s.opacity === 0) return false;
     const a = f.getBoundingClientRect();
     return [...document.querySelectorAll('#home .carousel-controls, #home .carousel-disclosure')].some(el => {
      const b = el.getBoundingClientRect();
      return a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;
     });
    });
    assert.equal(overlap, false, `the floating button does not cover the hero controls or badge at y=${y} (${code})`);
    const reachable = await visibleIn(m, '.rhs-wa-float, a[href^="https://wa.me/"], a[href^="mailto:"], button[data-copy]');
    assert.ok(reachable > 0, `a contact channel one tap away at y=${y} (${code})`);
   }
   await phone.close();
  }
  assert.equal(labels.size, routes.length, 'the floating button label is translated in each language');
  console.log(`PASS: WhatsApp (contact card, phone menu, floating button below 768 px) with the number and the greeting in ${routes.length} languages, no third-party script, Copy email with clipboard and aria-live, one-tap contact on phones, privacy note`);
 } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
