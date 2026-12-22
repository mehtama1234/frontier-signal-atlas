import "@mehtama1234/signal-desk-ui/css/core.css";
import "@mehtama1234/signal-desk-ui/css/charts.css";
import "@mehtama1234/signal-desk-ui/css/agent.css";
import "@mehtama1234/signal-desk-ui/css/admin.css";
import "@mehtama1234/signal-desk-ui/css/story.css";
import "@mehtama1234/signal-desk-ui/css/editor.css";
import "@mehtama1234/signal-desk-ui/css/finance.css";
import "@mehtama1234/signal-desk-ui/css/flow/Architecture.css";
import "@mehtama1234/signal-desk-ui/css/exports.css";
import "@mehtama1234/signal-desk-ui/css/boards/EvSealed.css";
import "@mehtama1234/signal-desk-ui/css/boards/XrLimit.css";
import "@mehtama1234/signal-desk-ui/css/boards/CnBeforeAfter.css";
import Shell from "../components/Shell";
import "./signal-desk-tokens.css";
import "./style.css";

export const metadata = {
  title: "Signal-Desk Studio",
  description: "Frontier research and systems workbench",
  openGraph: {
    title: "Signal-Desk Studio · Frontier Signal Atlas",
    description:
      "Zero-background, evidence-pinned first-principles whitepapers, 16:9 stage keynotes, editable PPTX decks, and verifiable CPU labs.",
    type: "website",
    siteName: "Frontier Signal Atlas",
  },
  twitter: {
    card: "summary_large_image",
    title: "Signal-Desk Studio · Frontier Signal Atlas",
    description:
      "Zero-background, evidence-pinned first-principles whitepapers, 16:9 stage keynotes, editable PPTX decks, and verifiable CPU labs.",
  },
};

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" data-theme="research-light">
      <body>
        <Shell>{children}</Shell>
      </body>
    </html>
  );
}
