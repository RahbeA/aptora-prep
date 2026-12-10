import { english } from "./english";
import { math } from "./math";
import { reading } from "./reading";
import { science } from "./science";

export type { Diagnostic, DiagnosticQuestion } from "./types";
export const diagnostics = [math, english, reading, science];
export const findDiagnostic = (slug: string) => diagnostics.find((d) => d.slug === slug);
