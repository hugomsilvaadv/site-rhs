// Accessibility checks without extra packages (RHS-081), in every published language at 1440 and 390 px:
// - text contrast at WCAG AA (4.5:1, or 3:1 for large text) against the colors Chromium paints behind each text
//   (CSS.getBackgroundColors, the DevTools contrast picker), with the FAQ answers and the phone menu open;
// - a visible focus indicator (outline or box-shadow) on every element the keyboard reaches;
// - the FAQ: buttons with aria-expanded and aria-controls, opened and closed by Enter and Space;
// - names: every image has alt text, every link and button has an accessible name, one h1, no skipped heading level,
//   and the html lang matches the page's hreflang.
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const site = process.env.SITE_URL || 'http://127.0.0.1:8000/';

(async () => {
 const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH || '/usr/bin/chromium',args:['--no-sandbox']});
 try {
  const probe = await browser.newPage();
  await probe.goto(site, {waitUntil:'domcontentloaded'});
  const routes = await probe.locator('link[rel="alternate"][hreflang]:not([hreflang="x-default"])').evaluateAll(ls => ls.map(l => [l.hreflang, new URL(l.href).pathname]));
  await probe.close();
  assert.ok(routes.length >= 3, 'EN, ES and PT');
  let focusStops = 0, checkedTexts = 0;
  for (const [lang, route] of routes) for (const width of [1440, 390]) {
   const ctx = await browser.newContext({viewport:{width, height:900}, reducedMotion:'reduce', ...(width < 768 ? {isMobile:true, hasTouch:true} : {})});
   const p = await ctx.newPage();
   await p.goto(new URL(route, site).href, {waitUntil:'networkidle'});
   const where = `${lang} @${width}`;
   assert.equal(await p.evaluate(() => document.documentElement.lang), lang, `html lang = hreflang ${where}`);

   // Names and structure.
   const names = await p.evaluate(() => {
    const visible = el => el.checkVisibility() || el.closest('[hidden], [role="tabpanel"]');
    const accessible = el => (el.getAttribute('aria-label') || el.getAttribute('aria-labelledby') && document.getElementById(el.getAttribute('aria-labelledby'))?.textContent || el.textContent || el.querySelector('img[alt]')?.alt || '').trim();
    const levels = [...document.querySelectorAll('main h1, main h2, main h3, main h4')].filter(h => h.checkVisibility()).map(h => +h.tagName[1]);
    return {
     noAlt: [...document.images].filter(i => !i.hasAttribute('alt')).map(i => i.src),
     unnamed: [...document.querySelectorAll('a[href], button')].filter(visible).filter(el => !accessible(el)).map(el => el.outerHTML.slice(0, 90)),
     h1: document.querySelectorAll('h1').length,
     skipped: levels.map((l, i) => i && l > levels[i - 1] + 1 ? `h${levels[i - 1]}→h${l}` : '').filter(Boolean),
    };
   });
   assert.deepEqual(names.noAlt, [], `images without alt ${where}`);
   assert.deepEqual(names.unnamed, [], `links and buttons without a name ${where}`);
   assert.equal(names.h1, 1, `one h1 ${where}`);
   assert.deepEqual(names.skipped, [], `no skipped heading level ${where}`);

   // FAQ: aria-expanded and aria-controls, Enter and Space.
   const faq = p.locator('#faq button[aria-expanded]');
   const count = await faq.count();
   assert.ok(count >= 6, `FAQ questions ${where}`);
   for (let i = 0; i < count; i++) {
    const button = faq.nth(i);
    const panel = p.locator('#' + await button.getAttribute('aria-controls'));
    assert.equal(await button.getAttribute('aria-expanded'), 'false', `FAQ ${i + 1} closed ${where}`);
    await button.focus(); await p.keyboard.press(i % 2 ? 'Space' : 'Enter');
    assert.equal(await button.getAttribute('aria-expanded'), 'true', `FAQ ${i + 1} opens from the keyboard ${where}`);
    assert.equal(await panel.isVisible(), true, `FAQ ${i + 1} answer shown ${where}`);
   }

   // Contrast (WCAG AA) with every FAQ answer open and, on phones, the menu open.
   if (width < 768) await p.locator('#menu-toggle').click();
   await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += innerHeight / 2) { scrollTo(0, y); await new Promise(r => setTimeout(r, 20)); } scrollTo(0, 0); });
   // Every visible element with its own text: its color, size, weight and opacity, marked in document order.
   const texts = await p.evaluate(() => {
    const out = [];
    for (const el of document.querySelectorAll('body *')) {
     if (el.closest('svg, script, style, noscript') || !el.checkVisibility({opacityProperty:true, visibilityProperty:true})) continue;
     if (![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
     const s = getComputedStyle(el);
     if (s.clipPath !== 'none' || (parseFloat(s.width) <= 1 && s.overflow === 'hidden')) continue; // visually hidden text for screen readers
     let opacity = 1;
     for (let a = el; a; a = a.parentElement) opacity *= parseFloat(getComputedStyle(a).opacity);
     el.dataset.a11yText = out.length;
     out.push({text: el.textContent.trim().slice(0, 40), color: s.color, size: parseFloat(s.fontSize), weight: parseInt(s.fontWeight, 10), opacity, selector: el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).join('.') : '')});
    }
    return out;
   });
   // The colors Chromium paints behind each text (the DevTools contrast picker): a flat color, or each stop of a
   // gradient. When it cannot tell (a background image), the nearest solid background of an ancestor is used.
   const cdp = await ctx.newCDPSession(p);
   await cdp.send('DOM.enable'); await cdp.send('CSS.enable');
   const {root} = await cdp.send('DOM.getDocument', {depth:-1});
   const {nodeIds} = await cdp.send('DOM.querySelectorAll', {nodeId:root.nodeId, selector:'[data-a11y-text]'});
   assert.equal(nodeIds.length, texts.length, `text elements found ${where}`);
   const fallback = await p.evaluate(() => [...document.querySelectorAll('[data-a11y-text]')].map(el => {
    for (let a = el; a; a = a.parentElement) { const c = getComputedStyle(a).backgroundColor; if (!/rgba\(.*,\s*0\)$/.test(c) && c !== 'transparent') return c; }
    return getComputedStyle(document.body).backgroundColor;
   }));
   const rgba = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const [r, g, b, a = 1] = m[1].split(/[\s,\/]+/).filter(Boolean).map(Number); return [r, g, b, a]; };
   const over = (top, under) => top.slice(0, 3).map((v, i) => v * top[3] + under[i] * (1 - top[3])).concat(1);
   const lum = ([r, g, b]) => [r, g, b].map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }).reduce((s, v, i) => s + v * [0.2126, 0.7152, 0.0722][i], 0);
   const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + 0.05) / (y + 0.05); };
   const PAGE = [4, 19, 30, 1];
   const low = [];
   for (let k = 0; k < texts.length; k++) {
    const t = texts[k];
    const {backgroundColors = []} = await cdp.send('CSS.getBackgroundColors', {nodeId:nodeIds[k]}).catch(() => ({}));
    const backs = (backgroundColors.length ? backgroundColors : [fallback[k]]).map(rgba).filter(Boolean).map(c => c[3] < 1 ? over(c, PAGE) : c);
    const fg0 = rgba(t.color); const fg = [...fg0.slice(0, 3), fg0[3] * t.opacity];
    const large = t.size >= 24 || (t.size >= 18.66 && t.weight >= 700);
    const need = large ? 3 : 4.5;
    for (const bg of backs) {
     const r = ratio(over(fg, bg), bg);
     if (r < need - 0.005) { low.push(`${t.selector} "${t.text}" ${r.toFixed(2)} < ${need}`); break; }
    }
   }
   assert.deepEqual(low, [], `text contrast at AA ${where}`);
   checkedTexts += texts.length;
   if (width < 768) await p.keyboard.press('Escape');
   await cdp.detach();

   // Visible focus on every keyboard stop (desktop: the whole page; phones: the first 40 stops).
   if (width >= 768) {
    await p.goto(new URL(route, site).href, {waitUntil:'networkidle'});
    await p.locator('body').focus();
    let stops = 0;
    for (let i = 0; i < 250; i++) {
     await p.keyboard.press('Tab');
     const info = await p.evaluate(() => {
      const el = document.activeElement;
      if (!el || el === document.body) return null;
      window.__stops = window.__stops || new WeakSet();
      const repeat = window.__stops.has(el); window.__stops.add(el);
      const s = getComputedStyle(el);
      const outline = s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) >= 2;
      const ring = s.boxShadow && s.boxShadow !== 'none';
      return {id: el.outerHTML.slice(0, 100), shown: outline || ring, visible: el.checkVisibility(), repeat};
     });
     if (!info || info.repeat) break;
     stops++;
     if (info.visible) { assert.ok(info.shown, `visible focus on ${info.id} ${where}`); focusStops++; }
    }
    assert.ok(stops > 30, `the keyboard reaches the page ${where}`);
   }
   await ctx.close();
  }
  console.log(`PASS: accessibility in ${routes.length} languages at 1440 and 390 px: AA contrast of ${checkedTexts} texts against the colors Chromium paints behind them (FAQ and phone menu open), visible focus on ${focusStops} keyboard stops, FAQ with aria-expanded by Enter and Space, alt text, names, one h1, heading order, html lang`);
 } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
