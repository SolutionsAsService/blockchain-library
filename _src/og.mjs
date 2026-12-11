// Renders _src/og.html (written by build.py) to site/og.png, 1200x630. Needs playwright: node _src/og.mjs
import { chromium } from "playwright";
import { fileURLToPath } from "url";
import path from "path";
const here = path.dirname(fileURLToPath(import.meta.url));
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
await p.goto("file://" + path.join(here, "og.html"));
await p.screenshot({ path: path.join(here, "..", "site", "og.png") });
await b.close();
