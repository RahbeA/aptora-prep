// Writes each page's HTML into dist/<path>/index.html so crawlers and slow phones see content at once.
import { mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { pages, render } from "../dist-ssr/entry-server.js";

const dist = new URL("../dist/", import.meta.url);
const template = readFileSync(new URL("index.html", dist), "utf8");
const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");

for (const page of pages) {
  const url = `https://aptoraprep.com${page.path === "/" ? "/" : `${page.path}/`}`;
  const html = template
    .replace(/<title>.*?<\/title>/s, () => `<title>${esc(page.title)}</title>`)
    .replace(/(<meta name="description" content=")[^"]*/, (_, a) => a + esc(page.description))
    .replace(/(<meta property="og:title" content=")[^"]*/, (_, a) => a + esc(page.title))
    .replace(/(<meta property="og:description" content=")[^"]*/, (_, a) => a + esc(page.description))
    .replace(/(<link rel="canonical" href=")[^"]*/, (_, a) => a + url)
    .replace(/(<meta property="og:url" content=")[^"]*/, (_, a) => a + url)
    .replace(/(<meta property="og:image" content=")[^"]*/, (m, a) => (page.image ? a + `https://aptoraprep.com${page.image}` : m))
    .replace(/(<meta property="og:image:alt" content=")[^"]*/, (m, a) => (page.imageAlt ? a + esc(page.imageAlt) : m))
    .replace("<!--app-->", () => render(page.path));
  const dir = new URL(page.path === "/" ? "./" : `.${page.path}/`, dist);
  mkdirSync(dir, { recursive: true });
  writeFileSync(new URL("index.html", dir), html);
  console.log(`Pre-rendered ${page.path}`);
}
rmSync(new URL("../dist-ssr", import.meta.url), { recursive: true, force: true });
