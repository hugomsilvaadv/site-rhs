"""Render the static language routes from one content source. No third-party build dependencies.

Languages are registered in LANGUAGES. Only the `published` ones are written and linked (hreflang,
language switchers, sitemap): a new language becomes a page by adding its copy here and in
sections.COPY, then publishing it. The approved hero and header fragments are the base; every
replacement must match exactly once, so a changed fragment fails loudly instead of silently.
"""
import json
from html import escape as esc
from pathlib import Path
from sections import CONTACT, COPY, LINKEDIN, check_structure, cta_link, faq_jsonld, icon, lower_page, mailto, whatsapp_href

ROOT = Path(__file__).resolve().parent.parent
HERO_STATE = ROOT / 'tools/capture/hero.json'  # written by tools/capture/hero-swap.mjs, the hero swap point
SITE_CONFIG = json.loads((ROOT / 'site.config.json').read_text(encoding='utf-8'))
# RHS-079: the privacy policy page, from the drafts in docs/web-studio/drafts/, is built only when this flag is on.
# It stays off until the owner, a lawyer, reviews the drafts.
PRIVACY_PAGE = SITE_CONFIG.get('privacyPage') is True
ORIGIN = SITE_CONFIG['productionOrigin'].rstrip('/')  # structured data needs absolute addresses
DRAFTS = ROOT / 'docs/web-studio/drafts'

LANGUAGES = {
 'en': {'path': '/', 'og_locale': 'en_US', 'label': 'EN', 'name': 'English', 'published': True},
 'es': {'path': '/es/', 'og_locale': 'es_ES', 'label': 'ES', 'name': 'Español', 'published': True},
 # RHS-080: Portuguese for Brazil, where the demo is set up (Pix, CPF). x-default stays English.
 'pt': {'path': '/pt/', 'og_locale': 'pt_BR', 'label': 'PT', 'name': 'Português', 'published': True, 'tag': 'pt-BR'},
}


def tag(code):
 """The language tag of a page (html lang, hreflang, the lang of its links): pt-BR for Portuguese, else the code."""
 return LANGUAGES[code].get('tag', code)

PAGE = {
 'en': {'title': 'RHS Labs Sentinel — Fraud and risk control for betting operators',
        'description': 'Fraud and risk control for betting operators: a risk score per transaction, '
                       'multi-account signals, alerts, ready-made rules and withdrawal recommendations.',
        'og_alt': 'RHS Labs Sentinel: risk and fraud control for regulated operators.',
        'nav': [['Platform', '#platform'], ['How it works', '#how'], ['Integration', '#security'], ['Modules', '#modules'], ['Back-office', '#back-office'], ['Pilot', '#pilot']],
        'skip': 'Skip to content', 'back_to_top': 'RHS Labs Sentinel — back to top', 'main_menu': 'Main menu',
        'open_navigation': 'Open navigation', 'close_navigation': 'Close navigation'},
 'pt': {'title': 'RHS Labs Sentinel — Antifraude para bets autorizadas',
        'description': 'Antifraude para bets autorizadas: controle de risco com score em cada transação, sinais '
                       'de multicontas, alertas, regras prontas e recomendações sobre saques.',
        'og_alt': 'RHS Labs Sentinel: controle de risco e fraude para operadoras reguladas.',
        'nav': [['Plataforma', '#platform'], ['Como funciona', '#how'], ['Integração', '#security'], ['Módulos', '#modules'], ['Back-office', '#back-office'], ['Piloto', '#pilot']],
        'skip': 'Pular para o conteúdo', 'back_to_top': 'RHS Labs Sentinel — voltar ao topo', 'main_menu': 'Menu principal',
        'open_navigation': 'Abrir navegação', 'close_navigation': 'Fechar navegação'},
 'es': {'title': 'RHS Labs Sentinel — Antifraude para operadores de apuestas',
        'description': 'Antifraude para operadores de apuestas: puntuación de riesgo por transacción, señales de '
                       'multicuenta, alertas, reglas predefinidas y recomendaciones de retiro.',
        'og_alt': 'RHS Labs Sentinel: control de riesgo y fraude para operadores regulados.',
        'nav': [['Plataforma', '#platform'], ['Cómo funciona', '#how'], ['Integración', '#security'], ['Módulos', '#modules'], ['Back-office', '#back-office'], ['Piloto', '#pilot']],
        'skip': 'Saltar al contenido', 'back_to_top': 'RHS Labs Sentinel — volver al inicio', 'main_menu': 'Menú principal',
        'open_navigation': 'Abrir navegación', 'close_navigation': 'Cerrar navegación'},
}

