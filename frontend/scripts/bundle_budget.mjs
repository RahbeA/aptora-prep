// Bundle budget: what a first visit to each key route downloads, checked against docs/PERFORMANCE.md.
//
//   npx vite build --manifest && node scripts/bundle_budget.mjs [distDir]
//
// Reads dist/.vite/manifest.json (written only with --manifest, so production builds don't ship it).
// A route's first-load cost is the entry chunk plus the route's lazy chunk, with all their static
// imports and CSS. Sizes are gzip, which is what the browser downloads. Exits 1 if a budget is over.
// No dependencies beyond Node.
import fs from "node:fs";
import path from "node:path";
import { gzipSync } from "node:zlib";

const KB = 1024;
// Gzip budgets in KB. Measured on Dec 18, 2026 (see docs/PERFORMANCE.md); about 10% headroom.
const ROUTES = [
  { name: "landing /", modules: [], js: 175, css: 28 },
  { name: "/app (dashboard)", modules: ["src/pages/app/Dashboard.tsx"], js: 185, css: 28 },
  { name: "lesson /app/lessons/:slug", modules: ["src/pages/app/Lesson.tsx"], js: 235, css: 28 },
];
const CHUNK_MAX = 60; // no single lazy chunk above this, gzip KB (the entry chunk has its own budget above)

const dist = path.resolve(process.argv[2] ?? "dist");
const manifestPath = path.join(dist, ".vite", "manifest.json");
if (!fs.existsSync(manifestPath)) {
  console.error(`No ${manifestPath}. Build with: npx vite build --manifest`);
  process.exit(2);
}
const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"));
const entryKey = Object.keys(manifest).find((k) => manifest[k].isEntry);

const sizes = new Map();
const gz = (file) => {
  if (!sizes.has(file)) {
    const buf = fs.readFileSync(path.join(dist, file));
    sizes.set(file, { raw: buf.length, gzip: gzipSync(buf, { level: 9 }).length });
  }
  return sizes.get(file);
};

// Static-import closure of manifest keys: the JS and CSS files that load before the route renders.
function closure(keys) {
  const seen = new Set();
  const js = new Set();
  const css = new Set();
  const visit = (k) => {
    if (seen.has(k)) return;
    const m = manifest[k];
    if (!m) throw new Error(`${k} is not in the manifest (renamed? update ROUTES in bundle_budget.mjs)`);
    seen.add(k);
    js.add(m.file);
    (m.css ?? []).forEach((c) => css.add(c));
    (m.imports ?? []).forEach(visit);
  };
  keys.forEach(visit);
  return { js: [...js], css: [...css] };
}
const sum = (files, field) => files.reduce((a, f) => a + gz(f)[field], 0);
const fmt = (b) => `${(b / KB).toFixed(1)} KB`;

let over = 0;
console.log("Route first load (gzip, raw in brackets):");
for (const r of ROUTES) {
  const { js, css } = closure([entryKey, ...r.modules]);
  const j = sum(js, "gzip");
  const c = sum(css, "gzip");
  const jsOk = j <= r.js * KB;
  const cssOk = c <= r.css * KB;
  if (!jsOk || !cssOk) over++;
  console.log(
    `  ${jsOk && cssOk ? "ok  " : "OVER"} ${r.name.padEnd(28)} JS ${fmt(j)} (${fmt(sum(js, "raw"))}) / ${r.js} KB, ` +
      `CSS ${fmt(c)} (${fmt(sum(css, "raw"))}) / ${r.css} KB, ${js.length} JS files`,
  );
}

const entryFile = manifest[entryKey].file;
const chunks = [...new Set(Object.values(manifest).map((m) => m.file))].filter((f) => f.endsWith(".js"));
const ranked = chunks.map((f) => ({ f, ...gz(f) })).sort((a, b) => b.gzip - a.gzip);
console.log("\nLargest chunks (gzip):");
for (const c of ranked.slice(0, 10)) console.log(`  ${fmt(c.gzip).padStart(9)}  ${c.f}`);
const big = ranked.filter((c) => c.f !== entryFile && c.gzip > CHUNK_MAX * KB);
for (const c of big) console.log(`  OVER lazy chunk ${c.f} is ${fmt(c.gzip)} (max ${CHUNK_MAX} KB)`);

if (over || big.length) {
  console.error(`\nBundle budget exceeded (${over} route(s), ${big.length} chunk(s)). See docs/PERFORMANCE.md.`);
  process.exit(1);
}
console.log("\nAll bundle budgets met.");
