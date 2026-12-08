import { ArrowLeft, ArrowRight, CircleCheck, PencilLine, Puzzle, Trash2, TriangleAlert } from "lucide-react";
import { useRef, useState, type PointerEvent } from "react";
import { goalsOf, SimFrame, str } from "./frame";
import { read, sentenceTest, swap, TOKENS, usedUp, words, WORDS, type Token, type Words } from "./sentence.math";
import type { EngineProps } from "./types";

const NAME: Partial<Record<Token, string>> = { ",": "comma", ";": "semicolon", ".": "period" };

function wordsOf(c: Record<string, unknown>): Words {
  const cl = Array.isArray(c.clauses) && c.clauses.length === 2 && c.clauses.every((x) => typeof x === "string" && x.trim()) ? (c.clauses as [string, string]) : WORDS.clauses;
  return { clauses: cl, joiner: str(c.joiner, WORDS.joiner), conjunction: str(c.conjunction, WORDS.conjunction) };
}
function startOf(c: Record<string, unknown>): Token[] {
  const t = ((c.start ?? {}) as Record<string, unknown>).tiles;
  return Array.isArray(t) ? t.filter((x): x is Token => TOKENS.includes(x as Token)) : [];
}

/** Build a sentence from clause, joiner and punctuation tiles; it says what you've built as you go. */
export default function SentenceSim({ config, title, prompt }: EngineProps) {
  const goals = goalsOf(config.goals);
  const W = wordsOf(config);
  const [line, setLine] = useState<Token[]>(() => startOf(config));
  const [pick, setPick] = useState<number | null>(null);
  const [drag, setDrag] = useState<{ x: Token; dx: number; dy: number } | null>(null);
  const g = useRef<{ x: Token; sx: number; sy: number; live: boolean } | null>(null);
  const skip = useRef(false);
  const r = read(line, W);
  const shown = words(line, W);
  const add = (x: Token) => { setLine((l) => [...l, x]); setPick(null); setDrag(null); };
  const tone = r.verdict === "complete" ? "good" : r.verdict === "empty" || r.verdict === "building" ? "neutral" : "bad";
  const V = { good: ["bg-green-50 border-green-200 text-green-700", CircleCheck], bad: ["bg-red-50 border-red-200 text-red-700", r.verdict === "fragment" ? Puzzle : TriangleAlert], neutral: ["bg-slate-50 border-line text-slate-700", PencilLine] }[tone] as [string, typeof CircleCheck];
  const Icon = V[1];

  const tileHandlers = (x: Token, off: boolean) => ({
    onClick: () => { if (!skip.current && !off) add(x); skip.current = false; },
    onPointerDown: (e: PointerEvent<HTMLButtonElement>) => {
      if (off || (e.pointerType === "mouse" && e.button !== 0)) return;
      g.current = { x, sx: e.clientX, sy: e.clientY, live: false };
      try { e.currentTarget.setPointerCapture(e.pointerId); } catch { /* fine without */ }
    },
    onPointerMove: (e: PointerEvent<HTMLButtonElement>) => {
      const d = g.current;
      if (!d || d.x !== x) return;
      const dx = e.clientX - d.sx, dy = e.clientY - d.sy;
      if (d.live || Math.hypot(dx, dy) > 6) { d.live = true; setDrag({ x, dx, dy }); }
    },
    onPointerUp: (e: PointerEvent<HTMLButtonElement>) => {
      const d = g.current;
      g.current = null;
      if (!d?.live) return;
      skip.current = true;
      setTimeout(() => { skip.current = false; }, 60);
      if (document.elementsFromPoint(e.clientX, e.clientY).some((z) => z.hasAttribute("data-drop"))) add(x);
      else setDrag(null);
    },
  });
  const tray: [string, Token[]][] = [["CLAUSES", ["A", "B"]], ["JOINING WORDS", ["S", "c"]], ["PUNCTUATION", [",", ";", "."]]];
  const text = (x: Token) => (x === "A" ? W.clauses[0] : x === "B" ? W.clauses[1] : x === "S" ? W.joiner : x === "c" ? W.conjunction : x);

  return (
    <SimFrame title={title} prompt={prompt} goals={goals} test={(w) => sentenceTest(w, line)} onReset={() => { setLine(startOf(config)); setPick(null); }}
      win={str(config.win, `Dependent part, comma, complete sentence. The SAT tests this pattern often.`)}
      visual={<>
        <p className="text-xs font-bold tracking-[0.06em] text-slate-500">YOUR SENTENCE</p>
        <div data-drop="1" className={`flex min-h-[150px] flex-wrap content-start gap-2 rounded-2xl border-2 bg-white p-4 ${drag ? "border-dashed border-blue-600" : line.length ? "border-solid border-slate-300" : "border-dashed border-slate-300"}`}>
          {line.map((x, i) => (
            <button key={i} type="button" onClick={() => setPick(pick === i ? null : i)} aria-pressed={pick === i}
              aria-label={`${NAME[x] ?? shown[i]}${pick === i ? ", selected" : ""}`}
              className={`min-h-[52px] min-w-12 cursor-pointer rounded-xl border-2 px-3.5 py-1.5 font-serif text-[clamp(19px,2vw,22px)] text-navy ${pick === i ? "border-blue-600 bg-[#dbeafe]" : /[,;.]/.test(x) ? "border-slate-400 bg-[#f0f6ff]" : "border-[#dbeafe] bg-[#f0f6ff]"}`}>
              {shown[i]}
            </button>
          ))}
          {!line.length && <p className="m-auto self-center text-sm text-slate-600">Tiles you add show up here.</p>}
        </div>
        {pick !== null && pick < line.length && (
          <div className="flex flex-wrap gap-2">
            <button type="button" className="btn btn-secondary min-h-11 px-3.5 text-sm" disabled={pick === 0} onClick={() => { setLine(swap(line, pick, -1)); setPick(pick - 1); }}><ArrowLeft className="size-4" aria-hidden="true" />Move left</button>
            <button type="button" className="btn btn-secondary min-h-11 px-3.5 text-sm" disabled={pick === line.length - 1} onClick={() => { setLine(swap(line, pick, 1)); setPick(pick + 1); }}>Move right<ArrowRight className="size-4" aria-hidden="true" /></button>
            <button type="button" className="btn btn-secondary min-h-11 px-3.5 text-sm" onClick={() => { setLine(line.filter((_, j) => j !== pick)); setPick(null); }}><Trash2 className="size-4" aria-hidden="true" />Remove</button>
          </div>
        )}
        <div aria-live="polite" className={`flex items-start gap-3 rounded-[14px] border px-4 py-3 ${V[0]}`}>
          <Icon className="mt-0.5 size-[22px] shrink-0" aria-hidden="true" />
          <div><p className="font-bold">{r.head}</p><p className="text-[15px] text-slate-700">{r.text}</p></div>
        </div>
      </>}
      side={
        <div className="flex flex-col gap-4">
          {tray.map(([h, ts]) => (
            <div key={h} className="flex flex-col gap-2">
              <p className="text-xs font-bold tracking-[0.06em] text-slate-500">{h}</p>
              <div className="flex flex-wrap gap-2">
                {ts.map((x) => {
                  const off = usedUp(line, x);
                  const d = drag?.x === x ? drag : null;
                  return (
                    <button key={x} type="button" disabled={off} {...tileHandlers(x, off)} aria-label={`Add ${NAME[x] ?? text(x)}`}
                      style={d ? { transform: `translate(${d.dx}px, ${d.dy}px)` } : undefined}
                      className={`relative min-h-12 min-w-[52px] cursor-grab touch-none select-none rounded-xl border-[1.5px] border-slate-300 bg-white px-3.5 py-1.5 text-left font-serif text-lg text-navy disabled:cursor-default disabled:opacity-35 ${d ? "z-10 shadow-lg" : ""}`}>
                      {text(x)}
                    </button>
                  );
                })}
              </div>
            </div>
          ))}
          <p className="text-[13px] text-slate-500">Tap a tile to add it, or drag it into your sentence. Tap a placed tile to move or remove it.</p>
        </div>
      }
    />
  );
}
