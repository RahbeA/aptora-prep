/**
 * Small, safe math for graphs: a parser for expressions in x (no eval), line equations like
 * "y = −x + 3", and a mini graph. Shared by question kinds and simulators.
 */

type Tok = { t: "num"; v: number } | { t: "x" } | { t: "op"; v: string } | { t: "fn"; v: string };
const FNS: Record<string, (v: number) => number> = { abs: Math.abs, sqrt: Math.sqrt, sin: Math.sin, cos: Math.cos, tan: Math.tan };

function tokens(src: string): Tok[] | null {
  const s = src.replace(/−/g, "-").replace(/×|·/g, "*").replace(/÷/g, "/").replace(/½/g, "(1/2)").replace(/\s+/g, "").toLowerCase();
  const out: Tok[] = [];
  let i = 0;
  while (i < s.length) {
    const c = s[i];
    const m = /^\d*\.?\d+/.exec(s.slice(i));
    if (m) {
      out.push({ t: "num", v: parseFloat(m[0]) });
      i += m[0].length;
    } else if (c === "x") {
      out.push({ t: "x" });
      i++;
    } else if ("+-*/^()".includes(c)) {
      out.push({ t: "op", v: c });
      i++;
    } else {
      const f = /^[a-z]+/.exec(s.slice(i))?.[0];
      if (f === "pi") {
        out.push({ t: "num", v: Math.PI });
        i += 2;
      } else if (f && FNS[f]) {
        out.push({ t: "fn", v: f });
        i += f.length;
      } else return null;
    }
  }
  // implicit multiplication: 2x, 2(x), x(x), )(
  const res: Tok[] = [];
  out.forEach((tk, k) => {
    const prev = out[k - 1];
    const prevEnds = prev && (prev.t === "num" || prev.t === "x" || (prev.t === "op" && prev.v === ")"));
    const startsVal = tk.t === "num" || tk.t === "x" || tk.t === "fn" || (tk.t === "op" && tk.v === "(");
    if (prevEnds && startsVal) res.push({ t: "op", v: "*" });
    res.push(tk);
  });
  return res;
}

/** Parse an expression in x into a function. Returns null for anything it can't read. */
export function parseExpr(src: string): ((x: number) => number) | null {
  const toks = tokens(src);
  if (!toks || !toks.length) return null;
  let p = 0;
  type F = (x: number) => number;
  const peek = () => toks[p];
  const isOp = (v: string) => peek()?.t === "op" && (peek() as { v: string }).v === v;
  const expr = (): F | null => {
    let l = term();
    while (l && (isOp("+") || isOp("-"))) {
      const op = (toks[p++] as { v: string }).v;
      const r = term();
      if (!r) return null;
      const a = l;
      l = op === "+" ? (x) => a(x) + r(x) : (x) => a(x) - r(x);
    }
    return l;
  };
  const term = (): F | null => {
    let l = unary();
    while (l && (isOp("*") || isOp("/"))) {
      const op = (toks[p++] as { v: string }).v;
      const r = unary();
      if (!r) return null;
      const a = l;
      l = op === "*" ? (x) => a(x) * r(x) : (x) => a(x) / r(x);
    }
    return l;
  };
  const unary = (): F | null => {
    if (isOp("-")) {
      p++;
      const u = unary();
      return u ? (x) => -u(x) : null;
    }
    if (isOp("+")) {
      p++;
      return unary();
    }
    return power();
  };
  const power = (): F | null => {
    const b = atom();
    if (b && isOp("^")) {
      p++;
      const e = unary();
      return e ? (x) => Math.pow(b(x), e(x)) : null;
    }
    return b;
  };
  const atom = (): F | null => {
    const tk = toks[p++];
    if (!tk) return null;
    if (tk.t === "num") return () => tk.v;
    if (tk.t === "x") return (x) => x;
    if (tk.t === "fn") {
      const a = atom();
      const f = FNS[tk.v];
      return a ? (x) => f(a(x)) : null;
    }
    if (tk.v === "(") {
      const e = expr();
      if (!e || !isOp(")")) return null;
      p++;
      return e;
    }
    return null;
  };
  const f = expr();
  return f && p === toks.length ? f : null;
}

