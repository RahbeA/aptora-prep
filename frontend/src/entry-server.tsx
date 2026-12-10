import { StrictMode } from "react";
import { renderToString } from "react-dom/server";
import App from "./App";
import { pages } from "./routes";

export { pages };

export const render = (path = "/") =>
  renderToString(
    <StrictMode>
      <App path={path} />
    </StrictMode>,
  );
