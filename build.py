#!/usr/bin/env python3
"""Builds the Innovent static site into dist/ from content_{uz,ru,en}.py."""
import os, re, html, importlib, sys, datetime
ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, 'dist')
sys.path.insert(0, ROOT)
UPDATED = '12.12.2026'
BASE_URL = 'https://innovent.uz'
LANGS = [l for l in ['uz', 'ru', 'en'] if os.path.exists(os.path.join(ROOT, f'content_{l}.py'))]
PREFIX = {'uz': '', 'ru': '/ru', 'en': '/en'}

def uzq(x):
    """Uzbek Latin orthography: o' g' -> oʻ gʻ (U+02BB), other ' -> ʼ (U+02BC)."""
    if isinstance(x, str):
        x = re.sub(r"=\'([^\'<>]*)\'", r'="\1"', x)
        x = re.sub(r"([oOgG])'", lambda m: m.group(1) + 'ʻ', x)
        return x.replace("'", 'ʼ')
    if isinstance(x, list): return [uzq(i) for i in x]
    if isinstance(x, tuple): return tuple(uzq(i) for i in x)
    if isinstance(x, dict): return {k: (v if k in ('href', 'slug', 'img', 'tel', 'mail') else uzq(v)) for k, v in x.items()}
    return x

import content_extra
NAME_FULL = {'uz': "O'zbekcha", 'ru': 'Русский', 'en': 'English'}
C = {}
for l in LANGS:
    mod = importlib.import_module('content_' + l)
    L0 = dict(mod.L); L0['x'] = content_extra.X[l]; L0['name_full'] = NAME_FULL[l]
    C[l] = uzq(L0) if l == 'uz' else L0

e = html.escape

# ---------- routes ----------
CASE_SLUGS = ['talim-xakatoni-2026', 'harbiy-muhandislik-akseleratsiyasi', 'kelajak-muhandislari-festivali-2026',
              'kelajak-muhandislari-akseleratsiyasi', 'innolab-akseleratsiyasi']
ROUTES = {'home': '', 'gov': 'for-government', 'uni': 'for-universities', 'biz': 'for-companies',
          'services': 'services', 'cases': 'projects', 'park': 'technopark', 'about': 'about',
          'contact': 'contact', 'privacy': 'privacy'}
def url(lang, key, slug=None):
    p = ROUTES[key]
    if slug: p = p + '/' + slug
    return PREFIX[lang] + '/' + (p + '/' if p else '')

# ---------- images ----------
IMGDIR = os.path.join(DIST, 'assets', 'img')
def has(n, w): return os.path.exists(os.path.join(IMGDIR, f'{n}-{w}.jpg'))
def picture(name, alt, sizes='(max-width: 900px) 100vw, 50vw', eager=False, vt=None, cls=''):
    ws = [w for w in (800, 1600) if has(name, w)]
    if not ws: raise SystemExit('missing image ' + name)
    webp = ', '.join(f'/assets/img/{name}-{w}.webp {w}w' for w in ws)
    jpg = ', '.join(f'/assets/img/{name}-{w}.jpg {w}w' for w in ws)
    style = f' style="view-transition-name:{vt}"' if vt else ''
    load = 'eager" fetchpriority="high' if eager else 'lazy'
    return (f'<picture><source type="image/webp" srcset="{webp}" sizes="{sizes}">'
            f'<img src="/assets/img/{name}-800.jpg" srcset="{jpg}" sizes="{sizes}" alt="{e(alt)}" loading="{load}"{style}{(" class=" + chr(34) + cls + chr(34)) if cls else ""}></picture>')
def fig(name, alt, cap=None, frame_cls='', sizes='(max-width: 900px) 100vw, 50vw', eager=False, vt=None, settle=True):
    c = 'frame' + (' settle' if settle else '') + (' ' + frame_cls if frame_cls else '')
    capt = f'<figcaption>{cap}</figcaption>' if cap else ''
    return f'<figure><div class="{c}">{picture(name, alt, sizes, eager, vt)}</div>{capt}</figure>'

def rise(lines):
    return f'<span class="rise"><span>{" ".join(lines)}</span></span>'

# ---------- shared visual data ----------
SVC_IMG = ['computer-room', 'big-hall', 'event-hall', 'lab-4', 'hall-talk', 'pr-3']
SLIDES = [('th-hall', 'case', 'talim-xakatoni-2026'), ('big-night2', 'cases', None), ('fest-stage', 'case', 'kelajak-muhandislari-festivali-2026'),
          ('pr-4', 'park', None), ('il-flask', 'case', 'innolab-akseleratsiyasi')]
AUD = [('gov', 'pk-2'), ('uni', 'lawn-group'), ('biz', 'pr-4')]
PAGE_IMG = {'gov': 'red-hall', 'uni': 'lawn-group', 'biz': 'pr-6', 'services': 'event-hall', 'cases': 'big-night2', 'park': 'building', 'about': 'hall-talk'}
GETS_IMG = {'gov': ['mil-drone', 'big-hall', 'pk-2'], 'uni': ['km-group', 'il-certs', 'robot-girls'], 'biz': ['pr-3', 'computer-room', 'fest-flags']}
STICKY_IMG = {'gov': 'th-stage', 'uni': 'il-flask', 'biz': 'pr-1'}
CASE_TAGS = {'talim-xakatoni-2026': 'gov hack', 'harbiy-muhandislik-akseleratsiyasi': 'gov acc', 'kelajak-muhandislari-festivali-2026': 'uni biz event',
             'kelajak-muhandislari-akseleratsiyasi': 'uni biz acc', 'innolab-akseleratsiyasi': 'uni acc'}
CASE_GALLERY = {'talim-xakatoni-2026': ['th-stage', 'computer-room'], 'harbiy-muhandislik-akseleratsiyasi': [],
                'kelajak-muhandislari-festivali-2026': ['fest-flags', 'big-robotics'], 'kelajak-muhandislari-akseleratsiyasi': ['km-group', 'pr-3'],
                'innolab-akseleratsiyasi': ['il-certs', 'lab-2']}
