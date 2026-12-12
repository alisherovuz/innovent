#!/usr/bin/env python3
"""Builds the Innovent static site into dist/ from content_{uz,ru,en}.py."""
import os, re, html, importlib, sys, datetime
ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, 'dist')
sys.path.insert(0, ROOT)
UPDATED = '12.12.2026'
BASE_URL = 'https://innovent.space'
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

C = {}
for l in LANGS:
    mod = importlib.import_module('content_' + l)
    C[l] = uzq(mod.L) if l == 'uz' else mod.L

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

# ---------- chrome ----------
def head(lang, title, desc, path, extra=''):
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
<meta property="og:type" content="website">
<meta property="og:title" content="{e(full)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{BASE_URL}/assets/img/th-hall-1600.jpg">
<meta property="og:url" content="{BASE_URL}{PREFIX[lang]}{path}">
<meta name="theme-color" content="#0f1435">
<link rel="icon" type="image/png" href="/assets/brand/mark_dark.png">
<link rel="preload" href="/assets/fonts/onest-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/source-serif-4-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v=2">
<script>(function(){{var d=document.documentElement;d.classList.add('js');try{{var t=localStorage.getItem('inv-text'),c=localStorage.getItem('inv-contrast'),m=localStorage.getItem('inv-motion');if(t==='1')d.classList.add('t-1');if(t==='2')d.classList.add('t-2');if(c==='1')d.classList.add('hc');if(m==='1')d.classList.add('calm')}}catch(e){{}}}})();</script>
{extra}
</head>
<body>
<a class="skip" href="#main">{U['skip']}</a>
'''

def header(lang, key, path):
    L = C[lang]; U = L['ui']
    aud = [('gov', U['nav_gov']), ('uni', U['nav_uni']), ('biz', U['nav_biz'])]
    util_links = ''.join(f'<a href="{url(lang, k)}"{" aria-current=page" if k == key else ""}>{e(t)}</a>' for k, t in aud)
    langs = ''.join(f'<a href="{PREFIX[l]}{path}" hreflang="{l}" lang="{l}"{" aria-current=true" if l == lang else ""}>{C[l]["short"]}</a>' for l in LANGS)
    main = [('services', U['nav_services']), ('cases', U['nav_cases']), ('park', U['nav_park']), ('about', U['nav_about']), ('contact', U['nav_contact'])]
    items = ''.join(f'<li><a href="{url(lang, k)}"{" aria-current=page" if (k == key or (k == "cases" and key == "case")) else ""}>{e(t)}</a></li>' for k, t in main)
    mob = ''.join(f'<a href="{url(lang, k)}">{e(t)}</a><br>' for k, t in aud)
    return f'''<div class="util"><div class="wrap">
<nav aria-label="{e(U['aud_label'])}">{util_links}</nav>
<div class="tools"><button class="a11y-toggle" type="button" aria-expanded="false" aria-controls="a11y">{U['a11y']}</button><div class="langs" role="group" aria-label="Til / Язык / Language">{langs}</div></div>
</div>
<div class="a11y-panel" id="a11y" role="dialog" aria-label="{e(U['a11y'])}">
<h2>{U['a11y']}</h2>
<fieldset><legend>{U['a_text']}</legend><div class="seg"><button type="button" data-pref="text" data-val="0">A</button><button type="button" data-pref="text" data-val="1">A+</button><button type="button" data-pref="text" data-val="2">A++</button></div></fieldset>
<fieldset><legend>{U['a_contrast']}</legend><div class="seg"><button type="button" data-pref="contrast" data-val="0">{U['a_normal']}</button><button type="button" data-pref="contrast" data-val="1">{U['a_high']}</button></div></fieldset>
<fieldset><legend>{U['a_motion']}</legend><div class="seg"><button type="button" data-pref="motion" data-val="0">{U['a_on']}</button><button type="button" data-pref="motion" data-val="1">{U['a_off']}</button></div></fieldset>
<button type="button" class="close">{U['a_close']}</button>
</div></div>
<header class="site-header"><div class="wrap">
<a class="brand" href="{url(lang, 'home')}"><img src="/assets/brand/innovent_dark.png" width="600" height="124" alt="Innovent"><span>{U['affil_short']}</span></a>
<nav class="mainnav" id="mainnav" aria-label="{e(U['nav_label'])}"><ul>{items}</ul>
<div class="mobile-extra"><p>{U['aud_label']}</p>{mob}</div></nav>
<a class="btn btn-primary" href="{url(lang, 'contact')}">{U['cta']}</a>
<button class="menu-btn" type="button" aria-controls="mainnav" aria-expanded="false" data-open="{U['menu']}" data-close="{U['close']}">{U['menu']}</button>
</div></header>
'''

def footer(lang):
    L = C[lang]; U = L['ui']; K = L['contacts']
    return f'''<footer class="site-footer"><div class="wrap">