# Hero copy. The three images stay the approved concept art until product captures are approved
# and swapped in on purpose (tools/capture/hero-swap.mjs); the badge under the orbit says which.
HERO = {
 'en': {'section': 'Sentinel platform showcase', 'eyebrow': 'SENTINEL PLATFORM',
        'h1': 'See risk. Decide with confidence. <span>Stay&nbsp;ahead.</span>',  # kept together: no lone "ahead." on a line
        # RHS-077: the outcome first; every part is a screen of the demo (score per event, rules that fired, policy bands).
        'subtitle': 'Catch multi-accounting and risky withdrawals before you pay them out: '
                    'a risk score for every transaction, the signals behind it and a clear recommendation for your team.',
        'carousel': {'concept': 'Three concept illustrations of Sentinel', 'product': 'Three Sentinel screens'},
        'choose': 'Choose showcase screen', 'show': 'Show {name}', 'roledescription': 'carousel',
        'pause': 'Pause motion', 'resume': 'Resume motion',
        'badge': {'concept': ['ILLUSTRATIVE CONCEPT', 'SIMULATED DATA', 'NOT THE CURRENT PRODUCT'],
                  'product': ['AVAILABLE', 'PRODUCT UI', 'SYNTHETIC DATA']},
        'values': [['Transaction risk', 'A level and score for each event'],
                   ['Multi-account signals', 'Shared IP addresses, cookies and devices'],
                   ['Alerts', 'Triggers and review steps'],
                   ['Rules', 'Ready-made packages and basic rules']]},
 'pt': {'section': 'Apresentação da plataforma Sentinel', 'eyebrow': 'PLATAFORMA SENTINEL',
        'h1': 'Veja o risco. Decida com confiança. <span>Saia na&nbsp;frente.</span>',
        'subtitle': 'Identifique multicontas e saques de risco antes do pagamento: '
                    'um score de risco para cada transação, os sinais que o explicam e uma recomendação clara para a sua equipe.',
        'carousel': {'concept': 'Três ilustrações conceituais do Sentinel', 'product': 'Três telas do Sentinel'},
        'choose': 'Escolher uma tela', 'show': 'Mostrar {name}', 'roledescription': 'carrossel',
        'pause': 'Pausar animação', 'resume': 'Retomar animação',
        'badge': {'concept': ['CONCEITO ILUSTRATIVO', 'DADOS SIMULADOS', 'NÃO É O PRODUTO ATUAL'],
                  'product': ['DISPONÍVEL', 'INTERFACE DO PRODUTO', 'DADOS SINTÉTICOS']},
        'values': [['Risco das transações', 'Um nível e um score por evento'],
                   ['Sinais de multicontas', 'Endereços IP, cookies e dispositivos compartilhados'],
                   ['Alertas', 'Gatilhos e etapas de análise'],
                   ['Regras', 'Pacotes prontos e regras básicas']]},
 'es': {'section': 'Presentación de la plataforma Sentinel', 'eyebrow': 'PLATAFORMA SENTINEL',
        'h1': 'Vea el riesgo. Decida con confianza. <span>Anticípese.</span>',
        'subtitle': 'Detecte multicuentas y retiros de riesgo antes de pagarlos: '
                    'una puntuación de riesgo para cada transacción, las señales que la explican y una recomendación clara para su equipo.',
        'carousel': {'concept': 'Tres ilustraciones conceptuales de Sentinel', 'product': 'Tres pantallas de Sentinel'},
        'choose': 'Elegir una pantalla', 'show': 'Mostrar {name}', 'roledescription': 'carrusel',
        'pause': 'Pausar movimiento', 'resume': 'Reanudar movimiento',
        'badge': {'concept': ['CONCEPTO ILUSTRATIVO', 'DATOS SIMULADOS', 'NO ES EL PRODUCTO ACTUAL'],
                  'product': ['DISPONIBLE', 'INTERFAZ DEL PRODUCTO', 'DATOS SINTÉTICOS']},
        'values': [['Riesgo de las transacciones', 'Un nivel y una puntuación por evento'],
                   ['Señales de multicuenta', 'Direcciones IP, cookies y dispositivos compartidos'],
                   ['Alertas', 'Disparadores y pasos de revisión'],
                   ['Reglas', 'Paquetes listos para usar y reglas básicas']]},
}

