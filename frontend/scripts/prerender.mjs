// Pre-renders each public route to static HTML so crawlers and slow phones see content at once.
// Also writes dist/app.html, an empty shell the server returns for every other route.
import { mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { prerenderRoutes, render, titleFor } from "../dist-ssr/entry-server.js";

const PRERENDERED = prerenderRoutes;
const dist = new URL("../dist/", import.meta.url);
const template = readFileSync(new URL("index.html", dist), "utf8");
const withTitle = (html, title) => html.replace(/<title>.*?<\/title>/, () => `<title>${title.replace(/&/g, "&amp;")}</title>`);

writeFileSync(new URL("app.html", dist), template.replace("<!--app-->", ""));

// "/" becomes dist/index.html (served by WhiteNoise). Other routes go to dist/_pages/<route>.html,
// which Django serves at the clean URL (/about, not /about/).
for (const route of PRERENDERED) {
  let html = withTitle(template, titleFor(route)).replace("<!--app-->", () => render(route));
  // The maintenance page is served at every URL, so it must not route by the URL it's shown at.
  if (route === "/maintenance") html = html.replace('<div id="root">', '<div id="root" data-fixed-route="/maintenance">');
  const file = route === "/" ? new URL("index.html", dist) : new URL(`_pages${route}.html`, dist);
  mkdirSync(new URL(".", file), { recursive: true });
  writeFileSync(file, html);
  console.log(`Pre-rendered ${route}`);
}
rmSync(new URL("../dist-ssr", import.meta.url), { recursive: true, force: true });