<div class="f-top">
<div class="lead"><p class="serif">{U['f_lead']}</p>
<div class="btns on-navy"><a class="btn btn-primary" href="{url(lang, 'contact')}">{U['cta']}</a><a class="btn btn-line" href="/assets/Innovent-profil-2026.pdf" download>{U['profile']} <small>PDF, 5 MB</small></a></div></div>
<dl class="rec">
<div><dt>{U['phone']}</dt><dd><a href="tel:+998555150955">+998 55 515 09 55</a></dd></div>
<div><dt>{U['email']}</dt><dd><a href="mailto:info@innotechnopark.com">info@innotechnopark.com</a></dd></div>
<div><dt>Telegram</dt><dd><a href="https://t.me/innotechnopark" rel="noopener">t.me/innotechnopark</a></dd></div>
<div><dt>{U['hours']}</dt><dd>{K['hours']}</dd></div>
<div><dt>{U['address']}</dt><dd>{K['address']}</dd></div>
<div><dt>{U['letters']}</dt><dd>{K['letters']}</dd></div>
</dl></div>
<div class="f-legal">
<div class="who"><img src="/assets/brand/innovent_white.png" width="600" height="124" alt="Innovent"><p>{U['f_legal']}</p><p>© 2026 Innovent. {U['updated']}: {UPDATED}</p></div>
<ul><li><a href="{url(lang, 'privacy')}">{U['privacy']}</a></li><li><a href="https://innotechnopark.com/" rel="noopener">innotechnopark.com</a></li><li><a href="https://yito.uz/" rel="noopener">yito.uz</a></li><li><a href="https://lex.uz/" rel="noopener">lex.uz</a></li></ul>
</div></div></footer>
<script src="/assets/site.js?v=2" defer></script>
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
def case_card(lang, slug, variant='', sizes='(max-width: 900px) 100vw, 40vw'):
    c = C[lang]['cases'][slug]
    return (f'<a class="case-card {variant}" href="{url(lang, "cases", slug)}">'
            f'<div class="frame">{picture(c["cover"], c["cover_alt"], sizes, vt="case-" + slug)}</div>'
            f'<div><div class="m"><span>{c["when"]}</span><span aria-hidden="true">·</span><span>{c["client_short"]}</span></div>'
            f'<h3>{c["title"]}</h3><p>{c["summary"]}</p></div></a>')

def cta_band(lang, title, sub=None):
    U = C[lang]['ui']
    return f'''<section class="section stone band-top"><div class="wrap cta-band"><h2>{title}</h2>
<div class="act"><a class="btn btn-primary" href="{url(lang, 'contact')}">{U['cta']}</a><a class="btn btn-line" href="/assets/Innovent-profil-2026.pdf" download>{U['profile']} <small>PDF, 5 MB</small></a>{f'<p>{sub}</p>' if sub else ''}</div></div></section>'''