# The approved V6 concept images: kept byte for byte (integrity manifest) until the swap.
HERO_CONCEPT = [
 {'src': '/assets/dashboard-1.webp',
  'name': {'en': 'Operations overview (concept)', 'es': 'Vista de operaciones (concepto)', 'pt': 'Visão das operações (conceito)'},
  'alt': {'en': 'Concept illustration, not the current product: an operations dashboard with simulated data.',
          'es': 'Ilustración conceptual, no el producto actual: un panel de operaciones con datos simulados.',
          'pt': 'Ilustração conceitual, não o produto atual: um painel de operações com dados simulados.'}},
 {'src': '/assets/dashboard-2.webp',
  'name': {'en': 'Investigation workspace (concept)', 'es': 'Espacio de investigación (concepto)', 'pt': 'Espaço de investigação (conceito)'},
  'alt': {'en': 'Concept illustration, not the current product: an investigation dashboard with simulated data.',
          'es': 'Ilustración conceptual, no el producto actual: un panel de investigación con datos simulados.',
          'pt': 'Ilustração conceitual, não o produto atual: um painel de investigação com dados simulados.'}},
 {'src': '/assets/dashboard-3.webp',
  'name': {'en': 'Payments overview (concept)', 'es': 'Vista de pagos (concepto)', 'pt': 'Visão de pagamentos (conceito)'},
  'alt': {'en': 'Concept illustration, not the current product: a payments dashboard with simulated data.',
          'es': 'Ilustración conceptual, no el producto actual: un panel de pagos con datos simulados.',
          'pt': 'Ilustração conceitual, não o produto atual: um painel de pagamentos com dados simulados.'}},
]
# Sentinel captures for the swap, front panel first (see tools/capture/hero-swap.mjs).
HERO_PRODUCT = [
 {'screen': 'sentinel-transactions',
  'name': {'en': 'Transactions', 'es': 'Transacciones', 'pt': 'Transações'},
  'alt': {'en': 'Sentinel: transaction list with risk levels and scores, with synthetic data.',
          'es': 'Sentinel: lista de transacciones con niveles y puntuaciones de riesgo, con datos sintéticos.',
          'pt': 'Sentinel: lista de transações com níveis e scores de risco, com dados sintéticos.'}},
 {'screen': 'sentinel-alerts',
  'name': {'en': 'Alerts', 'es': 'Alertas', 'pt': 'Alertas'},
  'alt': {'en': 'Sentinel: alert queue with synthetic alerts.',
          'es': 'Sentinel: cola de alertas con alertas sintéticas.',
          'pt': 'Sentinel: fila de alertas com alertas sintéticos.'}},
 {'screen': 'sentinel-rules',
  'name': {'en': 'Rules', 'es': 'Reglas', 'pt': 'Regras'},
  'alt': {'en': 'Sentinel: basic rules with ready-made packages and rule categories.',
          'es': 'Sentinel: reglas básicas con paquetes listos para usar y categorías de reglas.',
          'pt': 'Sentinel: regras básicas com pacotes prontos e categorias de regras.'}},
]

VALUE_ICONS = ['<path d="M4 18a8 8 0 1 1 16 0M12 18l4-6"/>',
               '<path d="m12 4-8 15h16ZM12 4v11M4 19l8-4 8 4"/><circle cx="12" cy="4" r="2"/><circle cx="4" cy="19" r="2"/><circle cx="20" cy="19" r="2"/><circle cx="12" cy="15" r="2"/>',
               '<path d="M6 16v-5a6 6 0 0 1 12 0v5l2 2H4Z"/><path d="M10 20a2 2 0 0 0 4 0"/>',
               '<path d="M4 6h10M4 12h16M4 18h7"/><circle cx="17" cy="6" r="2"/><circle cx="14" cy="18" r="2"/>']

