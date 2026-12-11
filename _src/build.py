#!/usr/bin/env python3
"""Build the static site (site/) from _src/catalogue.json. Run _src/index.py first when papers/ changed.

    python3 _src/index.py && python3 _src/build.py && python3 _src/check.py

Every figure printed on a page is computed here from the catalogue; check.py recomputes them from papers/ itself."""
import collections, hashlib, html, json, os, sys, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
import palette as P
import topics as T

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
REPO = "SolutionsAsService/Blockchain"
BRANCH = "master"
ORIGIN = "https://blockchain.shadw.app"
RAW = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/"
BLOB = f"https://github.com/{REPO}/blob/{BRANCH}/"
VIEWER = "https://mozilla.github.io/pdf.js/web/viewer.html?file="
esc = html.escape

cat = json.load(open(os.path.join(ROOT, "_src", "catalogue.json")))["papers"]
TOP = {s: (n, d) for s, n, d in T.TOPICS}
ORDER = [s for s, _, _ in T.TOPICS]
by_topic = {s: [p for p in cat if p["topic"] == s] for s in ORDER}

def quote(path):
    return urllib.parse.quote(path, safe="/")
def raw_url(p):
    return RAW + quote(p["path"])
def read_url(p):
    return VIEWER + urllib.parse.quote(raw_url(p), safe="")
def blob_url(p):
    return BLOB + quote(p["path"])
def mb(b):
    return f"{b / 1e6:.1f} MB" if b >= 1e5 else f"{max(1, round(b / 1e3))} KB"
def n(x):
    return f"{x:,}"

def merkle(topic):
    hs = sorted(p["sha256"] for p in by_topic[topic])
    return hashlib.sha256(("\n".join(hs) + "\n").encode()).hexdigest()
ROOTS = {s: merkle(s) for s in ORDER}
PREV = {s: (ROOTS[ORDER[i - 1]] if i else "0" * 64) for i, s in enumerate(ORDER)}

YEARS = [p["year"] for p in cat if p["year"]]
Y0, Y1 = min(YEARS), max(YEARS)
STRIP0, STRIP1 = 1985, 2019
def strip(s):
    c = collections.Counter(p["year"] for p in by_topic[s] if p["year"])
    return [c.get(y, 0) for y in range(STRIP0, STRIP1 + 1)]
F = {
    "papers": len(cat), "topics": len(ORDER), "pages": sum(p["pages"] or 0 for p in cat), "bytes": sum(p["bytes"] for p in cat),
    "copies": sum(len(p["copies"]) for p in cat), "years": len(YEARS), "y0": Y0, "y1": Y1,
}

START_HERE = ["bitcoin white paper.pdf", "Ethereum_white_paper", "Practical Byzantine Fault Tolerance.pdf", "Impossibility of Distributed Consensus with One Faulty Process.pdf",
              "Mastering_Bitcoin-Antonopoulos.pdf", "lamport-paxos.pdf", "Why and How zk-SNARK Works.pdf", "lightning-network-paper.pdf"]
def find(prefix):
    return next(p for p in cat if p["file"].startswith(prefix))
START = [find(x) for x in START_HERE]

# ---------------------------------------------------------------- shapes and style
GLYPH = {  # one distinct shape per topic, so colour is never the only cue (viewBox 0 0 12 12)
    "bitcoin": '<circle cx="6" cy="6" r="5"/>',
    "ethereum": '<path d="M6 .5 11.5 6 6 11.5.5 6z"/>',
    "consensus": '<path d="M6 .8 11.4 10.8H.6z"/>',
    "scaling": '<rect x="1" y="1" width="10" height="10"/>',
    "privacy": '<path d="M6 .5 10.8 3.2v5.6L6 11.5 1.2 8.8V3.2z"/>',
    "security": '<path d="M4 .8h4v3.2h3.2v4H8v3.2H4V8H.8V4H4z"/>',
    "platforms": '<path d="M6 .5 7.6 4.4 11.8 4.6 8.5 7.2 9.6 11.3 6 9 2.4 11.3 3.5 7.2.2 4.6 4.4 4.4z"/>',
    "industry": '<path d="M1 1h10v3H1zM1 6h10v3H1z"/>',
    "foundations": '<circle cx="6" cy="6" r="4.2" fill="none" stroke="currentColor" stroke-width="2.2"/>',
}
def glyph(s, cls="gl"):
    return f'<svg class="{cls}" viewBox="0 0 12 12" aria-hidden="true" focusable="false" fill="currentColor">{GLYPH[s]}</svg>'
SPRITE = ""

