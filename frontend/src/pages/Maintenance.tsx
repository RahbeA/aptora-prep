import { Wrench } from "lucide-react";
import { useEffect, useState } from "react";
import { LogoMark } from "../components/Logo";

type Status = { maintenance: boolean; until: string; message: string };

const DEFAULT_MESSAGE = "We're making improvements. Your progress and streak are safe; today's streak won't break during maintenance.";

/**
 * Shown for every page while the server is in maintenance mode (MAINTENANCE_MODE=1).
 * Reads the "back by" time and message from /api/status/.
 */
export default function Maintenance() {
  const [status, setStatus] = useState<Status | null>(null);
  useEffect(() => {
    fetch("/api/status/").then((r) => r.json()).then(setStatus).catch(() => {});
  }, []);
  return (
    <main id="main" className="flex min-h-svh flex-col items-center justify-center gap-3.5 bg-navy px-8 py-16 text-center text-white">
      <LogoMark className="mb-6 h-8 w-auto text-white" />
      <span className="grid size-16 place-items-center rounded-[18px] bg-white/8 text-blue-300">
        <Wrench className="size-[30px]" aria-hidden="true" />
      </span>
      <h1 className="text-[28px] font-extrabold">{status?.until ? `Back by ${status.until}` : "Back soon"}</h1>
      <p className="max-w-[380px] leading-relaxed text-slate-300">{status?.message || DEFAULT_MESSAGE}</p>
    </main>
  );
}