V6_HERO = {  # strings of the approved fragment that the copy replaces (each must occur exactly once)
 'h1': '<h1>See risk. Stop fraud. <span>Stay ahead.</span></h1>',
 'subtitle': '<p class="hero-subtitle">Connected intelligence across payments, identities, devices and accounts — designed for confident operational decisions.</p>',
 'section': 'aria-label="Sentinel platform showcase"',
 'eyebrow': '<span class="hero-eyebrow">RHS LABS &nbsp;/&nbsp; SENTINEL PLATFORM</span>',
 'cta_primary': '<a class="btn" href="#contact">Discuss a pilot <span aria-hidden="true">↗</span></a>',
 'cta_secondary': '<a class="btn alt" href="#platform">Explore the platform</a>',
 'carousel': 'aria-label="Three illustrative Sentinel interfaces"',
 'roledescription': 'aria-roledescription="carousel"',
 'choose': 'aria-label="Choose showcase screen"',
 'dots_close': '</div>\n    </div>\n    <p class="screen-name"',
 'title': '<p class="screen-name" id="showcase-title">01 &nbsp; / &nbsp; Operations Control Center</p>',
 'badge': '<div class="carousel-disclosure">PLATFORM IN DEVELOPMENT &nbsp;·&nbsp; ILLUSTRATIVE INTERFACES &nbsp;·&nbsp; SIMULATED DATA</div>',
 'panels': [
  ('<figure class="product-screen" data-index="0" aria-label="Operations Control Center"><div class="screen-art"><img src="/assets/dashboard-1.webp" width="1586" height="992" alt="Illustrative Sentinel Operations Control Center dashboard with inbound and outbound transactions, risk alerts, approvals and account clusters" fetchpriority="high"></div></figure>',
   '<button class="carousel-dot is-current" data-showcase="0" type="button" aria-label="Show Operations Control Center" aria-current="true"></button>'),
  ('<figure class="product-screen" data-index="1" aria-label="Multi-account Investigation"><div class="screen-art"><img src="/assets/dashboard-2.webp" width="1586" height="992" alt="Illustrative investigation dashboard showing linked accounts, shared devices, account statuses and risk alerts" decoding="async"></div></figure>',
   '<button class="carousel-dot" data-showcase="1" type="button" aria-label="Show Multi-account Investigation"></button>'),
  ('<figure class="product-screen" data-index="2" aria-label="Payments and Risk Overview"><div class="screen-art"><img src="/assets/dashboard-3.webp" width="1586" height="992" alt="Illustrative financial operations dashboard showing deposits, withdrawals, transaction review queues and compliance flags" decoding="async"></div></figure>',
   '<button class="carousel-dot" data-showcase="2" type="button" aria-label="Show Payments and Risk Overview"></button>'),
 ],
 'values': ['<svg viewBox="0 0 24 24"><path d="m14 2-9 12h7l-2 8 9-12h-7z"/></svg></span><span><b>Connected intelligence</b><small>Signals across operations</small>',
            '<svg viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="6" rx="2"/><rect x="3" y="13" width="18" height="8" rx="2"/><path d="M7 6h3M7 17h3"/></svg></span><span><b>Unified visibility</b><small>Accounts, devices and payments</small>',
            '<svg viewBox="0 0 24 24"><path d="M12 22s9-4 9-11V5l-9-3-9 3v6c0 7 9 11 9 11z"/><path d="m9 12 2 2 4-4"/></svg></span><span><b>Traceable investigations</b><small>Context with each decision</small>',
            '<svg viewBox="0 0 24 24"><path d="M3 20h18M6 16V9m6 7V4m6 12v-5"/></svg></span><span><b>Built for control</b><small>Modular, policy-led workflows</small>'],
}
V6_HEADER = {
 'back_to_top': 'aria-label="RHS Labs — Back to top"',
 'main_menu': 'aria-label="Main menu"',
 'open_navigation': 'aria-label="Open navigation"',
 'languages': '<span class="lang"><a href="/" data-language="en" lang="en" aria-label="English">EN</a> · <a href="/es/" data-language="es" lang="es" aria-label="Español">ES</a></span>',
 'nav_close': '</nav>',
 'cta': '<a class="btn sm" href="#contact">Discuss a pilot ↗</a>',
 'links': '<a href="#platform">Platform</a><a href="#modules">Solutions</a><a href="#use-cases">Use Cases</a><a href="#security">Security</a><a href="#company">Company</a>',
}


