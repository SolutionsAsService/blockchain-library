#!/usr/bin/env python3
"""One-off reorganisation of the flat repository into folders (idempotent: a file already in place is left alone).

  papers/<topic>/      each PDF, in its primary topic (see topics.py)
  papers/_duplicates/  byte-identical copies of a PDF kept elsewhere (same sha256), so nothing is deleted
  slides/  code/  images/  extras/   the non-PDF files that sat in the root

Run from the repository root: python3 _src/organize.py [--dry-run]"""
import hashlib, os, subprocess, sys, collections
sys.path.insert(0, os.path.dirname(__file__))
import topics as T, pdfmeta

dry = "--dry-run" in sys.argv
root = os.getcwd()
pdfs = sorted(f for f in os.listdir(root) if f.lower().endswith(".pdf"))
by_hash = collections.defaultdict(list)
for f in pdfs:
    by_hash[hashlib.sha256(open(f, "rb").read()).hexdigest()].append(f)

def canon(group):
    ranked = sorted(group, key=lambda f: ("(1)" in f, -len(T.clean_name(f)), f))
    return ranked[0]

moves = []
for h, group in by_hash.items():
    keep = canon(group)
    for f in group:
        if f == keep:
            meta = pdfmeta.read(f)
            title = T.title_of(f, meta["meta_title"])
            topic, _ = T.auto_topics(f, title, meta["text"])
            moves.append((f, f"papers/{topic}/{f}"))
        else:
            moves.append((f, f"papers/_duplicates/{f}"))
for f in sorted(os.listdir(root)):
    p = os.path.join(root, f)
    if not os.path.isfile(p) or f in ("README.md", ".gitignore") or f.lower().endswith(".pdf"):
        continue
    ext = f.rsplit(".", 1)[-1].lower()
    dest = {"pptx": "slides", "txt": "code", "js": "code", "png": "images"}.get(ext, "extras")
    moves.append((f, f"{dest}/{f}"))

for src, dst in moves:
    print(f"{src}  ->  {dst}")
    if not dry:
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        subprocess.run(["git", "mv", src, dst], check=True)
print(len(moves), "files", "(dry run)" if dry else "moved")