def css():
    v = []
    for s in ORDER:
        h = P.HUES[s]
        v.append(f"--h-{s}:{h};--i-{s}:{P.ink(h)};--w-{s}:{P.wash(h)};")
    return f""":root{{--night:{P.NIGHT};--night2:{P.NIGHT2};--paper:{P.PAPER};--ink:{P.INK};--mute:#505a68;--line:#ddd8c9;--sig:{P.SIGNAL};{''.join(v)}
--sans:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}
*{{box-sizing:border-box}}html{{-webkit-text-size-adjust:100%;scroll-behavior:smooth}}
body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 var(--sans)}}
a{{color:inherit}}h1,h2,h3{{line-height:1.12;margin:0;letter-spacing:-.01em}}
.skip{{position:absolute;left:-999px;top:0;background:#fff;color:#000;padding:12px 16px;z-index:20}}.skip:focus{{left:8px;top:8px}}
:focus-visible{{outline:3px solid #121722;outline-offset:2px;box-shadow:0 0 0 2px #fff,0 0 0 5px #ff8a00}}.vh{{position:absolute;width:1px;height:1px;margin:-1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}}
.wrap{{max-width:1180px;margin:0 auto;padding:0 20px}}
.top{{background:var(--night);color:#eef1f7}}.top .wrap{{display:flex;align-items:center;justify-content:space-between;min-height:52px}}
.brand{{display:flex;align-items:center;gap:10px;text-decoration:none;font:700 17px var(--mono);letter-spacing:.02em;min-height:44px;min-width:44px}}
.brand i{{display:inline-block;width:14px;height:14px;border:2px solid var(--h-bitcoin);transform:rotate(45deg)}}
.top nav{{display:flex;gap:2px}}.top nav a{{display:flex;align-items:center;min-height:44px;padding:0 12px;text-decoration:none;font-size:15px;color:#b9c2d4;border-radius:8px}}
.top nav a:hover{{color:#fff}}.top nav a[aria-current]{{color:#fff;box-shadow:inset 0 -2px 0 var(--sig);border-radius:0}}
.gl{{width:12px;height:12px;flex:none;vertical-align:-1px}}
/* night zone: the hues run at full strength */
.night{{background:var(--night);color:#eef1f7;padding:6px 0 30px}}
.night h1{{font-size:clamp(28px,4.4vw,50px);font-weight:700;margin:6px 0 8px;max-width:20ch}}
.night .sub{{margin:0 0 18px;max-width:64ch;color:#b9c2d4;font-size:17px}}
.sub code,.about code,.fact code{{font-family:var(--mono);font-size:.9em}}
.chain{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,1fr);gap:14px;counter-reset:b}}
.blk{{position:relative}}.blk a{{display:block;height:100%;text-decoration:none;background:var(--night2);border:1px solid color-mix(in srgb,var(--c) 55%,#0a0e17);border-top:3px solid var(--c);border-radius:6px;padding:10px 12px 10px;color:#eef1f7}}
.blk a:hover{{background:#182033;border-color:var(--c)}}
.blk::after{{content:"";position:absolute;top:50%;right:-15px;width:15px;border-top:2px dashed #3a4560}}
.blk:nth-child(3n)::after{{display:none}}
.blk .nm{{display:flex;align-items:center;gap:8px;font-weight:600;font-size:15px;color:#fff}}.blk .nm::after{{content:'\\2192';flex:none;margin-left:auto;color:var(--c);font-weight:400}}.blk .nm .gl{{color:var(--c)}}
.blk .ct{{display:flex;align-items:baseline;gap:8px;margin:2px 0 0}}.blk .ct b{{font:700 34px/1 var(--mono);color:var(--c)}}.blk .ct span{{font-size:15px;color:#b9c2d4}}
.blk svg.yr{{display:block;width:100%;height:30px;margin:6px 0 4px}}.blk svg.yr rect{{fill:var(--c)}}
.blk .hs{{font:12.5px var(--mono);color:#98a3b8;display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.shortt{{display:none}}
.fignote{{margin:12px 0 0;font-size:15px;color:#98a3b8;max-width:88ch}}
.fignote a{{color:#cfd7e6}}
/* light zones */
.zone{{padding:30px 0}}.zone h2{{font-size:26px;margin-bottom:6px}}.lede{{color:var(--mute);max-width:68ch;margin:0 0 16px}}
.find{{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 6px}}
input[type=search],input[type=text],select{{font:16px var(--sans);min-height:48px;padding:0 14px;border:1.5px solid #b9b3a0;background:#fff;color:var(--ink);border-radius:10px;width:100%}}
.find input{{flex:1 1 260px;width:auto}}
select{{padding-right:8px}}
button,.btn{{font:600 15px var(--sans);min-height:48px;padding:0 18px;border:1.5px solid var(--ink);background:var(--ink);color:#fff;border-radius:10px;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center;justify-content:center;gap:8px}}
button:hover,.btn:hover{{background:#26324a}}.btn.ghost,button.ghost{{background:transparent;color:var(--ink)}}.btn.ghost:hover,button.ghost:hover{{background:#0000000d}}
.cards{{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:12px}}
.card{{background:#fff;border:1px solid var(--line);border-left:4px solid var(--c);border-radius:8px;padding:12px 14px}}
.card h3{{font-size:16px;margin:0 0 4px}}.card h3 a{{text-decoration:none}}.card h3 a:hover{{text-decoration:underline}}.card h3 a,.foot a,.lede a{{display:inline-flex;align-items:center;min-height:44px}}
.meta{{font-size:15px;color:var(--mute);display:flex;gap:4px 12px;flex-wrap:wrap;align-items:center}}
.tag{{display:inline-flex;align-items:center;gap:6px;color:var(--ci);font-weight:600}}
.foot{{background:var(--night);color:#98a3b8;padding:20px 0 26px;font-size:15px}}.foot a{{color:#d6deec}}.foot p{{margin:4px 0}}
/* library */
.lib{{display:grid;grid-template-columns:260px minmax(0,1fr);gap:26px;align-items:start;padding:22px 0 40px}}
.filters{{position:sticky;top:8px}}
.fgroup{{margin:0 0 16px;border:0;padding:0;min-width:0}}.fgroup>legend{{padding:0;display:block;font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--mute);margin:0 0 6px}}
.tl{{list-style:none;margin:0;padding:0}}
.tl label{{display:flex;align-items:center;gap:8px;min-height:44px;cursor:pointer;font-size:15px}}
.tl input{{width:20px;height:20px;min-height:0;margin:0;accent-color:var(--ink)}}.tl .gl{{color:var(--ci)}}.tl em{{margin-left:auto;font:15px var(--mono);color:var(--mute);font-style:normal}}
.row2{{display:grid;grid-template-columns:1fr 1fr;gap:8px}}
.status{{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin:0 0 10px;color:var(--mute);font-size:15px}}
.ftoggle{{display:none}}
.res{{list-style:none;margin:0;padding:0;display:grid;gap:10px}}
.paper{{background:#fff;border:1px solid var(--line);border-left:5px solid var(--c);border-radius:8px;padding:12px 14px}}
.paper h3{{font-size:17px;margin:0 0 4px;overflow-wrap:anywhere}}
.paper p{{margin:6px 0 8px;color:#3a4452;font-size:15px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}}
.paper p,.card p,.paper h3{{overflow-wrap:anywhere}}.res>li,.cards>li{{min-width:0}}.acts{{display:flex;flex-wrap:wrap;gap:6px}}.acts a{{position:relative;display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border:1.5px solid var(--ink);border-radius:10px;text-decoration:none;font-size:15px;font-weight:600}}
.acts a.read{{background:var(--ink);color:#fff}}.acts a:hover{{background:#0000000d}}.acts a.read:hover{{background:#26324a}}
.more{{margin:14px 0 0}}
.empty{{padding:26px;border:1.5px dashed #b9b3a0;border-radius:8px;color:var(--mute)}}
/* topic pages: a wash of the topic's own hue */
.tophead{{background:var(--w);border-bottom:1px solid color-mix(in srgb,var(--c) 40%,var(--paper));padding:26px 0 22px}}
.tophead h1{{font-size:clamp(28px,4vw,42px);color:var(--ci);display:flex;gap:12px;align-items:center}}.tophead h1 .gl{{width:.7em;height:.7em}}
.tophead p{{max-width:66ch;color:#2d3646;margin:8px 0 0}}
.fact{{margin:12px 0 0;display:flex;gap:6px 18px;flex-wrap:wrap;font-size:15px;color:#2d3646}}
.about h2{{font-size:24px;margin:28px 0 6px}}.about p,.about li{{max-width:72ch}}
.about pre{{background:var(--night);color:#e4e9f4;padding:14px 16px;border-radius:8px;overflow-x:auto;font:14px/1.5 var(--mono)}}
.about table{{border-collapse:collapse;width:100%;font-size:15px}}.about td,.about th{{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top;overflow-wrap:anywhere}}
.about th{{font-size:13px;text-transform:uppercase;letter-spacing:.05em;color:var(--mute)}}
.tablewrap{{overflow-x:auto}}
@media (max-width:980px){{.chain{{grid-template-columns:repeat(2,1fr)}}.blk:nth-child(3n)::after{{display:block}}.blk:nth-child(2n)::after{{display:none}}.lib{{grid-template-columns:1fr}}.filters{{position:static}}.ftoggle{{display:inline-flex}}.filters[hidden]{{display:none}}.filters:not([hidden]){{display:block}}}}
@media (max-width:640px){{
 .wrap{{padding:0 14px}}.top nav a{{padding:0 9px}}.brand span{{display:none}}
 .night{{padding-bottom:18px}}.night h1{{font-size:25px;margin:4px 0 4px}}.night .sub{{font-size:15.5px;margin-bottom:10px}}.long{{display:none}}.shortt{{display:inline}}.blk:last-child{{grid-column:1/-1}}
 .chain{{grid-template-columns:1fr 1fr;gap:8px}}.blk::after{{display:none!important}}
 .blk a{{padding:7px 9px}}.blk .nm::after{{display:none}}.blk .nm{{font-size:15px;line-height:1.2;min-height:34px;align-items:flex-start}}.blk .nm .gl{{margin-top:3px}}.blk .ct b{{font-size:26px}}.blk .ct span{{display:none}}
 .blk svg.yr{{height:18px;margin:3px 0}}.blk .hs{{font-size:12px}}.fignote{{display:none}}
 .ftoggle{{display:inline-flex}}.filters[hidden]{{display:none}}.filters:not([hidden]){{display:block}}
 .row2{{grid-template-columns:1fr 1fr}}
}}
@media (prefers-reduced-motion:reduce){{*{{scroll-behavior:auto!important}}}}
"""

