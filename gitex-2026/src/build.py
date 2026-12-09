"""Builds the two T&I News GITEX 2026 magazines as A4 PDFs.
python3 build.py guide      -> out/exhibitor-guide.pdf   (from exhibitors.json)
python3 build.py coverage   -> out/coverage-edition.pdf  (from coverage.json, edition number + date in EDITION)
Copy is written without dash characters on purpose (house style)."""
import json, sys, re, html, collections, os
from pathlib import Path
ROOT = Path(__file__).parent.resolve(); OUT = ROOT / 'out'; OUT.mkdir(exist_ok=True)
EDITION = dict(no='01', date='Wednesday 9 December 2026', day='Day 2 of 4')

CSS = """
@font-face{font-family:Cal;src:url(CalSans.ttf)}@font-face{font-family:Mono;src:url(JetBrainsMono.ttf)}
@page{size:210mm 297mm;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Cal,system-ui,sans-serif;color:#0B1A1F;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.pg{width:210mm;height:297mm;position:relative;overflow:hidden;page-break-after:always;background:#F4F8F7}
.pg.dark{background:#06141A;color:#fff}
.pea{background:linear-gradient(180deg,#0B3D2E 0%,#0F7B6C 28%,#1C9BB8 52%,#3F5FDA 78%,#2A1E7A 100%);color:#fff}
.mono{font-family:Mono,monospace;letter-spacing:.14em;text-transform:uppercase;font-size:8.5pt}
.in{position:absolute;inset:16mm 15mm 18mm}
.foot{position:absolute;left:15mm;right:15mm;bottom:8mm;display:flex;justify-content:space-between;font-family:Mono,monospace;font-size:7pt;letter-spacing:.12em;color:#5B7279;text-transform:uppercase}
.dark .foot,.pea .foot{color:rgba(255,255,255,.65)}
h1{font-size:54pt;line-height:.95;font-weight:400;letter-spacing:-.01em}
h2{font-size:30pt;line-height:1.02;font-weight:400}
h3{font-size:15pt;line-height:1.1;font-weight:400}
p{font-size:10.5pt;line-height:1.5}
.kick{color:#0F7B6C}.dark .kick,.pea .kick{color:#6FD6EA}
.rule{height:2px;width:22mm;background:#1C9BB8;margin:5mm 0}
.cover-img{position:absolute;inset:0;background-size:cover;background-position:center}
.shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(4,12,16,.55) 0%,rgba(4,12,16,.15) 35%,rgba(4,12,16,.85) 72%,rgba(4,12,16,.97) 100%)}
.logos{display:flex;align-items:center;gap:6mm}.logos img{height:9mm}.logos i{width:1px;height:10mm;background:rgba(255,255,255,.5)}
.logos.dk i{background:rgba(11,61,46,.4)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:4mm}
.card{background:#fff;border-radius:3mm;padding:3.8mm 4.2mm;height:39mm;overflow:hidden;border:1px solid #DCE8E6;display:flex;gap:3.5mm;min-height:0}
.mg{flex:0 0 12mm;height:12mm;border-radius:2.5mm;display:flex;align-items:center;justify-content:center;color:#fff;font-size:13pt}
.lgo{flex:0 0 17mm;height:17mm;border-radius:2.5mm;background:#fff;border:1px solid #E3ECEA;display:flex;align-items:center;justify-content:center;padding:1.5mm}.lgo img{max-width:100%;max-height:100%;object-fit:contain}
.card b{display:block;font-weight:400;font-size:11pt;line-height:1.12;margin-bottom:1mm}
.card .st{font-family:Mono,monospace;font-size:7pt;letter-spacing:.08em;color:#3F5FDA;text-transform:uppercase}
.card .ds{font-size:8.2pt;line-height:1.38;color:#38525A;margin-top:1.3mm}
.az{column-count:3;column-gap:6mm;font-size:7.4pt;line-height:1.32}
.az div{break-inside:avoid;display:flex;justify-content:space-between;gap:2mm;border-bottom:1px dotted #CBDAD7;padding:.55mm 0;white-space:nowrap}.az div a{overflow:hidden;text-overflow:ellipsis}
.az div span{font-family:Mono,monospace;font-size:6.4pt;color:#0F7B6C;white-space:nowrap}
.az h4{font-weight:400;font-size:13pt;color:#1C9BB8;margin:1.5mm 0 .5mm;break-after:avoid}
.bar{display:flex;align-items:center;gap:3mm;margin:2.1mm 0;font-size:9.5pt}
.bar .l{flex:0 0 62mm}.bar .t{flex:1;height:5mm;background:#E2ECEA;border-radius:2.5mm;overflow:hidden}.bar .t i{display:block;height:100%;background:linear-gradient(90deg,#0F7B6C,#1C9BB8,#3F5FDA)}
.bar .n{flex:0 0 12mm;text-align:right;font-family:Mono,monospace;font-size:8pt}
.stat{border-top:2px solid #1C9BB8;padding-top:3mm}.stat b{display:block;font-size:34pt;font-weight:400;line-height:1}.stat span{font-size:10pt;color:#38525A}
.dark .stat span,.pea .stat span{color:rgba(255,255,255,.8)}
.art{columns:2;column-gap:7mm}.art p{font-size:9.8pt;line-height:1.5;margin-bottom:2.6mm}
.art h3,.art h4{font-size:11.5pt;font-weight:400;margin:1mm 0 1.6mm;color:#0F7B6C;break-after:avoid}
.art ul{padding-left:4mm;margin-bottom:2.6mm}.art li{font-size:9.6pt;line-height:1.45;margin-bottom:1mm}
.qr{width:26mm;height:26mm;background:#fff;padding:1.5mm;border-radius:2mm}
.pill{display:inline-block;background:#fff;color:#0B3D2E;border-radius:99px;padding:2.2mm 6mm;font-size:13pt}
.toc div{display:flex;gap:5mm;padding:3.2mm 0;border-bottom:1px solid #DCE8E6;font-size:12pt}.toc div span{font-family:Mono,monospace;color:#1C9BB8;font-size:9pt;flex:0 0 10mm;padding-top:1mm}
"""
def esc(s): return html.escape(s or '', quote=True)
def foot(left, n, dark=False): return f'<div class="foot"><span>{left}</span><span>{n:02d}</span></div>'
def logos(dark=False):
    if dark: return '<div class="logos"><img src="img/ti-news-logo-white.png"><i></i><img src="img/gitex-global-white.png"></div>'
    return '<div class="logos dk"><img src="img/ti-dark.png"><i></i><img src="img/gx-dark.png"></div>'
