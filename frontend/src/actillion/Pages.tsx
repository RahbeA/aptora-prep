import { useEffect, useMemo, useRef, useState, type CSSProperties, type MouseEvent } from "react";
import { deviceJoined, useJoined } from "../lib/hooks";
import { recordContentSource } from "../lib/source";
import { AceMascot } from "./AceMascot";
import { api, ApiError, type Board, type Results } from "./api";
import { BANDS, hx, km, KM, SEC, shareLabel, TIERS, tk, type TierKey } from "./data";
import { Icon } from "./Icon";
import { drawCard } from "./shareCard";
import { WaitlistModal } from "./WaitlistModal";
import { btnGhost, btnPrimary, card, dashed, DISPLAY, iconBtn, label, MONO, sectionHead } from "./styles";

const head: CSSProperties = { ...label, color: "#cfe0ff" };
const small: CSSProperties = { ...label, fontSize: 10 };
const prevent = (f: () => void) => (e: MouseEvent) => {
  e.preventDefault();
  f();
};

function Back({ onClick, aria, title }: { onClick: () => void; aria: string; title: string }) {
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
      <button type="button" onClick={onClick} aria-label={aria} style={iconBtn}>
        <Icon i="arrow-left" size={18} />
      </button>
      <h1 style={{ ...head, margin: 0 }}>{title}</h1>
    </div>
  );
}

function SectionTitle({ children, sub }: { children: string; sub?: string }) {
  return (
    <h2 style={sectionHead}>
      <span style={{ ...head, whiteSpace: "nowrap" }}>{children}</span>
      {sub && <span style={small}>{sub}</span>}
      <span style={dashed} />
    </h2>
  );
}

// ------------------------------------------------------------------------------------ results

const SEEN_KEY = "actillion_waitlist_seen";
function seenToday(date: string) {
  try {
    return localStorage.getItem(SEEN_KEY) === date;
  } catch {
    return false;
  }
}
function markSeen(date: string) {
  try {
    localStorage.setItem(SEEN_KEY, date);
  } catch {
    // storage off: it may pop up again, that's all
  }
}

type ResultsProps = {
  r: Results; nextIn: string; copy: () => void; goHome: () => void; goBoards: () => void; goInvite: () => void;
};

