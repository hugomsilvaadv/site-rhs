// Before/after evidence per section: the published site (BEFORE_URL, e.g. main served locally) next to this
// branch (AFTER_URL), English at 1440 and 390 px, reduced motion so the hero is still; then each other area of
// this branch's tour, which shows one area at a time. JPEG to keep the repository light; an index in Markdown
// for STATUS.md and the pull request.
//   BEFORE_URL=http://127.0.0.1:8001/ AFTER_URL=http://127.0.0.1:8000/ node tools/qa/before-after.mjs
import { mkdir, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import { launch } from '../capture/lib.mjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const outDir = path.join(root, 'docs/web-studio/real-product-evidence/before-after');
const before = process.env.BEFORE_URL ?? 'http://127.0.0.1:8001/';
const after = process.env.AFTER_URL ?? 'http://127.0.0.1:8000/';
// [label (file names), section on the published site (or null), section on this branch (or null), the section's
// name on the published site, its name on this branch (as each page's kicker reads)], in this branch's order.
// Phase 8 (RHS-057): the published Payments and Intelligence sections are gone (their anchors now lead to How it
// works and Modules), the published process section (#how) compares with Getting started (#pilot), and the PAM
// back-office section is new.
const PAIRS = [
  ['hero', '#home', '#home', 'Hero', 'Hero'],
  ['tour', '#platform', '#platform', 'Platform overview', 'Sentinel (tour)'],
  ['how', '#payments', '#how', 'Payments & risk', 'How it works'],
  ['security', '#security', '#security', 'Built for control', 'Access & integration'],
  ['modules', '#modules', '#modules', 'Our products', 'Modules'],
  ['intelligence', '#intelligence', null, 'Connected intelligence', null],
  ['back-office', null, '#back-office', null, 'The PAM back-office'],
  ['pilot', '#how', '#pilot', 'From data to decisions', 'Getting started'],
  ['company', '#company', '#company', 'About RHS Labs', 'About RHS Labs'],
  ['contact', '#contact', '#contact', 'Get in touch', 'Get in touch'],
  ['footer', '.rhs-footer', '.rhs-footer', 'Footer', 'Footer'],
];
const WIDTHS = [1440, 390];

await mkdir(outDir, { recursive: true });
const browser = await launch();
const rows = [];
try {
  for (const width of WIDTHS) {
    const pages = {};
    for (const [key, url] of [['before', before], ['after', after]]) {
      const page = await browser.newPage({ viewport: { width, height: 1000 }, deviceScaleFactor: 1, reducedMotion: 'reduce', ...(width < 600 ? { isMobile: true, hasTouch: true } : {}) });
      await page.goto(url, { waitUntil: 'networkidle' });
      await page.evaluate(() => document.fonts.ready);
      await page.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 600) { scrollTo(0, y); await new Promise(r => setTimeout(r, 30)); } scrollTo(0, 0); });
      await page.waitForLoadState('networkidle');
      // Sticky header and skip link would otherwise be stitched into tall section captures.
      await page.addStyleTag({ content: 'header{position:static!important}.rhs-skip{display:none!important}' });
      pages[key] = page;
    }
    for (const [label, oldSel, newSel, mainName, branchName] of PAIRS) {
      const files = {};
      for (const [key, selector] of [['before', oldSel], ['after', newSel]]) {
        if (!selector || !(await pages[key].locator(selector).count())) { files[key] = null; continue; }
        const name = `${label}-${width}-${key}.jpg`;
        await writeFile(path.join(outDir, name), await pages[key].locator(selector).first().screenshot({ type: 'jpeg', quality: 72 }));
        files[key] = name;
      }
      rows.push({ label, main: mainName, branch: branchName, width, ...files });
      console.log(`${label} @${width}: ${files.before ?? '—'} | ${files.after ?? '—'}`);
    }
    // The tour shows one area at a time and the section capture above has the first one; each other area of this
    // branch after its tab is chosen, so every screen of the tour is in the evidence (the published site has none).
    const tabs = await pages.after.locator('#platform [role="tab"]').evaluateAll(els => els.map(el => el.id).filter(Boolean));
    for (const tab of tabs.slice(1)) {
      const key = tab.replace(/^tour-tab-/, '');
      await pages.after.locator('#' + tab).click();
      const panel = pages.after.locator('#tour-' + key);
      await panel.scrollIntoViewIfNeeded();
      await pages.after.waitForLoadState('networkidle');
      await panel.evaluate(el => Promise.all([...el.querySelectorAll('img')].map(img => img.decode().catch(() => {}))));
      const name = `tour-${key}-${width}-after.jpg`;
      await writeFile(path.join(outDir, name), await panel.screenshot({ type: 'jpeg', quality: 72 }));
      const area = (await pages.after.locator('#' + tab).innerText()).trim();
      rows.push({ label: `tour › ${key}`, main: null, branch: `Sentinel (tour) › ${area}`, width, before: null, after: name });
      console.log(`tour › ${key} @${width}: — | ${name}`);
    }
    for (const page of Object.values(pages)) await page.close();
  }
} finally { await browser.close(); }
const cell = (file, side) => file ? `![](before-after/${file})` : side === 'before' ? '— (new)' : '— (removed)';
// Name both sides when the section changed: "How it works (main: Payments & risk)".
const section = r => r.main && r.branch && r.main !== r.branch ? `${r.branch} (main: ${r.main})` : r.branch || `${r.main} (main only)`;
const table = ['| Section | Width | Before (main) | After (this branch) |', '|---|---|---|---|', ...rows.map(r => `| ${section(r)} | ${r.width} | ${cell(r.before, 'before')} | ${cell(r.after, 'after')} |`)].join('\n');
await writeFile(path.join(root, 'docs/web-studio/real-product-evidence/before-after.md'), `# Before / after by section\n\nBefore: \`main\` (published site). After: this branch. English, reduced motion. Generated by \`tools/qa/before-after.mjs\`.\n\n${table}\n`);
console.log('Index: docs/web-studio/real-product-evidence/before-after.md');