BIG_IMG = ['big-night', 'big-cars', 'big-robowar', None, None, None]
BIG_NUM = ['1 946', '1 925', '100+', '48 566', '35 000+', '20 000+']
PARK_GAL = ['pr-4', 'km-laser', 'lab-2', 'lab-4', 'pk-2', 'hall-talk', 'pr-6', 'red-hall']

ICON = {
 'arrow': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
 'left': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6"/></svg>',
 'ne': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 17L17 7M8 7h9v9"/></svg>',
 'down': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>',
 'a11y': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="4.5" r="1.8"/><path d="M5 8.5l7 1.5 7-1.5M12 10v5l-3 6M12 15l3 6"/></svg>',
 'menu': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 8h16M4 16h16"/></svg>',
 'x': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>',
 'dl': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M5 20h14"/></svg>',
}
# the Innovent mark, redrawn as strokes so it can be drawn in on load
MARK = ('<svg class="mark" viewBox="0 0 270 260" fill="none" stroke="currentColor" stroke-width="5" aria-hidden="true">'
        '<path class="ln" d="M80 28L155 78L240 130L155 182L80 232L110 130Z"/><path class="ln" d="M110 130H240M155 78V182M110 130L155 78M110 130L155 182"/>'
        + ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="currentColor" stroke="none" style="--i:{i}"/>' for i, (x, y, r) in enumerate([(80, 28, 15), (155, 78, 15), (110, 130, 11), (240, 130, 20), (155, 182, 15), (80, 232, 15), (42, 78, 6), (12, 105, 5), (35, 130, 9), (12, 157, 5), (42, 182, 6)]))
        + '</svg>')

def img(name, alt='', sizes='50vw', eager=False, vt=None, cls=''):
    ws = [w for w in (800, 1600) if has(name, w)]
    if not ws: raise SystemExit('missing image ' + name)
    webp = ', '.join(f'/assets/img/{name}-{w}.webp {w}w' for w in ws)
    jpg = ', '.join(f'/assets/img/{name}-{w}.jpg {w}w' for w in ws)
    st = f' style="view-transition-name:{vt}"' if vt else ''
    ld = 'eager" fetchpriority="high' if eager else 'lazy'
    c = f' class="{cls}"' if cls else ''
    return (f'<picture><source type="image/webp" srcset="{webp}" sizes="{sizes}">'
            f'<img src="/assets/img/{name}-800.jpg" srcset="{jpg}" sizes="{sizes}" alt="{e(alt)}" loading="{ld}"{st}{c}></picture>')
def best(name): return f'/assets/img/{name}-{1600 if has(name, 1600) else 800}.webp'

def rise(text): return f'<span class="rise"><span>{text}</span></span>'
def H(lines): return ' '.join(lines) if isinstance(lines, list) else lines

# ---------- chrome ----------
def head(lang, title, desc, path):
    L = C[lang]; U = L['ui']
    alts = ''.join(f'<link rel="alternate" hreflang="{l}" href="{BASE_URL}{PREFIX[l]}{path}">' for l in LANGS)
    alts += f'<link rel="alternate" hreflang="x-default" href="{BASE_URL}{path}">'
    full = L['home']['seo_title'] if title == U['site'] else f'{title} — {U["site"]}'
    return f'''<!DOCTYPE html>
<html lang="{L['html_lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{BASE_URL}{PREFIX[lang]}{path}">
{alts}
<meta property="og:type" content="website"><meta property="og:title" content="{e(full)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{BASE_URL}/assets/img/th-hall-1600.jpg"><meta property="og:url" content="{BASE_URL}{PREFIX[lang]}{path}">
<meta name="theme-color" content="#070b26">
<link rel="icon" type="image/png" href="/assets/brand/mark_dark.png">
<link rel="preload" href="/assets/fonts/onest-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/onest-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v=3">
<script>(function(){{var d=document.documentElement;d.classList.add('js');try{{var t=localStorage.getItem('inv-text'),c=localStorage.getItem('inv-contrast'),m=localStorage.getItem('inv-motion');if(t==='1')d.classList.add('t-1');if(t==='2')d.classList.add('t-2');if(c==='1')d.classList.add('hc');if(m==='1')d.classList.add('calm')}}catch(e){{}}}})();</script>
</head>
<body>
<a class="skip" href="#main">{U['skip']}</a>
'''

