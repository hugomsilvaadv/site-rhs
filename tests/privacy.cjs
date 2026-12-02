// The privacy policy page (RHS-079). Its drafts live in docs/web-studio/drafts/ and the page exists only while
// "privacyPage" is true in site.config.json. Even then the generator refuses a text that still has the draft notice or
// a placeholder in brackets, so an unreviewed policy never goes live. The pages, the footer link and the sitemap
// follow the flag. Python 3 and the staged site on port 8000 are needed.
const { spawnSync } = require('node:child_process');
const { readFileSync, existsSync } = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '..');
const site = process.env.SITE_URL || 'http://127.0.0.1:8000/';
const on = JSON.parse(readFileSync(path.join(root, 'site.config.json'), 'utf8')).privacyPage === true;

(async () => {
 // 1. The three drafts exist, one per language of the site.
 for (const code of ['en', 'es', 'pt']) assert.ok(existsSync(path.join(root, `docs/web-studio/drafts/privacy-${code}.md`)), `privacy draft ${code}`);

 // 2. The generator's guard, on synthetic texts in a temporary folder: a notice or a placeholder stops it, a
 //    reviewed text renders a page with its title and canonical address, and Markdown links stay links.
 const python = String.raw`
import sys, tempfile, pathlib
sys.path.insert(0, 'tools')
import render
tmp = pathlib.Path(tempfile.mkdtemp())
render.PRIVACY_PAGE, render.DRAFTS = True, tmp
cases = {
 'notice': '# Privacy policy\n\n> DRAFT for the owner (RHS-079).\n\nText.\n',
 'placeholder': '# Privacy policy\n\nRun by RHS Labs (CNPJ [CNPJ]).\n',
 'todo': '# Privacy policy\n\n[TO CONFIRM: the host.]\n',
}
for name, text in cases.items():
 (tmp / 'privacy-en.md').write_text(text, encoding='utf-8')
 try: render.privacy_href('en'); print(name, 'accepted')
 except SystemExit: print(name, 'refused')
(tmp / 'privacy-en.md').write_text('# Privacy policy\n\nRun by RHS Labs. See [the authority](https://www.gov.br/anpd).\n\n## Your rights\n\n- Access\n- Correction\n', encoding='utf-8')
print('reviewed', render.privacy_href('en'))
html = render.render_privacy('en')
print('h1', '<h1>Privacy policy</h1>' in html, 'canonical', '<link rel="canonical" href="/privacy/">' in html, 'link', '<a href="https://www.gov.br/anpd">the authority</a>' in html, 'list', '<ul><li>Access</li><li>Correction</li></ul>' in html)
render.PRIVACY_PAGE = False
print('off', render.privacy_href('en'))
`;
 const run = spawnSync('python3', ['-c', python], { cwd: root, encoding: 'utf8' });
 assert.equal(run.status, 0, run.stderr);
 const out = run.stdout;
 for (const name of ['notice', 'placeholder', 'todo']) assert.match(out, new RegExp(`^${name} refused$`, 'm'), `an unreviewed text (${name}) is refused`);
 assert.match(out, /^reviewed \/privacy\/$/m, 'a reviewed text gets its page');
 assert.match(out, /^h1 True canonical True link True list True$/m, 'the page has its title, canonical address, links and lists');
 assert.match(out, /^off None$/m, 'flag off: no page');

 // 3. The published site follows the flag: pages, footer link and sitemap.
 const routes = [...readFileSync(path.join(root, 'index.html'), 'utf8').matchAll(/<link rel="alternate" hreflang="(?!x-default)[^"]+" href="(\/[^"]*)"/g)].map(m => m[1]);
 assert.ok(routes.length >= 2, 'published routes');
 for (const route of routes) {
  const page = await (await fetch(new URL(route, site))).text();
  assert.equal(page.includes('class="rhs-privacy-link"'), on, `footer privacy link follows the flag on ${route}`);
  const legal = await fetch(new URL(route + 'privacy/', site));
  assert.equal(legal.status === 200, on, `${route}privacy/ is ${on ? 'published' : 'not published'}`);
  const file = path.join(root, route === '/' ? '' : route.slice(1), 'privacy/index.html');
  assert.equal(existsSync(file), on, `${route}privacy/ ${on ? 'rendered' : 'not rendered'} in the repository`);
  if (on) assert.ok(!/RHS-079|\[[A-ZÀ-Ý][A-ZÀ-Ý0-9 .,:/@-]{2,}[^\]]*\](?!\()/.test(await legal.text()), `no draft notice or placeholder on ${route}privacy/`);
 }
 const sitemap = path.join(root, 'public/sitemap.xml');
 if (existsSync(sitemap)) assert.equal(/\/privacy\//.test(readFileSync(sitemap, 'utf8')), on, 'sitemap follows the flag');
 console.log(`PASS: privacy page ${on ? 'published from reviewed texts' : 'off (drafts only)'}; the generator refuses unreviewed drafts; pages, footer link and sitemap follow the flag in ${routes.length} languages`);
})().catch(e => { console.error(e); process.exitCode = 1; });
