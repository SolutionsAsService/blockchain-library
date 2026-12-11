"""Read what the site needs from a PDF with poppler: page count, metadata title, and the text of the first two pages."""
import re, subprocess

def read(path):
    out = {"pages": None, "meta_title": "", "created": "", "text": ""}
    try:
        info = subprocess.run(["pdfinfo", path], capture_output=True, text=True, timeout=30).stdout
        m = re.search(r"Pages:\s+(\d+)", info); out["pages"] = int(m.group(1)) if m else None
        m = re.search(r"Title:\s+(.+)", info); out["meta_title"] = m.group(1).strip() if m else ""
        m = re.search(r"CreationDate:\s+(.+)", info); out["created"] = m.group(1).strip() if m else ""
        out["text"] = subprocess.run(["pdftotext", "-l", "2", path, "-"], capture_output=True, text=True, timeout=60).stdout[:6000]
    except Exception:
        pass
    return out