export function ResultsPage({ r, nextIn, copy, goHome, goBoards, goInvite }: ResultsProps) {
  const score = r.score;
  useEffect(() => recordContentSource("actillion", `${score}/700`), [score]);
  // The waitlist pops up 3 seconds in, so the score lands first. Never for a device that
  // already joined, and only once per puzzle day if they closed it.
  const joinedNow = useJoined();
  const [onList] = useState(deviceJoined);
  const [modal, setModal] = useState(false);
  useEffect(() => {
    if (onList || seenToday(r.date)) return;
    const t = window.setTimeout(() => setModal(true), 3000);
    return () => window.clearTimeout(t);
  }, [onList, r.date]);
  const closeModal = () => {
    setModal(false);
    markSeen(r.date);
  };
  const joined = onList || !!joinedNow;
  const better = Math.round(r.percentile);
  const alone = r.players <= 1;
  // The real score spread of today's finished runs (71 bins of 10 points), lightly smoothed.
  const curve = useMemo(() => {
    const h = r.histogram.length === 71 ? r.histogram : Array(71).fill(0);
    const sm = h.map((_, i) => {
      let s = 0, w = 0;
      for (let d = -2; d <= 2; d++) {
        const v = h[i + d];
        if (v === undefined) continue;
        const k = 3 - Math.abs(d);
        s += v * k;
        w += k;
      }
      return s / w;
    });
    const max = Math.max(...sm, 1e-9);
    const cx = (v: number) => ((v / 700) * 100).toFixed(2);
    const cy = (i: number) => (96 - (sm[Math.max(0, Math.min(70, i))] / max) * 84).toFixed(2);
    const xs = sm.map((_, i) => i);
    const yi = Math.min(70, Math.floor(score / 10));
    return {
      fill: "M0,96 " + xs.map((i) => "L" + cx(i * 10) + "," + cy(i)).join(" ") + " L100,96 Z",
      line: "M0," + cy(0) + " " + xs.map((i) => "L" + cx(i * 10) + "," + cy(i)).join(" "),
      youX: cx(score),
      youY: cy(yi),
    };
  }, [r.histogram, score]);
  const betterT = alone ? "YOU’RE THE FIRST TO FINISH TODAY" : `BETTER THAN ${better}% OF TODAY’S ${r.players.toLocaleString("en-US")} PLAYERS`;
  const curveLab = alone ? "Score spread of today’s players. You’re the only finished run so far." : `Score spread of today’s players. You beat ${better}% of them.`;
  const band = r.band.name;
  const lb = r.logbook;
  return (
    <>
      <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
        <a href="/actillion" onClick={prevent(goHome)} aria-label="Actillion home" style={{ display: "flex", alignItems: "center", minHeight: 44, textDecoration: "none", fontFamily: DISPLAY, fontWeight: 900, fontSize: 24, letterSpacing: "0.03em", color: "#fff" }}>
          <span style={{ color: "#5aa9ff" }}>ACT</span>ILLION
        </a>
        <span style={{ flex: 1 }} />
        <h1 style={{ ...head, margin: 0 }}>RUN #{r.number} COMPLETE</h1>
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
        <div style={{ display: "flex", alignItems: "flex-end", gap: 12 }}>
          <span style={{ fontFamily: MONO, fontSize: 72, fontWeight: 800, lineHeight: 0.9 }}>{score}</span>
          <span style={{ fontFamily: MONO, fontSize: 15, fontWeight: 700, color: "#7cc4ff", paddingBottom: 6, whiteSpace: "nowrap" }}>+{km(score * KM)}</span>
          <span style={{ flex: 1 }} />
          <span style={{ padding: "4px 10px", marginBottom: 4, border: "1px solid rgba(255,197,61,0.6)", fontFamily: MONO, fontSize: 12, fontWeight: 700, letterSpacing: "0.1em", color: "#ffc53d" }}>{band.toUpperCase()}</span>
        </div>
        <div style={{ position: "relative", height: 84, marginTop: 8 }}>
          <svg viewBox="0 0 100 100" preserveAspectRatio="none" width="100%" height="100%" role="img" aria-label={curveLab}>
            <defs>
              <linearGradient id="actc" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0" stopColor="#3478f6" stopOpacity="0.55" />
                <stop offset="1" stopColor="#3478f6" stopOpacity="0.05" />
              </linearGradient>
            </defs>
            <path d={curve.fill} fill="url(#actc)" />
            <path d={curve.line} fill="none" stroke="#5aa9ff" strokeWidth="1.4" vectorEffect="non-scaling-stroke" />
            <line x1={curve.youX} y1={curve.youY} x2={curve.youX} y2="96" stroke="#ff8cc0" strokeWidth="2" vectorEffect="non-scaling-stroke" />
            <line x1="0" y1="96" x2="100" y2="96" stroke="rgba(255,255,255,0.3)" strokeWidth="1" vectorEffect="non-scaling-stroke" />
          </svg>
          <span style={{ position: "absolute", left: curve.youX + "%", top: curve.youY + "%", width: 10, height: 10, margin: "-5px 0 0 -5px", borderRadius: "50%", background: "#ff8cc0", boxShadow: "0 0 10px #ff8cc0" }} />
        </div>
        <div aria-hidden="true" style={{ position: "relative", height: 16 }}>
          {[0, 100, 200, 300, 400, 500, 600, 700].map((v) => (
            <span key={v} style={{ position: "absolute", left: v / 7 + "%", translate: "-50% 0", fontFamily: MONO, fontSize: 10, color: "#a9b6d3" }}>{v}</span>
          ))}
          <span style={{ position: "absolute", left: curve.youX + "%", top: 14, translate: "-50% 0", fontFamily: MONO, fontSize: 10, fontWeight: 800, color: "#ff8cc0" }}>YOU</span>
        </div>
        <p style={{ margin: "12px 0 0", fontFamily: MONO, fontSize: 13, fontWeight: 700, letterSpacing: "0.1em", color: "#7cc4ff" }}>{betterT}</p>
      </div>

      {/* Mobile first: the things you do next sit right under the score, not two screens down. */}
      <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
        <button type="button" onClick={copy} style={{ ...btnPrimary, minHeight: 56, fontSize: 15 }}>
          <Icon i="copy" size={17} />
          COPY RESULT
        </button>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
          <button type="button" onClick={goBoards} style={{ ...btnGhost, minHeight: 48, fontSize: 12 }}>LEADERBOARD</button>
          <button type="button" onClick={goInvite} style={{ ...btnGhost, minHeight: 48, fontSize: 12 }}>INVITE FRIENDS</button>
        </div>
      </div>

      <FriendsToday goBoards={goBoards} goInvite={goInvite} />

      <section style={{ display: "flex", flexDirection: "column", gap: 10 }}>
        <SectionTitle sub="HIGHER = RARER">CLIMB LOG</SectionTitle>
        <div role="list" aria-label="Points by round" style={{ display: "grid", gridTemplateColumns: "repeat(7,1fr)", gap: 8, alignItems: "end", height: 130, paddingBottom: 2, borderBottom: "1px solid rgba(255,255,255,0.25)" }}>
          {r.rounds.map((x, i) => {
            const t = tk(x.tier);
            return (
              <div key={i} role="listitem" aria-label={`Round ${i + 1}: ${t ? `${t.n}, ${t.p} points` : "no answer"}`} style={{ height: "100%", display: "flex", flexDirection: "column", justifyContent: "flex-end", alignItems: "center", gap: 4 }}>
                <span aria-hidden="true" style={{ display: "flex", color: t ? t.c : "#56658a" }}><Icon i={t ? t.i : "minus"} size={14} /></span>
                <span style={{ width: "100%", maxWidth: 28, height: t ? t.p + "%" : "3%", background: t ? t.c : "#56658a", animation: "act-grow 0.7s both" }} />
              </div>
            );
          })}
        </div>
        <div aria-hidden="true" style={{ display: "grid", gridTemplateColumns: "repeat(7,1fr)", gap: 8 }}>
          {r.rounds.map((_, i) => (
            <span key={i} style={{ textAlign: "center", fontFamily: MONO, fontSize: 11, color: "#a9b6d3" }}>{i + 1}</span>
          ))}
        </div>
      </section>

      <section style={{ display: "flex", flexDirection: "column", gap: 8 }}>
        <SectionTitle>WHERE YOU LANDED</SectionTitle>
        <ul style={{ margin: 0, padding: 0, listStyle: "none", display: "flex", flexDirection: "column", gap: 4 }}>
          {BANDS.map((b) => {
            const on = b[2] === band;
            return (
              <li key={b[2]} aria-current={on ? "true" : undefined} style={{ display: "grid", gridTemplateColumns: "72px minmax(0,1fr)", gap: 10, alignItems: "baseline", padding: "6px 10px", background: on ? "rgba(255,197,61,0.1)" : "transparent", border: `1px solid ${on ? "rgba(255,197,61,0.5)" : "rgba(255,255,255,0.08)"}` }}>
                <span style={{ fontFamily: MONO, fontSize: 12, fontWeight: 700, color: on ? "#ffc53d" : "#a9b6d3" }}>{b[0]}–{b[1]}</span>
                <span style={{ fontSize: 14, color: on ? "#fff" : "#cfe0ff" }}>
                  <strong style={{ color: on ? "#ffc53d" : "#a9b6d3" }}>{b[2]}.</strong> {b[3]}
                  {on && <span style={{ position: "absolute", width: 1, height: 1, overflow: "hidden", clip: "rect(0 0 0 0)" }}> You landed here.</span>}
                </span>
              </li>
            );
          })}
        </ul>
      </section>



      <div style={{ ...card, padding: 14, display: "flex", flexDirection: "column", gap: 6, color: "#fff", borderColor: "rgba(255,197,61,0.55)" }}>
        <span style={{ display: "flex", justifyContent: "space-between", fontFamily: MONO, fontSize: 10, fontWeight: 700, letterSpacing: "0.16em", color: "#ffc53d" }}>
          <span>COMING SOON · CLASSROOM MODE</span>
          <span style={{ color: "#a9b6d3" }}>2–40 PLAYERS</span>
        </span>
        <span style={{ fontFamily: DISPLAY, fontWeight: 900, fontSize: 24, lineHeight: 1.1 }}>Pop Quiz Party</span>
        <span style={{ fontSize: 14, color: "#cfe0ff" }}>Hot potato with a balloon. Answer and pass it before it pops. Last one standing wins.</span>
      </div>


      {joined ? (
        <p role="status" style={{ ...card, margin: 0, padding: "14px 18px", display: "flex", alignItems: "center", gap: 10, fontSize: 14, color: "#cfe0ff" }}>
          <span style={{ color: "#38e07a", display: "grid" }}><Icon i="check" size={18} /></span>
          You're on the Aptora waitlist. We'll email you when early access opens.
        </p>
      ) : (
        <section aria-labelledby="act-waitlist" style={{ ...card, padding: 18, display: "flex", flexDirection: "column", gap: 10, borderColor: "rgba(90,169,255,0.7)" }}>
          <span style={{ ...label, color: "#7cc4ff" }}>FROM THE MAKERS OF ACTILLION</span>
          <h2 id="act-waitlist" style={{ margin: 0, fontFamily: DISPLAY, fontWeight: 900, fontSize: 24, lineHeight: 1.15 }}>
            Want to climb this high on the real ACT or SAT?
          </h2>
          <p style={{ margin: 0, color: "#cfe0ff" }}>Aptora is a new ACT and SAT prep platform. Join the waitlist for early access.</p>
          <button type="button" onClick={() => setModal(true)} style={{ ...btnPrimary, height: 52, fontSize: 14 }}>
            GET EARLY ACCESS
          </button>
        </section>
      )}
      {modal && <WaitlistModal score={score} band={r.band.name} onClose={closeModal} />}

      <AnswerKey r={r} />

      <section style={{ display: "flex", flexDirection: "column", gap: 6, alignItems: "center", textAlign: "center", paddingBottom: 20 }}>
        <h2 style={{ ...head, margin: 0 }}>LOGBOOK</h2>
        <span style={{ fontFamily: MONO, fontSize: 12, letterSpacing: "0.08em" }}>
          PLAYED {lb.played} · AVG {lb.avg} · BEST {lb.bestScore}
        </span>
        <span style={{ fontFamily: MONO, fontSize: 12, letterSpacing: "0.12em", color: "#a9b6d3" }}>
          NEXT ACTILLION IN <span role="timer" style={{ color: "#fff" }}>{nextIn}</span>
        </span>
      </section>
    </>
  );
}