# ---------- pages ----------
def page_home(lang):
    L = C[lang]; U = L['ui']; H = L['home']
    aud = ''.join(f'<li><a href="{url(lang, k)}"><span class="who">{t}</span><span class="what">{d}</span><span class="go">{U["more"]}</span></a></li>' for k, t, d in H['aud'])
    rows = ''.join(f'<tr><td><a href="{url(lang, "services")}#{s}">{n}</a></td><td class="num" data-h="{H["th"][1]}">{d}</td><td data-h="{H["th"][2]}">{g}</td></tr>' for s, n, d, g in L['svc_rows'])
    strip = ''.join(f'<figure>{"<div class=frame>" + picture(n, a, "(max-width: 700px) 80vw, 30vw") + "</div>"}<figcaption>{a}</figcaption></figure>' for n, a in H['strip'])
    dl = ''.join(f'<dt class="num">{a}</dt><dd>{b}</dd>' for a, b in H['park_dl'])
    def way_link(kind, label):
        h = {'contact': url(lang, 'contact'), 'letter': url(lang, 'contact') + '#xat', 'tg': 'https://t.me/innotechnopark', 'pdf': '/assets/Innovent-profil-2026.pdf'}[kind]
        return f'<a href="{h}"{" download" if kind == "pdf" else ""}>{label}</a>'
    ways = ''.join(f'<li><div><strong>{a}</strong><span>{b}</span></div>{way_link(k, t)}</li>' for a, b, k, t in H['ways'])
    body = f'''<main id="main">
<section class="home-intro"><div class="wrap grid">
<div class="text"><div><h1>{rise(H['h1'])}</h1><p class="lede fade-in">{H['lede']}</p>
<div class="ctas fade-in"><a class="btn btn-primary" href="{url(lang, 'contact')}">{U['cta']}</a><a class="btn btn-line" href="{url(lang, 'services')}">{H['cta2']}</a></div></div>
<p class="affil fade-in">{H['affil']}</p></div>
<div class="pic">{fig('th-hall', H['pic_alt'], H['pic_cap'], sizes='(max-width: 900px) 100vw, 50vw', eager=True, settle=False)}</div>
</div></section>
<section class="section tight"><div class="wrap">
<div class="sec-top"><h2>{H['aud_h']}</h2><p>{H['aud_p']}</p></div>
<ul class="audiences">{aud}</ul></div></section>
<section class="section stone"><div class="wrap">
<div class="sec-top"><h2>{H['cases_h']}</h2><p class="aside"><a href="{url(lang, 'cases')}">{H['cases_all']}</a></p></div>
<div class="cases-feature"><div class="big">{case_card(lang, CASE_SLUGS[0], sizes='(max-width: 900px) 100vw, 58vw')}</div>
<div class="stack">{case_card(lang, CASE_SLUGS[1], sizes='(max-width: 900px) 50vw, 20vw')}{case_card(lang, CASE_SLUGS[2], sizes='(max-width: 900px) 50vw, 20vw')}</div></div>
</div></section>
<section class="section"><div class="wrap">
<div class="sec-top"><h2>{H['svc_h']}</h2><p>{H['svc_p']}</p></div>
<table class="svc-table"><thead><tr><th>{H['th'][0]}</th><th>{H['th'][1]}</th><th>{H['th'][2]}</th></tr></thead><tbody>{rows}</tbody></table>
<p style="margin-top:22px"><a href="{url(lang, 'services')}">{H['svc_link']}</a></p>
</div></section>
<section class="section navy on-navy" aria-labelledby="park-h"><div class="wrap park">
<div class="pic">{fig('pr-5', H['park_alt'], H['park_cap'], sizes='(max-width: 900px) 100vw, 58vw')}</div>
<div class="txt"><h2 id="park-h">{H['park_h']}</h2><p>{H['park_p']}</p><dl>{dl}</dl><a class="btn btn-line" href="{url(lang, 'park')}">{H['park_link']}</a></div>
</div></section>
<section class="section tight" aria-label="{e(H['strip_label'])}"><div class="strip"><div class="strip-track">{strip}</div></div></section>
<section class="section"><div class="wrap start"><h2>{H['start_h']}</h2><ul class="ways">{ways}</ul></div></section>
</main>'''
    return head(lang, U['site'], H['desc'], '/') + header(lang, 'home', '/') + body + footer(lang)

