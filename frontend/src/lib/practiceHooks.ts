// Practice and tutor hooks shared by several pages. They live outside pages/app/Practice.tsx so a page that
// only needs a hook (Lesson checks, Tutor, Search, PracticeSession) doesn't load the whole Practice page.
import { useState } from "react";
import { useNavigate } from "react-router";
import { useToast } from "../components/ds/feedback";
import { paths } from "../routes";
import { ApiError } from "./api";
import { practiceApi, tutorApi, type StartOptions } from "./practice";

/** Start a practice session and open it. Shows a toast if there's nothing to practice. */
export function useStartSession() {
  const navigate = useNavigate();
  const toast = useToast();
  const [busy, setBusy] = useState(false);
  const start = async (o: StartOptions) => {
    if (busy) return;
    setBusy(true);
    try {
      const { id } = await practiceApi.start(o);
      navigate(`/app/practice/session/${id}`);
    } catch (e) {
      toast.show({ tone: "dark", text: e instanceof ApiError ? e.message : "Couldn't start practice. Try again." });
    } finally {
      setBusy(false);
    }
  };
  return { start, busy };
}

/** Open a chat with Ace about a question. */
export function useAskAce() {
  const navigate = useNavigate();
  const toast = useToast();
  return async (question: number) => {
    try {
      const { id } = await tutorApi.start("mistake", { question });
      navigate(`${paths.tutor}/${id}`);
    } catch {
      toast.show({ tone: "dark", text: "Couldn't open a chat with Ace. Try again." });
    }
  };
}