NAV = [("library.html", "Library"), ("topics.html", "Topics"), ("about.html", "About")]

def page(fname, title, desc, body, body_class="", scripts="", rel=""):
    u = rel
    nav = "".join(f'<a href="{u}{h}"{" aria-current=\"page\"" if h == fname else ""}>{l}</a>' for h, l in NAV)
    url = ORIGIN + "/" + ("" if fname == "index.html" else fname)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{url}">
<meta name="theme-color" content="{P.NIGHT}"><link rel="icon" href="{u}favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{ORIGIN}/og.png"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{u}style.css"></head>
<body class="{body_class}"><a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap"><a class="brand" href="{u}index.html"><i></i><span>blockchain/library</span></a><nav aria-label="Main">{nav}<a href="https://github.com/{REPO}" rel="noopener">GitHub</a></nav></div></header>
<main id="main">{body}</main>
<footer class="foot"><div class="wrap"><p>{n(F['papers'])} papers, kept in <a href="https://github.com/{REPO}" rel="noopener">{REPO}</a>. The PDFs are read straight from GitHub; this site holds only the catalogue.</p><p>The papers belong to their authors. Years are estimated from each PDF's first two pages.</p></div></footer>
{scripts}</body></html>
"""

def block(s, i):
    name = TOP[s][0]
    bars = strip(s)
    mx = max(bars) or 1
    w = 100 / len(bars)
    rects = "".join(f'<rect x="{k * w + 0.6:.2f}%" width="{w - 1.2:.2f}%" y="{30 - max(2, 28 * c / mx) if c else 29:.1f}" height="{max(2, 28 * c / mx) if c else 1:.1f}"/>' for k, c in enumerate(bars))
    pp = sum(p["pages"] or 0 for p in by_topic[s])
    return f"""<li class="blk" style="--c:var(--h-{s})"><a href="library.html#t={s}" aria-label="{esc(name)}: {len(by_topic[s])} papers, open in the library">