function AnswerKey({ r }: { r: Results }) {
  const [open, setOpen] = useState(-1);
  const [ktab, setKtab] = useState<"all" | TierKey>("all");
  const [kq, setKq] = useState("");
  const norm = (s: string) => s.toLowerCase().replace(/\s+/g, " ").trim();
  return (
    <section style={{ display: "flex", flexDirection: "column", gap: 8 }}>
      <SectionTitle>THE ANSWER KEY</SectionTitle>
      <p style={{ ...small, margin: "-4px 0 0" }}>TAP A ROUND FOR EVERY ANSWER</p>
      <ol style={{ margin: 0, padding: 0, listStyle: "none", display: "flex", flexDirection: "column", gap: 6 }}>
        {r.key.map((k, i) => {
          const x = r.rounds[i];
          const t = tk(x?.tier);
          const isOpen = open === i;
          const counts = TIERS.map((m) => [m, k.answers.filter((a) => a.tier === m.k).length] as const).filter((z) => z[1]).reverse();
          const list = k.answers.filter((a) => (ktab === "all" || a.tier === ktab) && (!kq || norm(a.text).includes(norm(kq))));
          const who = t ? (x.others ? `${x.others.toLocaleString("en-US")} other player${x.others === 1 ? "" : "s"} said this` : "nobody else said this") : x?.mostCommon ? `no answer · most players said ${x.mostCommon}` : "no answer";
          return (
            <li key={i} style={{ background: "rgba(11,20,48,0.8)", border: "1px solid rgba(255,255,255,0.1)" }}>
              <button
                type="button"
                onClick={() => { setOpen(isOpen ? -1 : i); setKtab("all"); setKq(""); }}
                aria-expanded={isOpen}
                aria-label={`Round ${i + 1}, ${isOpen ? "hide" : "show"} every answer`}
                style={{ width: "100%", minHeight: 44, display: "grid", gridTemplateColumns: "22px minmax(0,1fr) auto 18px", gap: 10, alignItems: "center", padding: "10px 12px", background: "none", border: 0, color: "#fff", cursor: "pointer", textAlign: "left" }}
              >
                <span style={{ fontFamily: MONO, fontSize: 13, fontWeight: 800, color: "#ff8cc0" }}>{i + 1}</span>
                <span style={{ display: "flex", flexDirection: "column", minWidth: 0 }}>
                  <span style={{ fontFamily: MONO, fontSize: 10, letterSpacing: "0.06em", color: "#a9b6d3", lineHeight: 1.35 }}>
                    <span style={{ display: "inline-flex", verticalAlign: "-2px", marginRight: 4 }}><Icon i={SEC[k.section] || "calculator"} size={11} /></span>
                    {k.text.toUpperCase()}
                  </span>
                  <span style={{ fontWeight: 700, fontSize: 16 }}>{t ? x.shown : "—"}</span>
                  <span style={{ fontFamily: MONO, fontSize: 11, color: "#7cc4ff" }}>{who}</span>
                </span>
                <span style={{ display: "inline-flex", alignItems: "center", gap: 4, fontFamily: MONO, fontSize: 15, fontWeight: 800, color: t ? t.c : "#7d8bab" }}>
                  <Icon i={t ? t.i : "minus"} size={14} />
                  {t ? t.p : 0}
                </span>
                <span aria-hidden="true" style={{ fontFamily: MONO, fontSize: 18, color: "#a9b6d3" }}>{isOpen ? "−" : "+"}</span>
              </button>
              {isOpen && (
                <div style={{ padding: "0 12px 12px", display: "flex", flexDirection: "column", gap: 8 }}>
                  <div role="group" aria-label="Filter by tier" style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                    <button type="button" onClick={() => setKtab("all")} aria-pressed={ktab === "all"} style={chip("#ffffff", ktab === "all" ? "rgba(255,255,255,0.16)" : "transparent")}>All {k.answers.length}</button>
                    {counts.map(([m, n]) => (
                      <button key={m.k} type="button" onClick={() => setKtab(m.k)} aria-pressed={ktab === m.k} style={chip(m.c, ktab === m.k ? hx(m.c, 0.2) : "transparent")}>
                        {m.n} {n}
                      </button>
                    ))}
                  </div>
                  <input value={kq} onChange={(e) => setKq(e.target.value)} aria-label="Search every answer" placeholder="Search every answer…" style={{ height: 44, padding: "0 12px", background: "rgba(255,255,255,0.06)", border: "1px solid rgba(255,255,255,0.2)", color: "#fff", fontSize: 15 }} />
                  <ul style={{ margin: 0, padding: 0, listStyle: "none", display: "flex", flexDirection: "column" }}>
                    {list.map((a) => {
                      const m = tk(a.tier)!;
                      return (
                        <li key={a.text} style={{ display: "grid", gridTemplateColumns: "18px minmax(0,1fr) auto auto", gap: 10, alignItems: "center", padding: "7px 4px", borderBottom: "1px solid rgba(255,255,255,0.07)", background: a.you ? "rgba(52,120,246,0.2)" : "transparent" }}>
                          <span style={{ display: "flex", color: m.c }} title={m.n}><Icon i={m.i} size={14} /></span>
                          <span style={{ fontSize: 15, fontWeight: a.you ? 800 : 500 }}>{a.text}{a.you ? "  · you" : ""}</span>
                          <span style={{ fontFamily: MONO, fontSize: 11, color: "#a9b6d3" }}>{a.count ? shareLabel(a.share) : "0%"}</span>
                          <span style={{ fontFamily: MONO, fontSize: 13, fontWeight: 800, color: m.c }}>+{m.p}</span>
                        </li>
                      );
                    })}
                  </ul>
                  {!list.length && <p style={{ margin: 0, fontSize: 14, color: "#a9b6d3" }}>No answers match that.</p>}
                  <p style={{ margin: 0, fontFamily: MONO, fontSize: 11, color: "#a9b6d3" }}>
                    {k.answered ? `${k.answered.toLocaleString("en-US")} ${k.answered === 1 ? "player" : "players"} answered. ` : ""}Any other right answer you find counts as Ace Level.
                  </p>
                </div>
              )}
            </li>
          );
        })}
      </ol>
    </section>
  );
}