def header(lang, key, path):
    L = C[lang]; U = L['ui']; X = L['x']; XU = X['ui']
    drop = ''.join(f'<a href="{url(lang, k)}"><div class="dph">{img(im, "", "240px")}</div><strong>{L[k]["title"]}</strong><span>{X["home"]["aud"][i][0]}</span></a>' for i, (k, im) in enumerate(AUD))
    main = [('services', U['nav_services']), ('cases', U['nav_cases']), ('park', U['nav_park']), ('about', U['nav_about']), ('contact', U['nav_contact'])]
    items = ''.join(f'<li><a class="top" href="{url(lang, k)}"{" aria-current=page" if (k == key or (k == "cases" and key == "case")) else ""}>{e(t)}</a></li>' for k, t in main)
    langs = ''.join(f'<a href="{PREFIX[l]}{path}" hreflang="{l}" lang="{l}"{" aria-current=true" if l == lang else ""}>{C[l]["name_full"]}<span>{C[l]["short"]}</span></a>' for l in LANGS)
    return f'''<header class="site-header"><div class="wrap bar">
<a class="brand" href="{url(lang, 'home')}" aria-label="Innovent"><img class="d" src="/assets/brand/innovent_dark.png" width="600" height="124" alt="Innovent"><img class="w" src="/assets/brand/innovent_white.png" width="600" height="124" alt=""></a>
<nav class="mainnav" id="mainnav" aria-label="{e(U['nav_label'])}"><ul>
<li class="has-drop"><button class="top" type="button" aria-expanded="false" aria-haspopup="true">{XU['aud_menu']} {ICON['down']}</button><div class="drop">{drop}</div></li>
{items}</ul><a class="btn btn-cyan mob-cta" href="{url(lang, 'contact')}">{U['cta']} {ICON['arrow']}</a></nav>
<div class="tools">
<button class="icon-btn a11y-toggle" type="button" aria-expanded="false" aria-controls="a11y" aria-label="{e(U['a11y'])}" title="{e(U['a11y'])}">{ICON['a11y']}</button>
<div class="lang-wrap"><button class="icon-btn lang-btn" type="button" aria-expanded="false" aria-label="{e(XU['lang'])}">{C[lang]['short']} {ICON['down']}</button><div class="lang-menu">{langs}</div></div>
<a class="btn btn-blue hd" href="{url(lang, 'contact')}">{U['cta']}</a>
<button class="icon-btn menu-btn" type="button" aria-controls="mainnav" aria-expanded="false" aria-label="{U['menu']}" data-open="{U['menu']}" data-close="{U['close']}">{ICON['menu']}</button>
</div></div></header>
<div class="a11y-panel" id="a11y" role="dialog" aria-label="{e(U['a11y'])}">
<h2>{U['a11y']}</h2>
<fieldset><legend>{U['a_text']}</legend><div class="seg"><button type="button" data-pref="text" data-val="0">A</button><button type="button" data-pref="text" data-val="1">A+</button><button type="button" data-pref="text" data-val="2">A++</button></div></fieldset>
<fieldset><legend>{U['a_contrast']}</legend><div class="seg"><button type="button" data-pref="contrast" data-val="0">{U['a_normal']}</button><button type="button" data-pref="contrast" data-val="1">{U['a_high']}</button></div></fieldset>
<fieldset><legend>{U['a_motion']}</legend><div class="seg"><button type="button" data-pref="motion" data-val="0">{U['a_on']}</button><button type="button" data-pref="motion" data-val="1">{U['a_off']}</button></div></fieldset>
<button type="button" class="close">{U['a_close']}</button>
</div>
'''

def footer(lang):
    L = C[lang]; U = L['ui']; K = L['contacts']
    nav = [('gov', U['nav_gov']), ('uni', U['nav_uni']), ('biz', U['nav_biz']), ('services', U['nav_services']), ('cases', U['nav_cases']), ('park', U['nav_park']), ('about', U['nav_about'])]
    links = ''.join(f'<li><a href="{url(lang, k)}">{t}</a></li>' for k, t in nav)
    return f'''<footer class="site-footer"><div class="wrap">
<div class="f-grid">
<div class="lead"><p>{U['f_lead']}</p><div class="btns"><a class="btn btn-cyan" href="{url(lang, 'contact')}">{U['cta']} {ICON['arrow']}</a><a class="btn btn-ghost" href="/assets/Innovent-profil-2026.pdf" download>{ICON['dl']} {U['profile']} <small>PDF, 5 MB</small></a></div></div>
<div><h4>{U['nav_label']}</h4><ul>{links}</ul></div>
<div><h4>{U['nav_contact']}</h4><dl><dt>{U['phone']}</dt><dd><a href="tel:+998555150955">+998 55 515 09 55</a></dd><dt>{U['email']}</dt><dd><a href="mailto:info@innotechnopark.com">info@innotechnopark.com</a></dd><dt>Telegram</dt><dd><a href="https://t.me/innotechnopark" rel="noopener">t.me/innotechnopark</a></dd></dl></div>
<div><h4>{U['address']}</h4><dl><dd>{K['address']}</dd><dt>{U['hours']}</dt><dd>{K['hours']}</dd><dt>{U['letters']}</dt><dd>{K['letters']}</dd></dl></div>
</div>
<div class="f-legal"><div><img src="/assets/brand/innovent_white.png" width="600" height="124" alt="Innovent"><p>{U['f_legal']}</p><p style="margin-top:6px">© 2026 Innovent · {U['updated']}: {UPDATED}</p></div>
<ul><li><a href="{url(lang, 'privacy')}">{U['privacy']}</a></li><li><a href="https://innotechnopark.com/" rel="noopener">innotechnopark.com</a></li><li><a href="https://yito.uz/" rel="noopener">yito.uz</a></li><li><a href="https://lex.uz/" rel="noopener">lex.uz</a></li></ul></div>
</div></footer>
<script src="/assets/site.js?v=3" defer></script>
</body></html>
'''

def crumbs(lang, trail):
    U = C[lang]['ui']
    parts = [f'<a href="{url(lang, "home")}">{U["home"]}</a>']
    for t, h in trail:
        parts.append('<span aria-hidden="true">/</span>')
        parts.append(f'<a href="{h}">{e(t)}</a>' if h else f'<span aria-current="page">{e(t)}</span>')
    return f'<nav class="crumbs" aria-label="{U["crumbs"]}">{"".join(parts)}</nav>'

def write(lang, path, content):
    out = os.path.join(DIST, PREFIX[lang].strip('/'), path.strip('/'), 'index.html') if path != '/404' else os.path.join(DIST, PREFIX[lang].strip('/'), '404.html')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(content)
    PAGES.append(PREFIX[lang] + path)
PAGES = []

# ---------- shared blocks ----------
def sec_head(k, h, side=None, extra='', cls='d-md'):
    return f'<div class="sec-head"><div class="t rv"><span class="kicker">{k}</span><h2 class="{cls}">{h}</h2></div>{f"<p class=side>{side}</p>" if side else ""}{extra}</div>'

