/**
 * Build-time check for pre-rendered page meta. Every route needs its own description, unless it points its
 * canonical at another page (then it's a duplicate on purpose and may share that page's description).
 * Returns a list of problems; empty means the meta is fine.
 */
export function checkPageMeta(routes, pageMeta) {
  const problems = [];
  const seen = new Map();
  for (const route of routes) {
    const meta = pageMeta[route];
    if (meta?.canonical && meta.canonical !== route) continue;
    const description = meta?.description?.trim();
    if (!description) {
      problems.push(`${route}: no description in pageMeta (routes.ts)`);
      continue;
    }
    if (seen.has(description)) problems.push(`${route}: same description as ${seen.get(description)}`);
    else seen.set(description, route);
  }
  for (const [route, meta] of Object.entries(pageMeta)) {
    if (meta.canonical && meta.canonical !== "/" && meta.canonical.endsWith("/")) problems.push(`${route}: canonical must not end in "/"`);
  }
  return problems;
}
