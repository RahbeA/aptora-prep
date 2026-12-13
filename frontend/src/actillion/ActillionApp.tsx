import { useCallback, useEffect, useRef, useState, type CSSProperties, type KeyboardEvent } from "react";
import "./actillion.css";
import { AceMascot } from "./AceMascot";
import { api, ApiError, type AnswerResult, type Inviter, type Results, type RoundOpen, type Today } from "./api";
import { anc, easeInOutCubic, hx, km, KM, nb, ROUND_SECONDS, RULES, SEC, shareLabel, TIERS, tk, countdown, type TierKey } from "./data";
import { Icon } from "./Icon";
import { BoardsPage, InvitePage, ResultsPage, SharePage } from "./Pages";
import { btnGhost, btnPrimary, card, DISPLAY, hudBox, iconBtn, label, MONO, pill, BODY } from "./styles";
import { World, type Cam } from "./World";

export type Res = { ok: boolean; tier?: TierKey; points: number; shown?: string; share?: number; firstToSay?: boolean; mostCommon?: string };
type Msg = { k: "no" | "fix"; t: string } | null;
export type View = "loading" | "error" | "home" | "count" | "q" | "fly" | "rev" | "res" | "share" | "boards" | "invite";

type State = {
  v: View;
  today: Today | null;
  playId: string | null;
  qi: number;
  round: RoundOpen | null;
  res: Res[];
  ans: string;
  msg: Msg;
  fix: string;
  t: number;
  cd: number;
  cam: Cam | null;
  vel: number;
  land: boolean;
  how: boolean;
  busy: boolean;
  results: Results | null;
  copied: boolean;
  note: string;
  err: string;
};

const INITIAL: State = {
  v: "loading", today: null, playId: null, qi: 0, round: null, res: [], ans: "", msg: null, fix: "", t: ROUND_SECONDS, cd: 3,
  cam: null, vel: 0, land: false, how: false, busy: false, results: null, copied: false, note: "", err: "",
};

const reduced = () => typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const pts = (r: Res | undefined) => (r && r.ok ? r.points : 0);