def shape(value):
 """Structure of a copy value (keys, list lengths, nesting) without the words, to compare languages."""
 if isinstance(value, dict):
  return {key: shape(item) for key, item in value.items()}
 if isinstance(value, (list, tuple)):
  return [shape(item) for item in value]
 return 'text'


def check_parity(codes=None):
 """Every published language must carry the same copy structure as English (EN/ES parity)."""
 for code in codes or published():
  for name, table in (('PAGE', PAGE), ('HERO', HERO), ('COPY', COPY)):
   if code not in table or shape(table[code]) != shape(table['en']):
    raise ValueError(f'{name} copy for {code!r} does not match the English structure')
  for item in HERO_CONCEPT + HERO_PRODUCT:
   if code not in item['name'] or code not in item['alt']:
    raise ValueError(f'hero image text missing for {code!r}')
 check_structure()


def published():
 return [code for code, language in LANGUAGES.items() if language['published']]


def replace_once(text, old, new):
 count = text.count(old)
 if count != 1:
  raise ValueError(f'expected exactly one occurrence, found {count}: {old[:70]}')
 return text.replace(old, new)


def hero_state():
 return json.loads(HERO_STATE.read_text(encoding='utf-8')) if HERO_STATE.exists() else {'active': False}


def hero_file_exists(rel):
 return (ROOT / rel).exists()


def hero_panels(state):
 """The three orbit images: the concept art until the deliberate swap, then the clean 1586×992 copies of
 the real captures (assets/hero/<screen>.webp), front panel first."""
 if not (state or {}).get('active'):
  return 'concept', [dict(item, src=item['src'], width=1586, height=992) for item in HERO_CONCEPT]
 panels = []
 for item in HERO_PRODUCT:
  rel = f'assets/hero/{item["screen"]}.webp'
  if not hero_file_exists(rel):
   raise ValueError('hero swap is on but the capture copy is missing: ' + rel)
  panels.append(dict(item, src='/' + rel, width=1586, height=992))
 return 'product', panels


def language_links(code, cls=None):
 links = [f'<a href="{LANGUAGES[c]["path"]}" data-language="{c}" lang="{tag(c)}" aria-label="{LANGUAGES[c]["name"]}"'
          + (' aria-current="page"' if c == code and cls else '') + f'>{LANGUAGES[c]["label"]}</a>' for c in published()]
 return links


