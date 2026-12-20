import fs from "fs";
import path from "path";
import DecksClientPage, { type DeckRecord } from "./ClientPage";

export const metadata = {
  title: "Conference Slide Decks · Frontier Signal Studio",
  description:
    "6 conference-ready big-picture slide decks (1 flagship keynote + 5 platform track talks) with 2.5D isometric plates, speaker notes, and signal-desk-ui presentation boards.",
};

export default function DecksPage() {
  const dataDir = path.join(process.cwd(), "src", "data");
  const dkJson = JSON.parse(fs.readFileSync(path.join(dataDir, "decks.json"), "utf-8"));
  const wpJson = JSON.parse(fs.readFileSync(path.join(dataDir, "whitepapers.json"), "utf-8"));
  const decks: DeckRecord[] = dkJson.decks ?? [];
  const limitCounts: Record<string, number> = wpJson.whitepapers?.[0]?.limit_counts ?? {};
  return <DecksClientPage decks={decks} limitCounts={limitCounts} />;
}