def pcard(lang, slug, sizes='(max-width:760px) 90vw, 34vw', vt=True, cls=''):
    c = C[lang]['cases'][slug]; k = C[lang]['x']['kpis'][slug][0]
    return (f'<a class="pcard {cls}" href="{url(lang, "cases", slug)}" data-tags="{CASE_TAGS[slug]}"><div class="ph">{img(c["cover"], c["cover_alt"], sizes, vt=("case-" + slug) if vt else None)}'
            f'<div class="kpi"><b class="num">{k[0]}</b><small>{k[1]}</small></div><span class="go"><span class="arrow-c">{ICON["ne"]}</span></span>'
            f'<div class="ov"><div class="chips"><span class="chip">{c["when"]}</span><span class="chip">{c["client_short"]}</span></div><h3>{c["title"]}</h3></div></div></a>')

def carousel(lang, slugs, dark=False):
    XU = C[lang]['x']['ui']
    cards = ''.join(pcard(lang, s) for s in slugs)
    nav = f'<div class="car-nav"><button type="button" data-prev aria-label="{XU["prev"]}">{ICON["left"]}</button><button type="button" data-next aria-label="{XU["next"]}">{ICON["arrow"]}</button></div>'
    return cards, nav

def cta(lang, title=None, sub=None, im='hall-talk'):
    L = C[lang]; U = L['ui']; XH = L['x']['home']
    return f'''<section class="section tight"><div class="wrap"><div class="cta rv"><div class="ph parallax">{img(im, "", "100vw")}</div>
<h2 class="d-md">{title or XH['cta_h']}</h2>
<div class="act"><a class="btn btn-cyan" href="{url(lang, 'contact')}">{U['cta']} {ICON['arrow']}</a><a class="btn btn-ghost" href="/assets/Innovent-profil-2026.pdf" download>{ICON['dl']} {U['profile']} <small>PDF, 5 MB</small></a><p>{sub or XH['cta_p']}</p></div></div></div></section>'''

def gallery(items):
    n = len(items)
    cls = {3: ['g1', 'g2', 'g3'], 4: ['g1', 'g2', 'g3', 'gw'], 5: ['g1', 'g2', 'g3', 'g7', 'g8'], 6: ['g1', 'g2', 'g3', 'g4', 'g5', 'g6']}.get(n, ['g1', 'g2', 'g3', 'g4', 'g5', 'g6', 'g7', 'g8'])
    out = ''
    for i, (name, cap) in enumerate(items):
        out += f'<button type="button" class="{cls[i % len(cls)]} rv" data-full="{best(name)}" data-cap="{e(cap)}" aria-label="{e(cap)}">{img(name, cap, "(max-width:760px) 50vw, 40vw")}<span>{cap}</span></button>'
    return f'<div class="gallery">{out}</div>'

def lightbox(lang):
    XU = C[lang]['x']['ui']
    return f'<dialog class="lb" aria-label="{XU["gallery"]}"><div class="in"><img alt=""><p></p></div><button class="x" type="button" aria-label="{XU["close"]}">{ICON["x"]}</button><button class="pv" type="button" aria-label="{XU["prev"]}">{ICON["left"]}</button><button class="nx" type="button" aria-label="{XU["next"]}">{ICON["arrow"]}</button></dialog>'

def phero(lang, key, crumb_trail, title_lines, lede, ctas='', im=None):
    bg = f'<div class="bg parallax">{img(im, "", "100vw", eager=True)}</div>' if im else ''
    cls = 'phero' + ('' if im else ' plain')
    return f'''<section class="{cls}">{bg}<div class="wrap">{crumbs(lang, crumb_trail)}
<h1 class="d-lg">{rise(H(title_lines))}</h1><p class="lede fade-in">{lede}</p>{f'<div class="ctas fade-in">{ctas}</div>' if ctas else ''}</div></section>'''