export default function ActillionApp() {
  const [s, setS] = useState<State>(INITIAL);
  // Opened from a friend's link (/actillion/f/CODE redirects to /actillion/?from=CODE).
  const [inviter, setInviter] = useState<Inviter | null>(null);
  useEffect(() => {
    const code = new URLSearchParams(window.location.search).get("from");
    if (!code || !/^[A-Za-z0-9]{1,16}$/.test(code)) return;
    api.inviter(code).then(setInviter).catch(() => {});
    window.history.replaceState(null, "", window.location.pathname);
  }, []);
  const sr = useRef(s);
  sr.current = s;
  const set = useCallback((p: Partial<State>) => setS((prev) => ({ ...prev, ...p })), []);
  const [ph, setPh] = useState(() => typeof window !== "undefined" && window.innerWidth < 640);
  const vp = useVisibleViewport();
  // Short screens (small phones, or any phone with the keyboard up) get the compact layout.
  const short = !!vp && vp.h < 700;
  const [, setTick] = useState(0);
  const skew = useRef(0);
  const timer = useRef<number | undefined>(undefined);
  const later = useRef<number | undefined>(undefined);
  const raf = useRef(0);
  const ro = useRef<ResizeObserver | null>(null);
  const timingOut = useRef(false);

  const serverNow = () => Date.now() + skew.current;
  const sync = (iso: string) => {
    skew.current = new Date(iso).getTime() - Date.now();
  };

  const root = useCallback((el: HTMLDivElement | null) => {
    ro.current?.disconnect();
    ro.current = null;
    if (el && window.ResizeObserver) {
      ro.current = new ResizeObserver((es) => {
        const w = es[0].contentRect.width;
        if (w) setPh(w < 640);
      });
      ro.current.observe(el);
    }
  }, []);

  const stop = () => {
    window.clearInterval(timer.current);
    window.clearTimeout(later.current);
  };
  const after = (ms: number, f: () => void) => {
    window.clearTimeout(later.current);
    later.current = window.setTimeout(f, ms);
  };

  /** The design's camera tween: rAF, easeInOutCubic, the whole world scrolls past Ace. */
  const tween = (from: Cam, to: { a: number; sp: number; an?: number }, ms: number, done?: () => void) => {
    cancelAnimationFrame(raf.current);
    const end: Cam = { a: to.a, sp: to.sp, an: to.an === undefined ? anc(to.a) : to.an };
    if (reduced()) {
      set({ cam: end, vel: 0 });
      done?.();
      return;
    }
    const t0 = performance.now();
    const step = (now: number) => {
      const t = Math.min(1, (now - t0) / ms), e = easeInOutCubic(t), dt = Math.min(1, (now - t0 + 16) / ms);
      const a = from.a + (to.a - from.a) * e, sp = from.sp + (to.sp - from.sp) * e;
      const an = to.an === undefined ? anc(a) : from.an + (to.an - from.an) * e;
      const vel = Math.min(1, Math.abs(easeInOutCubic(dt) - e) * 60 * Math.max(1, Math.abs(to.a - from.a) / 4 + Math.abs(to.sp - from.sp) / 6));
      set({ cam: { a, sp, an }, vel });
      if (t < 1) raf.current = requestAnimationFrame(step);
      else {
        // Hold the camera at its final position: no reset before the reveal shows.
        set({ cam: end, vel: 0 });
        done?.();
      }
    };
    raf.current = requestAnimationFrame(step);
  };

  const load = useCallback(async () => {
    try {
      const today = await api.today();
      sync(today.serverNow);
      const p = today.player;
      set({ today, v: "home", playId: p?.playId ?? null, res: (p?.tiers || []).map((t) => ({ ok: !!t, tier: t || undefined, points: tk(t)?.p || 0 })) });
      if (p?.finished && p.playId) api.results(p.playId).then((results) => set({ results })).catch(() => {});
    } catch {
      set({ v: "error", err: "We couldn’t load today’s climb. Check your connection and try again." });
    }
  }, [set]);

  useEffect(() => {
    load();
    const id = window.setInterval(() => setTick((n) => n + 1), 1000);
    return () => {
      window.clearInterval(id);
      stop();
      cancelAnimationFrame(raf.current);
      ro.current?.disconnect();
    };
  }, [load]);

  // A new day started while the page was open.
  const resetsAt = s.today ? new Date(s.today.resetsAt).getTime() : 0;
  useEffect(() => {
    if (!resetsAt || !["home", "res"].includes(s.v)) return;
    const wait = resetsAt - serverNow() + 1500;
    if (wait > 2 ** 31 - 1) return;
    const id = window.setTimeout(load, Math.max(1000, wait));
    return () => window.clearTimeout(id);
  }, [resetsAt, s.v, load]);

  const go = (v: View, extra: Partial<State> = {}) => {
    stop();
    cancelAnimationFrame(raf.current);
    set({ v, cam: null, vel: 0, ...extra });
    window.scrollTo(0, 0);
  };

  const fail = (e: unknown) => {
    if (e instanceof ApiError && e.status === 410) {
      set({ note: "A new Actillion just went live." });
      load();
      return;
    }
    set({ busy: false, msg: { k: "no", t: e instanceof ApiError ? e.message : "connection lost. try again" } });
  };

  const tickRound = (round: RoundOpen, qi: number) => {
    window.clearInterval(timer.current);
    const clockStart = new Date(round.clockStartsAt).getTime();
    const end = new Date(round.roundEndsAt).getTime();
    const update = () => {
      const now = serverNow();
      if (now < clockStart) {
        set({ v: "count", cd: Math.max(1, Math.ceil((clockStart - now) / 1000)) });
        return;
      }
      const t = Math.max(0, (end - now) / 1000);
      if (sr.current.v === "count") set({ v: "q", t, cd: 0 });
      else set({ t });
      if (t <= 0) outOfTime(qi);
    };
    update();
    timer.current = window.setInterval(update, 200);
  };

  const start = async (qi: number, res: Res[]) => {
    const lift = sr.current.v === "home";
    stop();
    timingOut.current = false;
    set({ v: "count", qi, cd: 3, ans: "", res, msg: null, fix: "", t: ROUND_SECONDS, busy: false, land: false, round: null, cam: lift ? { a: 0, sp: 4, an: 0.825 } : null });
    if (lift) tween({ a: 0, sp: 4, an: 0.825 }, { a: 0, sp: 13, an: anc(0) }, 1900, () => set({ cam: null }));
    try {
      let playId = sr.current.playId;
      if (!playId) {
        playId = (await api.start()).playId;
        set({ playId });
      }
      const round = await api.open(playId, qi + 1);
      sync(round.serverNow);
      set({ round });
      tickRound(round, qi);
    } catch (e) {
      if (e instanceof ApiError && e.status === 409) {
        load(); // this round was already played (another tab): go back home with fresh state
        return;
      }
      fail(e);
    }
  };

  const launch = () => {
    const p = sr.current.today?.player;
    const resume = p?.playId && !p.finished && p.nextRound ? p.nextRound - 1 : 0;
    start(resume, resume ? sr.current.res.slice(0, resume) : []);
  };

  const lock = (r: Extract<AnswerResult, { result: "ok" }>) => {
    stop();
    const st = sr.current;
    const res = [...st.res.slice(0, st.qi), { ok: true, tier: r.tier, points: r.points, shown: r.shown, share: r.share, firstToSay: r.firstToSay }];
    const before = st.res.slice(0, st.qi).reduce((a, x) => a + pts(x), 0) * KM;
    const gain = r.points * KM;
    const ms = Math.min(2600, 1300 + gain * 90);
    const land = st.qi === 6;
    set({ v: "fly", res, land, busy: false, cam: { a: before, sp: 13, an: anc(before) }, vel: 0 });
    after(380, () => tween({ a: before, sp: 13, an: anc(before) }, { a: before + gain, sp: 13 }, ms, () => after(450, () => set({ v: "rev" }))));
  };

  const lockOut = (r: Extract<AnswerResult, { result: "out" }>) => {
    stop();
    const st = sr.current;
    const res = [...st.res.slice(0, st.qi), { ok: false, points: 0, mostCommon: r.mostCommon }];
    set({ v: "rev", res, land: st.qi === 6, busy: false, cam: null });
  };

  const outOfTime = async (qi: number) => {
    if (timingOut.current) return;
    timingOut.current = true;
    window.clearInterval(timer.current);
    const playId = sr.current.playId!;
    try {
      const r = await api.timeout(playId, qi + 1);
      if (r.result === "ok") lock(r);
      else if (r.result === "out") lockOut(r);
    } catch (e) {
      timingOut.current = false;
      fail(e);
    }
  };

  const submit = async () => {
    const st = sr.current;
    if (st.busy || st.v !== "q" || !st.playId) return;
    const raw = st.ans;
    if (!raw.trim()) {
      set({ msg: { k: "no", t: "type one answer first" } });
      return;
    }
    set({ busy: true });
    try {
      const r = await api.answer(st.playId, st.qi + 1, raw);
      if (sr.current.v !== "q") return;
      if (r.result === "fix") set({ busy: false, fix: r.suggestion, ans: r.suggestion, msg: { k: "fix", t: "“" + raw.trim() + "” → “" + r.suggestion + "”" } });
      else if (r.result === "reject") set({ busy: false, fix: "", msg: { k: "no", t: r.message.replace(/\.$/, "") + ". try again" } });
      else if (r.result === "ok") lock(r);
      else lockOut(r);
    } catch (e) {
      fail(e);
    }
  };

  const showResults = async () => {
    const st = sr.current;
    if (!st.playId) return;
    set({ busy: true });
    try {
      const results = st.results && st.results.number === st.today?.number ? st.results : await api.results(st.playId);
      const today = await api.today();
      go("res", { results, today, busy: false });
    } catch (e) {
      set({ busy: false });
      fail(e);
    }
  };

  const next = () => {
    const st = sr.current;
    if (st.land) showResults();
    else start(st.qi + 1, st.res);
  };

  const copy = async () => {
    const st = sr.current;
    let results = st.results;
    if (!results && st.playId) results = await api.results(st.playId);
    if (!results) return;
    try {
      await navigator.clipboard?.writeText(results.shareText);
    } catch {
      /* the share page still shows the text to copy by hand */
    }
    go("share", { copied: true, results });
  };

  // ------------------------------------------------------------------ derived values (the design's vals())
  const res = s.res;
  const inQ = s.v === "count" || s.v === "q";
  const scoreAt = (n: number) => res.slice(0, n).reduce((a, x) => a + pts(x), 0);
  const score = scoreAt(res.length);
  const before = inQ || s.v === "fly" ? scoreAt(s.qi) : score;
  const alt = s.v === "home" ? 0 : before * KM;
  const cam: Cam = s.cam || (["home", "loading", "error"].includes(s.v) ? { a: 0, sp: 4, an: 0.825 } : { a: alt, sp: 13, an: anc(alt) });
  const isPage = ["res", "share", "boards", "invite"].includes(s.v);
  const worldView = isPage ? "page" : s.v === "loading" || s.v === "error" ? "home" : s.v;
  const today = s.today;
  const player = today?.player;
  const rulerW = ph ? "44px" : "60px";
  const aceL = ph ? "10px" : "6%";
  const nextIn = countdown(resetsAt - serverNow());

  const hud = ["count", "q", "fly", "rev"].includes(s.v);
  const sq = Array.from({ length: 7 }, (_, i) => {
    const x = res[i];
    const done = i < res.length && (!inQ || i < s.qi) && !(s.v === "fly" && i === s.qi);
    if (done) return x.ok ? { bg: tk(x.tier)!.c, b: tk(x.tier)!.c } : { bg: "#3b4a6e", b: "#56658a" };
    if (i === s.qi && s.v !== "home") return { bg: "transparent", b: "#ffffff" };
    return { bg: "rgba(255,255,255,0.12)", b: "rgba(255,255,255,0.18)" };
  });
  const stage = inQ ? `PROMPT ${s.qi + 1} OF 7` : s.v === "fly" || s.v === "rev" ? (s.land ? "RUN COMPLETE" : `PROMPT ${Math.min(7, s.qi + 2)} OF 7`) : "";
  const answeredN = res.filter((_, i) => i < s.qi || s.v === "rev").length;
  const altT = km(s.cam && s.v === "fly" ? cam.a : s.v === "rev" ? score * KM : alt);
  const scoreT = String(s.v === "rev" ? score : s.v === "fly" ? before + Math.max(0, Math.round((cam.a - alt) / KM)) : before);
  const hudS = ph ? "16px" : "22px";

  // Mobile first: game screens are locked to the visible screen, above the keyboard when it's up,
  // so nothing needs scrolling while you play. Results, boards and invites are pages and scroll.
  const frame: CSSProperties = isPage
    ? { minHeight: "100dvh" }
    : { position: "fixed", left: 0, right: 0, top: vp ? vp.top : 0, height: vp ? vp.h : "100dvh", overflowX: "hidden", overflowY: s.v === "home" ? "auto" : "hidden", overscrollBehavior: "none" };

  return (
    <div
      ref={root}
      className="act-root"
      style={{ width: "100%", display: "flex", flexDirection: "column", position: "relative", overflow: "hidden", background: "#101c38", color: "#fff", fontFamily: BODY, fontSize: 16, lineHeight: 1.5, ...frame }}
    >
      <World cam={cam} vel={s.vel} view={worldView} ph={ph} />

      {hud && (
        <div style={{ position: "relative", zIndex: 3, display: "flex", alignItems: "flex-start", gap: 8, padding: ph ? (short ? "8px 10px 0" : "12px 12px 0") : "18px 76px 0 32px" }}>
          <button type="button" onClick={() => { go("home", { how: false }); load(); }} aria-label="Quit today’s run" style={iconBtn}>
            <Icon i="x" size={18} />
          </button>
          <div style={hudBox}>
            <span style={{ ...label, fontSize: 10 }}>ALTITUDE</span>
            <span style={{ fontFamily: MONO, fontSize: hudS, fontWeight: 700, color: "#7cc4ff", lineHeight: 1.1, whiteSpace: "nowrap" }}>{altT}</span>
          </div>
          <div style={{ flex: 1, display: "flex", justifyContent: "center" }}>
            <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 5, padding: "7px 8px 5px", background: "rgba(11,20,48,0.9)" }}>
              <div role="img" aria-label={`${stage || "Today’s run"}, ${answeredN} of 7 answered`} style={{ display: "flex", gap: 3 }}>
                {sq.map((d, i) => (
                  <span key={i} style={{ width: 11, height: 11, borderRadius: 2, background: d.bg, border: `1.5px solid ${d.b}` }} />
                ))}
              </div>
              <span style={{ ...label, fontSize: 10, letterSpacing: "0.1em", whiteSpace: "nowrap", color: "#cfe0ff" }}>{stage}</span>
            </div>
          </div>
          <div style={{ ...hudBox, alignItems: "flex-end" }}>
            <span style={{ ...label, fontSize: 10 }}>SCORE</span>
            <span style={{ fontFamily: MONO, fontSize: hudS, fontWeight: 700, color: "#ffc53d", lineHeight: 1.1 }} aria-live="off">{scoreT}</span>
          </div>
        </div>
      )}

      {(s.v === "loading" || s.v === "error") && (
        <main style={{ position: "relative", zIndex: 2, flex: 1, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 16, padding: 24, textAlign: "center" }}>
          <h1 aria-label="Actillion" style={{ margin: 0, fontFamily: DISPLAY, fontWeight: 900, fontSize: ph ? 52 : 84, lineHeight: 0.95, letterSpacing: "0.02em", color: "#101c38", textShadow: "0 3px 0 rgba(255,255,255,0.75)" }}>
            <span style={{ color: "#1b46a8" }}>ACT</span>ILLION
          </h1>
          <p role="status" style={{ margin: 0, padding: "4px 12px", background: "rgba(255,255,255,0.85)", color: "#101c38", fontWeight: 600 }}>
            {s.v === "loading" ? "Loading today’s climb…" : s.err}
          </p>
          {s.v === "error" && (
            <button type="button" onClick={() => { set({ v: "loading" }); load(); }} style={{ ...btnGhost, minHeight: 52 }}>
              TRY AGAIN
            </button>
          )}
        </main>
      )}

      {s.v === "home" && today && (
        <Home
          s={s} ph={ph} short={short} nextIn={nextIn} launch={launch} copy={copy} toggleHow={() => set({ how: !s.how })}
          goResults={showResults} goBoards={() => go("boards")} goInvite={() => go("invite", { copied: false })}
          inviter={inviter} dismissInviter={() => setInviter(null)}
        />
      )}

      {inQ && s.round && (
        <main style={{ position: "relative", zIndex: 2, flex: 1, display: "flex", flexDirection: "column", padding: ph ? (short ? "10px 46px 0 12px" : "16px 52px 0 16px") : "28px 76px 0 32px" }}>
          <PromptCard round={s.round} qi={s.qi} ph={ph} short={short} rise={s.v === "count"} />
          <div style={{ flex: 1 }} />
          {s.v === "count" && (
            <div style={{ alignSelf: "center", marginBottom: ph ? 64 : 90, padding: "10px 18px", background: "rgba(11,20,48,0.9)", border: "1px solid rgba(90,169,255,0.4)", fontFamily: MONO, fontSize: 12, letterSpacing: "0.06em", color: "#cfe0ff", whiteSpace: "nowrap" }}>
              launching · the clock starts in <span style={{ color: "#7cc4ff", fontWeight: 800 }}>{s.cd}</span>
            </div>
          )}
        </main>
      )}
      {inQ && !s.round && (
        <main style={{ position: "relative", zIndex: 2, flex: 1, display: "flex", alignItems: "flex-start", justifyContent: "center", padding: ph ? "16px 52px 0 16px" : "28px 76px 0 32px" }}>
          <p role="status" style={{ ...card, margin: 0, padding: "14px 18px", fontFamily: MONO, fontSize: 12, letterSpacing: "0.1em", color: "#cfe0ff" }}>
            {s.msg ? s.msg.t : "LAUNCHING…"}
          </p>
        </main>
      )}
      {inQ && !(vp && vp.h < 520) && (
        <div style={{ position: "absolute", zIndex: 2, top: ph ? "46%" : "44%", left: aceL }}>
          <AceMascot
            key={"q" + s.qi}
            size={ph ? "64px" : "96px"}
            mood={s.t <= 5 && s.v === "q" ? "surprised" : s.t <= 10 && s.v === "q" ? "focused" : s.qi === 0 ? "excited" : "curious"}
            intro={s.v === "count" && s.qi === 0 ? "cheer" : ""}
          />
        </div>
      )}
      {s.v === "q" && s.round && <AnswerBar s={s} ph={ph} short={short} set={set} submit={submit} />}

      {s.v === "fly" && <Fly s={s} cam={cam} ph={ph} rulerW={rulerW} aceL={aceL} scoreAt={scoreAt} />}
      {s.v === "rev" && <Reveal s={s} ph={ph} short={short} aceL={aceL} next={next} />}

      {isPage && (
        <main style={{ position: "relative", zIndex: 2, flex: 1, display: "flex", justifyContent: "center", padding: ph ? "16px 16px 28px" : "28px 32px 40px", background: "rgba(7,13,31,0.55)" }}>
          <div style={{ width: "100%", maxWidth: ph ? "100%" : s.v === "res" ? 600 : 520, display: "flex", flexDirection: "column", gap: 22 }}>
            {s.v === "res" && s.results && (
              <ResultsPage
                r={s.results} nextIn={nextIn} copy={copy} goHome={() => { go("home"); load(); }} goBoards={() => go("boards")}
                goInvite={() => go("invite", { copied: false })}
              />
            )}
            {s.v === "share" && s.results && <SharePage r={s.results} ph={ph} copied={s.copied} copy={copy} back={() => go("res")} />}
            {s.v === "boards" && <BoardsPage ph={ph} number={today?.number || 0} back={() => go("home")} goInvite={() => go("invite", { copied: false })} />}
            {s.v === "invite" && <InvitePage name={player?.name || ""} back={() => go("boards")} />}
          </div>
        </main>
      )}

      {s.note && (
        <p role="status" style={{ position: "fixed", zIndex: 5, left: "50%", bottom: 18, translate: "-50% 0", margin: 0, padding: "10px 14px", maxWidth: "calc(100% - 32px)", background: "#101c38", border: "1.5px solid #5aa9ff", fontFamily: MONO, fontSize: 12, letterSpacing: "0.04em", color: "#e6efff" }}>
          {s.note}{" "}
          <button type="button" onClick={() => set({ note: "" })} aria-label="Dismiss" style={{ background: "none", border: 0, color: "#a9b6d3", cursor: "pointer", minWidth: 44, minHeight: 44, verticalAlign: "middle" }}>
            <Icon i="x" size={14} />
          </button>
        </p>
      )}
    </div>
  );

}

