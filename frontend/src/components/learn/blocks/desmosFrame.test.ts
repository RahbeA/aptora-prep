/** The calculator frame's lesson checks (backend/learning/embed/desmos.js), run in node against a stand-in
 * calculator. Each Desmos lesson draft is played through its own steps: what a student types by following them
 * must pass, and the shortcuts must not. */
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { test } from "node:test";
import vm from "node:vm";
import { frameCheck } from "./desmos.math.ts";

const ROOT = resolve(process.cwd(), "..");
const FRAME = readFileSync(resolve(ROOT, "backend/learning/embed/desmos.js"), "utf8");
const DRAFTS = resolve(ROOT, "backend/learning/content/course_drafts/BOTH-MATH-U00");

// ---------- a small evaluator for the LaTeX the checks build (numbers, + - * /, ^, parentheses, constants) ----------
function evaluate(latex: string, consts: Record<string, number>): number | null {
  let s = latex.replace(/\\left|\\right/g, "").replace(/\\cdot/g, "*").replace(/\s+/g, "");
  const pt = s.match(/^\(\((.*)\)\)\.(x|y)$/);
  if (pt) {
    const parts = pt[1].split(",");
    if (parts.length !== 2) return null;
    return evaluate(parts[pt[2] === "x" ? 0 : 1], consts);
  }
  if (/[=<>,\\[\]]/.test(s)) return null;
  s = s.replace(/[a-wzA-Z]/g, (c) => (c in consts ? `(${consts[c]})` : "?")).replace(/\{/g, "(").replace(/\}/g, ")");
  if (s.includes("?")) return null;
  let i = 0;
  const peek = () => s[i];
  const atom = (): number => {
    if (peek() === "(") {
      i++;
      const v = expr();
      if (s[i++] !== ")") throw new Error("paren");
      return v;
    }
    const m = s.slice(i).match(/^(?:\d+(?:\.\d+)?|\.\d+)/);
    if (!m) throw new Error(`atom at ${i} in ${s}`);
    i += m[0].length;
    return Number(m[0]);
  };
  const power = (): number => {
    const b = atom();
    if (peek() === "^") {
      i++;
      return b ** factor();
    }
    return b;
  };
  const factor = (): number => {
    if (peek() === "-") { i++; return -factor(); }
    if (peek() === "+") { i++; return factor(); }
    return power();
  };
  const term = (): number => {
    let v = factor();
    for (;;) {
      const c = peek();
      if (c === "*") { i++; v *= factor(); }
      else if (c === "/") { i++; v /= factor(); }
      else if (c === "(" || (c !== undefined && /\d/.test(c))) v *= factor(); // implicit: 2(x), )(, )3
      else return v;
    }
  };
  const expr = (): number => {
    let v = term();
    for (;;) {
      if (peek() === "+") { i++; v += term(); }
      else if (peek() === "-") { i++; v -= term(); }
      else return v;
    }
  };
  try {
    const v = expr();
    return i === s.length && Number.isFinite(v) ? v : null;
  } catch {
    return null;
  }
}

// ---------- the frame, in a sandbox with a stand-in Desmos ----------
type Expr = { id: string; type: "expression"; latex: string };

