/** Ace's Obby behind the server gate: the run opens only if the server says today's goal is met and it hasn't run yet. */
import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router";
import { Ace } from "../components/Ace";
import { ErrorState } from "../components/ds/feedback";
import { useTitle } from "../components/learn/bits";
import { ApiError } from "../lib/api";
import { progressApi } from "../lib/progress";
import { paths } from "../routes";
import { BIG } from "./lib";
import { Obby } from "./Obby";

type Gate = "wait" | "open" | "closed" | "error";

export function ObbyRound() {
  const go = useNavigate();
  const [gate, setGate] = useState<Gate>("wait");
  const [why, setWhy] = useState("");
  const [tries, setTries] = useState(0);
  useTitle("Ace’s Obby");
  useEffect(() => {
    let live = true;
    progressApi.obbyStart().then(
      () => { if (live) setGate("open"); },
      (e: unknown) => {
        if (!live) return;
        if (e instanceof ApiError && e.status === 403) { setWhy(e.message); setGate("closed"); } else setGate("error");
      },
    );
    return () => { live = false; };
  }, [tries]);
  const exit = () => void go(paths.games);
  const finish = ({ coins }: { coins: number }) => { progressApi.obbyFinish(coins).catch(() => undefined); };

  if (gate === "open") return <Obby onFinish={finish} onExit={exit} />;
  if (gate === "error") return <div className="grid min-h-svh place-items-center bg-navy p-6"><ErrorState title="Couldn't open Ace’s Obby" onRetry={() => { setGate("wait"); setTries((t) => t + 1); }} /></div>;
  if (gate === "wait") return <div className="min-h-svh bg-navy" />;
  return (
    <div className="grid min-h-svh place-items-center bg-navy p-5">
      <div className="flex w-full max-w-[440px] flex-col items-center gap-3.5 rounded-3xl bg-white px-6 py-[26px] text-center">
        <Ace skin="student" mood="sleepy" className="size-[100px]" />
        <h1 className="text-[26px] font-extrabold tracking-[-0.02em]">Ace’s Obby is closed</h1>
        <p aria-live="polite" className="leading-normal text-slate-600">{why || "It opens once you meet today’s goal."}</p>
        <Link to={paths.games} className={`${BIG} w-full`}>Back to games</Link>
      </div>
    </div>
  );
}