COLS = ['#0F7B6C', '#1C9BB8', '#3F5FDA', '#2A1E7A', '#0B3D2E']
def mono_mark(name, i):
    w = re.sub(r'[^A-Za-z0-9 ]', ' ', name).split()
    ini = (w[0][0] + (w[1][0] if len(w) > 1 else (w[0][1] if len(w[0]) > 1 else ''))).upper() if w else '•'
    return f'<div class="mg" style="background:{COLS[i % 5]}">{esc(ini)}</div>'
SHORTC = {'United States of America': 'USA', 'United Arab Emirates': 'UAE', 'United Kingdom': 'UK', 'Taiwan Province, People’s Republic of China': 'Taiwan', 'Hong Kong Special Administrative Region': 'Hong Kong', 'Republic Of Korea': 'South Korea', 'Russian Federation': 'Russia'}
def short_c(c): return SHORTC.get(c or '', c or '')
def first_sentence(d, n=104):
    d = re.sub(r'\s+', ' ', d or '').strip().rstrip('.')
    s = re.split(r'(?<=[a-z0-9\)])\. ', d)[0]
    if len(s) > n: s = s[:n].rsplit(' ', 1)[0].rstrip(',;:') + '…'
    return s

def render(pages, name):
    doc = f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(pages)}</body></html>'
    (ROOT / f'{name}.html').write_text(doc)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = b.new_page(); pg.goto((ROOT / f'{name}.html').as_uri()); pg.wait_for_timeout(600)
        pg.pdf(path=str(OUT / f'{name}.pdf'), width='210mm', height='297mm', print_background=True, prefer_css_page_size=True)
        b.close()
    print('built', OUT / f'{name}.pdf', len(pages), 'pages')