/** "y = 2x + 1", "y = −3", "y = ½x − 2" -> {m, b}. Null if it isn't a straight line in that form. */
export function parseLine(src: string): { m: number; b: number } | null {
  const m = /^\s*y\s*=\s*(.+)$/i.exec(src);
  if (!m) return null;
  const f = parseExpr(m[1]);
  if (!f) return null;
  const b = f(0);
  const slope = f(1) - b;
  // a straight line has the same slope everywhere
  if (![b, slope].every(Number.isFinite) || Math.abs(f(3) - (b + 3 * slope)) > 1e-9 || Math.abs(f(-2) - (b - 2 * slope)) > 1e-9) return null;
  return { m: slope, b };
}

/** A function for a graph described as {fn}, {m, b}, or {a, h, k} (vertex form). */
export function graphFn(g: Record<string, unknown>): ((x: number) => number) | null {
  if (typeof g.fn === "string") return parseExpr(g.fn);
  const n = (v: unknown) => (typeof v === "number" ? v : null);
  if (n(g.m) !== null && n(g.b) !== null) return (x) => n(g.m)! * x + n(g.b)!;
  if (n(g.a) !== null && n(g.h) !== null && n(g.k) !== null) return (x) => n(g.a)! * (x - n(g.h)!) ** 2 + n(g.k)!;
  return null;
}

/** Plain-words description of a line for screen readers. */
export const describeLine = ({ m, b }: { m: number; b: number }) =>
  `line ${m > 0 ? "rising" : m < 0 ? "falling" : "flat"}, crosses the y-axis at ${String(Math.round(b * 100) / 100).replace("-", "−")}`;

/** An SVG path for f over [xmin, xmax], in a box of size w × h for the given window. Breaks at gaps and jumps. */
export function plotPath(f: (x: number) => number, win: { xmin: number; xmax: number; ymin: number; ymax: number }, w: number, h: number, samples = 160) {
  const X = (x: number) => ((x - win.xmin) / (win.xmax - win.xmin)) * w;
  const Y = (y: number) => h - ((y - win.ymin) / (win.ymax - win.ymin)) * h;
  let d = "";
  let pen = false;
  const span = win.ymax - win.ymin;
  for (let i = 0; i <= samples; i++) {
    const x = win.xmin + ((win.xmax - win.xmin) * i) / samples;
    const y = f(x);
    if (!Number.isFinite(y) || y > win.ymax + span * 2 || y < win.ymin - span * 2) {
      pen = false;
      continue;
    }
    d += `${pen ? "L" : "M"}${X(x).toFixed(1)} ${Y(y).toFixed(1)}`;
    pen = true;
  }
  return d;
}

/** A small square graph, −5 to 5 on both axes, for match cards and graph choices. */
export function MiniGraph({ f, className = "", dashed = false, tone = "blue" }: { f: (x: number) => number; className?: string; dashed?: boolean; tone?: "blue" | "green" | "red" }) {
  const win = { xmin: -5, xmax: 5, ymin: -5, ymax: 5 };
  const grid = Array.from({ length: 11 }, (_, i) => i * 16);
  const stroke = { blue: "#2563eb", green: "#15803d", red: "#dc2626" }[tone];
  return (
    <svg viewBox="0 0 160 160" aria-hidden="true" className={`block h-auto w-full ${className}`}>
      <rect width="160" height="160" fill="#fff" />
      <path d={grid.map((g) => `M${g} 0V160M0 ${g}H160`).join("")} stroke="#e2e8f0" strokeWidth="1" fill="none" />
      <path d="M0 80H160M80 0V160" stroke="#475569" strokeWidth="1.5" />
      <path d={plotPath(f, win, 160, 160)} stroke={stroke} strokeWidth="3.5" fill="none" strokeDasharray={dashed ? "9 8" : undefined} strokeLinecap="round" />
    </svg>
  );
}