<span class="nm">{glyph(s)}{esc(name)}</span><span class="ct"><b>{len(by_topic[s])}</b><span>papers · {n(pp)} pp</span></span>
<svg class="yr" viewBox="0 0 100 30" preserveAspectRatio="none" aria-hidden="true">{rects}</svg>
<span class="hs" title="Topic root: SHA-256 over this topic's paper hashes">root #{ROOTS[s][:12]}</span></a></li>"""

def card(p):
    s = p["topic"]
    y = f"c. {p['year']}" if p["year"] else "year n/a"
    return f"""<li class="card" style="--c:var(--h-{s});--ci:var(--i-{s})"><h3><a href="{read_url(p)}" rel="noopener">{esc(p['title'])}</a></h3>
<div class="meta"><span class="tag">{glyph(s)}{esc(TOP[s][0])}</span><span>{y}</span><span>{p['pages'] or '?'} pp</span><span>{mb(p['bytes'])}</span></div></li>"""

def paper_row(p):
    s = p["topic"]
    y = f"c. {p['year']}" if p["year"] else "year n/a"
    cp = f'<span>{len(p["copies"])} identical cop{"y" if len(p["copies"]) == 1 else "ies"} filed</span>' if p["copies"] else ""
    return f"""<li class="paper" style="--c:var(--h-{s});--ci:var(--i-{s})"><h3>{esc(p['title'])}</h3>
<div class="meta"><span class="tag">{glyph(s)}{esc(TOP[s][0])}</span><span>{y}</span><span>{p['pages'] or '?'} pp</span><span>{mb(p['bytes'])}</span>{cp}</div>
<p>{esc(p['blurb'])}</p><div class="acts"><a class="read" href="{read_url(p)}" rel="noopener">Read<span class="vh">: {esc(p["title"])}</span></a><a href="{raw_url(p)}" download rel="noopener">Download<span class="vh">: {esc(p["title"])}</span></a><a href="{blob_url(p)}" rel="noopener">GitHub<span class="vh">: {esc(p["title"])}</span></a></div></li>"""

# ---------------------------------------------------------------- pages
def home():
    blocks = "".join(block(s, i) for i, s in enumerate(ORDER))
    start = "".join(card(p) for p in START)
    body = f"""<section class="night"><div class="wrap">
<h1>{n(F['papers'])} papers on blockchains, sorted.</h1>
<p class="sub"><span class="long">Bitcoin to Byzantine agreement, filed in {F['topics']} topics. Each block is one topic; its bars count papers by estimated year ({STRIP0} to {STRIP1}), and the code is the topic root, a SHA-256 over its papers' SHA-256 hashes.</span><span class="shortt">Filed in {F['topics']} topics. Tap a block to open it in the library.</span></p>
<ol class="chain" aria-label="The {F['topics']} topics, as a chain of blocks">{blocks}</ol>
<p class="fignote">Tap a block to open it in the library. How the topic roots are computed, and how to check them, is on the <a href="about.html#roots">About page</a>.</p>
</div></section>
<section class="zone"><div class="wrap"><h2>Find a paper</h2><p class="lede">Search {n(F['papers'])} papers by title, first-page text and keywords. Filter by topic, year and length in the library.</p>
<form class="find" action="library.html" method="get" id="homeform" role="search"><input type="search" name="q" id="hq" placeholder="byzantine, zk-snark, selfish mining…" aria-label="Search papers" autocomplete="off"><button type="submit">Search the library</button></form></div></section>
<section class="zone" style="padding-top:0"><div class="wrap"><h2>Start here</h2><p class="lede">Eight papers that most of the others lean on.</p><ul class="cards">{start}</ul></div></section>"""
    js = """<script>document.getElementById('homeform').addEventListener('submit',function(e){e.preventDefault();var q=document.getElementById('hq').value.trim();location.href='library.html'+(q?'#q='+encodeURIComponent(q):'')});</script>"""
    return page("index.html", f"Blockchain library: {n(F['papers'])} papers, filed and searchable", f"{n(F['papers'])} research papers on Bitcoin, Ethereum, consensus, privacy and more, filed in {F['topics']} topics, with search and filters. PDFs open straight from GitHub.", body, "home", js)