def render_hero(code, state):
 h, v = HERO[code], V6_HERO
 kind, panels = hero_panels(state)
 html = (ROOT / 'assets/hero-v6-fragment.html').read_text(encoding='utf-8')
 html = replace_once(html, v['h1'], f'<h1>{h["h1"]}</h1>')
 html = replace_once(html, v['subtitle'], f'<p class="hero-subtitle">{h["subtitle"]}</p>')
 html = replace_once(html, v['section'], f'aria-label="{esc(h["section"])}"')
 html = replace_once(html, v['eyebrow'], f'<span class="hero-eyebrow">RHS LABS &nbsp;/&nbsp; {esc(h["eyebrow"])}</span>')
 # Primary CTA: a pre-filled demo e-mail; secondary: how a pilot works (its own e-mail is there).
 cta = COPY[code]['cta']
 html = replace_once(html, v['cta_primary'], f'<a class="btn" href="{esc(mailto(code, "demo"))}" data-cta="demo">{cta["demo"]}<span class="rhs-sr"> {cta["opens"]}</span> <span aria-hidden="true">↗</span></a>')
 html = replace_once(html, v['cta_secondary'], f'<a class="btn alt" href="#pilot">{cta["pilot"]}</a>')
 html = replace_once(html, v['carousel'], f'aria-label="{esc(h["carousel"][kind])}"')
 html = replace_once(html, v['roledescription'], f'aria-roledescription="{h["roledescription"]}"')
 html = replace_once(html, v['choose'], f'aria-label="{esc(h["choose"])}"')
 # WCAG 2.2.2: the continuous orbit gets a pause control beside the dots (it also pauses the backlight).
 html = replace_once(html, v['dots_close'], f'</div>\n      <button class="carousel-pause" id="motion-toggle" type="button" aria-pressed="false" data-label-pause="{esc(h["pause"])}" data-label-resume="{esc(h["resume"])}">{h["pause"]}</button>\n    </div>\n    <p class="screen-name"')
 names = [panel['name'][code] for panel in panels]
 # No data-suffix: the caption is the screen alone, without "CONTINUOUS 3D ORBIT" (RHS-071); hero-v6.js adds a suffix only when it is set.
 html = replace_once(html, v['title'], f'<p class="screen-name" id="showcase-title">01 &nbsp; / &nbsp; {esc(names[0])}</p>')
 html = replace_once(html, v['badge'], '<div class="carousel-disclosure" data-hero-images="' + kind + '">' + ' &nbsp;·&nbsp; '.join(h['badge'][kind]) + '</div>')
 for index, ((figure, dot), panel) in enumerate(zip(v['panels'], panels)):
  # The front image is fetched first; the two side images wait (low priority) so the headline's font and the
  # stylesheets are not starved on slow connections. Same bytes, same orbit.
  loading = 'fetchpriority="high"' if index == 0 else 'decoding="async" fetchpriority="low"'
  html = replace_once(html, figure, f'<figure class="product-screen" data-index="{index}" aria-label="{esc(panel["name"][code])}"><div class="screen-art"><img src="{panel["src"]}" width="{panel["width"]}" height="{panel["height"]}" alt="{esc(panel["alt"][code])}" {loading}></div></figure>')
  current = ' is-current' if index == 0 else ''
  aria_current = ' aria-current="true"' if index == 0 else ''
  html = replace_once(html, dot, f'<button class="carousel-dot{current}" data-showcase="{index}" type="button" aria-label="{esc(h["show"].format(name=panel["name"][code]))}"{aria_current}></button>')
 for old, icon, (title, text) in zip(v['values'], VALUE_ICONS, h['values']):
  html = replace_once(html, old, f'<svg viewBox="0 0 24 24">{icon}</svg></span><span><b>{title}</b><small>{text}</small>')
 return html, panels


def render_header(code):
 p, v = PAGE[code], V6_HEADER
 html = (ROOT / 'assets/header-fragment.html').read_text(encoding='utf-8')
 html = replace_once(html, v['back_to_top'], f'aria-label="{esc(p["back_to_top"])}"')
 html = replace_once(html, v['main_menu'], f'aria-label="{esc(p["main_menu"])}"')
 html = replace_once(html, v['open_navigation'], f'aria-label="{esc(p["open_navigation"])}" data-label-open="{esc(p["open_navigation"])}" data-label-close="{esc(p["close_navigation"])}"')
 html = replace_once(html, v['languages'], '<span class="lang">' + ' · '.join(language_links(code)) + '</span>')
 # WhatsApp in the phone menu only (RHS-076); the desktop header keeps the demo button alone.
 whatsapp = f'<a class="rhs-nav-whatsapp" href="{esc(whatsapp_href(code))}" target="_blank" rel="noopener noreferrer" data-cta="whatsapp-menu">{icon("whatsapp")}WhatsApp<span class="rhs-sr"> {COPY[code]["cta"]["whatsapp_opens"]}</span></a>'
 html = replace_once(html, v['nav_close'], whatsapp + '<span class="rhs-mobile-language">' + ' · '.join(language_links(code)) + '</span></nav>')
 cta = COPY[code]['cta']
 html = replace_once(html, v['cta'], f'<a class="btn sm" href="{esc(mailto(code, "demo"))}" data-cta="demo">{cta["demo_short"]}<span class="rhs-sr"> {cta["opens"]}</span> <span aria-hidden="true">↗</span></a>')
 html = replace_once(html, v['links'], ''.join(f'<a href="{href}">{label}</a>' for label, href in p['nav']))
 return html


