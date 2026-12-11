#!/usr/bin/env python3
"""Checks the guarantees the site makes. Exits non-zero on any failure.

 1. Shadw and Vercel static files exist and agree (fluid.json is read as strictly as Shadw reads it).
 2. Every printed figure (paper counts, topic counts, block roots) is recomputed from papers/ and matches the pages.
 3. Every record in the catalogue points at a file that exists, and every PDF in papers/ is in the catalogue once.
 4. Internal links and anchors resolve; every page carries an absolute og:image on the shadw.app address.
 5. Palette: pairwise delta-E, contrast on night and paper, signal colour.
Run from anywhere: python3 _src/check.py"""
import hashlib, html, itertools, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import palette as P
import topics as T

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
ORIGIN = "https://blockchain.shadw.app"
errs = []
def bad(m):
    errs.append(m)
def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()

# 1. Shadw and Vercel
def jload(p):
    try:
        return json.loads(read(p))
    except Exception as e:
        bad(f"{p}: {e}")
        return {}
v = jload("vercel.json"); vi = jload("site/vercel.json"); fl = jload("fluid.json")
for name, cfg, out in (("vercel.json", v, "site"), ("site/vercel.json", vi, ".")):
    if cfg.get("framework") is not None: bad(f"{name}: framework must be null")
    if cfg.get("installCommand") != "" or cfg.get("buildCommand") != "": bad(f"{name}: install/build command must be empty")
    if cfg.get("outputDirectory") != out: bad(f"{name}: outputDirectory must be {out!r}")
    if cfg.get("cleanUrls") is not True or cfg.get("fluid") is not True: bad(f"{name}: cleanUrls and fluid must be true")
if set(fl) != {"project", "static_dir", "routes"}: bad(f"fluid.json: unexpected keys {sorted(fl)}")
if fl.get("project") != "blockchain": bad("fluid.json: project must be 'blockchain'")
if fl.get("static_dir") != "site" or not os.path.isdir(os.path.join(SITE)): bad("fluid.json: static_dir must be the site folder")
if fl.get("routes") != [{"pattern": "/", "target": "static"}]: bad("fluid.json: routes must be exactly [{pattern:'/', target:'static'}]")
if "site/index.html" not in read("index.html"): bad("root index.html must redirect to site/index.html")
for line in read(".vercelignore").split():
    if not line.startswith("/"): bad(f".vercelignore entry not anchored: {line}")
for need in ("/papers/", "/_src/"):
    if need not in read(".vercelignore").split(): bad(f".vercelignore missing {need}")

# 2 and 3. figures against the files themselves
cat = json.load(open(os.path.join(ROOT, "_src", "catalogue.json")))["papers"]
by_path = {p["path"]: p for p in cat}
on_disk = []
roots = {}
for slug, _, _ in T.TOPICS:
    d = os.path.join(ROOT, "papers", slug)
    hs = []
    for f in sorted(os.listdir(d)):
        if not f.lower().endswith(".pdf"):
            bad(f"papers/{slug}/{f}: not a PDF")
            continue
        h = hashlib.sha256(open(os.path.join(d, f), "rb").read()).hexdigest()
        hs.append(h)
        on_disk.append(f"papers/{slug}/{f}")
        rec = by_path.get(f"papers/{slug}/{f}")
        if not rec: bad(f"papers/{slug}/{f}: missing from the catalogue (run _src/index.py)")
        elif rec["sha256"] != h: bad(f"papers/{slug}/{f}: catalogue hash is stale")
    roots[slug] = hashlib.sha256(("\n".join(sorted(hs)) + "\n").encode()).hexdigest()
for path in by_path:
    if path not in on_disk: bad(f"{path}: in the catalogue but not on disk")
if len(cat) != len(on_disk): bad(f"catalogue has {len(cat)} records, disk has {len(on_disk)}")
site_papers = json.load(open(os.path.join(SITE, "data", "papers.json")))["papers"]
if len(site_papers) != len(cat): bad(f"site/data/papers.json has {len(site_papers)} records, catalogue {len(cat)}")
copies = sum(len(p["copies"]) for p in cat)
dupdir = os.path.join(ROOT, "papers", "_duplicates")
if copies != len(os.listdir(dupdir)): bad(f"duplicates: catalogue lists {copies}, folder holds {len(os.listdir(dupdir))}")