# ======================================================= EXHIBITOR GUIDE
GROUPS = [
    ('Artificial Intelligence', ['Artificial Intelligence'], 'hd/g1.jpg'),
    ('Cybersecurity', ['Cyber security'], 'hd/g11.jpg'),
    ('Internet of Things', ['Internet of Things (IOT)'], 'hd/g15.jpg'),
    ('5G and Telecoms', ['5G & Telecommunications', 'Networking & Infrastructure'], 'hd/g7.jpg'),
    ('Cloud, Data and Data Centres', ['Cloud Services', 'Big Data & Analytics', 'Data Centres', 'Quantum & High Performance Computing'], 'hd/g21.jpg'),
    ('Consumer Tech and Smart Home', ['Consumer Tech, Smart Home & Smart Workplace', 'Mobile Accessories & Peripherals'], 'hd/g0.jpg'),
    ('Gaming and Extended Reality', ['Gaming', 'AR/VR/MR & Gaming'], 'hd/g30.jpg'),
    ('HealthTech', ['HealthTech'], 'hd/g16.jpg'),
    ('Mobility and Smart Cities', ['Future Mobility & Transportation', 'Smart Cities', 'Energy Tech'], 'hd/g9.jpg'),
    ('Fintech, Retail and Commerce', ['Digital Finance', 'Blockchain', 'Retail Tech', 'Ecommerce'], 'hd/g3.jpg'),
    ('Media, Marketing and Software', ['Media, Marketing & Advertising Tech', 'Software Services', 'Coding and Development'], 'hd/g22.jpg'),
    ('3D Printing and Smart Manufacturing', ['3D Printing & Printing Services', 'Smart Manufacturing'], 'hd/g25.jpg'),
]
def select(ex):
    used = set(); out = []
    for gi, (gname, keys, img) in enumerate(GROUPS):
        pool = [e for e in ex if e['s'] and e['s'][0] in keys and len(e['d']) > 90 and e['u'] not in used and e.get('lg')]
        import random; random.Random(gi * 7 + 3).shuffle(pool)
        pick = []; cc = collections.Counter()
        for e in pool:
            if cc[e['c']] >= 3: continue
            pick.append(e); cc[e['c']] += 1
            if len(pick) == 10: break
        pick.sort(key=lambda e: e['n'].lower()); used.update(e['u'] for e in pick); out.append(pick)
    return out
def logo_file(e):
    import hashlib; f = 'img/logos/' + hashlib.md5(e['u'].encode()).hexdigest()[:12] + '.png'
    return f if (ROOT / f).exists() else None
