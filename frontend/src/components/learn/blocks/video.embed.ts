/** Pure helpers for the video block: the embed address and the student's captions choice. */

export type VideoProvider = "youtube" | "cloudflare" | "mux";

export const CAPTIONS_KEY = "aptora:video-captions";

/** Captions are optional. They start on until the student turns them off; the choice is kept on this device. */
export function readCaptions(store: Pick<Storage, "getItem"> | undefined): boolean {
  try {
    return store?.getItem(CAPTIONS_KEY) !== "off";
  } catch {
    return true;
  }
}

export function saveCaptions(store: Pick<Storage, "setItem"> | undefined, on: boolean) {
  try {
    store?.setItem(CAPTIONS_KEY, on ? "on" : "off");
  } catch {
    /* private mode: still applies for this page */
  }
}

/**
 * The provider's player. Nothing loads from the provider until the student presses play.
 * `captions` sets whether captions show when the video starts; the player's own CC button changes it after that.
 * Mux: player.mux.com takes Mux Player options only with `player=mux-player`. Mux Player shows captions by
 * default when the video has a text track, and `default-hidden-captions` starts them hidden.
 */
export function embedUrl(p: VideoProvider, id: string, start: number, origin: string, captions = true) {
  const t = Math.max(0, Math.floor(start));
  const v = encodeURIComponent(id);
  if (p === "youtube") {
    return `https://www.youtube-nocookie.com/embed/${v}?autoplay=1${captions ? "&cc_load_policy=1" : ""}&rel=0&playsinline=1&enablejsapi=1&start=${t}&origin=${encodeURIComponent(origin)}`;
  }
  if (p === "cloudflare") return `https://iframe.videodelivery.net/${v}?autoplay=true${captions ? "&defaultTextTrack=en" : ""}&startTime=${t}s`;
  return `https://player.mux.com/${v}?player=mux-player&autoplay=true&start-time=${t}${captions ? "" : "&default-hidden-captions=true"}`;
}