# ---------- pages ----------
def page_home(lang):
    L = C[lang]; U = L['ui']; X = L['x']; XH = X['home']; XU = X['ui']
    slides = ''.join(f'<div class="slide{" on" if i == 0 else ""}">{img(im, XH["slides"][i][0], "(max-width:960px) 100vw, 50vw", eager=(i == 0))}</div>' for i, (im, _, _) in enumerate(SLIDES))
    def slink(k, s): return url(lang, k if k != 'case' else 'cases', s)
    caps = ''.join(f'<a href="{slink(k, s)}" class="{"on" if i == 0 else ""}"><span><small>{XH["slides"][i][1]}</small><strong>{XH["slides"][i][0]}</strong></span><span class="arrow-c">{ICON["ne"]}</span></a>' for i, (_, k, s) in enumerate(SLIDES))
    bars = ''.join(f'<button type="button" aria-label="{i + 1} / {len(SLIDES)}"><i></i></button>' for i in range(len(SLIDES)))
    foot = ''.join(f'<a href="{url(lang, "cases", s)}">{img(L["cases"][s]["cover"], "", "76px")}<span><small>{L["cases"][s]["when"]}</small><strong>{L["cases"][s]["crumb"]}</strong></span></a>' for s in CASE_SLUGS[:3])
    aud = ''
    for i, (k, im) in enumerate(AUD):
        d, tags = XH['aud'][i]
        aud += (f'<a href="{url(lang, k)}" class="rv d{i}"><div class="ph">{img(im, "", "(max-width:960px) 100vw, 40vw")}</div><span class="n">0{i + 1}</span><span class="go"><span class="arrow-c">{ICON["ne"]}</span></span>'
                f'<div class="body"><div class="tags">{"".join(f"<span>{t}</span>" for t in tags)}</div><h3>{L[k]["title"]}</h3><p>{d}</p></div></a>')
    nums = ''.join(f'<div class="rv d{i}"><b class="num">{a}<span>{p}</span></b><small>{b}</small></div>' for i, (a, p, b) in enumerate(XH['nums']))
    svc_items = ''
    for i, (sid, name, dur, gets) in enumerate(L['svc_rows']):
        svc_items += (f'<li data-gets="{e(gets)}"><a href="{url(lang, "services")}#{sid}"><span class="n">0{i + 1}</span><span><strong>{name}</strong><em>{XU["explore"]} · {gets}</em></span><span class="chip">{dur}</span>'
                      f'<span class="mimg">{img(SVC_IMG[i], "", "100vw")}</span></a></li>')
    svc_imgs = ''.join(img(SVC_IMG[i], L['svc_rows'][i][1], '(max-width:900px) 0px, 45vw', cls=('on' if i == 0 else '')) for i in range(len(SVC_IMG)))
    steps = ''.join(f'<li class="rv d{min(i, 3)}"><div class="dot">{i + 1}</div><h3>{h}</h3><span class="chip">{d}</span><p>{p}</p></li>' for i, (h, d, p) in enumerate(L['gov']['steps']))
    cards, cnav = carousel(lang, CASE_SLUGS)
    pf = ''.join(f'<div><b class="num">{a}</b><small>{b}</small></div>' for a, b in XH['park_facts'])
    names = ''.join(f'<div class="rv"><strong>{a}</strong><span>{b}</span></div>' for a, b in L['about']['names'])
    body = f'''<main id="main">
<section class="hero">{MARK}<div class="wrap"><div class="hero-grid">
<div><p class="affil fade-in"><img src="/assets/brand/mark_white.png" alt="">{U['affil_short']}</p>
<h1 class="d-xl">{rise(XH['h1'])}</h1><p class="lede fade-in">{XH['lede']}</p>
<div class="ctas fade-in"><a class="btn btn-cyan" href="{url(lang, 'contact')}">{U['cta']} {ICON['arrow']}</a><a class="btn btn-ghost" href="{url(lang, 'services')}">{L['home']['cta2']}</a></div></div>
<div class="stage" role="region" aria-label="{e(XU['slides'])}"><div class="bars">{bars}</div>{slides}<div class="capset">{caps}</div></div>
</div></div>
<div class="hero-foot"><div class="wrap">{foot}</div></div></section>

<section class="section"><div class="wrap">{sec_head(XH['aud_k'], XH['aud_h'], XH['aud_side'])}<div class="aud">{aud}</div></div></section>

<section class="section dark"><div class="wrap">
<div class="numbers-grid"><div>{sec_head(XH['num_k'], XH['num_h'], cls='d-md')}</div><div class="ph reveal">{img('big-night2', XH['slides'][1][0], '(max-width:900px) 100vw, 50vw')}</div></div>
<div class="nums" style="margin-top:56px">{nums}</div><p class="src">{XH['num_src']}</p></div></section>

<section class="section"><div class="wrap">{sec_head(XH['svc_k'], XH['svc_h'], XH['svc_side'])}
<div class="svc-pick"><ul class="svc-list">{svc_items}</ul>
<div class="svc-preview"><div class="ph">{svc_imgs}<div class="note"><small>{XU['gets']}</small><strong>{L['svc_rows'][0][3]}</strong></div></div></div></div>
<p style="margin-top:32px"><a class="btn btn-line" href="{url(lang, 'services')}">{L['home']['svc_link']} {ICON['arrow']}</a></p></div></section>

<section class="section dark"><div class="wrap">{sec_head(XH['proc_k'], XH['proc_h'], XH['proc_side'])}
<ol class="track"><span class="fill" aria-hidden="true"></span>{steps}</ol></div></section>

<section class="section mist carousel"><div class="wrap">{sec_head(XH['proj_k'], XH['proj_h'], None, cnav)}</div>
<div class="car-track">{cards}</div>
<div class="wrap" style="margin-top:28px"><a class="btn btn-line" href="{url(lang, 'cases')}">{L['home']['cases_all']} {ICON['arrow']}</a></div></section>

<section class="section"><div class="wrap"><div class="park rv"><div class="ph parallax">{img('pr-4', '', '100vw')}</div>
<div class="in"><span class="kicker" style="color:var(--cyan)">{XH['park_k']}</span><h2 class="d-md">{XH['park_h']}</h2><p>{XH['park_p']}</p><div class="facts">{pf}</div>
<div><a class="btn btn-cyan" href="{url(lang, 'park')}">{L['home']['park_link']} {ICON['arrow']}</a></div></div></div></div></section>

<section class="section tight"><div class="wrap">{sec_head(XH['part_k'], XH['part_h'], None)}<div class="names">{names}</div></div></section>
{cta(lang)}
</main>'''
    return head(lang, U['site'], L['home']['desc'], '/') + header(lang, 'home', '/') + body + footer(lang)

def page_audience(lang, key):
    L = C[lang]; U = L['ui']; A = L[key]; X = L['x']; XU = X['ui']; path = '/' + ROUTES[key] + '/'
    steps = ''.join(f'<li class="rv"><div class="top"><h3>{h}</h3><span class="chip">{d}</span></div><p>{p}</p></li>' for h, d, p in A['steps'])
    pack = ''.join(f'<div class="card rv d{i}"><span class="i">0{i + 1}</span><strong>{a}</strong><span>{b}</span></div>' for i, (a, b) in enumerate(A['pack']))
    gets = ''.join(f'<div class="rv d{i}"><div class="ph">{img(GETS_IMG[key][i], "", "(max-width:900px) 100vw, 33vw")}</div><strong>{a}</strong><span>{b}</span></div>' for i, (a, b) in enumerate(A['gets']))
    needs = ''.join(f'<div class="rv"><b>{i + 1}</b><div><strong>{a}</strong><span>{b}</span></div></div>' for i, (a, b) in enumerate(A['needs']))
    cards, cnav = carousel(lang, A['related'])
    extra = f'<div class="callout rv"><small>{A["extra_h"]}</small>{A["extra"]}</div>' if A.get('extra') else ''
    ctas = f'<a class="btn btn-cyan" href="{url(lang, "contact")}?type={key}">{A["cta"]} {ICON["arrow"]}</a><a class="btn btn-ghost" href="/assets/Innovent-profil-2026.pdf" download>{ICON["dl"]} {U["profile"]}</a>'
    body = f'''<main id="main">
{phero(lang, key, [(A['crumb'], None)], A['h1'], A['lede'], ctas, PAGE_IMG[key])}
<section class="section"><div class="wrap split">
<div><span class="kicker">{A['crumb']}</span><h2 class="d-md" style="margin:16px 0 40px">{A['steps_h']}</h2><ol class="steps">{steps}</ol><p class="muted" style="margin-left:72px">{A['steps_note']}</p></div>
<div class="sticky"><div class="ph reveal">{img(STICKY_IMG[key], '', '(max-width:900px) 100vw, 45vw')}</div>{extra}</div>
</div></section>
<section class="section mist"><div class="wrap">{sec_head(A['crumb'], A['pack_h'], A['pack_p'])}<div class="card-grid">{pack}</div></div></section>
<section class="section"><div class="wrap">{sec_head(XU['results'], A['gets_h'])}<div class="gets">{gets}</div></div></section>
<section class="section mist"><div class="wrap split"><div>{sec_head(A['crumb'], A['needs_h'], None)}<p class="lede">{A['money']}</p></div><div class="needs">{needs}</div></div></section>
<section class="section carousel"><div class="wrap">{sec_head(U['nav_cases'], A['rel_h'], None, cnav)}</div><div class="car-track">{cards}</div></section>
{cta(lang, A['band'], None, STICKY_IMG[key])}
</main>'''
    return head(lang, A['title'], A['desc'], path) + header(lang, key, path) + body + footer(lang)