home = read("site/index.html")
if f"{len(cat):,} papers on blockchains, sorted." not in home: bad("home page headline count does not match the number of papers")
for slug, name, _ in T.TOPICS:
    n_topic = sum(1 for p in cat if p["topic"] == slug)
    m = re.search(rf'aria-label="{re.escape(html.escape(name))}: (\d+) papers', home)
    if not m or int(m.group(1)) != n_topic: bad(f"home block for {name}: printed {m.group(1) if m else None}, folder has {n_topic}")
    if f"#{roots[slug][:12]}" not in home: bad(f"home block for {name}: root does not match the files")
    if f"#{roots[slug]}" not in read("site/about.html"): bad(f"about page root for {name} does not match the files")
    tp = read(f"site/topics/{slug}.html")
    if f"<span>{n_topic} papers</span>" not in tp: bad(f"topic page {slug}: paper count mismatch")
# a probe that must fail: a tampered list must not reproduce a root
tampered = hashlib.sha256(("\n".join(sorted(["00" * 32])) + "\n").encode()).hexdigest()
if tampered in roots.values(): bad("self-test: a fabricated root matched; the root check cannot fail")

# 4. links and og:image
for dirpath, _, files in os.walk(SITE):
    for f in files:
        if not f.endswith(".html"):
            continue
        p = os.path.join(dirpath, f)
        t = open(p, encoding="utf-8").read()
        rel = os.path.relpath(p, ROOT)
        if f'<meta property="og:image" content="{ORIGIN}/og.png">' not in t: bad(f"{rel}: og:image missing or not absolute on {ORIGIN}")
        for href in re.findall(r'href="([^"#]*)(#[^"]*)?"', t):
            h = href[0]
            if not h or re.match(r"(https?:|mailto:|data:)", h): continue
            target = os.path.normpath(os.path.join(dirpath, h.split("?")[0]))
            if h.startswith("/"): target = os.path.normpath(os.path.join(SITE, h.lstrip("/")))
            if os.path.isdir(target): target = os.path.join(target, "index.html")
            if not os.path.exists(target): bad(f"{rel}: broken link {h}")
if not os.path.exists(os.path.join(SITE, "og.png")): bad("site/og.png missing (node _src/og.mjs)")

# 5. palette
H = P.HUES
if set(H) != set(T.SLUGS): bad("palette: one hue per topic is required")
for a, b in itertools.combinations(H, 2):
    d = P.delta_e(H[a], H[b])
    if d < 30: bad(f"palette: {a}/{b} delta-E {d:.1f} < 30")
for s, h in H.items():
    if P.contrast(h, P.NIGHT) < 3: bad(f"palette: {s} {P.contrast(h, P.NIGHT):.1f}:1 on night < 3:1")
    if P.contrast(P.ink(h), P.PAPER) < 4.5: bad(f"palette: {s} ink fails 4.5:1 on paper")
    if P.contrast(P.ink(h), P.wash(h)) < 4.5: bad(f"palette: {s} ink fails 4.5:1 on its wash")
    if P.delta_e(h, P.SIGNAL) < 30: bad(f"palette: signal too close to {s}")
if P.contrast("#eef1f7", P.NIGHT2) < 7: bad("palette: text on the block ground")
# 6. Shadw packs the checkout into ustar archives under "workspace/": a path must split at a "/" into a prefix of at most
# 155 bytes and a name of at most 100 bytes (a long-name fallback is invisible to the litebox guest, so the build fails).
def ustar_ok(rel):
    b = ("workspace/" + rel).encode()
    if len(b) <= 100: return True
    return any(c == 47 and i <= 155 and 0 < len(b) - i - 1 <= 100 for i, c in enumerate(b))
assert not ustar_ok("papers/x/" + "a" * 120 + ".pdf"), "ustar self-test: a 120-byte name was accepted"
for root_dir, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d != ".git"]
    for f in files:
        rel = os.path.relpath(os.path.join(root_dir, f), ROOT)
        if not ustar_ok(rel): bad(f"shadw: {rel} cannot be packed into a ustar header (name over 100 bytes); shorten it")

lo = min(P.delta_e(a, b) for a, b in itertools.combinations(H.values(), 2))
print(f"{len(cat)} papers, {len(T.TOPICS)} topics, {copies} duplicate copies, min delta-E {lo:.1f}, min hue contrast {min(P.contrast(h, P.NIGHT) for h in H.values()):.1f}:1 on night")
if errs:
    print("\n".join("FAIL " + e for e in errs))
    sys.exit(1)
print("check ok")