def render(code, state=None):
 state = hero_state() if state is None else state
 language, p = LANGUAGES[code], PAGE[code]
 hero, panels = render_hero(code, state)
 header = render_header(code)
 hero_kind = 'product' if (state or {}).get('active') else 'concept'
 languages = ''.join(f'<a href="{LANGUAGES[c]["path"]}" data-language="{c}" lang="{tag(c)}" aria-label="{LANGUAGES[c]["name"]}"' + (' aria-current="page"' if c == code else '') + f'>{LANGUAGES[c]["label"]}</a>' for c in published())
 og_image = f'/assets/og-image-{code}.jpg' if (ROOT / f'assets/og-image-{code}.jpg').exists() else '/assets/og-image-en.jpg'
 locale_alternates = ''.join(f'<meta property="og:locale:alternate" content="{LANGUAGES[c]["og_locale"]}">' for c in published() if c != code)
 alternates = ''.join(f'<link rel="alternate" hreflang="{tag(c)}" href="{LANGUAGES[c]["path"]}">' for c in published())
 return f'''<!DOCTYPE html>
<html lang="{tag(code)}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><meta name="theme-color" content="#0A1426">
<title>{p['title']}</title><meta name="description" content="{p['description']}">
<link rel="canonical" href="{language['path']}">{alternates}<link rel="alternate" hreflang="x-default" href="/">
<meta property="og:type" content="website"><meta property="og:site_name" content="RHS Labs"><meta property="og:title" content="{p['title']}"><meta property="og:description" content="{p['description']}"><meta property="og:locale" content="{language['og_locale']}">{locale_alternates}<meta property="og:image" content="{og_image}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{esc(p['og_alt'])}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{og_image}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/assets/apple-touch-icon.png"><link rel="manifest" href="/assets/site.webmanifest"><link rel="preload" href="{panels[0]['src']}" as="image" fetchpriority="high">
<link rel="preload" href="/assets/fonts/sora-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="/assets/fonts/dm-sans-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/fonts.css"><link rel="stylesheet" href="/assets/hero-v6.css"><link rel="stylesheet" href="/site.css">
<script src="/site.js" defer></script><script src="/assets/hero-v6.js" defer></script>
<script type="application/ld+json">{site_jsonld(code)}</script>
<script type="application/ld+json">{faq_jsonld(code)}</script>
</head><body><a class="rhs-skip" href="#platform">{p['skip']}</a>
{header}<main>{hero}
{lower_page(code, languages, hero_kind, privacy_href(code))}</main></body></html>'''


def site_jsonld(code):
 """Organization and SoftwareApplication structured data (RHS-081): only facts the page states. No rating,
 review, price or offer: none exists to show."""
 org = f'{ORIGIN}/#organization'
 data = {'@context': 'https://schema.org', '@graph': [
  {'@type': 'Organization', '@id': org, 'name': 'RHS Labs', 'url': f'{ORIGIN}/', 'logo': f'{ORIGIN}/assets/icon-512.png',
   'email': CONTACT, 'sameAs': [LINKEDIN], 'address': {'@type': 'PostalAddress', 'addressCountry': 'BR'}},
  {'@type': 'SoftwareApplication', '@id': f'{ORIGIN}/#sentinel', 'name': 'Sentinel', 'applicationCategory': 'BusinessApplication',
   'operatingSystem': 'Web', 'description': PAGE[code]['description'], 'url': ORIGIN + LANGUAGES[code]['path'],
   'publisher': {'@id': org}}]}  # no inLanguage: on an application it would state the software's language, not the page's
 return json.dumps(data, ensure_ascii=False).replace('</', '<\\/')


