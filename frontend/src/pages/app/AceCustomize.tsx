import { Check, Hand, Lightbulb, PartyPopper, type LucideIcon } from "lucide-react";
import { useState } from "react";
import { Ace, AceEngine, type AceAction } from "../../components/Ace";
import type { AceAccessory, AceColor } from "../../components/ace/engine";
import { AppShell } from "../../components/app/AppShell";
import { useToast } from "../../components/ds/feedback";
import { useTitle } from "../../components/learn/bits";
import { savePrefs, usePrefs } from "../../lib/account";

const COLORS: [AceColor, string, string][] = [
  ["blue", "Classic blue", "#3478F6"], ["teal", "Teal", "#14B8A6"], ["violet", "Violet", "#8B5CF6"], ["coral", "Coral", "#F7735F"],
  ["gold", "Gold", "#F2AE1C"], ["green", "Green", "#22B35E"], ["navy", "Midnight", "#3A5288"],
];
const ACCS: [AceAccessory, string][] = [["none", "None"], ["cap", "Grad cap"], ["headphones", "Headphones"], ["glasses", "Glasses"]];
const TRIES: [string, LucideIcon, AceAction][] = [["Wave", Hand, "wave"], ["Cheer", PartyPopper, "cheer"], ["Correct answer", Check, "correct"], ["Thinking", Lightbulb, "think"]];

export default function AceCustomizePage() {
  useTitle("Customize Ace");
  return (
    <AppShell role="student">
      <Body />
    </AppShell>
  );
}

function Body() {
  const prefs = usePrefs();
  const toast = useToast();
  const saved = { color: (prefs.ace_color ?? "blue") as AceColor, accessory: (prefs.ace_accessory ?? "none") as AceAccessory };
  const [color, setColor] = useState<AceColor>(saved.color);
  const [accessory, setAccessory] = useState<AceAccessory>(saved.accessory);
  const [busy, setBusy] = useState(false);
  const emit = (a: AceAction) => setTimeout(() => AceEngine.emit(a, { target: "custom" }), 30);
  const dirty = color !== saved.color || accessory !== saved.accessory;

  const save = async () => {
    setBusy(true);
    try {
      await savePrefs({ ace_color: color, ace_accessory: accessory });
      AceEngine.setSkin({ color, accessory });
      emit("celebrate");
      toast.show({ tone: "dark", text: "Saved. Ace looks like this everywhere now." });
    } catch {
      toast.show({ tone: "dark", text: "Couldn't save Ace. Try again." });
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="mx-auto flex w-full max-w-[920px] flex-col gap-[22px]">
      <div className="flex flex-col gap-1">
        <h1 className="text-[clamp(28px,3.6vw,38px)] font-extrabold tracking-[-0.025em]">Customize Ace</h1>
        <p className="text-slate">Pick a color and an accessory. Ace keeps every move and reaction; only the look changes.</p>
      </div>
      <div className="flex flex-wrap items-stretch gap-5">
        <section aria-label="Preview" className="sheet-dark flex min-w-0 flex-[1_1_340px] flex-col items-center justify-center gap-[22px] rounded-3xl bg-navy p-7">
          <Ace name="custom" mood="happy" intro="wave" skin="student" color={color} accessory={accessory} className="size-[min(240px,60vw)]" />
          <div className="flex flex-wrap justify-center gap-2">
            {TRIES.map(([label, Icon, a]) => (
              <button key={label} type="button" onClick={() => emit(a)}
                className="inline-flex min-h-10 cursor-pointer items-center gap-1.5 rounded-full border border-white/20 bg-white/8 px-3.5 text-[13px] font-semibold text-white hover:bg-white/16">
                <Icon className="size-[15px]" aria-hidden="true" />{label}
              </button>
            ))}
          </div>
        </section>
        <section className="flex min-w-0 flex-[1_1_360px] flex-col gap-6 rounded-3xl border border-line bg-white p-6">
          <div className="flex flex-col gap-3">
            <h2 className="text-lg font-bold">Color</h2>
            <div role="radiogroup" aria-label="Color" className="flex flex-wrap gap-3">
              {COLORS.map(([k, label, hex]) => {
                const on = color === k;
                return (
                  <button key={k} type="button" role="radio" aria-checked={on} aria-label={label} title={label}
                    onClick={() => { setColor(k); emit("perk"); }}
                    className="grid size-12 cursor-pointer place-items-center rounded-full border-[3px] border-white p-0 text-white"
                    style={{ background: hex, boxShadow: `0 0 0 ${on ? "3px #101c38" : "1px #e2e8f0"}` }}>
                    {on && <Check className="size-5" strokeWidth={3} aria-hidden="true" />}
                  </button>
                );
              })}
            </div>
            <p className="text-[13px] text-slate">{COLORS.find((c) => c[0] === color)?.[1]}</p>
          </div>
          <div className="flex flex-col gap-3">
            <h2 className="text-lg font-bold">Accessory</h2>
            <div role="radiogroup" aria-label="Accessory" className="grid grid-cols-[repeat(auto-fill,minmax(96px,1fr))] gap-2.5">
              {ACCS.map(([k, label]) => {
                const on = accessory === k;
                return (
                  <button key={k} type="button" role="radio" aria-checked={on} onClick={() => { setAccessory(k); emit("hop"); }}
                    className={`flex cursor-pointer flex-col items-center gap-1.5 rounded-2xl border-2 px-1.5 pb-2.5 pt-3 text-[13px] font-semibold text-navy ${on ? "border-blue-deep bg-[#eef4ff]" : "border-line bg-white"}`}>
                    <Ace mood="idle" interactive={false} track={false} skin="student" color={color} accessory={k} label={`Ace with ${label.toLowerCase()}`} className="pointer-events-none size-[58px]" />
                    {label}
                  </button>
                );
              })}
            </div>
          </div>
          <div className="mt-auto flex flex-wrap items-center gap-2.5 border-t border-slate-100 pt-[18px]">
            <button type="button" onClick={save} disabled={busy} aria-busy={busy} className="btn btn-primary">Save Ace</button>
            <button type="button" onClick={() => { setColor("blue"); setAccessory("none"); emit("nod"); }} className="btn btn-secondary">Reset to classic</button>
            {dirty && <span className="text-[13px] text-slate">Unsaved changes</span>}
          </div>
        </section>
      </div>
    </div>
  );
}