def page_audience(lang, key):
    L = C[lang]; U = L['ui']; A = L[key]; path = '/' + ROUTES[key] + '/'
    steps = ''.join(f'<li><h3>{h}</h3><span class="dur">{d}</span><p>{p}</p></li>' for h, d, p in A['steps'])
    pack = ''.join(f'<li><strong>{a}</strong><span>{b}</span></li>' for a, b in A['pack'])
    gets = ''.join(f'<li><strong>{a}</strong><span>{b}</span></li>' for a, b in A['gets'])
    needs = ''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in A['needs'])
    rel = ''.join(case_card(lang, s) for s in A['related'])
    extra = f'<section class="section stone"><div class="wrap cols"><div class="c-1-4 side-head"><h2>{A["extra_h"]}</h2></div><div class="c-5-12 prose">{A["extra"]}</div></div></section>' if A.get('extra') else ''
    body = f'''<main id="main">
<section class="page-intro"><div class="wrap">{crumbs(lang, [(A['crumb'], None)])}<div class="grid">
<h1>{rise(A['h1'])}</h1><p class="lede fade-in">{A['lede']}</p>
<div class="side fade-in"><a class="btn btn-primary" href="{url(lang, 'contact')}?type={key}">{A['cta']}</a></div></div></div></section>
<section class="section"><div class="wrap cols"><div class="c-1-4 side-head"><h2>{A['steps_h']}</h2></div>
<div class="c-5-12"><ol class="steps">{steps}</ol><p class="note" style="margin-top:24px">{A['steps_note']}</p></div></div></section>
<section class="section stone"><div class="wrap">
<div class="sec-top"><h2>{A['pack_h']}</h2><p>{A['pack_p']}</p></div><ul class="deliver">{pack}</ul>
<div class="sec-top" style="margin-top:64px"><h2>{A['gets_h']}</h2></div><ul class="deliver">{gets}</ul></div></section>
<section class="section"><div class="wrap cols"><div class="c-1-4 side-head"><h2>{A['needs_h']}</h2></div><div class="c-5-12"><dl class="facts">{needs}</dl><p class="note" style="margin-top:28px">{A['money']}</p></div></div></section>
{extra}
<section class="section"><div class="wrap"><div class="sec-top"><h2>{A['rel_h']}</h2><p class="aside"><a href="{url(lang, 'cases')}">{U['all_cases']}</a></p></div><div class="related">{rel}</div></div></section>
{cta_band(lang, A['band'])}
</main>'''
    return head(lang, A['title'], A['desc'], path) + header(lang, key, path) + body + footer(lang)

def page_services(lang):
    L = C[lang]; U = L['ui']; S = L['services']; path = '/services/'
    idx = ''.join(f'<li><a href="#{s["id"]}">{s["name"]}</a></li>' for s in S['items'])
    blocks = ''
    for s in S['items']:
        we = ''.join(f'<li>{x}</li>' for x in s['we']); you = ''.join(f'<li>{x}</li>' for x in s['you'])
        facts = ''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in s['facts'])
        blocks += f'''<article class="svc" id="{s['id']}"><h2>{s['name']}</h2><p class="meta">{s['dur']}</p>
<div class="prose"><p>{s['p']}</p></div><dl class="facts" style="margin-top:26px">{facts}</dl>
<div class="two"><div><h3>{S['we_h']}</h3><ul>{we}</ul></div><div><h3>{S['you_h']}</h3><ul>{you}</ul></div></div></article>'''
    body = f'''<main id="main">
<section class="page-intro"><div class="wrap">{crumbs(lang, [(U['nav_services'], None)])}<div class="grid">
<h1>{rise(S['h1'])}</h1><p class="lede fade-in">{S['lede']}</p></div></div></section>
<section class="section"><div class="wrap svc-layout"><aside class="svc-index"><nav aria-label="{e(U['nav_services'])}"><ol>{idx}</ol></nav></aside>
<div class="svc-body">{blocks}</div></div></section>
{cta_band(lang, S['band'], S['band_p'])}
</main>'''
    return head(lang, S['title'], S['desc'], path) + header(lang, 'services', path) + body + footer(lang)

