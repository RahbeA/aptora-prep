import { useState, type MouseEvent, type ReactNode } from "react";
import { Link, useNavigate } from "react-router";
import type { Pick } from "../../lib/knowledge";
import { practiceApi } from "../../lib/practice";

/** A link to a recommender pick. Its href is always the pick's real page (`to`). A pick that carries a
 *  practice session (`start`) opens that session directly; if it can't start, the page at `to` opens instead,
 *  so a click never dead-ends. */
export function PickLink({ pick, className, children, testId }: { pick: Pick; className?: string; children: ReactNode; testId?: string }) {
  const navigate = useNavigate();
  const [busy, setBusy] = useState(false);
  const onClick = async (e: MouseEvent<HTMLAnchorElement>) => {
    if (!pick.start || e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
    e.preventDefault();
    if (busy) return;
    setBusy(true);
    try {
      const { id } = await practiceApi.start(pick.start);
      navigate(`/app/practice/session/${id}`);
    } catch {
      navigate(pick.to);
    } finally {
      setBusy(false);
    }
  };
  return (
    <Link to={pick.to} onClick={onClick} aria-busy={busy || undefined} className={className} data-testid={testId} data-kind={pick.kind}>
      {children}
    </Link>
  );
}
