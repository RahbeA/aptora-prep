import { Captions, CheckCircle2, Clock, Play } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { courses, type Lesson, type VideoStep } from "../../../lib/courses";
import { Ace } from "../../Ace";
import { field, inputCls } from "../../ops/ui";
import { MiniCheck } from "../questions/MiniCheck";
import { JsonEditor } from "./JsonEditor";
import type { BlockDef, Data } from "./types";
import { arr, s } from "./util";
import { soonLine } from "./video.soon";

export const clock = (t: number) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, "0")}`;

/** The provider's player, captions on. Nothing loads from the provider until the student presses play. */
export function embedUrl(p: VideoStep["provider"], id: string, start: number, origin: string) {
  const t = Math.max(0, Math.floor(start));
  const v = encodeURIComponent(id);
  if (p === "youtube") return `https://www.youtube-nocookie.com/embed/${v}?autoplay=1&cc_load_policy=1&rel=0&playsinline=1&enablejsapi=1&start=${t}&origin=${encodeURIComponent(origin)}`;
  if (p === "cloudflare") return `https://iframe.videodelivery.net/${v}?autoplay=true&defaultTextTrack=en&startTime=${t}s`;
  return `https://player.mux.com/${v}?autoplay=true&start-time=${t}&default-showing-captions=true`;
}

/** Which chapter a time falls in (the last one that started at or before it). */
export function chapterAt(chapters: { t: number }[], time: number) {
  let at = -1;
  chapters.forEach((c, i) => { if (c.t <= time) at = i; });
  return at;
}