def guide():
    ex = json.load(open(ROOT / 'exhibitors.json'))
    for e in ex: e['n'] = re.sub(r'\s+', ' ', e['n']).strip()
    total = len(ex); countries = collections.Counter(e['c'] or 'Other' for e in ex)
    pages = []; P = 1
    # cover
    pages.append(f'''<section class="pg dark"><div class="cover-img" style="background-image:url(img/hd/g7.jpg)"></div><div class="shade"></div>
    <div class="in">{logos(True)}
    <div style="position:absolute;left:0;right:0;bottom:6mm"><div class="mono kick">T&amp;I News · Official media partner</div>
    <h1 style="font-size:66pt;margin-top:5mm">The Exhibitor<br>Guide</h1>
    <p style="font-size:14pt;margin-top:6mm;max-width:150mm;opacity:.9">GITEX GLOBAL 2026 and Expand North Star. {total:,} exhibitors on the official list, sorted by sector, with a stand finder for every one.</p>
    <div class="mono" style="margin-top:8mm;opacity:.85">8 to 11 December 2026 · Dubai Exhibition Centre, Expo City Dubai</div></div></div></section>''')
    P += 1
    # welcome
    top = countries.most_common(10)
    tot_sec = collections.Counter()
    for e in ex:
        for gname, keys, _ in GROUPS:
            if e['s'] and e['s'][0] in keys: tot_sec[gname] += 1
    mx = max(tot_sec.values())
    bars = ''.join(f'<div class="bar"><span class="l">{esc(g)}</span><span class="t"><i style="width:{v / mx * 100:.0f}%"></i></span><span class="n">{v}</span></div>' for g, v in tot_sec.most_common())
    pages.append(f'''<section class="pg"><div class="in">{logos()}
    <div class="mono kick" style="margin-top:14mm">Welcome to the floor</div><h2 style="margin-top:3mm">Four days, one city,<br>the whole tech industry.</h2><div class="rule"></div>
    <p style="max-width:160mm">This guide is built from the official GITEX GLOBAL 2026 exhibitor list. Use the sector pages to see who is showing what, then turn to the stand finder at the back to locate any exhibitor by name. Every listing links back to the organiser's official profile, which carries the latest stand details.</p>
    <div class="mono kick" style="margin-top:9mm">Main sector of each exhibitor</div><div style="margin-top:3mm">{bars}</div>
    <p style="font-size:8.5pt;color:#5B7279;margin-top:4mm">Count by the first sector each exhibitor lists. {tot_sec and total - sum(tot_sec.values())} exhibitors list other sectors or none, and appear in the stand finder.</p></div>{foot('The Exhibitor Guide · GITEX GLOBAL 2026', P)}</section>''')
    P += 1
    # countries
    cmax = top[0][1]
    cb = ''.join(f'<div class="bar"><span class="l">{esc(c.replace("Taiwan Province, People’s Republic of China", "Taiwan"))}</span><span class="t"><i style="width:{v / cmax * 100:.0f}%"></i></span><span class="n">{v}</span></div>' for c, v in top)
    pages.append(f'''<section class="pg pea"><div class="in">{logos(True)}
    <div class="mono kick" style="margin-top:14mm">Who is here</div><h2 style="margin-top:3mm">{len(countries)} countries on the<br>exhibitor list</h2><div class="rule" style="background:#fff"></div>
    <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:5mm;margin:6mm 0 10mm">
    <div class="stat"><b>6,000+</b><span>exhibiting companies</span></div><div class="stat"><b>180+</b><span>countries</span></div><div class="stat"><b>400+</b><span>government entities</span></div><div class="stat"><b>200,000+</b><span>tech executives</span></div></div>
    <p style="font-size:8.5pt;opacity:.8;margin-bottom:6mm">Headline figures as published by the organisers. The bars below count the {total:,} companies on the official exhibitor list by home country; national pavilions host many more co-exhibitors.</p>
    <div style="background:rgba(255,255,255,.1);border-radius:4mm;padding:5mm 6mm;color:#fff">{cb.replace('background:#E2ECEA', '')}</div></div>{foot('The Exhibitor Guide · GITEX GLOBAL 2026', P)}</section>''')
    P += 1
    # sector pages
    toc = []; PICKS = select(ex)
    for gi, (gname, keys, img) in enumerate(GROUPS):
        pick = PICKS[gi]
        cards = ''.join(f'''<a class="card" href="{esc(e['u'])}" style="text-decoration:none;color:inherit">{('<div class="lgo"><img src="' + logo_file(e) + '"></div>') if logo_file(e) else mono_mark(e['n'], i + gi)}<div><b>{esc(e['n'])}</b><span class="st">Stand {esc((e['st'] or 'TBC')[:18])} · {esc(short_c(e['c']))}</span><div class="ds">{esc(first_sentence(e['d']))}</div></div></a>''' for i, e in enumerate(pick))
        toc.append((P, gname))
        pages.append(f'''<section class="pg"><div style="height:46mm;background:url(img/{img}) center/cover;position:relative"><div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(6,20,26,.92),rgba(6,20,26,.35))"></div>
        <div style="position:absolute;left:15mm;bottom:8mm;color:#fff"><div class="mono" style="color:#6FD6EA">Sector {gi + 1:02d} · {tot_sec[gname]} exhibitors</div><h2 style="margin-top:2mm">{esc(gname)}</h2></div></div>
        <div style="position:absolute;top:54mm;left:15mm;right:15mm"><p style="font-size:9pt;color:#5B7279;margin-bottom:4mm">A selection from the sector. Tap any listing to open its official GITEX profile.</p><div class="grid">{cards}</div></div>{foot('The Exhibitor Guide · ' + gname, P)}</section>''')
        P += 1
    # booth stories page
    pages.append(f'''<section class="pg dark"><div class="cover-img" style="background-image:url(img/hd/g21.jpg);opacity:.5"></div><div class="shade"></div><div class="in">{logos(True)}
    <div style="position:absolute;bottom:10mm;left:0;right:0"><div class="mono kick">Booth stories</div><h2 style="margin-top:3mm;font-size:38pt">Stands we visit,<br>on video.</h2>
    <p style="max-width:120mm;margin-top:5mm;opacity:.9">T&amp;I News is filming short booth stories across the halls all week. Each one lands on our coverage page and socials the same day, with the exhibitor's links on the end card.</p>
    <div style="display:flex;gap:6mm;align-items:center;margin-top:8mm"><img class="qr" src="img/qr_page.png"><div><div class="mono" style="opacity:.8">Watch them</div><div style="font-size:16pt;margin-top:1mm">tai.news/gitex-2026</div></div>
    <img class="qr" src="img/qr_cover.png" style="margin-left:10mm"><div><div class="mono" style="opacity:.8">Exhibiting?</div><div style="font-size:16pt;margin-top:1mm">Get your stand covered</div></div></div></div></div>{foot('The Exhibitor Guide · Booth stories', P)}</section>''')
    P += 1
    # A to Z stand finder
    ex_sorted = sorted(ex, key=lambda e: re.sub(r'^[^A-Za-z0-9]+', '', e['n']).lower())
    def letter(e):
        c = re.sub(r'^[^A-Za-z0-9]+', '', e['n'])[:1].upper()
        return c if c.isalpha() else '0 to 9'
    per = 148; chunks = [ex_sorted[i:i + per] for i in range(0, len(ex_sorted), per)]
    first_az = P
    for ci, ch in enumerate(chunks):
        rows = []; last = None
        for e in ch:
            L = letter(e)
            if L != last: rows.append(f'<h4>{L}</h4>'); last = L
            rows.append(f'<div><a href="{esc(e["u"])}" style="color:inherit;text-decoration:none">{esc(e["n"][:40])}</a><span>{esc((e["st"] or "")[:16])}</span></div>')
        head = f'<div class="mono kick">Stand finder · A to Z</div><h2 style="margin:2mm 0 5mm;font-size:24pt">Every exhibitor, by name</h2>' if ci == 0 else f'<div class="mono kick" style="margin-bottom:4mm">Stand finder · continued</div>'
        pages.append(f'''<section class="pg"><div class="in" style="bottom:14mm">{head}<div class="az">{"".join(rows)}</div></div>{foot('The Exhibitor Guide · Stand finder', P)}</section>''')
        P += 1
    # back cover
    pages.append(f'''<section class="pg pea"><div class="in" style="display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center">
    {logos(True)}<div class="mono" style="margin-top:10mm;opacity:.85">Official media partner · GITEX GLOBAL 2026</div>
    <h2 style="margin-top:6mm;font-size:36pt">Follow the week<br>as it happens.</h2><div style="margin-top:9mm"><span class="pill">tai.news/gitex-2026</span></div>
    <div style="display:flex;gap:14mm;margin-top:14mm"><div><img class="qr" src="img/qr_page.png"><div class="mono" style="margin-top:2mm">Coverage</div></div><div><img class="qr" src="img/qr_list.png"><div class="mono" style="margin-top:2mm">Official list</div></div></div>
    <p style="font-size:8.5pt;margin-top:14mm;opacity:.75;max-width:150mm">Listings come from the official GITEX GLOBAL 2026 exhibitor list as published on {EDITION['date'].split(' ', 1)[1]}. Stands can change, so check the official profile before you visit. Show photos and logos courtesy of GITEX GLOBAL and the exhibitors. Advertising and partnerships: info@tai.news</p></div></section>''')
    # contents on page 2: insert sector toc
    toc_html = ''.join(f'<div><span>{p:02d}</span>{esc(n)}</div>' for p, n in toc) + f'<div><span>{first_az:02d}</span>Stand finder, A to Z</div>'
    pages.insert(2, f'''<section class="pg"><div class="in"><div class="mono kick">Inside</div><h2 style="margin:3mm 0 6mm">Contents</h2><div class="toc">{toc_html}</div></div>{foot('The Exhibitor Guide · Contents', 3)}</section>''')
    # renumber footers after insert
    fixed = []
    for i, pg in enumerate(pages):
        fixed.append(re.sub(r'<span>(\d\d)</span></div>(</section>)$', f'<span>{i + 1:02d}</span></div>\\2', pg))
    # fix toc page numbers (+1 for inserted contents page)
    toc_html2 = ''.join(f'<div><span>{p + 1:02d}</span>{esc(n)}</div>' for p, n in toc) + f'<div><span>{first_az + 1:02d}</span>Stand finder, A to Z</div>'
    fixed = [pg.replace(toc_html, toc_html2) for pg in fixed]
    render(fixed, 'exhibitor-guide')