def page_cases(lang):
    L = C[lang]; U = L['ui']; P = L['cases_index']; path = '/projects/'
    items = ''
    for s in CASE_SLUGS:
        c = L['cases'][s]
        items += (f'<li><a href="{url(lang, "cases", s)}"><div class="frame settle">{picture(c["cover"], c["cover_alt"], "(max-width: 860px) 100vw, 22vw", vt="case-" + s)}</div>'
                  f'<div><h2>{c["title"]}</h2><p>{c["summary"]}</p></div>'
                  f'<div class="m"><span><b>{U["client"]}</b> {c["client"]}</span><span><b>{U["when"]}</b> {c["when"]}</span><span><b>{U["format"]}</b> {c["format"]}</span></div></a></li>')
    led = ''.join(f'<tr><td>{a}</td><td>{b}</td><td class="n num">{n}</td></tr>' for a, b, n in P['ledger'])
    body = f'''<main id="main">
<section class="page-intro"><div class="wrap">{crumbs(lang, [(U['nav_cases'], None)])}<div class="grid">
<h1>{rise(P['h1'])}</h1><p class="lede fade-in">{P['lede']}</p></div></div></section>
<section class="section"><div class="wrap"><ul class="case-list">{items}</ul></div></section>
<section class="section stone"><div class="wrap cols"><div class="c-1-4 side-head"><h2>{P['led_h']}</h2></div>
<div class="c-5-12"><p style="margin-bottom:28px;color:var(--ink-2)">{P['led_p']}</p>
<table class="ledger"><thead><tr><th>{P['led_th'][0]}</th><th>{P['led_th'][1]}</th><th class="n">{P['led_th'][2]}</th></tr></thead><tbody>{led}</tbody></table>
<p class="meta" style="margin-top:16px">{P['led_src']}</p></div></div></section>
{cta_band(lang, P['band'])}
</main>'''
    return head(lang, P['title'], P['desc'], path) + header(lang, 'cases', path) + body + footer(lang)

def page_case(lang, slug):
    L = C[lang]; U = L['ui']; c = L['cases'][slug]; path = f'/projects/{slug}/'
    facts = ''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in c['facts'])
    figs = ''
    if c.get('figs'):
        (a, aa, ac), (b, ba, bc) = c['figs']
        figs = f'<div class="figs" style="margin:8px 0 72px"><div class="a">{fig(a, aa, ac, sizes="(max-width: 760px) 100vw, 58vw")}</div><div class="b">{fig(b, ba, bc, sizes="(max-width: 760px) 100vw, 40vw")}</div></div>'
    secs = ''
    for n, (h, content) in enumerate(c['sections']):
        secs += f'<div class="cols" style="margin-bottom:56px"><div class="c-1-4"><h2>{h}</h2></div><div class="c-5-12 prose">{content}</div></div>'
        if n == 1: secs += figs
    i = CASE_SLUGS.index(slug); nxt = CASE_SLUGS[(i + 1) % len(CASE_SLUGS)]
    body = f'''<div class="progress" aria-hidden="true"></div>
<main id="main"><article>
<section class="case-hero"><div class="wrap">{crumbs(lang, [(U['nav_cases'], url(lang, 'cases')), (c['crumb'], None)])}
<div class="cols"><div class="c-1-8"><h1>{rise(c['h1'])}</h1><p class="lede fade-in">{c['lede']}</p></div></div>
<div class="cols"><div class="c-1-8"><dl class="facts">{facts}</dl></div></div>
<div class="pic">{fig(c['cover'], c['cover_alt'], c['cover_cap'], sizes='100vw', eager=True, vt='case-' + slug, settle=False)}</div></div></section>
<section class="section case-body"><div class="wrap">{secs}</div></section>
</article>
<section class="section tight"><div class="wrap"><a class="next-case" href="{url(lang, 'cases', nxt)}"><div><span>{U['next_case']}</span><strong>{L['cases'][nxt]['title']}</strong></div><span>{L['cases'][nxt]['when']}</span></a></div></section>
{cta_band(lang, U['case_band'])}
</main>'''
    return head(lang, c['crumb'], c['summary'], path) + header(lang, 'case', path) + body + footer(lang)

