// Pre-renders each public route to static HTML so crawlers and slow phones see content at once.
// Also writes dist/app.html, an empty shell the server returns for every other route.
import { mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { pageMeta, prerenderRoutes, render, titleFor } from "../dist-ssr/entry-server.js";
import { checkPageMeta } from "./page-meta-check.mjs";

const SITE = "https://aptoraprep.com";

const problems = checkPageMeta(prerenderRoutes, pageMeta);
if (problems.length) {
  console.error(`Page meta check failed:\n  ${problems.join("\n  ")}`);
  process.exit(1);
}
const dist = new URL("../dist/", import.meta.url);
const template = readFileSync(new URL("index.html", dist), "utf8");
const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;");

/** Every page gets its own title, canonical URL and og:url; description and share image when the page defines them. */
function withMeta(html, route) {
  const title = esc(titleFor(route));
  const meta = pageMeta[route];
  const url = `${SITE}${meta?.canonical ?? route}`;
  let out = html
    .replace(/<title>.*?<\/title>/s, () => `<title>${title}</title>`)
    .replace(/(<meta property="og:title" content=")[^"]*/, (_, a) => a + title)
    .replace(/(<link rel="canonical" href=")[^"]*/, (_, a) => a + url)
    .replace(/(<meta property="og:url" content=")[^"]*/, (_, a) => a + url);
  if (meta?.noindex) out = out.replace("</head>", '    <meta name="robots" content="noindex" />\n  </head>');
  if (meta?.description) {
    const description = esc(meta.description);
    out = out
      .replace(/(<meta name="description" content=")[^"]*/, (_, a) => a + description)
      .replace(/(<meta property="og:description" content=")[^"]*/, (_, a) => a + description);
  }
  if (meta) {
    if (meta.image) out = out.replace(/(<meta property="og:image" content=")[^"]*/, (_, a) => a + SITE + meta.image);
    if (meta.imageAlt) out = out.replace(/(<meta property="og:image:alt" content=")[^"]*/, (_, a) => a + esc(meta.imageAlt));
  }
  return out;
}

writeFileSync(new URL("app.html", dist), template.replace("<!--app-->", ""));

// "/" becomes dist/index.html (served by WhiteNoise). Other routes go to dist/_pages/<route>.html,
// which Django serves at the clean URL (/about, not /about/).
for (const route of prerenderRoutes) {
  let html = withMeta(template, route).replace("<!--app-->", () => render(route));
  // The maintenance page is served at every URL, so it must not route by the URL it's shown at.
  if (route === "/maintenance") html = html.replace('<div id="root">', '<div id="root" data-fixed-route="/maintenance">');
  const file = route === "/" ? new URL("index.html", dist) : new URL(`_pages${route}.html`, dist);
  mkdirSync(new URL(".", file), { recursive: true });
  writeFileSync(file, html);
  console.log(`Pre-rendered ${route}`);
}
rmSync(new URL("../dist-ssr", import.meta.url), { recursive: true, force: true });
