import { english } from "./english";
import { math } from "./math";
import { reading } from "./reading";

export type { Diagnostic, DiagnosticQuestion } from "./types";
// ACT Science is "coming soon": its mini-diagnostic (./science) stays in the repo but isn't offered or routed.
export const diagnostics = [math, english, reading];
export const findDiagnostic = (slug: string) => diagnostics.find((d) => d.slug === slug);