def library():
    tl = "".join(f'<li><label style="--ci:var(--i-{s})"><input type="checkbox" name="t" value="{s}">{glyph(s)}{esc(TOP[s][0])}<em>{len(by_topic[s])}</em></label></li>' for s in ORDER)
    yrs = "".join(f'<option value="{y}">{y}</option>' for y in range(Y0, Y1 + 1))
    body = f"""<div class="wrap"><div class="lib">
<aside class="filters" id="filters" aria-label="Filters">
<fieldset class="fgroup"><legend>Topics</legend><ul class="tl" id="tl">{tl}</ul></fieldset>
<fieldset class="fgroup"><legend>Estimated year</legend><div class="row2"><select id="y0" aria-label="From year"><option value="">From</option>{yrs}</select><select id="y1" aria-label="To year"><option value="">To</option>{yrs}</select></div></fieldset>
<fieldset class="fgroup"><legend>Length</legend><select id="len" aria-label="Length"><option value="">Any length</option><option value="s">Short, up to 10 pages</option><option value="m">11 to 30 pages</option><option value="l">31 to 100 pages</option><option value="x">Over 100 pages</option></select></fieldset>
<fieldset class="fgroup"><legend>Sort by</legend><select id="sort" aria-label="Sort"><option value="rel">Best match</option><option value="az">Title A to Z</option><option value="new">Newest first</option><option value="old">Oldest first</option><option value="long">Longest first</option></select></fieldset>
<button type="button" class="ghost" id="clear">Clear filters</button></aside>
<section aria-label="Papers"><h1 style="font-size:28px;margin:0 0 10px">Library</h1>
<div class="find"><input type="search" id="q" placeholder="Search {n(F['papers'])} papers" aria-label="Search papers" autocomplete="off"><button type="button" class="ghost ftoggle" id="ftoggle" aria-expanded="false" aria-controls="filters">Filters</button></div>
<div class="status"><span id="count" role="status" aria-live="polite">Loading the catalogue…</span><span id="rnd"></span></div>
<ul class="res" id="res"></ul><p class="more"><button type="button" class="ghost" id="more" hidden>Show more</button></p>
<noscript><p class="empty">The filters need JavaScript. Without it, every paper is listed on its <a href="topics.html">topic page</a>.</p></noscript></section></div></div>"""
    return page("library.html", "Library: search and filter the papers", f"Search and filter {n(F['papers'])} blockchain papers by topic, estimated year and length. Read them in the browser or download from GitHub.", body, "page-lib", '<script src="library.js" defer></script>')

def topics_hub():
    items = ""
    for s in ORDER:
        nm, d = TOP[s]
        pp = sum(p["pages"] or 0 for p in by_topic[s])
        items += f"""<li class="card" style="--c:var(--h-{s});--ci:var(--i-{s})"><h3><a href="topics/{s}.html">{esc(nm)}</a></h3>
<div class="meta"><span class="tag">{glyph(s)}{len(by_topic[s])} papers</span><span>{n(pp)} pp</span></div><p style="margin:8px 0 0;font-size:15px;color:#3a4452">{esc(d)}</p></li>"""
    body = f"""<section class="zone"><div class="wrap"><h1 style="font-size:32px;margin-bottom:8px">Topics</h1><p class="lede">A paper lives in one folder, its topic, and the counts here are those folders. A search still finds a paper by any word in it, whatever its topic.</p><ul class="cards">{items}</ul></div></section>"""
    return page("topics.html", "Topics: the nine shelves of the library", "The nine topics the papers are filed under, with counts.", body)

def topic_page(s):
    nm, d = TOP[s]
    ps = by_topic[s]
    pp = sum(p["pages"] or 0 for p in ps)
    ys = [p["year"] for p in ps if p["year"]]
    rows = "".join(paper_row(p) for p in ps)
    body = f"""<section class="tophead" style="--c:var(--h-{s});--ci:var(--i-{s});--w:var(--w-{s})"><div class="wrap"><h1>{glyph(s)}{esc(nm)}</h1><p>{esc(d)}</p>
<div class="fact"><span>{len(ps)} papers</span><span>{n(pp)} pages</span><span>{mb(sum(p['bytes'] for p in ps))}</span><span>c. {min(ys)} to {max(ys)}</span><span>root <code>#{ROOTS[s][:12]}</code></span></div>
<p style="margin-top:12px"><a class="btn ghost" href="../library.html#t={s}">Filter these in the library</a></p></div></section>
<section class="zone"><div class="wrap"><ul class="res" style="--ci:var(--i-{s})">{rows}</ul></div></section>"""
    return page(f"topics/{s}.html", f"{nm}: {len(ps)} papers", f"{d} {len(ps)} papers, each readable in the browser.", body, rel="../")

