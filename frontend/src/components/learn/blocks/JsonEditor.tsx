import { useState } from "react";
import { field } from "../../ops/ui";
import type { Data, EditorProps } from "./types";
import { ta } from "./util";

/** Edits some of a step's fields as JSON. For blocks whose shape is easier to write than to click
 *  together (video chapters, trap lines, cheat sheet sections). The server validates on save. */
export function JsonEditor({ st, upd, keys, label, rows = 10 }: EditorProps & { keys: string[]; label: string; rows?: number }) {
  const pick = (d: Data) => Object.fromEntries(keys.filter((k) => d[k] !== undefined).map((k) => [k, d[k]]));
  const [text, setText] = useState(() => JSON.stringify(pick(st), null, 2));
  const [error, setError] = useState("");
  return (
    <label className={field}>
      {label}
      <textarea rows={rows} value={text} spellCheck={false} className={`${ta} font-mono text-[12px]`}
        onChange={(e) => {
          setText(e.target.value);
          try {
            const v = JSON.parse(e.target.value) as unknown;
            if (!v || typeof v !== "object" || Array.isArray(v)) throw new Error("not an object");
            const patch: Data = Object.fromEntries(keys.map((k) => [k, (v as Data)[k]]));
            upd(patch);
            setError("");
          } catch {
            setError("This isn't valid JSON yet. Fix it to save.");
          }
        }} />
      {error && <span role="alert" className="text-[12px] font-semibold text-red-700">{error}</span>}
    </label>
  );
}
