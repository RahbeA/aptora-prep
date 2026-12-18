/** Connects the arcade games to the routes and the round API that the repo already has. */
import { useState, type ComponentType } from "react";
import { useNavigate, useSearchParams } from "react-router";
import { loadSummary } from "../lib/learning";
import { progressApi } from "../lib/progress";
import { paths } from "../routes";
import { AOrB } from "./AOrB";
import { BeatAce } from "./BeatAce";
import { BoatRace } from "./BoatRace";
import { BossLevel } from "./BossLevel";
import { bossUnit } from "./bossUnits";
import { KartRace } from "./KartRace";
import { SpeedSprint } from "./SpeedSprint";
import { reportSkills } from "./report";
import { Sprite } from "./sprites";
import { TowerDefense } from "./TowerDefense";
import { TrapHunter } from "./TrapHunter";
import type { GameProps, GameResult } from "./types";

/** Keys are the slugs in backend/learning/content/games.py: four arcade games and four quick games. The Obby is left out: it's a reward and doesn't record a round. */
export const ARCADE: Record<string, ComponentType<GameProps>> = {
  "tower-defense": TowerDefense,
  "kart-race": KartRace,
  "boat-race": BoatRace,
  "boss-level": BossLevel,
  "a-or-b": AOrB,
  "beat-ace": BeatAce,
  "speed-sprint": SpeedSprint,
  "trap-hunter": TrapHunter,
};

/** Games with character art on their card. The quick games keep the line icon. */
export const COVERED = new Set(["tower-defense", "kart-race", "boat-race", "boss-level"]);

/** Character art for the game cards, in place of the line icon. */
export function ArcadeCover({ slug }: { slug: string }) {
  if (slug === "tower-defense") return <span className="flex h-full items-end gap-1 pb-2"><Sprite name="flip" className="h-[74px] w-16" /><Sprite name="halfsy" className="h-[74px] w-16" /><Sprite name="wobble" className="h-[74px] w-16" /></span>;
  if (slug === "kart-race") return <span className="flex h-full items-end gap-1 pb-2"><Sprite name="kart-riley" className="h-[74px] w-[84px]" /><Sprite name="kart-nova" className="h-[74px] w-[84px]" /></span>;
  if (slug === "boat-race") return <Sprite name="boat-riley" box="0 0 130 98" className="h-[78px]" />;
  return <Sprite name="sign-snatcher" pose="gloat" className="h-20" />;
}

export function ArcadeRound({ slug, daily }: { slug: string; daily: boolean }) {
  const Game = ARCADE[slug];
  const go = useNavigate();
  const [xp, setXp] = useState<number | null>(null);
  const [params] = useSearchParams();
  // Boss Level unit review: ?unit=BOTH-MATH-U01. Picked once, so the questions don't reshuffle mid-fight.
  const [unit] = useState(() => (slug === "boss-level" ? bossUnit(params.get("unit")) : null));
  const save = async (r: GameResult) => {
    setXp(null);
    if (!r.answered) return;
    reportSkills(slug, r.results);
    try {
      const saved = await progressApi.round(slug, { score: r.score, correct: r.correct, answered: r.answered, best_streak: r.bestStreak, daily, seconds: r.seconds });
      setXp(saved.xp);
      void loadSummary(true);
    } catch {
      // The finish screen still works without a saved round. It just doesn't show XP.
    }
  };
  const props = { onFinish: (r: GameResult) => void save(r), onExit: () => void go(paths.games), xp };
  if (unit) return <BossLevel {...props} questions={unit.questions} final={unit.final} unit={unit.title} />;
  return <Game {...props} />;
}