const chip = (c: string, bg: string): CSSProperties => ({ minHeight: 44, padding: "0 10px", background: bg, border: `1.5px solid ${c}`, color: c, fontFamily: MONO, fontSize: 11, fontWeight: 700, cursor: "pointer", whiteSpace: "nowrap" });

// ------------------------------------------------------------------------------------ share

export function SharePage({ r, ph, copied, copy, back }: { r: Results; ph: boolean; copied: boolean; copy: () => void; back: () => void }) {
  const [note, setNote] = useState("");
  const tiles = r.rounds.map((x) => tk(x.tier));
  const [img, setImg] = useState("");
  const blobRef = useRef<Blob | null>(null);
  useEffect(() => {
    let url = "";
    drawCard(r).then((b) => {
      blobRef.current = b;
      url = URL.createObjectURL(b);
      setImg(url);
    }).catch(() => setNote("Couldn\u2019t draw the image. Copy the text instead."));
    return () => {
      if (url) URL.revokeObjectURL(url);
    };
  }, [r]);
  const shareImage = async () => {
    try {
      const blob = blobRef.current || (await drawCard(r));
      const file = new File([blob], `actillion-${r.number}.png`, { type: "image/png" });
      const nav = navigator as Navigator & { canShare?: (d: ShareData) => boolean };
      if (nav.share && nav.canShare?.({ files: [file] })) {
        await nav.share({ files: [file], text: r.shareText });
        return;
      }
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = file.name;
      a.click();
      window.setTimeout(() => URL.revokeObjectURL(url), 2000);
      setNote("Image saved to your downloads.");
    } catch (e) {
      if ((e as Error)?.name !== "AbortError") setNote("Couldn’t make the image. Copy the text instead.");
    }
  };
  return (
    <>
      <Back onClick={back} aria="Back to results" title="SHARE" />
      {copied && (
        <p role="status" style={{ margin: 0, alignSelf: "center", display: "inline-flex", alignItems: "center", gap: 8, padding: "8px 14px", background: "rgba(74,222,128,0.14)", border: "1px solid #4ade80", fontFamily: MONO, fontSize: 13, fontWeight: 700, letterSpacing: "0.1em", color: "#4ade80" }}>
          <Icon i="check" size={16} />
          COPIED TO CLIPBOARD
        </p>
      )}
      <div style={{ alignSelf: "center", width: ph ? "min(100%, max(220px, calc((100dvh - 250px) * 0.8)))" : 380, aspectRatio: "4 / 5", position: "relative", background: "#0a1636", border: "2px solid #5aa9ff", boxShadow: "0 0 30px rgba(90,169,255,0.35)" }}>
        {img ? (
          <img src={img} alt={`Share image: Actillion #${r.number}, ${r.score} points, ${r.band.name}. Tiers: ${tiles.map((t) => (t ? t.n : "No answer")).join(", ")}.`} style={{ display: "block", width: "100%", height: "100%" }} />
        ) : (
          <p role="status" style={{ ...label, margin: 0, position: "absolute", inset: 0, display: "grid", placeItems: "center" }}>DRAWING YOUR CARD…</p>
        )}
      </div>
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
        <button type="button" onClick={copy} style={{ ...btnGhost, minHeight: 52, fontSize: 12 }}>COPY AGAIN</button>
        <button type="button" onClick={shareImage} style={{ ...btnPrimary, minHeight: 52, fontSize: 12 }}>
          <Icon i="share-2" size={16} />
          SHARE IMAGE
        </button>
      </div>
      {note && <p role="status" style={{ margin: 0, textAlign: "center", fontSize: 14, color: "#cfe0ff" }}>{note}</p>}
      <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
        <h2 style={{ ...label, margin: 0 }}>{copied ? "WHAT GOT COPIED" : "YOUR RESULT"}</h2>
        <pre style={{ margin: 0, padding: "12px 14px", background: "rgba(11,20,48,0.9)", border: "1px solid rgba(255,255,255,0.14)", fontFamily: MONO, fontSize: 14, lineHeight: 1.5, whiteSpace: "pre-wrap" }}>{r.shareText}</pre>
      </div>
    </>
  );
}

