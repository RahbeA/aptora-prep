import { ArrowRightLeft, BookA, FlaskConical, RefreshCw, RotateCcw, Sigma, SpellCheck, type LucideIcon } from "lucide-react";
import { useSearchParams } from "react-router";
import { useCallback, useEffect, useRef, useState } from "react";
import { Ace } from "../../components/Ace";
import { AppShell } from "../../components/app/AppShell";
import { SectionTabs } from "../../components/app/SectionTabs";
import { CardSkeleton, ErrorState } from "../../components/ds/feedback";
import { useTitle } from "../../components/learn/bits";
import { useLoad } from "../../lib/courses";
import { loadSummary } from "../../lib/learning";
import { days, progressApi, type Card, type Flashcards } from "../../lib/progress";

const ICONS: Record<string, LucideIcon> = { "book-a": BookA, sigma: Sigma, "spell-check": SpellCheck, "arrow-right-left": ArrowRightLeft, "flask-conical": FlaskConical, "rotate-ccw": RotateCcw };

export default function FlashcardsPage() {
  return (
    <AppShell role="student">
      <div className="flex flex-col gap-[22px]">
        <SectionTabs group="practice" />
        <Body />
      </div>
    </AppShell>
  );
}

function Body() {
  const [params] = useSearchParams();
  const [deck, setDeck] = useState<string | null>(params.get("deck"));
  const { data, error, reload } = useLoad(`cards:${deck ?? "all"}`, () => progressApi.flashcards(deck));
  useTitle("Flashcards");
  if (error) return <ErrorState title="Couldn't load flashcards" onRetry={reload} />;
  if (!data) return <CardSkeleton />;
  return <Review key={`${deck}`} data={data} deck={deck} setDeck={setDeck} reload={reload} />;
}