def about():
    dups = ""
    for p in cat:
        if p["copies"]:
            dups += f"<tr><td>{esc(p['title'])}<br><code>{esc(p['path'])}</code></td><td>" + "<br>".join(f"<code>papers/_duplicates/{esc(c)}</code>" for c in p["copies"]) + "</td></tr>"
    rows = "".join(f"<tr><td>{esc(TOP[s][0])}</td><td><code>#{ROOTS[s]}</code></td></tr>" for s in ORDER)
    body = f"""<section class="zone about"><div class="wrap"><h1 style="font-size:32px;margin-bottom:6px">About</h1>
<p class="lede">A reading list of {n(F['papers'])} research papers, reports and books on Bitcoin, Ethereum, distributed consensus and cryptography, collected in <a href="https://github.com/{REPO}" rel="noopener">{REPO}</a>. This site is the catalogue.</p>
<h2>Where the papers live</h2><p>Every PDF is in the GitHub repository under <code>papers/&lt;topic&gt;/</code>. The site never copies them: <b>Read</b> opens the file in the pdf.js viewer fetched straight from GitHub, <b>Download</b> is the raw file, and <b>GitHub</b> is the file's page. If a viewer will not open on your device, use Download.</p>
<h2>How the catalogue is made</h2><p><code>_src/index.py</code> scans <code>papers/</code> with poppler (<code>pdfinfo</code>, <code>pdftotext</code>) and writes one record per paper. The topic is the folder a paper sits in; the folders were first filled by keyword scores and then corrected by hand. Titles come from a PDF's own metadata when it is a real title, otherwise from a hand-kept list or the file name. The summary is the text after "Abstract" on the first pages, or the start of the first page. <b>The year is the latest year printed on the first two pages (or the PDF's creation date), so it is an estimate and can be wrong.</b> {F['years']} of {F['papers']} papers have one. The year is corrected by hand where a paper cites an earlier date than its own (the Ethereum white paper).</p>
<h2 id="roots">The block codes</h2><p>The code on each block of the home page is the <b>topic root</b>: the SHA-256 of that topic's papers' own SHA-256 hashes, sorted, one per line. If you add, remove or change a paper, its topic's root changes. To check one:</p>
<pre>cd papers/bitcoin
find . -maxdepth 1 -iname '*.pdf' -exec sha256sum {{}} + | cut -d' ' -f1 | LC_ALL=C sort | sha256sum</pre>
<p>The result equals the topic's root below. The roots are computed the same way in <code>_src/build.py</code>.</p>
<div class="tablewrap"><table><thead><tr><th>Topic</th><th>Root</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>What changed in the repository</h2><p>The repository used to hold every file in its root. It is now organised as <code>papers/&lt;topic&gt;/</code> for the {F['papers']} papers, <code>papers/_duplicates/</code> for {F['copies']} byte-identical copies of a paper kept elsewhere (nothing was deleted), <code>slides/</code>, <code>code/</code>, <code>images/</code> and <code>extras/</code> for the other files, and <code>_src/</code> and <code>site/</code> for this catalogue. Old links to files in the root no longer resolve; git history keeps them.</p>
<div class="tablewrap"><table><thead><tr><th>Kept as</th><th>Identical copies</th></tr></thead><tbody>{dups}</tbody></table></div>
<h2>Adding a paper</h2><p>Put the PDF in the right <code>papers/&lt;topic&gt;/</code> folder, then run <code>python3 _src/index.py &amp;&amp; python3 _src/build.py &amp;&amp; python3 _src/check.py</code> and commit <code>site/</code>. New titles that read badly go in <code>_src/topics.py</code>.</p>
</div></section>"""
    return page("about.html", "About the Blockchain library", f"How the {n(F['papers'])}-paper catalogue is built, how the block codes are computed and what changed in the repository.", body)

def notfound():
    body = '<section class="zone"><div class="wrap"><h1 style="font-size:32px">No such page</h1><p class="lede">Try the <a href="/library.html">library</a> or the <a href="/topics.html">topics</a>.</p></div></section>'
    return page("404.html", "Not found", "Page not found.", body)