def page_park(lang):
    L = C[lang]; U = L['ui']; P = L['park']; path = '/technopark/'
    sp = ''
    for i, (img, alt, h, p) in enumerate(P['spaces']):
        if i == 0:
            sp += f'<div class="space wide">{fig(img, alt, None, sizes="(max-width: 860px) 100vw, 58vw")}<div><h3>{h}</h3>{p}</div></div>'
        else:
            sp += f'<div class="space">{fig(img, alt, None, sizes="(max-width: 860px) 100vw, 50vw")}<h3>{h}</h3><p>{p}</p></div>'
    facts = ''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in P['facts'])
    body = f'''<main id="main">
<section class="page-intro"><div class="wrap">{crumbs(lang, [(U['nav_park'], None)])}<div class="grid">
<h1>{rise(P['h1'])}</h1><p class="lede fade-in">{P['lede']}</p></div></div></section>
<section class="section tight"><div class="wrap">{fig('building', P['bld_alt'], P['bld_cap'], frame_cls='', sizes='100vw')}</div></section>
<section class="section"><div class="wrap cols"><div class="c-1-4 side-head"><h2>{P['facts_h']}</h2></div><div class="c-5-12"><dl class="facts">{facts}</dl></div></div></section>
<section class="section stone"><div class="wrap"><div class="sec-top"><h2>{P['sp_h']}</h2><p>{P['sp_p']}</p></div><div class="spaces">{sp}</div></div></section>
<section class="section"><div class="wrap cols"><div class="c-1-4 side-head"><h2>{P['res_h']}</h2></div><div class="c-5-12 prose">{P['res']}</div></div></section>
<section class="section stone"><div class="wrap cols"><div class="c-1-4 side-head"><h2>{P['visit_h']}</h2></div><div class="c-5-12 prose">{P['visit']}</div></div></section>
{cta_band(lang, P['band'])}
</main>'''
    return head(lang, P['title'], P['desc'], path) + header(lang, 'park', path) + body + footer(lang)

def page_about(lang):
    L = C[lang]; U = L['ui']; A = L['about']; path = '/about/'
    org = ''.join(f'<li><strong>{a}</strong><span>{b}</span></li>' for a, b in A['org'])
    people = ''.join(f'<div class="person">{fig(img, n, None, sizes="(max-width: 600px) 100vw, 25vw")}<h3>{n}</h3><p>{r}</p></div>' for img, n, r in A['people'])
    acts = ''.join(f'<li><div class="id">{i}<small>{d}</small></div><p><b>{A["acts_th"][0]}</b>{w}</p><p><b>{A["acts_th"][1]}</b>{u}</p></li>' for i, d, w, u in A['acts'])
    names = ''.join(f'<li>{a}<span>{b}</span></li>' for a, b in A['names'])
    led = ''.join(f'<tr><td>{a}</td><td class="n num">{n}</td></tr>' for a, n in A['nums'])
    body = f'''<main id="main">
<section class="page-intro"><div class="wrap">{crumbs(lang, [(U['nav_about'], None)])}<div class="grid">
<h1>{rise(A['h1'])}</h1><p class="lede fade-in">{A['lede']}</p></div></div></section>
<section class="section"><div class="wrap cols"><div class="c-1-4 side-head"><h2>{A['org_h']}</h2></div><div class="c-5-12"><ul class="org">{org}</ul></div></div></section>
<section class="section stone"><div class="wrap"><div class="sec-top"><h2>{A['people_h']}</h2><p>{A['people_p']}</p></div><div class="people">{people}</div></div></section>
<section class="section" id="legal"><div class="wrap"><div class="sec-top"><h2>{A['acts_h']}</h2><p>{A['acts_p']}</p></div><ul class="acts">{acts}</ul></div></section>
<section class="section stone"><div class="wrap cols"><div class="c-1-4 side-head"><h2>{A['names_h']}</h2></div><div class="c-5-12"><ul class="names">{names}</ul></div></div></section>
<section class="section"><div class="wrap cols"><div class="c-1-4 side-head"><h2>{A['nums_h']}</h2></div><div class="c-5-12">
<table class="ledger"><thead><tr><th>{A['nums_th'][0]}</th><th class="n">{A['nums_th'][1]}</th></tr></thead><tbody>{led}</tbody></table><p class="meta" style="margin-top:16px">{A['nums_src']}</p></div></div></section>
{cta_band(lang, A['band'])}
</main>'''
    return head(lang, A['title'], A['desc'], path) + header(lang, 'about', path) + body + footer(lang)