function frame() {
  const origin = "http://frame.test";
  let exprs: Expr[] = [];
  const posted: Record<string, unknown>[] = [];
  const consts = () => {
    const out: Record<string, number> = {};
    for (const e of exprs) {
      const m = e.latex.replace(/\s+/g, "").match(/^([a-wz])=(-?(?:\d+\.?\d*|\.\d+))$/);
      if (m) out[m[1]] = Number(m[2]);
    }
    return out;
  };
  const upsert = (e: { id: string; latex: string }) => {
    exprs = exprs.filter((x) => x.id !== e.id).concat({ id: e.id, type: "expression", latex: e.latex });
  };
  const calc = {
    setBlank: () => { exprs = []; },
    setExpressions: (list: { id: string; latex: string }[]) => list.forEach(upsert),
    setExpression: upsert,
    getExpressions: () => exprs.slice(),
    HelperExpression: ({ latex }: { latex: string }) => ({ get numericValue() { return evaluate(latex, consts()); } }),
    observeEvent: () => {}, setMathBounds: () => {}, destroy: () => {}, getState: () => ({}), setState: () => {},
  };
  const el = () => ({ style: {}, textContent: "", hidden: false, appendChild: () => {} });
  const listeners: Record<string, (e: unknown) => void> = {};
  const parent = { postMessage: (m: Record<string, unknown>) => posted.push(m) };
  const window = {
    location: { origin }, parent,
    addEventListener: (t: string, f: (e: unknown) => void) => { listeners[t] = f; },
    Desmos: { GraphingCalculator: () => calc, ScientificCalculator: () => calc },
  };
  const document = {
    getElementById: () => el(), createElement: () => el(),
    head: { appendChild: (s: { onload?: () => void }) => s.onload?.() },
  };
  const store: Record<string, string> = {};
  const sessionStorage = { getItem: (k: string) => store[k] ?? null, setItem: (k: string, v: string) => { store[k] = v; } };
  vm.runInNewContext(FRAME, { window, document, sessionStorage, setTimeout, clearTimeout });
  const send = (data: Record<string, unknown>) => listeners.message({ origin, source: parent, data: { source: "aptora-desmos", ...data } });
  let n = 0;
  return {
    init: (expressions: { latex: string }[]) => send({ type: "init", apiKey: "testkey", preset: { expressions } }),
    type: (...lines: string[]) => lines.forEach((latex) => upsert({ id: `student-${++n}`, latex })),
    check: (check: unknown) => new Promise<boolean>((done) => {
      const id = ++n;
      send({ type: "check", id, check });
      const wait = () => {
        const m = posted.find((p) => p.type === "checked" && p.id === id);
        if (m) done(Boolean(m.ok));
        else setTimeout(wait, 20);
      };
      wait();
    }),
  };
}

type Step = { kind: string; expressions: { latex: string }[]; steps: string[]; check: Parameters<typeof frameCheck>[0] };
const step = (skill: string): Step => {
  const d = JSON.parse(readFileSync(resolve(DRAFTS, `BOTH-MATH-U00-${skill}.json`), "utf8"));
  return d.steps.find((s: Step) => s.kind === "desmos");
};

async function play(skill: string, typed: string[]) {
  const st = step(skill);
  const f = frame();
  f.init(st.expressions);
  f.type(...typed);
  return f.check(frameCheck(st.check));
}

test("the evaluator reads what the checks build", () => {
  assert.equal(evaluate("\\left(18\\right)-\\left(-2\\left(1\\right)^{2}+4\\left(1\\right)+16\\right)", {}), 0);
  assert.equal(evaluate("\\left(\\left(7,16\\right)\\right).y", {}), 16);
  assert.equal(evaluate("-\\left(-1.7\\right)^{2}", {}), -(1.7 ** 2));
  assert.equal(evaluate("kx", {}), null);
});

test("S04 vertex: graph the curve, read the top dot, type it", async () => {
  assert.ok(step("S04").steps.some((t) => /type that point/.test(t)), "the steps say to type the point");
  assert.equal(await play("S04", ["y=-2x^{2}+4x+16", "\\left(1,18\\right)"]), true);
  assert.equal(await play("S04", ["y=-2x^{2}+4x+16"]), false); // the curve alone isn't an answer
  assert.equal(await play("S04", ["y=-2x^{2}+4x+16", "\\left(0,16\\right)"]), false); // the y-intercept
});

test("S06 slider: k set to -2 is read from its k = number line", async () => {
  assert.equal(await play("S06", ["kx+3y=2", "k=-2"]), true);
  assert.equal(await play("S06", ["kx+3y=2", "k=3"]), false);
  assert.equal(await play("S06", ["kx+3y=2"]), false);
});