function Player({ step: v, index, lesson }: { step: VideoStep; index: number; lesson: Lesson }) {
  const [start, setStart] = useState<number | null>(null); // null until play is pressed
  const [now, setNow] = useState(0);
  const [watched, setWatched] = useState(v.watched);
  const frame = useRef<HTMLIFrameElement>(null);
  const chapters = v.chapters ?? [];
  const soon = !v.video_id;

  const markWatched = () => {
    if (watched) return;
    setWatched(true);
    void courses.progress(lesson.slug, { watched: index }).catch(() => setWatched(false));
  };

  // YouTube reports time and state by postMessage once asked to; that's how chapters follow along and
  // the end is noticed. Other providers: the student marks it watched.
  useEffect(() => {
    if (start === null || v.provider !== "youtube") return;
    const onMsg = (e: MessageEvent) => {
      if (!/^https:\/\/www\.youtube(-nocookie)?\.com$/.test(e.origin) || typeof e.data !== "string") return;
      try {
        const m = JSON.parse(e.data) as { event?: string; info?: { currentTime?: number; duration?: number; playerState?: number } };
        if (m.event !== "infoDelivery" || !m.info) return;
        if (typeof m.info.currentTime === "number") setNow(m.info.currentTime);
        const d = m.info.duration ?? 0;
        if (m.info.playerState === 0 || (d > 0 && (m.info.currentTime ?? 0) / d >= 0.9)) markWatched();
      } catch { /* not ours */ }
    };
    window.addEventListener("message", onMsg);
    return () => window.removeEventListener("message", onMsg);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [start, v.provider]);

  const listen = () => frame.current?.contentWindow?.postMessage(JSON.stringify({ event: "listening", id: index }), "*");
  const seek = (t: number) => {
    setNow(t);
    if (start === null) return setStart(t);
    if (v.provider === "youtube" && frame.current?.contentWindow) {
      frame.current.contentWindow.postMessage(JSON.stringify({ event: "command", func: "seekTo", args: [t, true] }), "*");
    } else setStart(t); // reloads the player at that time
  };
  const current = start === null ? -1 : chapterAt(chapters, now);

  const practice = v.questions.length > 0 && (
        <section className="flex flex-col gap-3">
          <h2 className="flex flex-wrap items-baseline gap-x-2 font-display text-xl font-bold">
            {soon ? "Practice" : "Practice after the video"}
            <span className="flex items-center gap-1 font-sans text-[14px] font-normal text-slate-500"><Clock className="size-3.5" aria-hidden="true" />{v.questions.length} question{v.questions.length === 1 ? "" : "s"}, about {v.questions.length} min</span>
          </h2>
          <div className="grid gap-3 min-[900px]:grid-cols-2">
            {v.questions.map((q, j) => (
              <MiniCheck key={q.id} q={q} kicker={`Question ${j + 1} of ${v.questions.length}`}
                grade={(r) => courses.check(lesson.slug, index, r, null, j)} />
            ))}
          </div>
        </section>
      );

  if (soon) {
    // No video yet: a small note, no minutes and no player-sized box, so it reads as one tap past.
    const line = soonLine(v, lesson.steps.some((x, j) => j !== index && x.kind !== "video" && x.kind !== "mastery"));
    return (
      <>
        <div className="flex flex-col gap-3 rounded-2xl border border-line bg-white p-4">
          <div className="flex items-center gap-3">
            <Ace skin="student" mood="idle" track={false} interactive={false} className="size-10 shrink-0" />
            <div className="min-w-0">
              <span className="text-sm font-semibold text-slate-500">Video</span>
              <h2 className="font-display text-base font-bold leading-tight">{v.title}</h2>
            </div>
          </div>
          <p className="text-[15px] text-slate-600">{line}</p>
          {v.steps?.length ? (
            <ol className="flex list-decimal flex-col gap-2 pl-5 text-[15px] leading-relaxed text-slate-700">
              {v.steps.map((t, i) => <li key={i}>{t}</li>)}
            </ol>
          ) : null}
        </div>
        {practice}
      </>
    );
  }

  return (
    <>
      <div className="grid overflow-hidden rounded-2xl border border-line bg-white min-[900px]:grid-cols-[minmax(0,1fr)_280px]">
        <div className="relative aspect-video min-w-0 bg-navy">
          {start === null ? (
            <button type="button" onClick={() => setStart(0)} aria-label={`Play video: ${v.title}`}
              className="group flex h-full w-full cursor-pointer items-center justify-center gap-6 bg-[radial-gradient(circle_at_30%_30%,#1e3a8a_0,transparent_60%)] focus-visible:outline-[3px] focus-visible:-outline-offset-4 focus-visible:outline-white">
              <span className="grid size-16 place-items-center rounded-full bg-blue-deep text-white shadow-lg group-hover:scale-105 motion-reduce:transform-none">
                <Play className="size-7 translate-x-0.5 fill-current" aria-hidden="true" />
              </span>
              <Ace skin="student" mood="idle" track={false} interactive={false} className="hidden size-24 sm:block" />
            </button>
          ) : (
            <iframe ref={frame} key={start} src={embedUrl(v.provider, v.video_id, start, window.location.origin)} title={v.title}
              onLoad={listen} allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowFullScreen
              className="absolute inset-0 h-full w-full border-0" />
          )}
        </div>
        <div className="flex min-w-0 flex-col gap-3 p-4 sm:p-5">
          <span className="text-[12px] font-bold uppercase tracking-[0.06em] text-blue-deep">Video · {v.minutes} min</span>
          <h2 className="font-display text-xl font-bold leading-tight">{v.title}</h2>
          {chapters.length > 0 && (
            <ul className="flex flex-col" aria-label="Chapters">
              {chapters.map((c, i) => {
                const on = i === current;
                return (
                  <li key={i}>
                    <button type="button" onClick={() => seek(c.t)} aria-current={on ? "true" : undefined}
                      className={`flex min-h-11 w-full cursor-pointer items-center gap-2.5 rounded-lg px-2 text-left text-[15px] focus-visible:outline-[3px] focus-visible:outline-blue-deep ${on ? "bg-sky font-semibold text-blue-deep" : "text-slate-700 hover:bg-canvas"}`}>
                      <span aria-hidden="true" className={`size-3.5 shrink-0 rounded-full border-2 ${on ? "border-blue-deep bg-blue-deep" : "border-slate-400"}`} />
                      <span className="min-w-0 flex-1">{c.label}</span>
                      <span className="text-[13px] tabular-nums text-slate-500">{clock(c.t)}</span>
                    </button>
                  </li>
                );
              })}
            </ul>
          )}
          <p className="flex items-center gap-1.5 text-[13px] text-slate-500"><Captions className="size-4" aria-hidden="true" />Captions start on.</p>
          {watched ? (
            <p className="flex items-center gap-1.5 text-[15px] font-semibold text-green-700"><CheckCircle2 className="size-[18px]" aria-hidden="true" />Watched. Try the practice below.</p>
          ) : start !== null ? (
            <button type="button" onClick={markWatched}
              className="min-h-11 cursor-pointer self-start rounded-xl border border-slate-300 bg-white px-4 text-[15px] font-semibold text-navy focus-visible:outline-[3px] focus-visible:outline-blue-deep">
              I've watched it
            </button>
          ) : null}
        </div>
      </div>
      {practice}
    </>
  );
}

export const video: BlockDef<VideoStep> = {
  kind: "video",
  name: "Video",
  titled: true,
  gates: false,
  template: { kind: "video", label: "Video", title: "", provider: "youtube", video_id: "", minutes: 4, chapters: [], practice: [] },
  Player: ({ step, index, lesson }) => <Player step={step} index={index} lesson={lesson} />,
  Editor: ({ st, upd, lists }) => (
    <>
      <div className="grid grid-cols-[140px_1fr_100px] gap-2 max-[600px]:grid-cols-1">
        <label className={field}>Provider<select value={s(st.provider)} onChange={(e) => upd({ provider: e.target.value })} className={inputCls}>
          <option value="youtube">YouTube</option><option value="cloudflare">Cloudflare</option><option value="mux">Mux</option></select></label>
        <label className={field}>Video id (empty shows "coming soon")<input value={s(st.video_id)} onChange={(e) => upd({ video_id: e.target.value.trim() })} className={`${inputCls} font-mono`} /></label>
        <label className={field}>Minutes<input type="number" min={1} max={60} value={s(st.minutes)} onChange={(e) => upd({ minutes: Number(e.target.value) })} className={inputCls} /></label>
      </div>
      <JsonEditor st={st} upd={upd} lists={lists} keys={["chapters", "steps", "practice", "captions_url"]}
        label='Chapters [{"t": seconds, "label"}], steps shown while coming soon, practice question slugs' />
    </>
  ),
  Preview: ({ st }) => (
    <div className="flex flex-col gap-1.5 text-[14px]">
      <p className="font-semibold">{s(st.video_id) ? `${s(st.provider)} · ${s(st.video_id)}` : "Video coming soon"} · {s(st.minutes)} min</p>
      {arr<Data>(st.chapters).map((c, i) => <p key={i} className="text-slate-600">{clock(Number(c.t) || 0)} {s(c.label)}</p>)}
      {arr<string>(st.practice).length > 0 && <p className="text-slate-600">Practice: {arr<string>(st.practice).join(", ")}</p>}
    </div>
  ),
};