def page_services(lang):
    L = C[lang]; U = L['ui']; S = L['services']; XU = L['x']['ui']; path = '/services/'
    chips = ''.join(f'<a href="#{s["id"]}">{s["name"]}</a>' for s in S['items'])
    rows = ''
    for i, s in enumerate(S['items']):
        we = ''.join(f'<li>{x}</li>' for x in s['we']); you = ''.join(f'<li>{x}</li>' for x in s['you'])
        facts = ''.join(f'<span class="chip">{a}: {b}</span>' for a, b in s['facts'][:2])
        res = s['facts'][-1][1]
        rows += f'''<article class="svc-row" id="{s['id']}"><div class="ph reveal">{img(SVC_IMG[i], s['name'], '(max-width:900px) 100vw, 50vw')}</div>
<div class="rv"><span class="n">0{i + 1} · {s['dur']}</span><h2 class="d-md">{s['name']}</h2><p class="lede" style="margin-top:16px">{s['p']}</p><div class="chips">{facts}</div>
<div class="gets-line"><small>{XU['gets']}</small><strong>{res}</strong></div>
<div class="lists"><div><h3>{S['we_h']}</h3><ul>{we}</ul></div><div><h3>{S['you_h']}</h3><ul>{you}</ul></div></div></div></article>'''
    body = f'''<main id="main">
{phero(lang, 'services', [(U['nav_services'], None)], S['h1'], S['lede'], f'<a class="btn btn-cyan" href="{url(lang, "contact")}">{U["cta"]} {ICON["arrow"]}</a>', PAGE_IMG['services'])}
<nav class="chipnav" aria-label="{e(U['nav_services'])}"><div class="wrap">{chips}</div></nav>
<div class="wrap">{rows}</div>
{cta(lang, S['band'], S['band_p'], 'computer-room')}
</main>'''
    return head(lang, S['title'], S['desc'], path) + header(lang, 'services', path) + body + footer(lang)

def page_cases(lang):
    L = C[lang]; U = L['ui']; P = L['cases_index']; X = L['x']; path = '/projects/'
    cnt = {f: sum(1 for s in CASE_SLUGS if f == 'all' or f in CASE_TAGS[s].split()) for f, _ in X['filters']}
    filters = ''.join(f'<button type="button" data-f="{f}" aria-pressed="{str(f == "all").lower()}">{t}<small>{cnt[f]}</small></button>' for f, t in X['filters'] if cnt[f])
    grid = ''.join(pcard(lang, s, '(max-width:760px) 100vw, 50vw', cls=('wide' if i == 0 else '')) for i, s in enumerate(CASE_SLUGS))
    big = ''
    for i, (t, d) in enumerate(X['big']):
        ph = f'<div class="ph">{img(BIG_IMG[i], "", "(max-width:900px) 100vw, 33vw")}</div>' if BIG_IMG[i] else ''
        big += f'<div class="big rv{" plain" if not BIG_IMG[i] else ""}">{ph}<b class="num">{BIG_NUM[i] if lang != "en" else BIG_NUM[i].replace(" ", ",")}</b><strong>{t}</strong><span>{d}</span></div>'
    body = f'''<main id="main">
{phero(lang, 'cases', [(U['nav_cases'], None)], P['h1'], P['lede'], '', PAGE_IMG['cases'])}
<section class="section"><div class="wrap"><div class="filters" role="group" aria-label="{e(U['nav_cases'])}">{filters}</div><div class="pgrid">{grid}</div></div></section>
<section class="section dark"><div class="wrap">{sec_head(X['ui']['more_projects'], P['led_h'], P['led_p'])}<div class="big-list">{big}</div><p class="src">{P['led_src']}</p></div></section>
{cta(lang, P['band'], None, 'big-robotics')}
</main>'''
    return head(lang, P['title'], P['desc'], path) + header(lang, 'cases', path) + body + footer(lang)

