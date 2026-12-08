/**
 * Simulator engines, one file each, loaded only when a sim step shows. The server's list of engines and
 * the config each one accepts is backend/learning/sims.py; keep the two in step.
 */
import { lazy, type ComponentType, type LazyExoticComponent } from "react";
import type { EngineProps } from "./types";

type Engine = { name: string; load: LazyExoticComponent<ComponentType<EngineProps>> };

export const ENGINES: Record<string, Engine> = {
  graph: { name: "Graphs: line and parabola", load: lazy(() => import("./graph")) },
  unit_circle: { name: "Unit circle and right triangle", load: lazy(() => import("./trig")) },
  geometry: { name: "Triangle angles", load: lazy(() => import("./geometry")) },
  sentence_builder: { name: "Sentence builder", load: lazy(() => import("./sentence")) },
  passage_annotator: { name: "Passage annotator", load: lazy(() => import("./annotate")) },
  data_explorer: { name: "Mean and median", load: lazy(() => import("./data")) },
  number_line: { name: "Number line", load: lazy(() => import("./number")) },
  balance: { name: "Balance scale equations", load: lazy(() => import("./balance")) },
  percent_bar: { name: "Percents and ratios", load: lazy(() => import("./percent")) },
  function_machine: { name: "Function machine", load: lazy(() => import("./function")) },
  shape: { name: "Perimeter, area and volume", load: lazy(() => import("./shape")) },
};

export type { EngineProps } from "./types";
