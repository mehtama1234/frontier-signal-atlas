import fs from "fs";
import path from "path";
import type { WhitepaperRecord } from "./ClientPage";
import StageWhitepapersHub from "../../components/stage/StageWhitepapersHub";
import type { StageEdition, StageEditionsPayload } from "../../components/stage/types";

export const metadata = {
  title: "First-Principles Whitepapers · Frontier Signal Studio",
  description:
    "21 zero-background, evidence-pinned Stage Whitepapers + 9 first-principles pillar compendiums with 2.5D isometric diagrams, 3–5 year horizon analyses, commercial opportunities, and standalone HTML/PDF export.",
};

export default function WhitepapersPage() {
  const dataDir = path.join(process.cwd(), "src", "data");
  const wpJson = JSON.parse(fs.readFileSync(path.join(dataDir, "whitepapers.json"), "utf-8"));
  const legacyWhitepapers: WhitepaperRecord[] = wpJson.whitepapers ?? [];
  const limitCounts: Record<string, number> = legacyWhitepapers[0]?.limit_counts ?? {};

  const stagePath = path.join(dataDir, "stage-editions.json");
  let stageWhitepapers: StageEdition[] = [];
  let visualPlates: Record<string, string> | undefined;
  if (fs.existsSync(stagePath)) {
    const stageJson: StageEditionsPayload = JSON.parse(fs.readFileSync(stagePath, "utf-8"));
    stageWhitepapers = (stageJson.editions ?? []).filter((e) => e.kind === "whitepaper");
    visualPlates = stageJson.visualPlates;
  }

  return (
    <StageWhitepapersHub
      stageWhitepapers={stageWhitepapers}
      legacyWhitepapers={legacyWhitepapers}
      limitCounts={limitCounts}
      visualPlates={visualPlates}
    />
  );
}