def page_case(lang, slug):
    L = C[lang]; U = L['ui']; c = L['cases'][slug]; X = L['x']; XU = X['ui']; path = f'/projects/{slug}/'
    facts = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in c['facts'])
    kpis = ''.join(f'<div class="rv d{i}"><b class="num">{a}</b><small>{b}</small></div>' for i, (a, b) in enumerate(X['kpis'][slug]))
    secs = ''.join(f'<div class="case-sec rv"><h2>{h}</h2><div class="prose">{content}</div></div>' for h, content in c['sections'])
    gal = [(c['cover'], c['cover_cap'])] + [(f[0], f[2]) for f in c['figs']] + [(n, c['crumb']) for n in CASE_GALLERY[slug]]
    i = CASE_SLUGS.index(slug); nxt = CASE_SLUGS[(i + 1) % len(CASE_SLUGS)]; n = L['cases'][nxt]
    body = f'''<div class="progress" aria-hidden="true"></div>
<main id="main"><article>
<section class="chero"><div class="bg">{img(c['cover'], c['cover_alt'], '100vw', eager=True, vt='case-' + slug)}</div><div class="wrap">
{crumbs(lang, [(U['nav_cases'], url(lang, 'cases')), (c['crumb'], None)])}
<h1 class="d-lg">{rise(H(c['h1']))}</h1><p class="lede fade-in">{c['lede']}</p>
<dl class="facts-row fade-in">{facts}</dl></div></section>
<section class="section"><div class="wrap">{sec_head(XU['results'], c['summary'], None, cls='d-sm')}<div class="kpis">{kpis}</div></div></section>
<section class="section tight"><div class="wrap">{secs}</div></section>
<section class="section tight"><div class="wrap">{sec_head(XU['gallery'], c['crumb'], None, cls='d-sm')}{gallery(gal)}</div></section>
</article>
<section class="section tight"><div class="wrap"><a class="next" href="{url(lang, 'cases', nxt)}"><div class="ph">{img(n['cover'], '', '100vw')}</div><div><small>{U['next_case']} · {n['when']}</small><strong>{n['title']}</strong></div><span class="arrow-c">{ICON['ne']}</span></a></div></section>
{cta(lang, U['case_band'], None, 'computer-room')}
{lightbox(lang)}
</main>'''
    return head(lang, c['crumb'], c['summary'], path) + header(lang, 'case', path) + body + footer(lang)

def page_park(lang):
    L = C[lang]; U = L['ui']; P = L['park']; X = L['x']; XH = X['home']; path = '/technopark/'
    facts = ''.join(f'<div class="rv"><b class="num">{a}</b><small>{b}</small></div>' for a, b in XH['park_facts'])
    rows = ''
    for i, (im, alt, h, p) in enumerate(P['spaces']):
        rows += f'<article class="svc-row"><div class="ph reveal">{img(im, alt, "(max-width:900px) 100vw, 50vw")}</div><div class="rv"><span class="n">0{i + 1}</span><h2 class="d-md">{h}</h2><div class="lede prose" style="margin-top:16px">{p if p.startswith("<") else f"<p>{p}</p>"}</div></div></article>'
    gal = gallery(list(zip(PARK_GAL, X['park_gallery'])))
    tbl = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in P['facts'])
    body = f'''<main id="main">
{phero(lang, 'park', [(U['nav_park'], None)], P['h1'], P['lede'], f'<a class="btn btn-cyan" href="{url(lang, "contact")}">{U["cta"]} {ICON["arrow"]}</a>', PAGE_IMG['park'])}
<section class="section dark"><div class="wrap">{sec_head(XH['park_k'], XH['park_h'], None)}<div class="nums">{facts}</div><dl class="facts-row" style="margin-top:40px">{tbl}</dl></div></section>
<div class="wrap">{rows}</div>
<section class="section"><div class="wrap">{sec_head(X['ui']['gallery'], P['sp_h'], P['sp_p'])}{gal}</div></section>
<section class="section mist"><div class="wrap split"><div class="rv"><span class="kicker">PQ-307</span><h2 class="d-md" style="margin:16px 0 20px">{P['res_h']}</h2><div class="prose lede">{P['res']}</div></div>
<div class="rv"><span class="kicker">{U['address']}</span><h2 class="d-md" style="margin:16px 0 20px">{P['visit_h']}</h2><div class="prose lede">{P['visit']}</div></div></div></section>
{cta(lang, P['band'], None, 'lab-1')}
{lightbox(lang)}
</main>'''
    return head(lang, P['title'], P['desc'], path) + header(lang, 'park', path) + body + footer(lang)

def page_about(lang):
    L = C[lang]; U = L['ui']; A = L['about']; path = '/about/'
    chain = ''.join(f'<div class="rv d{min(i, 3)}"><i>0{i + 1}</i><strong>{a}</strong><span>{b}</span></div>' for i, (a, b) in enumerate(A['org']))
    people = ''.join(f'<div class="person rv"><div class="ph">{img(im, n, "(max-width:900px) 50vw, 25vw")}</div><div class="t"><h3>{n}</h3><p>{r}</p></div></div>' for im, n, r in A['people'])
    acts = ''.join(f'<div class="lact rv"><div class="h"><b>{i}</b><small>{d}</small></div><p>{w}</p><div class="we"><small>{A["acts_th"][1]}</small>{u}</div></div>' for i, d, w, u in A['acts'])
    names = ''.join(f'<div class="rv"><strong>{a}</strong><span>{b}</span></div>' for a, b in A['names'])
    nums = ''.join(f'<tr><td>{a}</td><td class="n num">{n}</td></tr>' for a, n in A['nums'])
    body = f'''<main id="main">
{phero(lang, 'about', [(U['nav_about'], None)], A['h1'], A['lede'], '', PAGE_IMG['about'])}
<section class="section"><div class="wrap">{sec_head('Innovent', A['org_h'], None)}<div class="chain">{chain}</div></div></section>
<section class="section mist"><div class="wrap">{sec_head(A['people_h'], A['people_h'], A['people_p'])}<div class="people">{people}</div></div></section>
<section class="section" id="legal"><div class="wrap">{sec_head('lex.uz', A['acts_h'], A['acts_p'])}<div class="acts" style="--x:0">{acts}</div></div></section>
<section class="section mist"><div class="wrap">{sec_head(A['names_h'], A['names_h'], None)}<div class="names">{names}</div></div></section>
<section class="section"><div class="wrap split"><div>{sec_head(A['nums_h'], A['nums_h'], None, cls='d-sm')}<div class="ph reveal" style="aspect-ratio:4/3;border-radius:var(--r-xl)">{img('big-guinness', '', '(max-width:900px) 100vw, 45vw')}</div></div>
<div><table class="ledger"><thead><tr><th>{A['nums_th'][0]}</th><th class="n">{A['nums_th'][1]}</th></tr></thead><tbody>{nums}</tbody></table><p class="muted" style="margin-top:16px;font-size:.82rem">{A['nums_src']}</p></div></div></section>
{cta(lang, A['band'], None, 'sign')}
</main>'''
    return head(lang, A['title'], A['desc'], path) + header(lang, 'about', path) + body + footer(lang)

