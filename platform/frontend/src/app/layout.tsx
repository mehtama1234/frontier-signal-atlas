import "@mehtama1234/signal-desk-ui/css/core.css";
import "@mehtama1234/signal-desk-ui/css/editor.css";
import "@mehtama1234/signal-desk-ui/css/finance.css";
import "@mehtama1234/signal-desk-ui/css/boards/EvSealed.css";
import Shell from "../components/Shell";
import "./style.css";

export const metadata = {
  title: "Signal-Desk Studio",
  description: "Frontier research and systems workbench",
};

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" data-theme="research-dark">
      <body>
        <Shell>{children}</Shell>
      </body>
    </html>
  );
}