def unreviewed(text):
 """What still marks a privacy text as a draft: the RHS-079 draft notice and placeholders in capitals between
 brackets, such as [CNPJ] or [TO CONFIRM: ...]. Markdown links, [text](url), are not placeholders."""
 import re
 marks = ['draft notice (RHS-079)'] if any(line.startswith('> ') and 'RHS-079' in line for line in text.splitlines()) else []
 return marks + re.findall(r'\[[A-ZÀ-Ý][A-ZÀ-Ý0-9 .,:/@-]{2,}[^\]]*\](?!\()', text)


def privacy_href(code):
 draft = DRAFTS / f'privacy-{code}.md'
 if not (PRIVACY_PAGE and draft.exists()):
  return None
 # Turning the flag on never publishes an unreviewed draft: the owner fills the placeholders and removes the notice first.
 left = unreviewed(draft.read_text(encoding='utf-8'))
 if left:
  where = draft.relative_to(ROOT).as_posix() if draft.is_relative_to(ROOT) else draft.as_posix()
  raise SystemExit(f'"privacyPage" is on, but {where} is still a draft: {", ".join(left[:6])}. Nothing was rendered.')
 return LANGUAGES[code]['path'] + 'privacy/'


def inline(text):
 """Bold, inline code and links of the drafts' Markdown, after escaping."""
 import re
 text = esc(text, quote=False)
 text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
 text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
 return re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+|/[^)\s]*)\)', r'<a href="\2">\1</a>', text)


def markdown(source):
 """The small Markdown subset of the drafts: headings, paragraphs, lists and quotes."""
 html, para, items = [], [], []
 def flush():
  if para: html.append('<p>' + inline(' '.join(para)) + '</p>'); para.clear()
  if items: html.append('<ul>' + ''.join(f'<li>{inline(i)}</li>' for i in items) + '</ul>'); items.clear()
 for line in source.splitlines():
  s = line.strip()
  if not s: flush(); continue
  if s.startswith('#'):
   flush(); level = len(s) - len(s.lstrip('#')); html.append(f'<h{level}>{inline(s[level:].strip())}</h{level}>'); continue
  if s.startswith('- '): para and flush(); items.append(s[2:]); continue
  if s.startswith('> '): flush(); html.append('<blockquote><p>' + inline(s[2:]) + '</p></blockquote>'); continue
  if items: items[-1] += ' ' + s
  else: para.append(s)
 flush()
 return '\n'.join(html)


def render_privacy(code):
 language, p = LANGUAGES[code], PAGE[code]
 body = markdown((DRAFTS / f'privacy-{code}.md').read_text(encoding='utf-8'))
 title = COPY[code]['footer']['privacy_page']
 return f'''<!DOCTYPE html>
<html lang="{tag(code)}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><meta name="theme-color" content="#0A1426">
<title>{esc(title)} — RHS Labs</title><link rel="canonical" href="{language['path']}privacy/">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/assets/fonts.css"><link rel="stylesheet" href="/site.css">
</head><body class="rhs-legal-page"><header class="rhs-legal-header"><div><a href="{language['path']}">RHS Labs <em>/ Sentinel</em></a></div></header>
<main class="rhs-legal">{body}</main></body></html>'''


def privacy_file(code):
 path = LANGUAGES[code]['path'].strip('/')
 return ROOT / ((path + '/') if path else '') / 'privacy/index.html'


def route_file(code):
 path = LANGUAGES[code]['path'].strip('/')
 return ROOT / (path + '/index.html' if path else 'index.html')


if __name__ == '__main__':
 check_parity()
 state = hero_state()
 for code in published(): privacy_href(code)  # an unreviewed privacy draft stops the render before any file is written
 for code in published():
  out = route_file(code); out.parent.mkdir(exist_ok=True, parents=True); out.write_bytes(render(code, state).encode('utf-8'))  # UTF-8 and LF on every system, Windows included
  # The privacy page exists only while its flag is on; turning it off removes it, so staging never finds an old copy.
  legal = privacy_file(code)
  if privacy_href(code):
   legal.parent.mkdir(exist_ok=True, parents=True); legal.write_bytes(render_privacy(code).encode('utf-8'))
  elif legal.exists():
   legal.unlink()
   if not any(legal.parent.iterdir()): legal.parent.rmdir()
 print('Rendered ' + ', '.join(LANGUAGES[c]['path'] for c in published()) + ' from shared content source.')
