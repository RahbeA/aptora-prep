import { ArrowRight } from "lucide-react";
import { paths } from "../../routes";

/** Top-of-page strip for Kentucky families. Links to the free diagnostics, which work without an account. */
export function KentuckyBanner() {
  return (
    <aside aria-label="Kentucky ACT" className="sheet-dark bg-navy text-white">
      <p className="wrap flex flex-wrap items-center justify-center gap-x-3 gap-y-1 py-2.5 text-center text-sm">
        <span className="font-semibold">Every Kentucky public junior takes the ACT in March 2027</span>
        <a href={paths.diagnostics} className="inline-flex items-center gap-1 font-semibold text-blue-300 underline-offset-2 hover:underline">
          Try a free diagnostic
          <ArrowRight className="size-3.5" aria-hidden="true" />
        </a>
      </p>
    </aside>
  );
}
