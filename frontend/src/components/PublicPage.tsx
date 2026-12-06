import type { ReactNode } from "react";
import { SkipLink } from "../pages/Home";
import { SiteFooter } from "./SiteFooter";
import { SiteNav } from "./SiteNav";

/** Frame for every public marketing page: skip link, nav, main, footer. */
export function PublicPage({ children }: { children: ReactNode }) {
  return (
    <>
      <SkipLink />
      <SiteNav />
      <main id="main">{children}</main>
      <SiteFooter />
    </>
  );
}
