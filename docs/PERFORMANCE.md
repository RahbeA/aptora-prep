# Performance budget (frontend)

What a first visit downloads, measured from the production build on Dec 18, 2026 (course-ui plus this
change). Sizes are gzip, which is what the browser transfers; raw minified sizes are in brackets.

## How to measure

```sh
cd frontend
npx vite build --manifest            # --manifest writes dist/.vite/manifest.json; normal builds don't
node scripts/bundle_budget.mjs       # prints per-route totals and the largest chunks; exits 1 if over budget
```

A route's first load is the entry chunk plus that route's lazy chunk, with all their static imports and
the CSS. Later navigations only fetch the new route's chunk. The script isn't wired into CI yet.

## Numbers

| Route | JS gzip (raw) | JS files | CSS gzip (raw) |
|---|---|---|---|
| Landing `/` (waitlist until launch) | 156.9 KB (517 KB) | 1 | 24.9 KB (142 KB) |
| `/app/dashboard` | 168.9 KB (552 KB) | 8 | 24.9 KB |
| Lesson `/app/lessons/:slug` | 214.4 KB (682 KB) | 39 | 24.9 KB |

There is one CSS file (Tailwind) shared by every page.

Largest chunks (gzip):

| Chunk | Size | Loaded |
|---|---|---|
| `index` (entry) | 156.9 KB | every page |
| `Games` | 47.7 KB | `/app/games` only |
| firebase/auth | 35.0 KB | only when Google sign-in starts (dynamic import) |
| `ActillionApp` | 24.4 KB | `/actillion` |
| lesson block `registry` | 13.1 KB | lessons |
| ops `Settings` | 12.1 KB | `/ops/settings` |

### What's in the entry chunk (517 KB raw)

- react-dom: about 202 KB raw. This is fixed cost.
- react-router: 39 KB. lucide-react icons used by public pages: 13 KB.
- Public pages, which stay eager on purpose: landing sections, Parents, Exam, Blog, Legal, FAQ and the
  free tools. The diagnostics pages and data (about 55 KB raw), the balance simulator and Actillion's
  shell are all prerendered to static HTML by `scripts/prerender.mjs` with `renderToString`. Making them
  `lazy()` would put the Suspense fallback ("Loading…") into their static HTML, which hurts crawlers
  and slow phones. Don't lazy-load a prerendered route without first moving prerendering to a streaming
  renderer that waits for lazy chunks.
- Every `/app`, `/parent`, `/ops` and auth page is already `lazy()`.

## Budget

These are the limits in `frontend/scripts/bundle_budget.mjs`, about 10% above today's numbers:

| Route | JS gzip | CSS gzip |
|---|---|---|
| Landing `/` | 175 KB | 28 KB |
| `/app/dashboard` | 185 KB | 28 KB |
| Lesson | 235 KB | 28 KB |
| Any single lazy chunk | 60 KB | |

If a change goes over, first check whether a page imports a hook or helper from another page module. That
pulls in the whole page. Shared hooks belong in `src/lib/`.

## Changes in this PR

- **Lesson first load: about 8 KB gzip smaller (222.1 to 213.8 KB before the latest course-ui merge).** Lesson
  checks, Tutor, Search, PracticeSession and the new KnowledgeProgress card imported `useStartSession` / `useAskAce` from `pages/app/Practice.tsx`,
  which pulled the whole Practice page (17.5 KB gzip) into every lesson. The hooks now live in
  `src/lib/practiceHooks.ts`.
- **Images:** every `<img>` now has a size. Tutor's mascot and the ops 2FA QR code got `width`/`height`.
  The Actillion share image sits in a fixed `aspect-ratio` box, so it can't shift layout. The landing page
  has no raster images; the logo and mascot are inline SVG.
- **Dead imports:** `tsc` runs with `noUnusedLocals`, so the build already rejects unused imports. The four
  that the hook move left behind in Practice.tsx are removed.

## Follow-ups (not done here)

- The lesson block `registry` (13 KB) statically imports every block type. Loading blocks per lesson would
  save most of it, but it touches the lesson renderer, so it's a separate change.
- Wire `bundle_budget.mjs` into CI. This needs a workflow change, which only Rahbe can merge.
- Tailwind CSS is 142 KB raw / 25 KB gzip. Check for unused `@source` paths or safelisted classes.
