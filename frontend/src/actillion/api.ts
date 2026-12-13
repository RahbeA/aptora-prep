/** The Actillion API client. The server owns the clock and the answer key. */
import type { TierKey } from "./data";

const API = ((import.meta.env.VITE_API_BASE_URL ?? "") as string).replace(/\/$/, "") + "/api/actillion";

export type PlayerSummary = {
  played: number;
  avg: number;
  bestScore: number;
  name: string;
  friends: number;
  playId: string | null;
  finished?: boolean;
  score?: number;
  tiers?: (TierKey | null)[];
  nextRound?: number | null;
};

export type Today = {
  number: number;
  date: string;
  resetsAt: string;
  serverNow: string;
  sections: string[];
  player: PlayerSummary | null;
};

export type RoundOpen = {
  round: number;
  prompt: { text: string; section: string; kind: string; hint: string; symbols: string[] };
  openedAt: string;
  clockStartsAt: string;
  roundEndsAt: string;
  deadlineAt: string;
  serverNow: string;
  seconds: number;
};

export type AnswerResult =
  | { result: "reject"; message: string }
  | { result: "fix"; suggestion: string }
  | {
      result: "ok";
      round: number;
      tier: TierKey;
      points: number;
      shown: string;
      share: number;
      listed: boolean;
      firstToSay: boolean;
      climbKm: number;
      finished: boolean;
      alreadyClosed?: boolean;
    }
  | { result: "out"; round: number; mostCommon: string; finished: boolean; alreadyClosed?: boolean };

export type KeyAnswer = { text: string; share: number; tier: TierKey; count: number; you: boolean };
export type Results = {
  number: number;
  date: string;
  score: number;
  altitudeKm: number;
  percentile: number;
  players: number;
  histogram: number[];
  rounds: { order: number; section: string; text: string; shown: string; tier: TierKey | null; points: number; others: number; mostCommon: string | null }[];
  key: { order: number; section: string; text: string; kind: string; answered: number; answers: KeyAnswer[] }[];
  band: { name: string; line: string; from: number; to: number };
  logbook: { played: number; avg: number; bestScore: number };
  resetsAt: string;
  shareText: string;
  player: { name: string };
};

export type TodayRow = { rank: number | null; name: string; score: number | null; altitudeKm: number | null; me: boolean; status: "done" | "climbing" | "waiting" };
export type WeekRow = { rank: number | null; name: string; score: number; days: number; me: boolean };
export type Board = { board: "friends"; number: number; friends: number; name: string; code: string; today: TodayRow[]; week: WeekRow[] };
export type Inviter = { name: string; number: number; score: number | null; band: string | null };

export class ApiError extends Error {
  status: number;
  body: Record<string, unknown>;
  constructor(status: number, body: Record<string, unknown>) {
    super(String(body.detail || `Request failed (${status})`));
    this.status = status;
    this.body = body;
  }
}

async function call<T>(path: string, body?: unknown): Promise<T> {
  const res = await fetch(API + path, {
    method: body === undefined ? "GET" : "POST",
    credentials: "same-origin",
    headers: body === undefined ? {} : { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  let data: Record<string, unknown> = {};
  try {
    data = await res.json();
  } catch {
    /* empty body */
  }
  if (!res.ok) throw new ApiError(res.status, data);
  return data as T;
}

export const api = {
  today: () => call<Today>("/today"),
  start: () => call<{ playId: string; number: number }>("/plays", {}),
  open: (play: string, n: number) => call<RoundOpen>(`/plays/${play}/rounds/${n}/open`, {}),
  answer: (play: string, n: number, raw: string) => call<AnswerResult>(`/plays/${play}/rounds/${n}/answer`, { raw }),
  timeout: (play: string, n: number) => call<AnswerResult>(`/plays/${play}/rounds/${n}/timeout`, {}),
  results: (play: string) => call<Results>(`/plays/${play}/results`),
  board: () => call<Board>("/leaderboards"),
  invite: () => call<{ code: string; link: string; teaser: string }>("/invite", {}),
  name: (name: string) => call<{ ok: boolean; name: string }>("/name", { name }),
  addFriend: (code: string) => call<{ ok: boolean; name: string }>("/friends", { code }),
  inviter: (code: string) => call<Inviter>(`/inviter/${encodeURIComponent(code)}`),
};