// ------------------------------------------------------------------------------------ boards

export function BoardsPage({ ph, number, back, goInvite }: { ph: boolean; number: number; back: () => void; goInvite: () => void }) {
  const [b, setB] = useState<Board | null>(null);
  const [err, setErr] = useState("");
  const [tab, setTab] = useState<"today" | "week">("today");
  const reload = () => api.board().then(setB).catch(() => setErr("Couldn\u2019t load the board. Try again in a moment."));
  useEffect(() => {
    reload();
  }, []);
  return (
    <>
      <Back onClick={back} aria="Actillion home" title={`FRIENDS · #${b?.number ?? number}`} />
      {!b && !err && <p role="status" style={{ ...label, margin: 0 }}>LOADING…</p>}
      {err && <p role="alert" style={{ margin: 0, color: "#ffb347" }}>{err}</p>}
      {b && !b.name && <NameCard onSaved={reload} />}
      {b && b.friends === 0 && (
        <div style={{ ...card, padding: 20, display: "flex", flexDirection: "column", alignItems: "center", gap: 8, textAlign: "center" }}>
          <AceMascot size={ph ? "84px" : "104px"} mood="curious" intro="look" />
          <h2 style={{ margin: 0, fontFamily: DISPLAY, fontWeight: 900, fontSize: 24 }}>No friends here yet</h2>
          <p style={{ margin: 0, color: "#cfe0ff" }}>Send your link. Anyone who opens it and plays shows up here, and you show up on theirs.</p>
          <button type="button" onClick={goInvite} style={{ ...btnPrimary, minHeight: 50, fontSize: 13, padding: "0 18px", alignSelf: "stretch" }}>INVITE FRIENDS</button>
        </div>
      )}
      {b && b.friends > 0 && (
        <>
          <div role="tablist" aria-label="Leaderboard" style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 6 }}>
            {(["today", "week"] as const).map((t) => (
              <button
                key={t} type="button" role="tab" aria-selected={tab === t} onClick={() => setTab(t)}
                style={{ ...(tab === t ? btnPrimary : btnGhost), minHeight: 46, fontSize: 12, boxShadow: tab === t ? btnPrimary.boxShadow : "none" }}
              >
                {t === "today" ? "TODAY" : "THIS WEEK"}
              </button>
            ))}
          </div>
          <p style={{ ...label, margin: 0, fontSize: 11 }}>
            {b.friends} {b.friends === 1 ? "FRIEND" : "FRIENDS"} · {tab === "today" ? `ACTILLION #${b.number}` : "LAST 7 DAYS, POINTS ADDED UP"}
          </p>
          <ol role="tabpanel" style={{ margin: 0, padding: 0, listStyle: "none", display: "flex", flexDirection: "column", gap: 5 }}>
            {tab === "today"
              ? b.today.map((r, i) => (
                  <BoardLine key={i} rank={r.rank} name={r.name} me={r.me}
                    right={r.status === "done" ? String(r.score) : r.status === "climbing" ? "CLIMBING…" : "NOT YET"}
                    sub={r.status === "done" && r.altitudeKm != null ? km(r.altitudeKm) : undefined} faded={r.status !== "done"} />
                ))
              : b.week.map((r, i) => (
                  <BoardLine key={i} rank={r.rank} name={r.name} me={r.me} right={r.days ? String(r.score) : "–"}
                    sub={`${r.days} ${r.days === 1 ? "DAY" : "DAYS"}`} faded={!r.days} />
                ))}
          </ol>
          <button type="button" onClick={goInvite} style={{ ...btnGhost, minHeight: 50, fontSize: 13 }}>
            <Icon i="user-plus" size={16} />
            INVITE MORE FRIENDS
          </button>
        </>
      )}
      {b && <AddByCode mine={b.code} onAdded={reload} />}
    </>
  );
}