LIB_JS = r"""(function(){
var $=function(i){return document.getElementById(i)},res=$('res'),cnt=$('count'),more=$('more'),PER=40,shown=PER,all=[],cur=[];
var VIEW='__VIEW__',RAW='__RAW__',BLOB='__BLOB__';
var TOP=__TOP__;
var st={q:'',t:[],y0:'',y1:'',len:'',sort:'rel'};
function enc(p){return p.split('/').map(encodeURIComponent).join('/')}
function mb(b){return b>=1e5?(b/1e6).toFixed(1)+' MB':Math.max(1,Math.round(b/1e3))+' KB'}
function readHash(){var h=location.hash.replace(/^#/,'');var o={};h.split('&').forEach(function(kv){var a=kv.split('=');if(a[0])o[a[0]]=decodeURIComponent((a[1]||'').replace(/\+/g,' '))});
 st.q=o.q||'';st.t=o.t?o.t.split(','):[];st.y0=o.y0||'';st.y1=o.y1||'';st.len=o.len||'';st.sort=o.sort||(st.q?'rel':'az')}
function writeHash(){var a=[];if(st.q)a.push('q='+encodeURIComponent(st.q));if(st.t.length)a.push('t='+st.t.join(','));if(st.y0)a.push('y0='+st.y0);if(st.y1)a.push('y1='+st.y1);if(st.len)a.push('len='+st.len);if(st.sort!=='az'&&st.sort!=='rel')a.push('sort='+st.sort);
 history.replaceState(null,'',a.length?'#'+a.join('&'):location.pathname)}
function syncControls(){$('q').value=st.q;$('y0').value=st.y0;$('y1').value=st.y1;$('len').value=st.len;$('sort').value=st.sort;
 [].forEach.call(document.querySelectorAll('#tl input'),function(c){c.checked=st.t.indexOf(c.value)>-1})}
function lenOk(p){var n=p.p||0;switch(st.len){case's':return n<=10;case'm':return n>10&&n<=30;case'l':return n>30&&n<=100;case'x':return n>100}return true}
function run(){var terms=st.q.toLowerCase().split(/\s+/).filter(Boolean);
 cur=all.filter(function(p){
  if(st.t.length&&st.t.indexOf(p.topic)<0)return false;
  if(st.y0&&(!p.y||p.y<+st.y0))return false;if(st.y1&&(!p.y||p.y>+st.y1))return false;if(!lenOk(p))return false;
  for(var i=0;i<terms.length;i++){if(p.hay.indexOf(terms[i])<0)return false}return true});
 cur.forEach(function(p){var s=0;terms.forEach(function(t){if(p.tl.indexOf(t)>-1)s+=5;if(p.hay.indexOf(t)>-1)s+=1});p.s=s+(st.t.length&&st.t.indexOf(p.topic)>-1?2:0)});
 var by={az:function(a,b){return a.tl<b.tl?-1:1},new:function(a,b){return (b.y||0)-(a.y||0)||(a.tl<b.tl?-1:1)},old:function(a,b){return (a.y||9999)-(b.y||9999)||(a.tl<b.tl?-1:1)},long:function(a,b){return (b.p||0)-(a.p||0)},rel:function(a,b){return b.s-a.s||(a.tl<b.tl?-1:1)}};
 cur.sort(by[st.sort]||by.az);shown=PER;draw()}
function draw(){res.replaceChildren();var part=cur.slice(0,shown);
 part.forEach(function(p){var li=document.createElement('li');li.className='paper';li.style.setProperty('--c','var(--h-'+p.topic+')');li.style.setProperty('--ci','var(--i-'+p.topic+')');
  var u=RAW+enc(p.path);
  li.innerHTML='<h3></h3><div class="meta"><span class="tag"></span><span class="y"></span><span class="pg"></span><span class="sz"></span></div><p></p><div class="acts"><a class="read" rel="noopener">Read</a><a download rel="noopener">Download</a><a rel="noopener">GitHub</a></div>';
  li.querySelector('h3').textContent=p.t;
  var tag=li.querySelector('.tag');tag.innerHTML='<svg class="gl" viewBox="0 0 12 12" aria-hidden="true" focusable="false" fill="currentColor">'+TOP[p.topic].g+'</svg>';tag.appendChild(document.createTextNode(TOP[p.topic].n));
  li.querySelector('.y').textContent=p.y?'c. '+p.y:'year n/a';li.querySelector('.pg').textContent=(p.p||'?')+' pp';li.querySelector('.sz').textContent=mb(p.b);
  li.querySelector('p').textContent=p.bl;var a=li.querySelectorAll('.acts a');
  a[0].href=VIEW+encodeURIComponent(u);a[1].href=u;a[2].href=BLOB+enc(p.path);a.forEach(function(x){var v=document.createElement('span');v.className='vh';v.textContent=': '+p.t;x.appendChild(v)});
  res.appendChild(li)});
 if(!cur.length){var e=document.createElement('li');e.className='empty';e.textContent='No paper matches. Loosen a filter or clear them all.';res.appendChild(e)}
 cnt.textContent='Showing '+part.length+' of '+cur.length+(cur.length===all.length?' papers':' matching papers (of '+all.length+')');
 more.hidden=shown>=cur.length}
function setFrom(){st.q=$('q').value.trim();st.t=[].map.call(document.querySelectorAll('#tl input:checked'),function(c){return c.value});st.y0=$('y0').value;st.y1=$('y1').value;st.len=$('len').value;st.sort=$('sort').value;writeHash();run()}
var tm;$('q').addEventListener('input',function(){clearTimeout(tm);tm=setTimeout(function(){if(st.sort!=='rel'&&!$('q').value&&false)return;setFrom()},120)});
['y0','y1','len','sort'].forEach(function(i){$(i).addEventListener('change',setFrom)});
$('tl').addEventListener('change',setFrom);
$('clear').addEventListener('click',function(){st={q:'',t:[],y0:'',y1:'',len:'',sort:'az'};syncControls();writeHash();run()});
more.addEventListener('click',function(){var n=shown;shown+=PER;draw();var li=res.children[n];if(li){var a=li.querySelector('a');if(a)a.focus({preventScroll:false})}});
var ft=$('ftoggle'),fl=$('filters');
function fsync(){if(innerWidth<=980){if(ft.getAttribute('aria-expanded')!=='true')fl.hidden=true}else fl.hidden=false}
ft.addEventListener('click',function(){var o=ft.getAttribute('aria-expanded')==='true';ft.setAttribute('aria-expanded',String(!o));fl.hidden=o;if(!o){var f1=fl.querySelector('input,select');if(f1)f1.focus()}});addEventListener('resize',fsync);fsync();
$('rnd').innerHTML='<button type="button" class="ghost" id="rb" style="min-height:44px">Random paper</button>';
$('rb').addEventListener('click',function(){var p=all[Math.floor(Math.random()*all.length)];st={q:'',t:[],y0:'',y1:'',len:'',sort:'az'};syncControls();$('q').value=p.t;setFrom()});
addEventListener('hashchange',function(){readHash();syncControls();run()});
fetch('data/papers.json').then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(d){all=d.papers.map(function(p){p.tl=p.t.toLowerCase();p.hay=(p.t+' '+p.bl+' '+p.kw.join(' ')+' '+p.path).toLowerCase();return p});readHash();syncControls();run()}).catch(function(){cnt.textContent='The catalogue did not load. Try again, or use the topic pages.'});
})();"""