def page_contact(lang):
    L = C[lang]; U = L['ui']; K = L['contact']; path = '/contact/'
    types = ''.join(f'<label><input type="radio" name="tashkilot_turi" value="{v}"{" checked" if i == 0 else ""}> {t}</label>' for i, (v, t) in enumerate(K['types']))
    opts = ''.join(f'<option>{o}</option>' for o in K['services'])
    det = ''.join(f'<div{" class=w" if j in (0, 6) else ""}><dt>{a}</dt><dd>{b}</dd></div>' for j, (a, b) in enumerate(K['details']))
    body = f'''<main id="main">
{phero(lang, 'contact', [(U['nav_contact'], None)], K['h1'], K['lede'], '', 'pk-2')}
<section class="section"><div class="wrap contact-wrap">
<aside class="contact-side rv" id="xat"><div class="ph">{img('sign', '', '(max-width:900px) 100vw, 40vw')}</div><h2 class="d-sm">{K['det_h']}</h2><dl>{det}</dl></aside>
<div class="form-card rv"><h2 class="d-sm">{K['form_h']}</h2>
<form id="request" name="murojaat" method="POST" action="{path}" data-livops-form="murojaat" netlify novalidate>
<input type="hidden" name="form-name" value="murojaat"><input type="hidden" name="til" value="{lang}">
<p class="hp"><label>Website <input name="website" tabindex="-1" autocomplete="off"></label></p>
<fieldset class="field"><legend>{K['f_type']}</legend><div class="radios">{types}</div></fieldset>
<div class="row2"><div class="field"><label for="f-name">{K['f_name']}</label><input id="f-name" name="ism" required autocomplete="name"><span class="err">{K['f_req']}</span></div>
<div class="field"><label for="f-pos">{K['f_pos']}</label><input id="f-pos" name="lavozim" autocomplete="organization-title"></div></div>
<div class="field"><label for="f-org">{K['f_org']}</label><input id="f-org" name="tashkilot" required autocomplete="organization"><span class="err">{K['f_req']}</span></div>
<div class="row2"><div class="field"><label for="f-tel">{K['f_tel']} <span class="hint">{K['f_tel_h']}</span></label><input id="f-tel" name="telefon" type="tel" required autocomplete="tel" inputmode="tel"><span class="err">{K['f_req']}</span></div>
<div class="field"><label for="f-mail">{K['f_mail']}</label><input id="f-mail" name="email" type="email" autocomplete="email"></div></div>
<div class="field"><label for="f-svc">{K['f_svc']}</label><select id="f-svc" name="xizmat">{opts}</select></div>
<div class="field"><label for="f-msg">{K['f_msg']} <span class="hint">{K['f_msg_h']}</span></label><textarea id="f-msg" name="xabar" rows="5" required></textarea><span class="err">{K['f_req']}</span></div>
<label class="consent"><input type="checkbox" name="rozilik" value="ha" required> <span>{K['f_consent'].replace('{privacy}', url(lang, 'privacy'))}</span></label>
<button class="btn btn-blue" type="submit">{K['f_send']} {ICON['arrow']}</button>
<p class="form-status" role="status" tabindex="-1" data-ok="{e(K['f_ok'])}" data-bad="{e(K['f_bad'])}"></p>
</form></div></div></section>
</main>'''
    return head(lang, K['title'], K['desc'], path) + header(lang, 'contact', path) + body + footer(lang)

def page_privacy(lang):
    L = C[lang]; U = L['ui']; P = L['privacy']; path = '/privacy/'
    body = f'''<main id="main">{phero(lang, 'privacy', [(U['privacy'], None)], P['h1'], P['desc'])}
<section class="section"><div class="wrap"><div class="prose" style="max-width:760px">{P['body']}<p class="muted" style="margin-top:28px">{U['updated']}: {UPDATED}</p></div></div></section></main>'''
    return head(lang, P['h1'][0], P['desc'], path) + header(lang, 'privacy', path) + body + footer(lang)

def page_404(lang):
    L = C[lang]; U = L['ui']; N = L['nf']
    body = f'''<main id="main">{phero(lang, '404', [], N['h1'], N['p'], f'<a class="btn btn-cyan" href="{url(lang, "home")}">{U["home"]} {ICON["arrow"]}</a>', 'big-night')}</main>'''
    return head(lang, N['h1'][0], N['p'], '/404') + header(lang, '404', '/') + body + footer(lang)

# ---------- build ----------
for lang in LANGS:
    write(lang, '/', page_home(lang))
    for k in ('gov', 'uni', 'biz'):
        write(lang, '/' + ROUTES[k] + '/', page_audience(lang, k))
    write(lang, '/services/', page_services(lang))
    write(lang, '/projects/', page_cases(lang))
    for s in CASE_SLUGS:
        write(lang, f'/projects/{s}/', page_case(lang, s))
    write(lang, '/technopark/', page_park(lang))
    write(lang, '/about/', page_about(lang))
    write(lang, '/contact/', page_contact(lang))
    write(lang, '/privacy/', page_privacy(lang))
    write(lang, '/404', page_404(lang))

sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for p in PAGES:
    if p.endswith('/404'): continue
    sm.append(f'<url><loc>{BASE_URL}{p}</loc><lastmod>2026-12-12</lastmod></url>')
sm.append('</urlset>')
open(os.path.join(DIST, 'sitemap.xml'), 'w').write('\n'.join(sm))
open(os.path.join(DIST, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n')
print(len(PAGES), 'pages')