test("S11 preset lines: the student types the crossing point", async () => {
  assert.ok(step("S11").steps.some((t) => /type that point/.test(t)), "the steps say to type the point");
  assert.equal(await play("S11", ["\\left(7,16\\right)"]), true);
  assert.equal(await play("S11", []), false); // the preset lines alone are no work
  assert.equal(await play("S11", ["y=4\\left(x-3\\right)", "y=x+9"]), false); // retyping both presets
});

test("S07 inequalities: one typed point, not every answer choice", async () => {
  const want = step("S07").check;
  assert.equal(want.type, "point");
  const [x, y] = (want as { answer: [number, number] }).answer;
  assert.equal(await play("S07", [`\\left(${x},${y}\\right)`]), true);
  assert.equal(await play("S07", ["\\left(2,3\\right)", `\\left(${x},${y}\\right)`, "\\left(0,0\\right)"]), false);
});

test("S08 and S09 expressions: the answer passes, a retyped preset doesn't", async () => {
  for (const skill of ["S08", "S09"]) {
    const st = step(skill);
    const answer = (st.check as { answer: string }).answer;
    assert.equal(await play(skill, [answer]), true, `${skill} answer`);
    assert.equal(await play(skill, [st.expressions[0].latex]), false, `${skill} preset retyped`);
    assert.equal(await play(skill, [` ${st.expressions[0].latex.replace(/\\left|\\right/g, "")} `]), false, `${skill} preset without \\left`);
  }
});

test("expression samples where the answer is undefined are skipped", async () => {
  const f = frame();
  f.init([]);
  f.type("y=\\left(x-1\\right)^{.5}+x");
  // At negative samples the square root is undefined for both; the defined samples still have to agree.
  assert.equal(await f.check({ kind: "expression", latex: "y=\\left(x-1\\right)^{.5}+x" }), true);
});

test("point by two lines: two different lines, not copies, multiples, identities or presets", async () => {
  // S11's answer is (7, 16); its presets are y=4(x-3) and y=x+9.
  assert.equal(await play("S11", ["y=2x+2", "y=-x+23"]), true); // two new lines through (7, 16)
  assert.equal(await play("S11", ["y=2x+2", "y=2x+2"]), false); // the same line twice
  assert.equal(await play("S11", ["y=2x+2", "2y=4x+4"]), false); // a multiple of it
  assert.equal(await play("S11", ["y=2x+2", "x=x"]), false); // an identity is true everywhere
  assert.equal(await play("S11", ["2y=8\\left(x-3\\right)", "3y=3x+27"]), false); // both presets, scaled
  assert.equal(await play("S11", ["y=2x+2", "2y=2x+18"]), false); // one new line and a preset multiple
});

test("expression checks: every line of the answer's shape must be the answer", async () => {
  const s9 = step("S09");
  const choices = ["y=-x^{2}-3x-4", "y=-x^{2}+9x-4", "y=3x^{2}-3x-4", "y=-x^{2}+9x+4"];
  assert.equal(await play("S09", choices), false); // all four choices typed, as the steps start
  assert.equal(await play("S09", [(s9.check as { answer: string }).answer]), true); // the other three deleted
  assert.equal(await play("S09", ["y=-x^2+9x-4", "y = - x^{2} + 9 x - 4"]), true); // the answer twice is fine
});

test("a preset retyped in another spelling isn't the student's work", async () => {
  assert.equal(await play("S08", ["x^2+y^2+6x-8y=0"]), false);
  assert.equal(await play("S08", ["x^{2} + y^{2} + 6x - 8y = 0"]), false);
  assert.equal(await play("S09", ["y=(x+4)(x-1)-2x(x-3)"]), false);
  assert.equal(await play("S08", ["\\left(x+3\\right)^2+\\left(y-4\\right)^2=25"]), true);
});
