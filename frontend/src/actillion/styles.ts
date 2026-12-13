import type { CSSProperties } from "react";

/** Shared styles copied from the design so every view matches it. */
export const MONO = "'JetBrains Mono Variable', 'JetBrains Mono', ui-monospace, monospace";
export const DISPLAY = "'Gabarito Variable', Gabarito, sans-serif";
export const BODY = "'Inter Variable', Inter, system-ui, sans-serif";

const cut = (n: number) =>
  `polygon(${n}px 0,calc(100% - ${n}px) 0,100% ${n}px,100% calc(100% - ${n}px),calc(100% - ${n}px) 100%,${n}px 100%,0 calc(100% - ${n}px),0 ${n}px)`;

export const card: CSSProperties = {
  background: "rgba(11,20,48,0.97)",
  border: "1.5px solid rgba(90,169,255,0.45)",
  boxShadow: "0 0 0 1px rgba(11,20,48,0.6),0 10px 30px rgba(7,13,31,0.35)",
  clipPath: cut(10),
};

export const iconBtn: CSSProperties = {
  width: 44, height: 44, flexShrink: 0, display: "grid", placeItems: "center", background: "rgba(11,20,48,0.9)",
  border: "1.5px solid rgba(90,169,255,0.45)", color: "#fff", cursor: "pointer", padding: 0, textDecoration: "none",
};

export const hudBox: CSSProperties = {
  display: "flex", flexDirection: "column", gap: 1, padding: "6px 10px", background: "rgba(11,20,48,0.9)",
  border: "1.5px solid rgba(90,169,255,0.45)", clipPath: cut(6),
};

export const label: CSSProperties = {
  fontFamily: MONO, fontSize: 12, fontWeight: 700, letterSpacing: "0.16em", color: "#a9b6d3", lineHeight: 1.3,
};

export const btnGhost: CSSProperties = {
  display: "flex", alignItems: "center", justifyContent: "center", gap: 8, padding: "0 18px",
  background: "rgba(11,20,48,0.92)", border: "2px solid #5aa9ff", boxShadow: "0 0 18px rgba(90,169,255,0.35)",
  color: "#fff", fontFamily: MONO, fontWeight: 800, letterSpacing: "0.2em", cursor: "pointer", textDecoration: "none",
  whiteSpace: "nowrap",
};

export const btnPrimary: CSSProperties = {
  display: "flex", alignItems: "center", justifyContent: "center", gap: 8, background: "#3478f6", border: 0,
  boxShadow: "inset 0 -4px 0 #1b46a8,0 0 18px rgba(52,120,246,0.45)", color: "#fff", fontFamily: MONO,
  fontWeight: 800, letterSpacing: "0.16em", cursor: "pointer", textDecoration: "none", whiteSpace: "nowrap",
};

export const pill: CSSProperties = {
  display: "inline-flex", alignItems: "center", justifyContent: "center", minHeight: 44, padding: "0 12px",
  border: "1.5px solid rgba(207,224,255,0.45)", background: "rgba(11,20,48,0.85)", color: "#e6efff",
  fontFamily: MONO, fontSize: 11, fontWeight: 700, letterSpacing: "0.12em", textDecoration: "none",
  whiteSpace: "nowrap", cursor: "pointer",
};

export const sectionHead: CSSProperties = { margin: 0, display: "flex", alignItems: "center", gap: 10 };
export const dashed: CSSProperties = { flex: 1, borderTop: "1px dashed rgba(255,255,255,0.18)" };
