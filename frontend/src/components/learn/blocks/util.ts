import { inputCls } from "../../ops/ui";

export const s = (v: unknown) => (v === null || v === undefined ? "" : String(v));
export const arr = <T,>(v: unknown) => (Array.isArray(v) ? (v as T[]) : []);
export const lines = (v: unknown) => arr<string>(v).join("\n");
export const toLines = (t: string) => t.split("\n");
export const ta = `${inputCls} h-auto py-2 leading-relaxed`;
