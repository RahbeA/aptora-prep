// Writes the page's HTML into dist/index.html so crawlers and slow phones see content at once.
import { readFileSync, rmSync, writeFileSync } from "node:fs";
import { render } from "../dist-ssr/entry-server.js";

const file = new URL("../dist/index.html", import.meta.url);
writeFileSync(file, readFileSync(file, "utf8").replace("<!--app-->", () => render()));
rmSync(new URL("../dist-ssr", import.meta.url), { recursive: true, force: true });
console.log("Pre-rendered dist/index.html");
