#!/usr/bin/env python3
"""Scan papers/ and write the catalogue the site is built from (_src/catalogue.json).

Per paper: topic (the folder), other topics (keyword scores), title, estimated year, pages, size, sha256, a short blurb and
keywords from the first two pages, and the names of byte-identical copies in papers/_duplicates. Extraction is cached by sha256
in _src/.cache.json so a rebuild only reads new files. Run from the repository root."""
import collections, hashlib, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import topics as T, pdfmeta

ROOT = os.getcwd()
CACHE = os.path.join(ROOT, "_src", ".cache.json")
cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
STOP = set("""about above after again against also among because before being between both cannot could does doing during each either
every first from further have having here however into itself just like make many more most much must other over same should since some
such than that their them then there these they this those through under until very want were what when where which while will with within
without would your paper papers using used based show shows shown proposed propose present results result section figure table university
abstract introduction keywords copyright email available http https www org com blockchain""".split())

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def tidy(s):
    s = re.sub(r"-\s*\n\s*", "", s)
    s = re.sub(r"[\x00-\x1f­]", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def blurb(text, title):
    t = tidy(text)
    m = re.search(r"\babstract\b[\s:.\-—]*", t, re.I)
    body = t[m.end():] if m else t
    if not m:
        i = t.lower().find(title.lower()[:30])
        if i >= 0:
            body = t[i + len(title):]
    body = body.strip()
    if len(body) < 80:
        body = t
    cut = body[:300]
    if len(body) > 300:
        cut = cut.rsplit(" ", 1)[0] + "…"
    return cut

def year(text, created):
    t = tidy(text)[:3000]
    ys = [int(y) for y in re.findall(r"(?<!\d)(19[89]\d|20[01]\d)(?!\d)", t) if int(y) <= 2019]
    if ys:
        return max(ys)
    m = re.search(r"(19[89]\d|20[01]\d)", created or "")
    return int(m.group(1)) if m and int(m.group(1)) <= 2019 else None

def keywords(text, n=10):
    words = re.findall(r"[a-zA-Z][a-zA-Z\-]{4,}", tidy(text).lower())
    c = collections.Counter(w for w in words if w not in STOP)
    return [w for w, _ in c.most_common(n)]

papers, dupes = [], collections.defaultdict(list)
dup_dir = os.path.join(ROOT, "papers", "_duplicates")
dup_hash = {}
if os.path.isdir(dup_dir):
    for f in sorted(os.listdir(dup_dir)):
        dup_hash[f] = sha(os.path.join(dup_dir, f))
for slug, _, _ in T.TOPICS:
    d = os.path.join(ROOT, "papers", slug)
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not f.lower().endswith(".pdf"):
            continue
        p = os.path.join(d, f)
        h = sha(p)
        if h not in cache:
            cache[h] = pdfmeta.read(p)
        m = cache[h]
        title = T.title_of(T.ORIGINAL_NAME.get(f, f), m["meta_title"])
        _, others = T.auto_topics(T.ORIGINAL_NAME.get(f, f), title, m["text"])
        papers.append({
            "id": h[:10], "sha256": h, "file": f, "path": f"papers/{slug}/{f}", "topic": slug, "also": others, "title": title,
            "year": T.YEAR_OVERRIDE.get(f) or year(m["text"], m["created"]), "pages": m["pages"], "bytes": os.path.getsize(p),
            "blurb": blurb(m["text"], title), "kw": keywords(m["text"]),
            "copies": [x for x, xh in dup_hash.items() if xh == h],
        })
json.dump(cache, open(CACHE, "w"), ensure_ascii=False)
papers.sort(key=lambda r: r["title"].lower())
json.dump({"papers": papers}, open(os.path.join(ROOT, "_src", "catalogue.json"), "w"), ensure_ascii=False, indent=1)
print(len(papers), "papers;", sum(1 for p in papers if p["year"]), "with a year;", sum(len(p["copies"]) for p in papers), "duplicate copies")
