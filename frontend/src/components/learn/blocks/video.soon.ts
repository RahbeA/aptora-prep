/** What a video step says while its video isn't ready. It only points at the rest of the lesson when there is one. */
export function soonLine(v: { steps?: unknown[]; questions: unknown[] }, otherSteps: boolean) {
  if (v.steps?.length) return "Video coming soon. Here are the key points for now.";
  if (v.questions.length) return "Video coming soon. You can still try the practice below.";
  return otherSteps ? "Video coming soon. Keep going: the other steps in this lesson cover it." : "Video coming soon.";
}