/** The part of the screen you can actually see: shrinks when the phone keyboard opens. */
function useVisibleViewport() {
  const [v, setV] = useState<{ h: number; top: number } | null>(null);
  useEffect(() => {
    const vv = window.visualViewport;
    const up = () => setV({ h: Math.round(vv ? vv.height : window.innerHeight), top: Math.round(vv ? vv.offsetTop : 0) });
    up();
    vv?.addEventListener("resize", up);
    vv?.addEventListener("scroll", up);
    window.addEventListener("resize", up);
    return () => {
      vv?.removeEventListener("resize", up);
      vv?.removeEventListener("scroll", up);
      window.removeEventListener("resize", up);
    };
  }, []);
  return v;
}

// Module level on purpose: a component defined inside ActillionApp remounts on every render,
// which restarted the rise animation 5 times a second during the countdown.
function PromptCard({ round, qi, ph, short, rise }: { round: RoundOpen; qi: number; ph: boolean; short: boolean; rise: boolean }) {
  const p = round.prompt;
  return (
    <div style={{ ...card, width: "100%", maxWidth: ph ? "100%" : 640, alignSelf: "center", padding: ph ? (short ? "12px 14px" : "16px 18px") : "24px 28px", display: "flex", flexDirection: "column", gap: short ? 6 : 8, animation: rise ? "apt-rise 0.5s both" : undefined }}>
      <span style={{ display: "inline-flex", alignItems: "center", gap: 6, fontFamily: MONO, fontSize: 12, fontWeight: 700, letterSpacing: "0.18em", color: "#ff8cc0" }}>
        <Icon i={SEC[p.section] || "calculator"} size={14} />
        PROMPT {qi + 1} OF 7 · {p.section.toUpperCase()}
      </span>
      <h2 style={{ margin: 0, fontFamily: DISPLAY, fontWeight: 900, fontSize: ph ? (p.text.length > 40 ? 22 : 24) : 34, lineHeight: 1.2 }}>{nb(p.text)}</h2>
      {!short && <span style={{ fontFamily: MONO, fontSize: 11, letterSpacing: "0.12em", color: "#a9b6d3" }}>▲ rarer answers fly higher ▲</span>}
    </div>
  );
}

