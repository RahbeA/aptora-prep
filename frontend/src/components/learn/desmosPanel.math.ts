/** Keeps the header's grip (its left end) on screen: x from 0, and at least 80 px of header visible. */
export function clampPos(x: number, y: number, vw: number, vh: number) {
  return { x: Math.max(0, Math.min(x, vw - 80)), y: Math.max(8, Math.min(y, vh - 48)) };
}