# ======================================================= COVERAGE EDITION
def clean_article(h):
    h = re.sub(r'<(div|span|section)[^>]*>|</(div|span|section)>', '', h)
    h = re.sub(r'<h2([^>]*)>', r'<h3>', h).replace('</h2>', '</h3>')
    h = re.sub(r'<a [^>]*>(.*?)</a>', r'\1', h, flags=re.S)
    h = re.sub(r'<(iframe|img|figure|blockquote class="twitter)[^>]*>.*?(</iframe>|</figure>)?', '', h, flags=re.S)
    h = re.sub(r'\s(class|style|id)="[^"]*"', '', h)
    return h.replace('&#8217;', '’')
def coverage():
    d = json.load(open(ROOT / 'coverage.json')); posts = sorted(d['posts'], key=lambda p: p['date'], reverse=True)
    pages = []
    pages.append(f'''<section class="pg dark"><div class="cover-img" style="background-image:url(img/hd/g9.jpg)"></div><div class="shade"></div><div class="in">{logos(True)}
    <div class="mono" style="position:absolute;right:0;top:2mm;text-align:right;line-height:1.6">Edition {EDITION['no']}<br>{EDITION['date']}</div>
    <div style="position:absolute;left:0;right:0;bottom:6mm"><div class="mono kick">The Coverage Edition</div><h1 style="font-size:60pt;margin-top:4mm">GITEX 2026,<br>as it happened.</h1>
    <p style="font-size:13.5pt;margin-top:6mm;max-width:155mm;opacity:.92">The stories T&amp;I News filed from GITEX GLOBAL 2026 and Expand North Star, gathered into one edition that grows every night of the show.</p>
    <div class="mono" style="margin-top:7mm;opacity:.85">{EDITION['day']} · Dubai Exhibition Centre, Expo City Dubai</div></div></div></section>''')
    toc = ''.join(f'<div><span>{i + 4:02d}</span>{esc(html.unescape(p["title"]))}</div>' for i, p in enumerate(posts))
    pages.append(f'''<section class="pg"><div class="in">{logos()}<div class="mono kick" style="margin-top:14mm">Editor's note</div>
    <h2 style="margin-top:3mm">The biggest week in the<br>regional tech calendar.</h2><div class="rule"></div>
    <p style="max-width:165mm">As the official media partner of GITEX GLOBAL 2026, T&amp;I News is on the ground at Expo City Dubai all week: in the halls, at the GITEX Summit stages and at Expand North Star, where founders meet the investors who back them. This edition collects what we have published so far. A new edition goes out each night, so the magazine you are reading keeps growing until the show closes on 11 December.</p>
    <div class="mono kick" style="margin-top:10mm">In this edition</div><div class="toc" style="margin-top:2mm">{toc}<div><span>{len(posts) + 4:02d}</span>From the organisers</div><div><span>{len(posts) + 5:02d}</span>Watch and follow</div></div></div>{foot('The Coverage Edition · Edition ' + EDITION['no'], 2)}</section>''')
    pages.append(f'''<section class="pg pea"><div class="in">{logos(True)}<div class="mono kick" style="margin-top:14mm">The show in numbers</div><h2 style="margin-top:3mm;font-size:36pt">Bold new frontiers</h2><div class="rule" style="background:#fff"></div>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:10mm 8mm;margin-top:10mm"><div class="stat"><b style="font-size:52pt">6,000+</b><span>exhibiting companies</span></div><div class="stat"><b style="font-size:52pt">180+</b><span>countries</span></div><div class="stat"><b style="font-size:52pt">400+</b><span>government entities</span></div><div class="stat"><b style="font-size:52pt">200,000+</b><span>tech executives</span></div></div>
    <p style="margin-top:12mm;max-width:160mm;opacity:.9">Figures as published by the organisers. GITEX GLOBAL runs 8 to 11 December 2026 at Dubai Exhibition Centre, Expo City Dubai, with Expand North Star, the startup and investor event, alongside it.</p></div>{foot('The Coverage Edition · Edition ' + EDITION['no'], 3)}</section>''')
    for i, p in enumerate(posts):
        dt = p['date'][:10]; y, m, dd = dt.split('-'); mon = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'][int(m) - 1]
        body = clean_article(p['html'])
        img = f'<div style="height:78mm;background:url({p["img"]}) center/cover;border-radius:3mm;margin:5mm 0 6mm"></div>' if p.get('img') else ''
        pages.append(f'''<section class="pg"><div class="in"><div class="mono kick">T&amp;I News · {int(dd)} {mon} {y}</div><h2 style="margin-top:3mm;font-size:25pt">{esc(html.unescape(p["title"]))}</h2>{img}
        <div class="art">{body}</div><div class="mono" style="position:absolute;bottom:0;left:0;color:#5B7279">Read online · {esc(p["link"].replace("https://", ""))}</div></div>{foot('The Coverage Edition · Edition ' + EDITION['no'], i + 4)}</section>''')
    pr = d['nr']['press'][:6]
    items = ''.join(f'''<a href="{esc(x['link'])}" style="display:block;text-decoration:none;color:inherit;padding:4mm 0;border-bottom:1px solid #DCE8E6"><div class="mono kick">{esc(x['date'].replace('/', ' / '))}</div><div style="font-size:13pt;margin-top:1.5mm">{esc(html.unescape(x['title']))}</div></a>''' for x in pr)
    n = len(posts) + 4
    pages.append(f'''<section class="pg"><div class="in"><div class="mono kick">From the organisers</div><h2 style="margin:3mm 0 4mm">Official press releases</h2><p style="color:#5B7279;font-size:9.5pt;margin-bottom:3mm">Headlines from the GITEX GLOBAL media hub. Tap any one to read the full release on gitex.com.</p>{items}</div>{foot('The Coverage Edition · Edition ' + EDITION['no'], n)}</section>''')
    pages.append(f'''<section class="pg dark"><div class="cover-img" style="background-image:url(img/hd/g3.jpg);opacity:.5"></div><div class="shade"></div><div class="in">{logos(True)}
    <div style="position:absolute;bottom:8mm;left:0;right:0"><div class="mono kick">Watch and follow</div><h2 style="margin-top:3mm;font-size:36pt">Booth stories, interviews<br>and voices from the floor.</h2>
    <div style="display:flex;gap:10mm;margin-top:10mm"><div><img class="qr" src="img/qr_page.png"><div class="mono" style="margin-top:2mm">Coverage page</div></div><div><img class="qr" src="img/qr_yt.png"><div class="mono" style="margin-top:2mm">YouTube playlist</div></div><div><img class="qr" src="img/qr_cover.png"><div class="mono" style="margin-top:2mm">Get covered</div></div></div>
    <p style="margin-top:9mm;opacity:.85;max-width:150mm">Exhibiting or speaking? Tell us what you are launching and we will try to fit you into the coverage. info@tai.news</p></div></div>{foot('The Coverage Edition · Edition ' + EDITION['no'], n + 1)}</section>''')
    pages.append(f'''<section class="pg pea"><div class="in" style="display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center">{logos(True)}
    <div class="mono" style="margin-top:10mm;opacity:.85">Official media partner · GITEX GLOBAL 2026</div><h2 style="margin-top:6mm;font-size:36pt">Next edition<br>tomorrow night.</h2><div style="margin-top:9mm"><span class="pill">tai.news/gitex-2026</span></div>
    <p style="font-size:8.5pt;margin-top:16mm;opacity:.75;max-width:150mm">Published by T&amp;I News. Show photos: GITEX GLOBAL, courtesy of the organisers. Advertising and partnerships: info@tai.news</p></div></section>''')
    render(pages, 'coverage-edition')

def dump_picks():
    import hashlib
    ex = json.load(open(ROOT / 'exhibitors.json')); L = []
    for pk in select(ex):
        for e in pk: L.append([hashlib.md5(e['u'].encode()).hexdigest()[:12], e['lg'].replace('thumb_', '')])
    json.dump(L, open(ROOT / 'picks.json', 'w')); print(len(L))
if __name__ == '__main__':
    if sys.argv[1] == 'picks': dump_picks(); sys.exit()
    {'guide': guide, 'coverage': coverage}[sys.argv[1]]()