// ---------------------------------------------------------------------------------------------

function InviterBanner({ inv, played, colW, goBoards, close }: { inv: Inviter; played: boolean; colW: number | string; goBoards: () => void; close: () => void }) {
  const who = inv.name || "Your friend";
  const line = inv.score != null
    ? `${who} climbed ${inv.score} today and reached the ${inv.band}. ${played ? "See how you stack up." : "Can you go higher?"}`
    : `${who} hasn\u2019t climbed yet today. ${played ? "You\u2019re ahead for now." : "Get there first."}`;
  const tail = played ? "" : " Play and you\u2019ll be on each other\u2019s Friends board.";
  return (
    <div role="status" style={{ ...card, width: "100%", maxWidth: colW, marginTop: 12, padding: "12px 8px 12px 14px", display: "flex", alignItems: "center", gap: 10, borderColor: "rgba(255,197,61,0.7)", animation: "apt-rise 0.5s both" }}>
      <span aria-hidden="true" style={{ width: 36, height: 36, flexShrink: 0, display: "grid", placeItems: "center", background: "rgba(255,197,61,0.16)", color: "#ffc53d" }}>
        <Icon i="user-plus" size={18} />
      </span>
      <span style={{ flex: 1, minWidth: 0, display: "flex", flexDirection: "column", gap: 2 }}>
        <span style={{ ...label, fontSize: 10, color: "#ffc53d" }}>{who.toUpperCase()} INVITED YOU</span>
        <span style={{ fontSize: 14, fontWeight: 600, color: "#e6efff" }}>{line}{tail}</span>
        {played && (
          <a href="#boards" onClick={(e) => { e.preventDefault(); goBoards(); }} style={{ fontFamily: MONO, fontSize: 12, fontWeight: 700, color: "#7cc4ff", letterSpacing: "0.08em", minHeight: 28, display: "inline-flex", alignItems: "center" }}>SEE THE FRIENDS BOARD ›</a>
        )}
      </span>
      <button type="button" onClick={close} aria-label="Dismiss" style={{ width: 44, height: 44, flexShrink: 0, background: "none", border: 0, color: "#a9b6d3", cursor: "pointer" }}>
        <Icon i="x" size={16} />
      </button>
    </div>
  );
}

