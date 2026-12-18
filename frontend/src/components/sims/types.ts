/** What every engine gets from the sim step. `config` is the step's config, unchecked: engines read it
 *  with fallbacks, so an empty config still shows a working simulator. */
export type EngineProps = {
  config: Record<string, unknown>;
  title: string;
  prompt: string;
  /** Called once, when every goal is done. */
  onComplete?: () => void;
};
