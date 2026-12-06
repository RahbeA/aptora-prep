import { useEffect, useState } from "react";
import { api } from "./api";

/** Public Firebase web config, served by the backend so it isn't baked into the build. */
type FirebaseConfig = { apiKey: string; authDomain: string; projectId: string; appId: string };

let configPromise: Promise<FirebaseConfig | null> | null = null;
export function googleConfig() {
  configPromise ??= api<{ google: FirebaseConfig | null }>("auth/providers/")
    .then((r) => r.google)
    .catch(() => {
      configPromise = null; // try again next time
      return null;
    });
  return configPromise;
}

/** True once we know the server has Google sign-in set up; false while loading or when it doesn't. */
export function useGoogleAvailable() {
  const [ok, setOk] = useState(false);
  useEffect(() => {
    let live = true;
    void googleConfig().then((c) => {
      if (!live || !c) return;
      setOk(true);
      // Load the SDK ahead of the click so the popup opens straight from it (Safari blocks late popups).
      void loadFirebase(c).catch(() => undefined);
    });
    return () => void (live = false);
  }, []);
  return ok;
}

export class GoogleCancelled extends Error {}

type FirebaseKit = { auth: import("firebase/auth").Auth; mod: typeof import("firebase/auth") };
let ready: FirebaseKit | null = null;
let authPromise: Promise<FirebaseKit> | null = null;
function loadFirebase(config: FirebaseConfig) {
  authPromise ??= (async () => {
    // Loaded only when someone clicks the button, so the SDK stays out of the main bundle.
    const [{ initializeApp }, { initializeAuth, inMemoryPersistence, browserPopupRedirectResolver }] = await Promise.all([
      import("firebase/app"),
      import("firebase/auth"),
    ]);
    const mod = await import("firebase/auth");
    const app = initializeApp(config);
    // In-memory: Firebase never keeps its own session. Django's session cookie is the only login.
    const auth = initializeAuth(app, { persistence: inMemoryPersistence, popupRedirectResolver: browserPopupRedirectResolver });
    ready = { auth, mod };
    return ready;
  })().catch((e) => {
    authPromise = null;
    throw e;
  });
  return authPromise;
}

const CANCEL_CODES = new Set(["auth/popup-closed-by-user", "auth/cancelled-popup-request", "auth/user-cancelled"]);

/** Opens the Google account picker and returns a Firebase ID token for the backend to verify. */
export async function googleIdToken(): Promise<string> {
  let kit = ready; // normally preloaded, so nothing is awaited before the popup opens
  if (!kit) {
    const config = await googleConfig();
    if (!config) throw new Error("Google sign-in isn't available right now.");
    kit = await loadFirebase(config);
  }
  const { auth, mod: { GoogleAuthProvider, signInWithPopup, signOut } } = kit;
  const provider = new GoogleAuthProvider();
  provider.setCustomParameters({ prompt: "select_account" });
  try {
    const cred = await signInWithPopup(auth, provider);
    const token = await cred.user.getIdToken();
    await signOut(auth).catch(() => undefined);
    return token;
  } catch (e) {
    const code = (e as { code?: string }).code ?? "";
    if (CANCEL_CODES.has(code)) throw new GoogleCancelled();
    if (code === "auth/popup-blocked") {
      // Redirect is not used: Firebase is in-memory (Django holds the session) and AUTH_DOMAIN is
      // *.firebaseapp.com, so signInWithRedirect would lose state and fail in browsers that block
      // third-party storage. Ask the student to allow the popup instead.
      throw new Error("Your browser blocked the Google window. Allow pop-ups for this site and try again.");
    }
    if (code === "auth/unauthorized-domain") throw new Error("Google sign-in isn't set up for this web address yet.");
    if (code === "auth/network-request-failed") throw new Error("Couldn't reach Google. Check your connection and try again.");
    throw new Error("Google sign-in didn't go through. Please try again.");
  }
}