def build():
    os.makedirs(os.path.join(SITE, "topics"), exist_ok=True)
    os.makedirs(os.path.join(SITE, "data"), exist_ok=True)
    comp = [{"id": p["id"], "t": p["title"], "y": p["year"], "p": p["pages"], "b": p["bytes"], "topic": p["topic"], "also": p["also"], "bl": p["blurb"], "kw": p["kw"], "path": p["path"]} for p in cat]
    json.dump({"papers": comp}, open(os.path.join(SITE, "data", "papers.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    top = {s: {"n": TOP[s][0], "g": GLYPH[s].replace('"', '\\"')} for s in ORDER}
    topjs = json.dumps({s: {"n": TOP[s][0], "g": GLYPH[s]} for s in ORDER}, ensure_ascii=False)
    js = LIB_JS.replace("__VIEW__", VIEWER).replace("__RAW__", RAW).replace("__BLOB__", BLOB).replace("__TOP__", topjs)
    files = {"style.css": css(), "library.js": js, "index.html": home(), "library.html": library(), "topics.html": topics_hub(), "about.html": about(), "404.html": notfound(),
             "favicon.svg": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="{P.NIGHT}"/><rect x="8" y="8" width="16" height="16" transform="rotate(45 16 16)" fill="none" stroke="{P.HUES["bitcoin"]}" stroke-width="3"/></svg>'}
    for s in ORDER:
        files[f"topics/{s}.html"] = topic_page(s)
    for name, txt in files.items():
        open(os.path.join(SITE, name), "w", encoding="utf-8").write(txt)
    # the Shadw and Vercel static files
    open(os.path.join(ROOT, "vercel.json"), "w").write(json.dumps({"framework": None, "installCommand": "", "buildCommand": "", "outputDirectory": "site", "cleanUrls": True, "fluid": True}, indent=2) + "\n")
    open(os.path.join(SITE, "vercel.json"), "w").write(json.dumps({"framework": None, "installCommand": "", "buildCommand": "", "outputDirectory": ".", "cleanUrls": True, "fluid": True}, indent=2) + "\n")
    open(os.path.join(ROOT, "fluid.json"), "w").write(json.dumps({"project": "blockchain", "static_dir": "site", "routes": [{"pattern": "/", "target": "static"}]}, indent=2) + "\n")
    open(os.path.join(ROOT, "index.html"), "w").write('<!doctype html><meta charset="utf-8"><title>Blockchain library</title><meta http-equiv="refresh" content="0; url=site/index.html"><link rel="canonical" href="site/index.html"><p><a href="site/index.html">Open the site</a></p>\n')
    open(os.path.join(ROOT, ".vercelignore"), "w").write("/_src/\n/papers/\n/slides/\n/code/\n/images/\n/extras/\n/README.md\n/DESIGN-LOG.md\n/DESIGN-CARRY-FORWARD.md\n")
    # the social card source
    open(os.path.join(ROOT, "_src", "og.html"), "w").write(og())
    print("built", len(files), "pages;", F["papers"], "papers")

def og():
    cells = ""
    for i, s in enumerate(ORDER):
        x, y = 70 + (i % 3) * 360, 250 + (i // 3) * 118
        cells += f'<rect x="{x}" y="{y}" width="340" height="102" rx="6" fill="{P.NIGHT2}" stroke="{P.HUES[s]}" stroke-width="2"/><rect x="{x}" y="{y}" width="340" height="5" fill="{P.HUES[s]}"/><text x="{x + 16}" y="{y + 36}" fill="#fff" font-size="21" font-weight="600">{esc(TOP[s][0])}</text><text x="{x + 16}" y="{y + 82}" fill="{P.HUES[s]}" font-size="40" font-weight="700" font-family="monospace">{len(by_topic[s])}</text><text x="{x + 120}" y="{y + 82}" fill="#98a3b8" font-size="17" font-family="monospace">#{ROOTS[s][:10]}</text>'
    return f'<!doctype html><meta charset="utf-8"><style>html,body{{margin:0}}</style><svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630" font-family="system-ui,Segoe UI,Roboto,sans-serif"><rect width="1200" height="630" fill="{P.NIGHT}"/><text x="70" y="110" fill="#fff" font-size="62" font-weight="700">{F["papers"]} papers on blockchains, sorted.</text><text x="70" y="170" fill="#b9c2d4" font-size="26">Bitcoin to Byzantine agreement, in {F["topics"]} topics. Search, filter, read from GitHub.</text><text x="70" y="212" fill="#98a3b8" font-size="20" font-family="monospace">blockchain.shadw.app</text>{cells}</svg>'

if __name__ == "__main__":
    build()
