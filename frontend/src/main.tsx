import { StrictMode } from "react";
import { createRoot, hydrateRoot } from "react-dom/client";
import { BrowserRouter, MemoryRouter } from "react-router";
import App from "./App";
import "./index.css";
import { track } from "./lib/analytics";
import { getAttribution } from "./lib/attribution";

const root = document.getElementById("root")!;
// Pages pre-rendered for one fixed route (the maintenance screen) ignore the real URL.
const fixedRoute = root.dataset.fixedRoute;
const app = (
  <StrictMode>
    {fixedRoute ? (
      <MemoryRouter initialEntries={[fixedRoute]}>
        <App />
      </MemoryRouter>
    ) : (
      <BrowserRouter>
        <App />
      </BrowserRouter>
    )}
  </StrictMode>
);
// Pre-rendered pages hydrate; the SPA shell (routes without pre-rendered HTML) renders fresh.
if (root.firstElementChild) hydrateRoot(root, app);
else createRoot(root).render(app);

getAttribution();
track("page_view");