type HomeProps = {
  s: State; ph: boolean; short: boolean; nextIn: string; launch: () => void; copy: () => void; toggleHow: () => void;
  goResults: () => void; goBoards: () => void; goInvite: () => void;
  inviter: Inviter | null; dismissInviter: () => void;
};

function Home({ s, ph, short, nextIn, launch, copy, toggleHow, goResults, goBoards, goInvite, inviter, dismissInviter }: HomeProps) {
  const today = s.today!;
  const p = today.player;
  const played = !!p?.finished;
  const resuming = !!p?.playId && !p.finished && !!p.nextRound && p.nextRound > 1;
  const colW = ph ? "100%" : 640;
  const tiles = (p?.tiers || []).map((t) => (t ? { bg: tk(t)!.c, i: tk(t)!.i, ink: "#101c38", l: tk(t)!.n } : { bg: "rgba(255,255,255,0.1)", i: "minus" as const, ink: "#a9b6d3", l: "No answer" }));
  const boardLink = (e: React.MouseEvent) => { e.preventDefault(); goBoards(); };
  return (
    <main style={{ position: "relative", zIndex: 2, flex: 1, display: "flex", flexDirection: "column", alignItems: "center", padding: ph ? (short ? "10px 14px max(12px, env(safe-area-inset-bottom))" : "14px 16px max(18px, env(safe-area-inset-bottom))") : "24px 32px 28px" }}>
      <div style={{ width: "100%", maxWidth: colW, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <a href="#boards" onClick={boardLink} aria-label="Leaderboards" style={iconBtn}>
          <Icon i="trophy" size={18} />
        </a>
        <a href="#invite" onClick={(e) => { e.preventDefault(); goInvite(); }} aria-label="Invite friends" style={iconBtn}>
          <Icon i="user-plus" size={18} />
        </a>
      </div>
      {inviter && <InviterBanner inv={inviter} played={played} colW={colW} goBoards={goBoards} close={dismissInviter} />}
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 6, marginTop: ph ? (short ? 4 : 28) : 24, textAlign: "center" }}>
        <h1 aria-label="Actillion" style={{ margin: 0, fontFamily: DISPLAY, fontWeight: 900, fontSize: ph ? (short ? 44 : 52) : 84, lineHeight: 0.95, letterSpacing: "0.02em", color: "#101c38", textShadow: "0 3px 0 rgba(255,255,255,0.75)" }}>
          <span style={{ color: "#1b46a8" }}>ACT</span>ILLION
        </h1>
        <p style={{ margin: 0, fontFamily: MONO, fontWeight: 800, fontSize: short ? 13 : 15, letterSpacing: "0.32em", color: "#101c38" }}>THE DAILY CLIMB</p>
        <p style={{ margin: "2px 0 0", padding: "2px 10px", background: "rgba(255,255,255,0.78)", color: "#101c38", fontSize: 13, fontWeight: 600, whiteSpace: "nowrap" }}>7 prompts · 25 seconds · rarer answers fly higher</p>
      </div>
      <div style={{ flex: 1, minHeight: 12 }} />
      <div style={{ display: "flex", justifyContent: "center", marginBottom: -6 }}>
        <AceMascot key={"home" + played} size={ph ? (short ? "72px" : "96px") : "128px"} mood={played ? "happy" : "idle"} intro="look" />
      </div>
      <div style={{ width: "100%", maxWidth: colW, display: "flex", flexDirection: "column", gap: short ? 8 : 10 }}>
        <div style={{ ...card, padding: "4px 14px" }}>
          <button type="button" onClick={toggleHow} aria-expanded={s.how} style={{ width: "100%", minHeight: 44, display: "flex", alignItems: "center", gap: 8, background: "none", border: 0, color: "#cfe0ff", cursor: "pointer", padding: 0, fontFamily: MONO, fontSize: 13, fontWeight: 700, letterSpacing: "0.18em" }}>
            {s.how ? "▾" : "▸"} HOW TO PLAY
          </button>
          {s.how && (
            <ol style={{ margin: "0 0 12px", padding: 0, listStyle: "none", display: "flex", flexDirection: "column", gap: 7 }}>
              {RULES.map((r) => (
                <li key={r} style={{ fontFamily: MONO, fontSize: 12, lineHeight: 1.5, letterSpacing: "0.03em", color: "#e6efff", textTransform: "uppercase" }}>{r}</li>
              ))}
            </ol>
          )}
        </div>
        {!short && <div style={{ ...card, padding: "10px 14px", display: "flex", alignItems: "center", gap: 12, color: "#fff", borderColor: "rgba(255,197,61,0.55)" }}>
          <span aria-hidden="true" style={{ width: 44, height: 44, flexShrink: 0, borderRadius: "50%", background: "radial-gradient(circle at 35% 30%,#ffe08a,#ffc53d 55%,#e09b12)", display: "grid", placeItems: "center", color: "#101c38", fontFamily: MONO, fontSize: 9, fontWeight: 800, lineHeight: 1, textAlign: "center" }}>POP<br />QUIZ</span>
          <span style={{ display: "flex", flexDirection: "column", minWidth: 0, flex: 1 }}>
            <span style={{ fontFamily: MONO, fontSize: 10, fontWeight: 700, letterSpacing: "0.16em", color: "#ffc53d" }}>SOON · CLASSROOM MODE</span>
            <span style={{ fontFamily: DISPLAY, fontWeight: 900, fontSize: 20, lineHeight: 1.15 }}>Pop Quiz Party</span>
          </span>
          <span style={{ fontFamily: MONO, fontSize: 11, color: "#a9b6d3", whiteSpace: "nowrap" }}>2–40 players</span>
        </div>}
        {!played && (
          <button type="button" onClick={launch} style={{ ...btnGhost, minHeight: short ? 56 : 64, fontSize: 18 }}>
            {resuming ? "▲ RESUME ▲" : "▲ LAUNCH ▲"}
          </button>
        )}
        {played && (
          <div style={{ ...card, padding: short ? 12 : 14, display: "flex", flexDirection: "column", gap: short ? 8 : 10 }}>
            <div style={{ display: "flex", alignItems: "baseline", gap: 10 }}>
              <span style={label}>RUN #{today.number} COMPLETE</span>
              <span style={{ flex: 1 }} />
              <span style={{ fontFamily: MONO, fontSize: 26, fontWeight: 800, color: "#ffc53d" }}>{p!.score}</span>
            </div>
            <div role="img" aria-label={"Your 7 tiers today: " + tiles.map((t) => t.l).join(", ")} style={{ display: "grid", gridTemplateColumns: "repeat(7,1fr)", gap: 5 }}>
              {tiles.map((t, i) => (
                <span key={i} title={t.l} style={{ aspectRatio: short ? "1.6" : "1", background: t.bg, color: t.ink, display: "grid", placeItems: "center" }}><Icon i={t.i} size={16} /></span>
              ))}
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
              <button type="button" onClick={goResults} style={{ ...btnGhost, fontSize: 13, minHeight: 48 }}>SEE RESULTS</button>
              <button type="button" onClick={copy} style={{ ...btnPrimary, minHeight: 48, fontSize: 13 }}>COPY RESULT</button>
            </div>
            <p style={{ margin: 0, textAlign: "center", fontFamily: MONO, fontSize: 12, letterSpacing: "0.12em", color: "#a9b6d3" }}>
              NEXT ACTILLION IN <span role="timer" style={{ color: "#fff" }}>{nextIn}</span>
            </p>
          </div>
        )}
        <div style={{ display: "flex", alignItems: "center", gap: 6, flexWrap: "wrap" }}>
          <span style={{ ...label, fontSize: 11, color: "#cfe0ff" }}>ACTILLION #{today.number}</span>
          <span style={{ flex: 1 }} />
          <a href="#boards" onClick={boardLink} style={pill}>LEADERBOARD</a>
          <a href="#invite" onClick={(e) => { e.preventDefault(); goInvite(); }} style={pill}>FRIENDS</a>
        </div>
      </div>
    </main>
  );
}

