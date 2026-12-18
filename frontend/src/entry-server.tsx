import { StrictMode } from "react";
import { renderToString } from "react-dom/server";
import { StaticRouter } from "react-router";
import App, { pageTitle } from "./App";
import { posts } from "./content/blog";
import { diagnostics } from "./diagnostics";
import { LAUNCHED, pageMeta, paths } from "./routes";

export { pageMeta };

export const render = (url: string) =>
  renderToString(
    <StrictMode>
      <StaticRouter location={url}>
        <App />
      </StaticRouter>
    </StrictMode>,
  );

export const titleFor = pageTitle;

/** Public pages written to static HTML at build time. Auth pages depend on the URL query and session, so they aren't. */
export const prerenderRoutes = [
  paths.home, paths.sat, paths.act, paths.pricing, paths.parents, paths.about, paths.faq,
  paths.terms, paths.privacy, paths.contact, paths.maintenance, paths.blog, ...posts.map((p) => paths.blogPost(p.slug)), paths.waitlist,
  paths.diagnostics, ...diagnostics.map((d) => paths.diagnostic(d.slug)), paths.balanceSim, paths.actillion,
  ...(LAUNCHED ? [] : [paths.homePreview])];
