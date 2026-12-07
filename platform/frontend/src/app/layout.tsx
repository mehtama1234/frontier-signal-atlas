import Shell from "../components/Shell";
import "./signal-desk-tokens.css";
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