/** Today's Friends board in miniature on the results, so the race is right there. */
function FriendsToday({ goBoards, goInvite }: { goBoards: () => void; goInvite: () => void }) {
  const [b, setB] = useState<Board | null>(null);
  useEffect(() => {
    let live = true;
    api.board().then((r) => live && setB(r)).catch(() => {});
    return () => {
      live = false;
    };
  }, []);
  if (!b) return null;
  if (b.friends === 0) {
    return (
      <button type="button" onClick={goInvite} style={{ ...card, padding: "14px 16px", display: "flex", alignItems: "center", gap: 12, color: "#fff", cursor: "pointer", textAlign: "left" }}>
        <span aria-hidden="true" style={{ width: 40, height: 40, flexShrink: 0, display: "grid", placeItems: "center", background: "rgba(255,197,61,0.16)", color: "#ffc53d" }}><Icon i="user-plus" size={20} /></span>
        <span style={{ display: "flex", flexDirection: "column", gap: 2 }}>
          <span style={{ ...label, fontSize: 11, color: "#ffc53d" }}>RACE YOUR FRIENDS</span>
          <span style={{ fontSize: 14, color: "#e6efff" }}>Send your link and see who climbs highest, every day.</span>
        </span>
      </button>
    );
  }
  const rows = b.today.slice(0, 5);
  return (
    <section aria-label="Friends today" style={{ display: "flex", flexDirection: "column", gap: 6 }}>
      <SectionTitle sub={`${b.friends} ${b.friends === 1 ? "FRIEND" : "FRIENDS"}`}>FRIENDS TODAY</SectionTitle>
      <ol style={{ margin: 0, padding: 0, listStyle: "none", display: "flex", flexDirection: "column", gap: 5 }}>
        {rows.map((r, i) => (
          <BoardLine key={i} rank={r.rank} name={r.name} me={r.me}
            right={r.status === "done" ? String(r.score) : r.status === "climbing" ? "CLIMBING…" : "NOT YET"}
            faded={r.status !== "done"} />
        ))}
      </ol>
      {b.today.length > rows.length && (
        <button type="button" onClick={goBoards} style={{ background: "none", border: 0, color: "#7cc4ff", fontFamily: MONO, fontSize: 12, fontWeight: 700, letterSpacing: "0.1em", minHeight: 44, cursor: "pointer" }}>
          SEE ALL {b.today.length} ›
        </button>
      )}
    </section>
  );
}

