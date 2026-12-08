/** Dev page: every character and piece in every pose, and every arcade and quick game to play. Not for students. */
import { useState, type ComponentType } from "react";
import { AOrB } from "./AOrB";
import { BeatAce } from "./BeatAce";
import { BoatRace } from "./BoatRace";
import { BossLevel } from "./BossLevel";
import { KartRace } from "./KartRace";
import { Obby } from "./Obby";
import { SpeedSprint } from "./SpeedSprint";
import { Sprite, SPRITES, type SpriteName } from "./sprites";
import { TowerDefense } from "./TowerDefense";
import { TrapHunter } from "./TrapHunter";

const GAMES: Record<string, ComponentType<{ onExit?: () => void }>> = { "Tower defense": TowerDefense, "Kart race": KartRace, "Boat race": BoatRace, "Boss level": BossLevel, "Ace’s Obby": Obby, "A or B": AOrB, "Beat Ace": BeatAce, "Speed sprint": SpeedSprint, "Trap hunter": TrapHunter };
/** Same component, any sprite and pose: only this page needs to be that loose. */
const Any = Sprite as unknown as ComponentType<{ name: SpriteName; pose?: string; className?: string; label?: string }>;

export default function Gallery() {
  const [playing, setPlaying] = useState<string | null>(null);
  if (playing) { const Game = GAMES[playing]; return <Game onExit={() => setPlaying(null)} />; }
  const names = Object.keys(SPRITES) as SpriteName[];
  return (
    <main className="mx-auto flex max-w-6xl flex-col gap-8 p-6">
      <h1 className="text-3xl font-extrabold">Game kit</h1>
      <div className="flex flex-wrap gap-2.5">{Object.keys(GAMES).map((g) => <button key={g} type="button" onClick={() => setPlaying(g)} className="btn btn-primary">{g}</button>)}</div>
      {[...new Set(names.map((n) => SPRITES[n].group))].map((group) => (
        <section key={group} className="flex flex-col gap-3">
          <h2 className="text-xl font-extrabold">{group}</h2>
          <div className="grid grid-cols-[repeat(auto-fill,minmax(150px,1fr))] gap-3">
            {names.filter((n) => SPRITES[n].group === group).flatMap((n) => (SPRITES[n].poses.length ? [...SPRITES[n].poses] : [undefined]).map((pose) => (
              <figure key={n + pose} className="flex flex-col gap-2 rounded-2xl border border-line bg-[#dfeaf6] p-3">
                <Any name={n} pose={pose} label={`${SPRITES[n].title} ${pose ?? ""}`} className="h-28 w-full" />
                <figcaption className="text-xs"><code>{n}</code>{pose ? ` · ${pose}` : ""}</figcaption>
              </figure>
            )))}
          </div>
        </section>
      ))}
    </main>
  );
}
