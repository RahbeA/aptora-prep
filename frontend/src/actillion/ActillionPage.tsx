import { lazy, Suspense, useEffect, useState } from "react";

const ActillionApp = lazy(() => import("./ActillionApp"));

/** The prerendered shell. The game needs the browser (cookie, clock, Ace), so it mounts after hydration. */
function Shell({ text }: { text: string }) {
  return (
    <div style={{ minHeight: "100vh", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 16, padding: 24, background: "linear-gradient(180deg,#a8d3ff,#dcefff)", color: "#101c38", textAlign: "center" }}>
      <h1 aria-label="Actillion" style={{ margin: 0, fontFamily: "'Gabarito Variable', Gabarito, sans-serif", fontWeight: 900, fontSize: "clamp(52px, 10vw, 84px)", lineHeight: 0.95, letterSpacing: "0.02em", textShadow: "0 3px 0 rgba(255,255,255,0.75)" }}>
        <span style={{ color: "#1b46a8" }}>ACT</span>ILLION
      </h1>
      <p style={{ margin: 0, fontWeight: 800, letterSpacing: "0.32em", fontSize: 15 }}>THE DAILY CLIMB</p>
      <p role="status" style={{ margin: 0, padding: "4px 12px", background: "rgba(255,255,255,0.85)", fontWeight: 600 }}>{text}</p>
      <noscript>
        <p style={{ margin: 0 }}>Actillion needs JavaScript turned on.</p>
      </noscript>
    </div>
  );
}

export function ActillionPage() {
  const [mounted, setMounted] = useState(false);
  useEffect(() => setMounted(true), []);
  if (!mounted) return <Shell text="Loading today’s climb…" />;
  return (
    <Suspense fallback={<Shell text="Loading today’s climb…" />}>
      <ActillionApp />
    </Suspense>
  );
}