function AnswerBar({ s, ph, short, set, submit }: { s: State; ph: boolean; short: boolean; set: (p: Partial<State>) => void; submit: () => void }) {
  const round = s.round!;
  const t = s.t, urgent = t <= 5, warn = t <= 10;
  const C = 2 * Math.PI * 22;
  const ringC = urgent ? "#ff5fa8" : warn ? "#ffc53d" : "#5aa9ff";
  const symLabel: Record<string, string> = { "(": "Open bracket", ")": "Close bracket", ",": "Comma", "−": "Minus", ".": "Decimal point", "/": "Fraction bar", x: "x", "+": "Plus", "=": "Equals" };
  const input = useRef<HTMLInputElement>(null);
  useEffect(() => {
    input.current?.focus({ preventScroll: true });
  }, []);
  const onKey = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter") {
      e.preventDefault();
      submit();
    }
  };
  const addSym = (k: string) => {
    set({ ans: s.ans + (k === "," ? ", " : k) });
    input.current?.focus();
  };
  return (
    <div style={{ position: "absolute", zIndex: 3, left: 0, right: 0, bottom: 0, padding: ph ? (short ? "18px 46px 8px 12px" : "24px 52px max(14px, env(safe-area-inset-bottom)) 16px") : "36px 76px 24px 32px", background: "linear-gradient(180deg,rgba(11,20,48,0) 0,rgba(11,20,48,0.92) 34px)", display: "flex", flexDirection: "column", alignItems: "center", gap: 8 }}>
      <div style={{ width: "100%", maxWidth: ph ? "100%" : 640, display: "flex", flexDirection: "column", gap: 8 }}>
        {s.msg && (
          <p role="status" style={{ margin: 0, textAlign: "center", fontFamily: MONO, fontSize: 12, letterSpacing: "0.04em", lineHeight: 1.4 }}>
            {s.msg.k === "no" && <span style={{ color: "#ffb347" }}>{nb(s.msg.t)}</span>}
            {s.msg.k === "fix" && (
              <>
                <span style={{ color: "#9fd0ff" }}>{s.msg.t}</span>
                <br />
                <span style={{ color: "#a9b6d3" }}>tap confirm to keep it, or edit</span>
              </>
            )}
          </p>
        )}
        {round.prompt.symbols.length > 0 && (
          <div role="group" aria-label="Math symbols" style={{ display: "flex", gap: 6, justifyContent: "center" }}>
            {round.prompt.symbols.map((k) => (
              <button key={k} type="button" onMouseDown={(e) => e.preventDefault()} onClick={() => addSym(k)} aria-label={symLabel[k] || k} style={{ minWidth: 44, height: short ? 40 : 44, padding: "0 10px", background: "rgba(255,255,255,0.08)", border: "1px solid rgba(255,255,255,0.22)", color: "#fff", fontFamily: MONO, fontSize: 18, fontWeight: 700, cursor: "pointer" }}>
                {k}
              </button>
            ))}
          </div>
        )}
        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <div role="timer" aria-label={`${Math.ceil(t)} seconds left`} style={{ position: "relative", width: 52, height: 52, flexShrink: 0, animation: urgent ? "apt-pulse 0.5s infinite" : "none" }}>
            <svg width="52" height="52" viewBox="0 0 52 52" aria-hidden="true">
              <circle cx="26" cy="26" r="22" fill="rgba(11,20,48,0.9)" stroke="rgba(255,255,255,0.14)" strokeWidth="4" />
              <circle cx="26" cy="26" r="22" fill="none" stroke={ringC} strokeWidth="4" strokeDasharray="138.2" strokeDashoffset={(C * (1 - t / ROUND_SECONDS)).toFixed(1)} transform="rotate(-90 26 26)" style={{ transition: "stroke-dashoffset 0.25s linear" }} />
            </svg>
            <span style={{ position: "absolute", inset: 0, display: "grid", placeItems: "center", fontFamily: MONO, fontSize: 17, fontWeight: 800, color: ringC }}>{Math.ceil(t)}</span>
          </div>
          <input
            ref={input}
            value={s.ans}
            onChange={(e) => set({ ans: e.target.value, msg: s.msg && s.msg.k === "fix" ? s.msg : null })}
            onKeyDown={onKey}
            aria-label="Your answer"
            autoComplete="off"
            autoCapitalize="off"
            spellCheck={false}
            maxLength={120}
            placeholder={round.prompt.hint}
            style={{ flex: 1, minWidth: 0, height: 52, padding: "0 14px", background: "rgba(11,20,48,0.95)", border: "1.5px solid #5aa9ff", color: "#fff", fontFamily: MONO, fontSize: 17, fontWeight: 700, outlineOffset: 2 }}
          />
          <button type="button" onMouseDown={(e) => e.preventDefault()} onClick={submit} aria-disabled={!s.ans.trim() || s.busy} style={{ ...btnPrimary, height: 52, padding: "0 14px", fontSize: 14, opacity: s.ans.trim() && !s.busy ? 1 : 0.5 }}>
            {s.msg && s.msg.k === "fix" ? "CONFIRM" : "LAUNCH"}
          </button>
        </div>
        <div aria-hidden="true" style={{ height: 4, background: "rgba(255,255,255,0.12)" }}>
          <div style={{ width: ((t / ROUND_SECONDS) * 100).toFixed(1) + "%", height: "100%", background: ringC, transition: "width 0.25s linear" }} />
        </div>
      </div>
    </div>
  );
}