function BoardLine({ rank, name, me, right, sub, faded }: { rank: number | null; name: string; me: boolean; right: string; sub?: string; faded?: boolean }) {
  const rankC = rank ? ["#ffc53d", "#e2e8f0", "#f0a35e"][rank - 1] || "#a9b6d3" : "#5d6b8a";
  return (
    <li aria-current={me ? "true" : undefined} style={{ display: "grid", gridTemplateColumns: "30px minmax(0,1fr) auto", gap: 10, alignItems: "center", minHeight: 52, padding: "0 12px", background: me ? "rgba(23,50,122,0.95)" : "rgba(11,20,48,0.92)", border: `1px solid ${me ? "#5aa9ff" : "rgba(90,169,255,0.25)"}`, color: faded && !me ? "#cfe0ff" : "#fff" }}>
      <span style={{ fontFamily: MONO, fontWeight: 800, color: rankC }}>{rank ?? "·"}</span>
      <span style={{ minWidth: 0, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap", fontWeight: me ? 800 : 600 }}>{name}</span>
      <span style={{ display: "flex", flexDirection: "column", alignItems: "flex-end", lineHeight: 1.15 }}>
        <span style={{ fontFamily: MONO, fontWeight: 800, fontSize: faded ? 11 : 16, letterSpacing: faded ? "0.12em" : 0, color: faded ? "#a9b6d3" : "#fff" }}>{right}</span>
        {sub && <span style={{ fontFamily: MONO, fontSize: 10, color: "#7cc4ff", letterSpacing: "0.06em" }}>{sub}</span>}
      </span>
    </li>
  );
}

function NameCard({ onSaved }: { onSaved: () => void }) {
  const [name, setName] = useState("");
  const [err, setErr] = useState("");
  const save = async () => {
    try {
      await api.name(name);
      onSaved();
    } catch (e) {
      setErr(e instanceof ApiError ? e.message.replace(/^./, (c) => c.toUpperCase()) + "." : "Couldn\u2019t save. Try again.");
    }
  };
  return (
    <form onSubmit={(e) => { e.preventDefault(); save(); }} style={{ ...card, padding: 14, display: "flex", flexDirection: "column", gap: 8, borderColor: "rgba(255,197,61,0.6)" }}>
      <label htmlFor="act-board-name" style={{ ...label, color: "#ffc53d" }}>FRIENDS SEE YOU AS “CLIMBER”. ADD YOUR FIRST NAME</label>
      <div style={{ display: "flex", gap: 6 }}>
        <input id="act-board-name" value={name} onChange={(e) => setName(e.target.value)} maxLength={40} autoComplete="given-name" placeholder="Your first name" aria-invalid={!!err} style={{ flex: 1, minWidth: 0, height: 50, padding: "0 14px", background: "rgba(11,20,48,0.95)", border: "1.5px solid rgba(90,169,255,0.6)", color: "#fff", fontSize: 16 }} />
        <button type="submit" style={{ ...btnPrimary, height: 50, padding: "0 16px", fontSize: 12 }}>SAVE</button>
      </div>
      {err && <p role="alert" style={{ margin: 0, fontSize: 14, color: "#ffb347" }}>{err}</p>}
    </form>
  );
}

function AddByCode({ mine, onAdded }: { mine: string; onAdded: () => void }) {
  const [code, setCode] = useState("");
  const [msg, setMsg] = useState<{ ok: boolean; t: string } | null>(null);
  const add = async () => {
    try {
      const r = await api.addFriend(code.trim());
      setMsg({ ok: true, t: `${r.name} is on your board now.` });
      setCode("");
      onAdded();
    } catch (e) {
      setMsg({ ok: false, t: e instanceof ApiError ? e.message.replace(/^./, (c) => c.toUpperCase()) + "." : "Couldn\u2019t add them. Try again." });
    }
  };
  return (
    <form onSubmit={(e) => { e.preventDefault(); add(); }} style={{ display: "flex", flexDirection: "column", gap: 6, marginTop: 6 }}>
      <label htmlFor="act-friend-code" style={{ ...label, color: "#cfe0ff" }}>GOT A FRIEND’S CODE?</label>
      <div style={{ display: "flex", gap: 6 }}>
        <input id="act-friend-code" value={code} onChange={(e) => setCode(e.target.value)} maxLength={16} autoCapitalize="characters" autoComplete="off" spellCheck={false} placeholder="Their code" style={{ flex: 1, minWidth: 0, height: 50, padding: "0 14px", background: "rgba(11,20,48,0.95)", border: "1.5px solid rgba(90,169,255,0.6)", color: "#fff", fontSize: 16, fontFamily: MONO, letterSpacing: "0.1em" }} />
        <button type="submit" disabled={!code.trim()} style={{ ...btnGhost, height: 50, padding: "0 16px", fontSize: 12 }}>ADD</button>
      </div>
      {msg && <p role={msg.ok ? "status" : "alert"} style={{ margin: 0, fontSize: 14, color: msg.ok ? "#4ade80" : "#ffb347" }}>{msg.t}</p>}
      <p style={{ margin: 0, fontFamily: MONO, fontSize: 12, color: "#a9b6d3", letterSpacing: "0.06em" }}>
        YOUR CODE: <span style={{ color: "#fff", fontWeight: 800, letterSpacing: "0.14em" }}>{mine}</span>
      </p>
    </form>
  );
}

// ------------------------------------------------------------------------------------ invite

export function InvitePage({ back, name: start }: { back: () => void; name: string }) {
  const [inv, setInv] = useState<{ code: string; link: string; teaser: string } | null>(null);
  const [name, setName] = useState(start);
  const [saved, setSaved] = useState(start);
  const [nameErr, setNameErr] = useState("");
  const saveName = async () => {
    try {
      const r = await api.name(name);
      setName(r.name);
      setSaved(r.name);
      setNameErr("");
      setInv(await api.invite());
    } catch (e) {
      setNameErr(e instanceof ApiError ? e.message.replace(/^./, (c) => c.toUpperCase()) + "." : "Couldn\u2019t save. Try again.");
    }
  };
  const [copied, setCopied] = useState(false);
  const [err, setErr] = useState("");
  useEffect(() => {
    api.invite().then(setInv).catch(() => setErr("Couldn’t make your link. Try again in a moment."));
  }, []);
  const url = inv ? "https://" + inv.link : "";
  const msg = inv ? `${inv.teaser} ${url}` : "";
  const copyLink = async () => {
    try {
      await navigator.clipboard?.writeText(url);
    } catch {
      /* the link is shown on screen */
    }
    setCopied(true);
  };
  const share = async () => {
    if (navigator.share) {
      try {
        await navigator.share({ text: inv!.teaser, url });
      } catch {
        /* dismissed */
      }
    } else copyLink();
  };
  const linkBtn: CSSProperties = { ...btnGhost, minHeight: 50, fontSize: 11, padding: "0 8px", letterSpacing: "0.1em" };
  return (
    <>
      <Back onClick={back} aria="Back to leaderboards" title="INVITE FRIENDS" />
      <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
        <h2 style={{ margin: 0, fontFamily: DISPLAY, fontWeight: 900, fontSize: 30, lineHeight: 1.15 }}>Race your friends to space</h2>
        <p style={{ margin: 0, color: "#cfe0ff" }}>Anyone who joins from your link shows up on your Friends board, and you show up on theirs.</p>
      </div>
      {err && <p role="alert" style={{ margin: 0, color: "#ffb347" }}>{err}</p>}
      <form onSubmit={(e) => { e.preventDefault(); saveName(); }} style={{ display: "flex", flexDirection: "column", gap: 6 }}>
        <label htmlFor="act-name" style={{ ...label, color: "#cfe0ff" }}>YOUR FIRST NAME (SO FRIENDS KNOW IT\u2019S YOU)</label>
        <div style={{ display: "flex", gap: 6 }}>
          <input id="act-name" value={name} onChange={(e) => setName(e.target.value)} maxLength={40} autoComplete="given-name" placeholder="Your first name" aria-invalid={!!nameErr} style={{ flex: 1, minWidth: 0, height: 52, padding: "0 14px", background: "rgba(11,20,48,0.95)", border: `1.5px solid ${nameErr ? "#ffb347" : "rgba(90,169,255,0.6)"}`, color: "#fff", fontSize: 16 }} />
          <button type="submit" style={{ ...btnGhost, height: 52, padding: "0 14px", fontSize: 12, letterSpacing: "0.12em" }}>{saved && saved === name.trim() ? "SAVED" : "SAVE"}</button>
        </div>
        {nameErr && <p role="alert" style={{ margin: 0, fontSize: 14, color: "#ffb347" }}>{nameErr}</p>}
      </form>
      <div style={{ display: "flex", gap: 6 }}>
        <span aria-label="Your invite link" style={{ flex: 1, minWidth: 0, display: "flex", alignItems: "center", height: 52, padding: "0 12px", background: "rgba(11,20,48,0.95)", border: "1.5px solid rgba(90,169,255,0.6)", fontFamily: MONO, fontSize: 13, overflow: "hidden", whiteSpace: "nowrap", textOverflow: "ellipsis" }}>
          {inv ? inv.link : "making your link…"}
        </span>
        <button type="button" onClick={copyLink} aria-disabled={!inv} style={{ ...btnPrimary, height: 52, padding: "0 14px", fontSize: 12 }}>
          {copied ? "COPIED" : "COPY LINK"}
        </button>
      </div>
      {copied && <p role="status" style={{ position: "absolute", width: 1, height: 1, overflow: "hidden", clip: "rect(0 0 0 0)" }}>Link copied</p>}
      <div style={{ ...card, padding: 14, display: "flex", flexDirection: "column", gap: 8 }}>
        <span style={{ ...label, color: "#ffc53d" }}>THEY’LL SEE THIS</span>
        <p style={{ margin: 0, fontWeight: 700 }}>{inv ? inv.teaser : " "}</p>
        <p style={{ margin: 0, fontSize: 14, color: "#a9b6d3" }}>Spoiler-free: no prompts or answers until they play.</p>
      </div>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(3,1fr)", gap: 8 }}>
        <a href={inv ? "sms:?&body=" + encodeURIComponent(msg) : undefined} style={linkBtn} aria-disabled={!inv}>
          <Icon i="message-circle" size={16} />
          TEXT
        </a>
        <button type="button" onClick={share} disabled={!inv} style={linkBtn}>
          <Icon i="share-2" size={16} />
          SHARE
        </button>
        <a href={inv ? `mailto:?subject=${encodeURIComponent("Race me on Actillion")}&body=${encodeURIComponent(msg)}` : undefined} style={linkBtn} aria-disabled={!inv}>
          <Icon i="mail" size={16} />
          EMAIL
        </a>
      </div>
    </>
  );
}
