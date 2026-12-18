import { createContext } from "react";

/** True inside the signed-in app frame (AppShell), so shared pages such as the 404 can drop the public header. */
export const InShell = createContext(false);