function Fly({ s, cam, ph, rulerW, aceL, scoreAt }: { s: State; cam: Cam; ph: boolean; rulerW: string; aceL: string; scoreAt: (n: number) => number }) {
  const x = s.res[s.qi];
  const t = x && x.ok ? tk(x.tier)! : null;
  const span = cam.sp, high = cam.a + span * cam.an;
  const yOf = (a: number) => (((high - a) / span) * 100).toFixed(2) + "%";
  const base = scoreAt(s.qi) * KM;
  return (
    <>
      <div aria-hidden="true" style={{ position: "absolute", zIndex: 2, inset: 0 }}>
        {TIERS.map((m) => {
          const la = base + m.p * KM, passed = la < cam.a - 0.05, hit = !!t && m.k === t.k && Math.abs(la - cam.a) < 0.4;
          return (
            <div key={m.k} style={{ position: "absolute", left: 0, right: rulerW, top: yOf(la), opacity: passed ? 0.4 : 1, display: "flex", alignItems: "center", gap: 8, padding: `0 10px 0 ${ph ? "16px" : "32px"}` }}>
              <span style={{ flex: 1, borderTop: `${hit ? "3px" : "1.5px"} dashed ${m.c}`, boxShadow: hit ? `0 0 14px ${m.c}` : "none" }} />
              <span style={{ display: "inline-flex", alignItems: "center", gap: 5, padding: "2px 7px", background: "rgba(11,20,48,0.86)", fontFamily: MONO, fontSize: 11, fontWeight: 700, letterSpacing: "0.08em", color: m.c, whiteSpace: "nowrap", boxShadow: hit ? `0 0 14px ${m.c}` : "none" }}>
                <Icon i={m.i} size={12} />
                {m.n.toUpperCase()} · {m.p}
              </span>
            </div>
          );
        })}
        <div style={{ position: "absolute", left: "50%", top: (cam.an * 100).toFixed(2) + "%", width: 0, display: "flex", justifyContent: "center" }}>
          <div style={{ display: "flex", flexDirection: "column", alignItems: "center", transform: "translateY(-24px)", animation: "act-launch 0.5s cubic-bezier(.2,.9,.3,1) both" }}>
            <span style={{ padding: "9px 16px", background: "#101c38", border: `2px solid ${t ? t.c : "#fff"}`, boxShadow: `0 0 22px ${t ? t.c : "#fff"}`, fontFamily: MONO, fontSize: 18, fontWeight: 800, color: "#fff", whiteSpace: "nowrap", animation: "act-jitter 0.16s linear infinite" }}>
              {x && x.ok ? "“" + x.shown + "”" : ""} ▲
            </span>
            <span style={{ width: 14, height: 22, marginTop: -2, borderRadius: "0 0 50% 50%", background: "radial-gradient(ellipse at 50% 0,#fff 0,#ffe08a 30%,#ff8a3d 65%,rgba(255,95,40,0) 72%)", animation: "act-flame 0.12s linear infinite alternate" }} />
            <span style={{ width: 4, height: Math.round(60 + s.vel * 220), background: "linear-gradient(180deg,rgba(255,255,255,0.95),rgba(255,255,255,0))", filter: "blur(0.5px)" }} />
          </div>
        </div>
      </div>
      <div style={{ position: "absolute", zIndex: 2, top: (cam.an * 100 - 4).toFixed(2) + "%", left: aceL }}>
        <AceMascot key="fly" size={ph ? "72px" : "96px"} mood="excited" intro="look" />
      </div>
      <p role="status" style={{ position: "absolute", width: 1, height: 1, overflow: "hidden", clip: "rect(0 0 0 0)" }}>
        {x && x.ok ? `Climbing: ${x.shown}` : ""}
      </p>
    </>
  );
}

