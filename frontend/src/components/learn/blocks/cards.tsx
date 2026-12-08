import { Layers, RefreshCw } from "lucide-react";
import { useRef, useState } from "react";
import { Link } from "react-router";
import { useLoad, type CardsStep } from "../../../lib/courses";
import { days, progressApi, type Card } from "../../../lib/progress";
import { CardSkeleton, ErrorState } from "../../ds/feedback";
import { field, inputCls } from "../../ops/ui";
import type { BlockDef } from "./types";
import { s } from "./util";

/** A short run through one deck inside a lesson. Ratings go through progressApi.rate, so they feed the
 *  same schedule as the Flashcards page. Shows only what's due or new today, like that page. */
function Deck({ step }: { step: CardsStep }) {
  const { data, error, reload } = useLoad(`deck:${step.deck}`, () => progressApi.flashcards(step.deck));
  if (error) return <ErrorState title="Couldn't load these cards" onRetry={reload} />;
  if (!data) return <CardSkeleton />;
  return <Run key={step.deck} cards={data.queue} step={step} />;
}

function Run({ cards, step }: { cards: Card[]; step: CardsStep }) {
  const [queue, setQueue] = useState(cards);
  const [flipped, setFlipped] = useState(false);
  const [done, setDone] = useState(0);
  const [again, setAgain] = useState(0);
  const last = useRef(Date.now());
  const total = cards.length;
  const card = queue[0];
  const rate = (rating: "again" | "good" | "easy") => {
    if (!card || !flipped) return;
    const now = Date.now();
    const elapsed = document.visibilityState === "visible" ? Math.min(300, Math.round((now - last.current) / 1000)) : 0;
    last.current = now;
    void progressApi.rate(card.id, rating, elapsed);
    setFlipped(false);
    if (rating === "again") {
      setAgain((n) => n + 1);
      setQueue((q) => [...q.slice(1), { ...card, is_new: false, next: { good: 1, easy: 4 } }]);
    } else {
      setDone((n) => n + 1);
      setQueue((q) => q.slice(1));
    }
  };
  const head = (
    <div className="flex flex-wrap items-center justify-between gap-2">
      <h1 className="flex items-center gap-2 font-display text-xl font-bold"><Layers className="size-5 text-blue-deep" aria-hidden="true" />{step.title || step.label || step.deck_name}</h1>
      {total > 0 && (
        <span className="flex items-center gap-2 text-[14px] text-slate-600">
          {card ? `Card ${Math.min(total, done + 1)} of ${total}` : `${total} of ${total} done`}
          <span aria-hidden="true" className="flex gap-1">{cards.map((_, i) => <span key={i} className={`h-1.5 w-4 rounded-full ${i < done ? "bg-navy" : i === done && card ? "bg-blue-deep" : "bg-slate-200"}`} />)}</span>
        </span>
      )}
    </div>
  );
  if (!total || !card) {
    return (
      <div className="flex flex-col gap-4 rounded-2xl border border-line bg-white p-5">
        {head}
        <div className="flex flex-col items-center gap-2 py-6 text-center" aria-live="polite">
          <h2 className="font-display text-2xl font-extrabold">{total ? "Deck done" : "Nothing due in this deck today"}</h2>
          <p className="max-w-[420px] text-[15px] text-slate-600">
            {total
              ? again ? `${again === 1 ? "One card" : `${again} cards`} came back during this run. Every card is now scheduled for a later day.` : "Every card is scheduled for a later day."
              : "These cards come back on their own schedule. You can see them all on the Flashcards page."}
          </p>
          {!total && <Link to={`/app/flashcards?deck=${step.deck}`} className="mt-1 text-[15px] font-semibold text-blue-deep underline underline-offset-2">Open {step.deck_name || "the deck"}</Link>}
        </div>
      </div>
    );
  }
  return (
    <div className="flex flex-col gap-4 rounded-2xl border border-line bg-white p-4 sm:p-5">
      {head}
      <div className="flex flex-col gap-3 min-[800px]:flex-row min-[800px]:items-center">
        <button type="button" onClick={() => setFlipped((f) => !f)} aria-label={flipped ? "Show the question side" : "Flip to see the answer"}
          className={`flex min-h-[200px] min-w-0 flex-1 cursor-pointer flex-col items-center justify-center gap-2.5 rounded-2xl border p-6 text-center focus-visible:outline-[3px] focus-visible:outline-offset-2 focus-visible:outline-blue-deep ${flipped ? "border-navy bg-navy text-white" : "border-line bg-white text-navy"}`}>
          <span className={`text-[12px] font-bold ${flipped ? "text-[#93c5fd]" : "text-slate-500"}`}>{flipped ? "Answer" : "Question"}</span>
          <span aria-live="polite" className="max-w-[520px] whitespace-pre-line font-display text-[clamp(20px,2.4vw,26px)] font-bold leading-tight">{flipped ? card.back : card.front}</span>
          {flipped && card.example && <span className="text-[15px] text-slate-300">{card.example}</span>}
        </button>
        {!flipped ? (
          <button type="button" onClick={() => setFlipped(true)}
            className="flex min-h-12 cursor-pointer items-center justify-center gap-2 rounded-xl bg-blue-deep px-6 text-[15px] font-bold text-white focus-visible:outline-[3px] focus-visible:outline-offset-2 focus-visible:outline-blue-deep min-[800px]:w-[200px]">
            <RefreshCw className="size-4" aria-hidden="true" />Flip card
          </button>
        ) : (
          <div className="grid grid-cols-3 gap-2 min-[800px]:w-[200px] min-[800px]:grid-cols-1">
            {([["again", "Again", "Later today", "border-red-200 text-red-700"], ["good", "Good", `In ${days(card.next.good)}`, "border-blue-200 text-blue-700"], ["easy", "Easy", `In ${days(card.next.easy)}`, "border-green-200 text-green-700"]] as const).map(([r, l, sub, tone]) => (
              <button key={r} type="button" onClick={() => rate(r)}
                className={`flex min-h-12 cursor-pointer flex-col items-center justify-center rounded-xl border-[1.5px] bg-white px-2 focus-visible:outline-[3px] focus-visible:outline-blue-deep ${tone}`}>
                <span className="font-bold">{l}</span><span className="text-[12px] text-slate-600">{sub}</span>
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export const cards: BlockDef<CardsStep> = {
  kind: "cards",
  name: "Flashcards",
  titled: false,
  gates: false,
  template: { kind: "cards", label: "Quick cards", deck: "" },
  Player: ({ step }) => <Deck step={step} />,
  Editor: ({ st, upd }) => (
    <label className={field}>Deck slug (an existing flashcard deck)<input value={s(st.deck)} onChange={(e) => upd({ deck: e.target.value.trim() })} className={`${inputCls} font-mono`} /></label>
  ),
  Preview: ({ st }) => <p className="text-[14px]">Flashcards from the <strong>{s(st.deck) || "?"}</strong> deck. Ratings feed the normal review schedule.</p>,
};
