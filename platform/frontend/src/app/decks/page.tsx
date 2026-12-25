import fs from "fs";
import path from "path";
import type { DeckRecord } from "./ClientPage";
import StageDecksHub from "../../components/stage/StageDecksHub";
import type { StageEdition, StageEditionsPayload } from "../../components/stage/types";

export const metadata = {
  title: "Distributable Stage Decks & Keynotes · Frontier Signal Studio",
  description:
    "Zero-background stage keynotes, investor strategy briefs, and conference track talks with live 16:9 stage, speaker notes, standalone HTML, editable .pptx downloads, and 16:9 PDF export.",
};

export default function DecksPage() {
  const dataDir = path.join(process.cwd(), "src", "data");
  const dkJson = JSON.parse(fs.readFileSync(path.join(dataDir, "decks.json"), "utf-8"));
  const wpJson = JSON.parse(fs.readFileSync(path.join(dataDir, "whitepapers.json"), "utf-8"));
  const legacyDecks: DeckRecord[] = dkJson.decks ?? [];
  const limitCounts: Record<string, number> = wpJson.whitepapers?.[0]?.limit_counts ?? {};

  const stagePath = path.join(dataDir, "stage-editions.json");
  let stageDecks: StageEdition[] = [];
  let visualPlates: Record<string, string> | undefined;
  if (fs.existsSync(stagePath)) {
    const stageJson: StageEditionsPayload = JSON.parse(fs.readFileSync(stagePath, "utf-8"));
    stageDecks = (stageJson.editions ?? []).filter((e) => e.kind === "keynote");
    visualPlates = stageJson.visualPlates;
  }

  return (
    <StageDecksHub
      stageDecks={stageDecks}
      legacyDecks={legacyDecks}
      limitCounts={limitCounts}
      visualPlates={visualPlates}
    />
  );
}