function Reveal({ s, ph, short, aceL, next }: { s: State; ph: boolean; short: boolean; aceL: string; next: () => void }) {
  const x = s.res[s.qi] || { ok: false, points: 0 };
  const t = x.ok ? tk(x.tier)! : null;
  const ace = !!t && t.k === "ace";
  const who = x.ok
    ? x.firstToSay
      ? "nobody else said this today"
      : `${shareLabel(x.share || 0)} of players said this`
    : x.mostCommon
      ? "most players said " + x.mostCommon
      : "the clock won that one.";
  const rMood = !x.ok ? "encouraging" : ace ? "proud" : t!.k === "curve" || t!.k === "rare" ? "happy" : t!.k === "over" ? "thinking" : "idle";
  const rIntro = !x.ok ? "nod" : ace ? "celebrate" : t!.p >= 60 ? "cheer" : t!.k === "over" ? "think" : "nod";
  const medS = ph ? (short ? (ace ? 96 : 80) : ace ? 132 : 112) : ace ? 168 : 140;
  const medI = ph ? (short ? (ace ? 46 : 38) : ace ? 60 : 50) : ace ? 76 : 64;
  const btn = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    btn.current?.focus({ preventScroll: true });
  }, []);
  return (
    <>
      <main style={{ position: "relative", zIndex: 2, flex: 1, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", padding: ph ? (short ? "8px 46px max(16px, env(safe-area-inset-bottom)) 12px" : "12px 52px max(28px, env(safe-area-inset-bottom)) 16px") : "24px 76px 40px 32px" }}>
        <div role="status" style={{ ...card, width: "100%", maxWidth: ph ? 310 : 480, padding: ph ? (short ? "12px 14px" : "18px 16px") : "26px 28px", display: "flex", flexDirection: "column", alignItems: "center", gap: short ? 5 : 8, textAlign: "center" }}>
          <div style={{ position: "relative", width: medS, height: medS, display: "grid", placeItems: "center" }}>
            {ace && <div aria-hidden="true" className="act-rays" />}
            <span aria-hidden="true" style={{ position: "relative", width: "100%", height: "100%", borderRadius: "50%", display: "grid", placeItems: "center", color: t ? t.c : "#7d8bab", background: `radial-gradient(circle,${t ? hx(t.c, ace ? 0.75 : 0.45) : "transparent"},rgba(16,28,56,0) 70%)`, animation: ace ? "apt-ace 1.1s both" : t ? "apt-pop 0.55s both" : "apt-drop 0.6s both" }}>
              <Icon i={t ? t.i : "timer-off"} size={medI} />
            </span>
          </div>
          <p style={{ margin: 0, fontFamily: MONO, fontSize: ph ? (short ? (ace ? 32 : 28) : ace ? 40 : 34) : ace ? 56 : 46, fontWeight: 800, letterSpacing: "0.12em", lineHeight: 1.05, color: t ? t.c : "#7d8bab" }}>{t ? t.n.toUpperCase() : "NO ANSWER"}</p>
          <p style={{ margin: 0, fontFamily: MONO, fontSize: 18, fontWeight: 700 }}>{x.ok ? "“" + x.shown + "”" : "—"}</p>
          <p style={{ margin: 0, fontFamily: MONO, fontSize: 16, fontWeight: 700 }}>
            <span style={{ color: t ? t.c : "#7d8bab" }}>{t ? `+${t.p} PTS` : "+0 PTS"}</span> · {t ? "climb " + km(t.p * KM) : "no climb"}
          </p>
          <p style={{ margin: 0, fontSize: 15, color: "#cfe0ff" }}>{t ? t.line : "the clock won that one."}</p>
          <p style={{ margin: 0, fontFamily: MONO, fontSize: 12, letterSpacing: "0.06em", color: "#a9b6d3" }}>{who}</p>
        </div>
        <div style={{ height: ph ? (short ? 10 : 16) : 22 }} />
        <button ref={btn} type="button" onClick={next} style={{ ...btnGhost, minWidth: 200, minHeight: short ? 50 : 56 }}>
          {s.land ? "LAND ▼" : "CLIMB ▲"}
        </button>
      </main>
      <div style={{ position: "absolute", zIndex: 2, top: ph ? "84px" : "24%", left: aceL, display: ph && short ? "none" : undefined }}>
        <AceMascot key={"rev" + s.qi} size={ph ? "72px" : "96px"} mood={rMood} intro={rIntro} />
      </div>
    </>
  );
}