function Review({ data, deck, setDeck, reload }: { data: Flashcards; deck: string | null; setDeck: (d: string | null) => void; reload: () => void }) {
  const [queue, setQueue] = useState<Card[]>(data.queue);
  const total = data.queue.length;
  const [flipped, setFlipped] = useState(false);
  const [known, setKnown] = useState(0);
  const [learning, setLearning] = useState(0);
  const [done, setDone] = useState(0);
  const last = useRef(Date.now());
  const card = queue[0];
  const deckName = deck ? data.decks.find((d) => d.slug === deck)?.name : null;

  const rate = useCallback((rating: "again" | "good" | "easy") => {
    if (!card || !flipped) return;
    const now = Date.now();
    const elapsed = document.visibilityState === "visible" ? Math.min(300, Math.round((now - last.current) / 1000)) : 0;
    last.current = now;
    void progressApi.rate(card.id, rating, elapsed);
    setFlipped(false);
    if (rating === "again") {
      setLearning((n) => n + 1);
      // Bring it back later in this session, as a review card.
      setQueue((q) => [...q.slice(1), { ...card, is_new: false, next: { good: 1, easy: 4 } }]);
    } else {
      setKnown((n) => n + 1);
      setDone((n) => n + 1);
      setQueue((q) => q.slice(1));
    }
  }, [card, flipped]);

  useEffect(() => {
    if (card) return;
    void loadSummary(true);
  }, [card]);

  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if ((e.target as HTMLElement).closest("input,textarea")) return;
      if (e.key === " " || e.key === "Enter") { e.preventDefault(); setFlipped((f) => !f); }
      if (e.key === "1") rate("again");
      if (e.key === "2") rate("good");
      if (e.key === "3") rate("easy");
    };
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, [rate]);

  const st = data.strength;
  const all = Math.max(1, st.long + st.reviewing + st.learning + st.new);
  return (
    <>
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-[34px] font-extrabold tracking-[-0.025em]">Flashcards</h1>
          <p className="mt-1.5 text-slate">Spaced repetition brings each card back right before you'd forget it.</p>
        </div>
        <span className="text-sm text-slate-600"><strong className="text-navy">{queue.length}</strong> of {total} left today{deckName ? ` · ${deckName}` : ""}</span>
      </div>
      <section className="flex flex-wrap items-stretch gap-5">
        <div className="flex min-w-0 flex-[2_1_460px] flex-col gap-3.5">
          {card ? (
            <>
              <div className="flex justify-between text-[13px] text-slate">
                <span>{deckName ? deckName : `Daily review · ${card.deck_name}`}{card.is_new ? " · new card" : ""}</span>
                <span>Card {Math.min(total, done + 1)} of {total}</span>
              </div>
              <button type="button" onClick={() => setFlipped((f) => !f)} aria-label={flipped ? "Show the prompt" : "Reveal the answer"}
                className={`flex min-h-[300px] cursor-pointer flex-col items-center justify-center gap-3.5 rounded-[20px] border p-8 text-center shadow-[0_24px_40px_-28px_rgba(16,28,56,0.45)] transition-colors ${flipped ? "border-navy bg-navy text-white" : "border-line bg-white text-navy"}`}>
                <span className={`text-[11px] font-bold tracking-[0.08em] ${flipped ? "text-[#93c5fd]" : "text-slate-400"}`}>{flipped ? "ANSWER" : "PROMPT"}</span>
                <span className={`max-w-[520px] whitespace-pre-line font-display font-bold leading-[1.2] ${card.front.length > 90 && !flipped ? "text-xl" : "text-[clamp(26px,3.4vw,38px)]"}`} aria-live="polite">
                  {flipped ? card.back : card.front}
                </span>
                {flipped && card.example && <span className="max-w-[480px] text-[15px] italic leading-relaxed text-slate-300">{card.example}</span>}
                <span className={`flex items-center gap-1.5 text-xs ${flipped ? "text-[#93c5fd]" : "text-slate-400"}`}>
                  <RefreshCw className="size-[13px]" aria-hidden="true" />{flipped ? "Rate how well you knew it" : "Tap or press Space to reveal"}
                </span>
              </button>
              <div className={`grid grid-cols-3 gap-2.5 transition-opacity ${flipped ? "" : "opacity-45"}`}>
                {([["again", "Still learning", "Again today", "border-red-200 text-red-700"], ["good", "Got it", `In ${days(card.next.good)}`, "border-blue-200 text-blue-700"], ["easy", "Know it", `In ${days(card.next.easy)}`, "border-green-200 text-green-700"]] as const).map(([r, l, sub, tone], i) => (
                  <button key={r} type="button" onClick={() => rate(r)} disabled={!flipped} aria-keyshortcuts={String(i + 1)}
                    className={`flex min-h-14 cursor-pointer flex-col items-center justify-center gap-0.5 rounded-[14px] border-[1.5px] bg-white disabled:cursor-default ${tone}`}>
                    <span className="font-bold">{l}</span><span className="text-xs text-slate">{sub}</span>
                  </button>
                ))}
              </div>
            </>
          ) : (
            <div className="flex min-h-[300px] flex-col items-center justify-center gap-3 rounded-[20px] border border-line bg-white p-8 text-center">
              <Ace skin="student" mood="proud" intro="celebrate" className="size-[90px] shrink-0" />
              <h2 className="text-[26px] font-extrabold">{total ? "Today's review is done" : "Nothing due right now"}</h2>
              <p className="text-slate">{total ? `${known} known · ${learning} still learning. More cards come due tomorrow.` : "Pick a deck below to see when its cards come back."}</p>
              {deck && <button type="button" onClick={() => setDeck(null)} className="btn btn-secondary btn-sm">Review all decks</button>}
              {!deck && total > 0 && <button type="button" onClick={reload} className="btn btn-secondary btn-sm">Check for more</button>}
            </div>
          )}
        </div>
        <aside className="flex min-w-0 flex-[1_1_260px] flex-col gap-3.5 rounded-[18px] border border-line bg-white p-[18px]">
          <h2 className="text-[17px] font-extrabold">This session</h2>
          <div className="flex gap-2.5">
            <div className="flex-1 rounded-xl bg-green-50 p-3"><p className="text-xs font-semibold text-green-700">Known</p><p className="mt-0.5 font-display text-[26px] font-extrabold">{known}</p></div>
            <div className="flex-1 rounded-xl bg-red-50 p-3"><p className="text-xs font-semibold text-red-700">Still learning</p><p className="mt-0.5 font-display text-[26px] font-extrabold">{learning}</p></div>
          </div>
          <div className="flex flex-col gap-2">
            <span className="text-[13px] font-bold">Card strength across all decks</span>
            <div className="flex h-2.5 overflow-hidden rounded-md" role="img" aria-label={`Long-term ${st.long}, reviewing ${st.reviewing}, learning ${st.learning}, new ${st.new}`}>
              <span className="bg-navy" style={{ width: `${(100 * st.long) / all}%` }} /><span className="bg-blue" style={{ width: `${(100 * st.reviewing) / all}%` }} />
              <span className="bg-[#93c5fd]" style={{ width: `${(100 * st.learning) / all}%` }} /><span className="bg-line" style={{ width: `${(100 * st.new) / all}%` }} />
            </div>
            <div className="grid grid-cols-2 gap-1 text-xs text-slate">
              <span>■ Long-term {st.long}</span><span className="text-blue-ink">■ Reviewing {st.reviewing}</span><span className="text-blue-400">■ Learning {st.learning}</span><span>■ New {st.new}</span>
            </div>
          </div>
          <p className="rounded-xl bg-canvas p-3 text-[13px] leading-normal text-slate-600">
            {data.mistake_cards ? `Missed questions turn into cards automatically. ${data.mistake_cards} card${data.mistake_cards === 1 ? " is" : "s are"} from your mistakes.` : "Missed questions turn into cards automatically, in the \"From your mistakes\" deck."}
            {" "}Up to 10 new cards a day.
          </p>
        </aside>
      </section>
      <section className="flex flex-col gap-3" aria-labelledby="decks-title">
        <div className="flex items-center justify-between">
          <h2 id="decks-title" className="text-xl font-extrabold">Decks</h2>
          {deck && <button type="button" onClick={() => setDeck(null)} className="cursor-pointer text-[13px] font-semibold text-blue-deep">All decks</button>}
        </div>
        <div className="grid grid-cols-[repeat(auto-fill,minmax(230px,1fr))] gap-3">
          {data.decks.map((d) => {
            const Icon = ICONS[d.icon] ?? BookA;
            const on = deck === d.slug;
            return (
              <button key={d.slug} type="button" onClick={() => setDeck(on ? null : d.slug)} aria-pressed={on}
                className={`flex cursor-pointer flex-col gap-2.5 rounded-2xl border bg-white p-4 text-left text-navy hover:border-[#93c5fd] ${on ? "border-2 border-blue-deep" : "border-line"}`}>
                <span className="flex items-center justify-between">
                  <span className="grid size-[38px] place-items-center rounded-[11px] bg-sky text-blue-deep"><Icon className="size-[19px]" aria-hidden="true" /></span>
                  {d.due > 0 ? <span className="rounded-full bg-sky px-[9px] py-[3px] text-xs font-bold text-blue-deep">{d.due} due</span>
                    : d.new > 0 ? <span className="rounded-full bg-slate-100 px-[9px] py-[3px] text-xs font-semibold text-slate-600">{d.new} new</span> : null}
                </span>
                <span className="font-display text-base font-bold">{d.name}</span>
                <span className="text-xs text-slate">{d.total} cards · {d.meta}</span>
                <span className="h-1.5 overflow-hidden rounded bg-slate-100" title={`${d.pct}% of cards in long-term review`}><span className="block h-full bg-navy" style={{ width: `${d.pct}%` }} /></span>
              </button>
            );
          })}
        </div>
      </section>
    </>
  );
}
