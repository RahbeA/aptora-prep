import { useEffect, useRef } from "react";
import { WaitlistForm } from "../components/waitlist/WaitlistForm";
import { track } from "../lib/analytics";
import { useJoined } from "../lib/hooks";
import { AceMascot } from "./AceMascot";
import { km, KM } from "./data";
import { Icon } from "./Icon";
import { BODY, btnPrimary, DISPLAY, label, MONO } from "./styles";

const PERKS = ["Early access before Aptora opens to everyone", "Structured ACT and SAT courses", "Practice with progress tracking"];

type Props = { score: number; band: string; onClose: () => void };

/**
 * The waitlist pitch shown over the results a few seconds after a run.
 * Entrance uses opacity and `top` only: Ace sits inside, and Ace and its ancestors never get a transform.
 */
export function WaitlistModal({ score, band, onClose }: Props) {
  const joined = useJoined();
  const panel = useRef<HTMLDivElement>(null);
  const closeRef = useRef(onClose);
  closeRef.current = onClose;

  useEffect(() => {
    const before = document.activeElement as HTMLElement | null;
    panel.current?.focus();
    const scroll = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.preventDefault();
        closeRef.current();
        return;
      }
      if (e.key !== "Tab" || !panel.current) return;
      // Keep keyboard focus inside the dialog.
      const items = panel.current.querySelectorAll<HTMLElement>(
        'button:not([disabled]), a[href], input:not([tabindex="-1"]):not([disabled])',
      );
      if (!items.length) return;
      const first = items[0], last = items[items.length - 1];
      if (e.shiftKey && (document.activeElement === first || document.activeElement === panel.current)) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    };
    document.addEventListener("keydown", onKey);
    track("actillion_waitlist_modal", { action: "shown", score: String(score) });
    return () => {
      document.removeEventListener("keydown", onKey);
      document.body.style.overflow = scroll;
      before?.focus?.();
    };
  }, [score]);

  return (
    <div
      onMouseDown={(e) => e.target === e.currentTarget && onClose()}
      style={{
        position: "fixed", inset: 0, zIndex: 50, display: "flex", alignItems: "flex-start", justifyContent: "center",
        padding: "max(16px, 6vh) 16px 16px", overflowY: "auto", background: "rgba(4,8,22,0.74)",
        backdropFilter: "blur(5px)", WebkitBackdropFilter: "blur(5px)", animation: "act-fade 0.3s both",
      }}
    >
      <div
        ref={panel}
        role="dialog"
        aria-modal="true"
        aria-labelledby="act-wl-title"
        tabIndex={-1}
        style={{
          position: "relative", width: "100%", maxWidth: 460, outline: "none", color: "#fff",
          background: "linear-gradient(180deg,#1a3170 0%,#0f1d45 38%,#0b1430 100%)",
          border: "1.5px solid #5aa9ff", boxShadow: "0 0 0 1px rgba(11,20,48,0.8),0 0 48px rgba(90,169,255,0.35),0 24px 60px rgba(0,0,0,0.5)",
          animation: "act-modal-in 0.45s cubic-bezier(.2,.9,.3,1.2) both",
        }}
      >
        <div aria-hidden="true" style={{ position: "absolute", inset: 0, overflow: "hidden", pointerEvents: "none" }}>
          <div style={{ position: "absolute", left: "-20%", right: "-20%", top: -120, height: 260, background: "radial-gradient(closest-side,rgba(124,196,255,0.35),rgba(124,196,255,0))" }} />
        </div>

        <button
          type="button"
          onClick={onClose}
          aria-label="Close and keep reading my results"
          style={{ position: "absolute", top: 6, right: 6, zIndex: 2, width: 44, height: 44, display: "grid", placeItems: "center", background: "transparent", border: 0, color: "#cfe0ff", cursor: "pointer" }}
        >
          <Icon i="x" size={20} />
        </button>

        <div style={{ position: "relative", padding: "20px 20px 0", display: "flex", alignItems: "center", gap: 14 }}>
          <div style={{ position: "relative", width: 76, height: 76, flexShrink: 0 }}>
            <AceMascot size="76px" mood={joined ? "excited" : "happy"} intro="cheer" label="Ace cheering you on" />
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 2, minWidth: 0 }}>
            <span style={{ ...label, fontSize: 10, color: "#7cc4ff" }}>TODAY'S CLIMB</span>
            <span style={{ fontFamily: DISPLAY, fontWeight: 900, fontSize: 40, lineHeight: 1 }}>
              {score}
              <span style={{ fontSize: 18, color: "#a9b6d3", fontWeight: 700 }}> / 700</span>
            </span>
            <span style={{ fontFamily: MONO, fontSize: 12, fontWeight: 700, letterSpacing: "0.08em", color: "#ffc53d" }}>
              +{km(score * KM)} · {band.toUpperCase()}
            </span>
          </div>
        </div>

        <div style={{ position: "relative", padding: "16px 20px 0", display: "flex", flexDirection: "column", gap: 8 }}>
          <h2 id="act-wl-title" style={{ margin: 0, fontFamily: DISPLAY, fontWeight: 900, fontSize: 28, lineHeight: 1.1 }}>
            {joined ? "You're in. See you at the top." : <>Climb this high on <span style={{ color: "#7cc4ff" }}>test day.</span></>}
          </h2>
          {!joined && (
            <>
              <p style={{ margin: 0, color: "#cfe0ff", fontSize: 15, lineHeight: 1.5 }}>
                Aptora is the new ACT and SAT prep platform from the makers of Actillion. Join the waitlist and get in first.
              </p>
              <ul style={{ margin: "4px 0 0", padding: 0, listStyle: "none", display: "flex", flexDirection: "column", gap: 6 }}>
                {PERKS.map((p) => (
                  <li key={p} style={{ display: "flex", alignItems: "center", gap: 10, fontSize: 14, color: "#e6efff" }}>
                    <span aria-hidden="true" style={{ width: 22, height: 22, flexShrink: 0, display: "grid", placeItems: "center", borderRadius: "50%", background: "rgba(56,224,122,0.16)", color: "#38e07a" }}>
                      <Icon i="check" size={14} />
                    </span>
                    {p}
                  </li>
                ))}
              </ul>
            </>
          )}
        </div>

        <div style={{ position: "relative", margin: "16px 12px 12px", padding: "18px 16px", background: "#fff", color: "#101c38", fontFamily: BODY, borderRadius: 4, boxShadow: "0 6px 24px rgba(0,0,0,0.25)" }}>
          <WaitlistForm location="actillion_results_modal" submitLabel="Get Early Access" source={{ content: "actillion", score: `${score}/700` }} />
        </div>

        <div style={{ position: "relative", padding: "0 12px 12px" }}>
          {joined ? (
            <button type="button" onClick={onClose} style={{ ...btnPrimary, width: "100%", height: 48, fontSize: 13 }}>
              BACK TO MY RESULTS
            </button>
          ) : (
            <button
              type="button"
              onClick={onClose}
              style={{ width: "100%", minHeight: 44, background: "transparent", border: 0, color: "#a9b6d3", fontFamily: MONO, fontSize: 12, letterSpacing: "0.1em", cursor: "pointer" }}
            >
              MAYBE LATER, SHOW MY RESULTS
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