def page_contact(lang):
    L = C[lang]; U = L['ui']; K = L['contact']; path = '/contact/'
    types = ''.join(f'<label><input type="radio" name="tashkilot_turi" value="{v}"{" checked" if i == 0 else ""}> {t}</label>' for i, (v, t) in enumerate(K['types']))
    opts = ''.join(f'<option>{o}</option>' for o in K['services'])
    det = ''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in K['details'])
    body = f'''<main id="main">
<section class="page-intro"><div class="wrap">{crumbs(lang, [(U['nav_contact'], None)])}<div class="grid">
<h1>{rise(K['h1'])}</h1><p class="lede fade-in">{K['lede']}</p></div></div></section>
<section class="section"><div class="wrap contact-grid">
<div class="form"><h2 style="margin-bottom:26px">{K['form_h']}</h2>
<form id="request" name="murojaat" method="POST" action="{path}" data-livops-form="murojaat" netlify novalidate>
<input type="hidden" name="form-name" value="murojaat"><input type="hidden" name="til" value="{lang}">
<p class="hp"><label>Website <input name="website" tabindex="-1" autocomplete="off"></label></p>
<fieldset class="field"><legend>{K['f_type']}</legend><div class="radios">{types}</div></fieldset>
<div class="row2">
<div class="field"><label for="f-name">{K['f_name']}</label><input id="f-name" name="ism" required autocomplete="name"><span class="err">{K['f_req']}</span></div>
<div class="field"><label for="f-pos">{K['f_pos']}</label><input id="f-pos" name="lavozim" autocomplete="organization-title"></div></div>
<div class="field"><label for="f-org">{K['f_org']}</label><input id="f-org" name="tashkilot" required autocomplete="organization"><span class="err">{K['f_req']}</span></div>
<div class="row2">
<div class="field"><label for="f-tel">{K['f_tel']} <span class="hint">{K['f_tel_h']}</span></label><input id="f-tel" name="telefon" type="tel" required autocomplete="tel" inputmode="tel"><span class="err">{K['f_req']}</span></div>
<div class="field"><label for="f-mail">{K['f_mail']}</label><input id="f-mail" name="email" type="email" autocomplete="email"></div></div>
<div class="field"><label for="f-svc">{K['f_svc']}</label><select id="f-svc" name="xizmat">{opts}</select></div>
<div class="field"><label for="f-msg">{K['f_msg']} <span class="hint">{K['f_msg_h']}</span></label><textarea id="f-msg" name="xabar" rows="6" required></textarea><span class="err">{K['f_req']}</span></div>
<label class="consent"><input type="checkbox" name="rozilik" value="ha" required> <span>{K['f_consent'].replace('{privacy}', url(lang, 'privacy'))}</span></label>
<button class="btn btn-primary" type="submit">{K['f_send']}</button>
<p class="form-status" role="status" tabindex="-1" data-ok="{e(K['f_ok'])}" data-bad="{e(K['f_bad'])}"></p>
</form></div>
<aside class="details"><h2 style="margin-bottom:26px" id="xat">{K['det_h']}</h2><dl>{det}</dl></aside>
</div></section>
</main>'''
    return head(lang, K['title'], K['desc'], path) + header(lang, 'contact', path) + body + footer(lang)

def page_privacy(lang):
    L = C[lang]; U = L['ui']; P = L['privacy']; path = '/privacy/'
    body = f'''<main id="main"><section class="page-intro"><div class="wrap">{crumbs(lang, [(U['privacy'], None)])}<div class="grid"><h1>{rise(P['h1'])}</h1></div></div></section>
<section class="section"><div class="wrap cols"><div class="c-1-8 prose">{P['body']}<p class="meta" style="margin-top:28px">{U['updated']}: {UPDATED}</p></div></div></section></main>'''
    return head(lang, P['h1'][0], P['desc'], path) + header(lang, 'privacy', path) + body + footer(lang)

def page_404(lang):
    L = C[lang]; U = L['ui']; N = L['nf']
    body = f'''<main id="main"><section class="page-intro" style="border:0;min-height:50vh"><div class="wrap"><div class="grid"><h1>{rise(N['h1'])}</h1><p class="lede">{N['p']}</p>
<div class="side"><a class="btn btn-primary" href="{url(lang, 'home')}">{U['home']}</a></div></div></div></section></main>'''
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
