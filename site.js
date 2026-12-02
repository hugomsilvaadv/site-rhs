/* Progressive enhancement for the static language routes. Every visible string comes from the page. */
(() => {
 'use strict';
 document.documentElement.classList.add('rhs-js');
 // Published languages and their routes come from the page's hreflang links (any number of them).
 // Languages are keyed by their primary subtag, so "pt", "pt-BR" and "pt-br" are one language.
 const key = tag => String(tag || '').toLowerCase().split('-')[0];
 const routes = new Map([...document.querySelectorAll('link[rel="alternate"][hreflang]')]
  .filter(link => link.hreflang !== 'x-default').map(link => [key(link.hreflang), new URL(link.href, location.href).pathname]));
 const lang = key(document.documentElement.lang);
 const qs = new URLSearchParams(location.search);
 const requested = qs.has('lang') ? key(qs.get('lang')) : null;
 let preferred;
 try { preferred = key(localStorage.getItem('rhs-language')); } catch {}
 if (routes.has(requested) && requested !== lang) {
  try { localStorage.setItem('rhs-language', requested); } catch {}
  location.replace(routes.get(requested) + location.hash); return;
 }
 // An explicit language route wins over a stored preference; only the root may restore another language.
 if (routes.get(lang) === '/' && routes.has(preferred) && preferred !== lang && requested !== lang) {
  location.replace(routes.get(preferred) + location.hash); return;
 }
 document.querySelectorAll('[data-language]').forEach(link => link.addEventListener('click', () => {
  try { localStorage.setItem('rhs-language', link.dataset.language); } catch {}
 }));
 try { localStorage.setItem('rhs-language', lang); } catch {}
 const reduced = matchMedia('(prefers-reduced-motion: reduce)');

 const menu = document.getElementById('main-nav');
 const toggle = document.getElementById('menu-toggle');
 function closeMenu(returnFocus = false) {
  menu.classList.remove('open'); toggle.setAttribute('aria-expanded', 'false');
  document.documentElement.classList.remove('rhs-menu-open');
  toggle.setAttribute('aria-label', toggle.dataset.labelOpen);
  if (returnFocus) toggle.focus();
 }
 toggle.addEventListener('click', () => {
  const on = !menu.classList.contains('open'); menu.classList.toggle('open', on);
  document.documentElement.classList.toggle('rhs-menu-open', on);
  toggle.setAttribute('aria-expanded', String(on));
  toggle.setAttribute('aria-label', on ? toggle.dataset.labelClose : toggle.dataset.labelOpen);
 });
 menu.querySelectorAll('a').forEach(a => a.addEventListener('click', () => closeMenu()));
 document.addEventListener('keydown', e => { if (e.key === 'Escape' && menu.classList.contains('open')) closeMenu(true); });
 document.addEventListener('click', e => { if (!e.target.closest('header')) closeMenu(); });

 // WCAG 2.2.2: one control pauses the continuous orbit and its backlight.
 const motion = document.getElementById('motion-toggle');
 if (motion) motion.addEventListener('click', () => {
  const paused = motion.getAttribute('aria-pressed') !== 'true';
  document.documentElement.dataset.motion = paused ? 'paused' : 'running';
  motion.setAttribute('aria-pressed', String(paused));
  motion.textContent = paused ? motion.dataset.labelResume : motion.dataset.labelPause;
  document.dispatchEvent(new CustomEvent('rhs:motion', { detail: paused }));
 });

 // Product tour: ARIA tabs with automatic activation; #tour-<area> links open that area.
 const tour = document.querySelector('[data-tour]');
 if (tour) {
  const tabs = [...tour.querySelectorAll('[role="tab"]')];
  const panels = tabs.map(tab => document.getElementById(tab.getAttribute('aria-controls')));
  const select = (index, focus) => {
   tabs.forEach((tab, i) => {
    const on = i === index;
    tab.setAttribute('aria-selected', String(on)); tab.tabIndex = on ? 0 : -1; panels[i].hidden = !on;
   });
   if (focus) tabs[index].focus();
  };
  tabs.forEach((tab, i) => {
   tab.addEventListener('click', () => { select(i); history.replaceState(null, '', '#' + panels[i].id); });
   tab.addEventListener('keydown', e => {
    let next;
    if (e.key === 'ArrowRight' || e.key === 'ArrowDown') next = (i + 1) % tabs.length;
    if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') next = (i + tabs.length - 1) % tabs.length;
    if (e.key === 'Home') next = 0;
    if (e.key === 'End') next = tabs.length - 1;
    if (next !== undefined) { e.preventDefault(); select(next, true); }
   });
  });
  const fromHash = () => {
   const index = panels.findIndex(panel => '#' + panel.id === location.hash);
   if (index < 0) return;
   select(index);
   tour.scrollIntoView({ block: 'start', behavior: reduced.matches ? 'auto' : 'smooth' });
  };
  window.addEventListener('hashchange', fromHash);
  fromHash();
 }

 // Privacy information is a real disclosure, not a fabricated legal document.
 document.querySelectorAll('a[href="#privacy"]').forEach(a => a.addEventListener('click', () => { document.getElementById('privacy').open = true; }));
 if (location.hash === '#privacy') document.getElementById('privacy').open = true;

 // FAQ (RHS-077): each question opens and closes its own answer; without this script every answer stays open.
 document.querySelectorAll('.rhs-faq-q').forEach(button => {
  const answer = document.getElementById(button.getAttribute('aria-controls'));
  const set = open => { button.setAttribute('aria-expanded', String(open)); answer.hidden = !open; };
  set(false);
  button.addEventListener('click', () => set(button.getAttribute('aria-expanded') !== 'true'));
 });

 // Copy email (RHS-076): for visitors without an email app. Without this script the button stays hidden.
 const copyStatus = document.getElementById('rhs-copy-status');
 const copyText = async text => {
  try { await navigator.clipboard.writeText(text); return true; } catch {}
  try {
   const area = document.createElement('textarea');
   area.value = text; area.setAttribute('readonly', ''); area.style.cssText = 'position:fixed;top:0;left:0;opacity:0';
   document.body.append(area); area.select();
   const ok = document.execCommand('copy'); area.remove(); return ok;
  } catch { return false; }
 };
 document.querySelectorAll('button[data-copy]').forEach(button => {
  const label = button.querySelector('span');
  button.hidden = false;
  button.addEventListener('click', async () => {
   const ok = await copyText(button.dataset.copy);
   if (copyStatus) { copyStatus.textContent = ''; setTimeout(() => { copyStatus.textContent = ok ? copyStatus.dataset.done : copyStatus.dataset.failed; }, 50); }
   if (!ok) return;
   button.classList.add('is-copied'); label.textContent = button.dataset.done;
   clearTimeout(button.rhsTimer);
   button.rhsTimer = setTimeout(() => { button.classList.remove('is-copied'); label.textContent = button.dataset.label; }, 2500);
  });
 });

 // Floating WhatsApp button (phones only, site.css): tucked away while the hero's controls or badge pass through the
 // strip at the bottom of the screen where it sits, so it never covers them.
 const float = document.querySelector('.rhs-wa-float');
 const guarded = [...document.querySelectorAll('#home .carousel-controls, #home .carousel-disclosure')];
 if (float && guarded.length && 'IntersectionObserver' in window) {
  let observer;
  const seen = new Set();
  const watch = () => {
   if (observer) observer.disconnect();
   seen.clear();
   observer = new IntersectionObserver(entries => {
    entries.forEach(entry => (entry.isIntersecting ? seen.add(entry.target) : seen.delete(entry.target)));
    float.classList.toggle('is-tucked', seen.size > 0);
   }, { rootMargin: `-${Math.max(0, innerHeight - 96)}px 0px 0px 0px` });
   guarded.forEach(el => observer.observe(el));
  };
  watch();
  addEventListener('resize', watch);
 }
})();
