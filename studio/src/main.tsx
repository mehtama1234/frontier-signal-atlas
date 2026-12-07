import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "./sd-ui/tokens.css";
import "./sd-ui/base.css";
import "./styles/studio.css";
import { App } from "./App";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
