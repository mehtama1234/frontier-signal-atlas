import fs from "node:fs";
import path from "node:path";
import type { StageEditionsPayload } from "../../components/stage/types";
import StartupPatentLandscape, {
  type StartupLandscapeData,
} from "./StartupPatentLandscape";

export const metadata = {
  title: "Startup Landscape, White Spaces & Patent Map · Frontier Signal Studio",
  description:
    "Interactive 6-vertical explorer for investors, founders, and enterprise leaders: SOTA frontier, startup archetypes with crowding levels, underserved white spaces, plain unit economics, verified CPC patent maps, and 3–5 year disproof tests.",
};

const FALLBACK_DATA: StartupLandscapeData = {
  review_status: "draft_awaiting_meaning_review",
  claims_allowed: false,
  verticals: [],
};

const GALLERY_PLATE_KEYS = [
  "whitespace_matrix",
  "patent_heatmap",
  "unit_economics_waterfall",
  "horizon_roadmap",
  "diagram_build_vs_buy_moat",
  "six_limits_radar",
];

export default function StartupsPage() {
  const dataDir = path.join(process.cwd(), "src", "data");
  const landscapePath = path.join(dataDir, "startup-patent-landscape.json");
  const stagePath = path.join(dataDir, "stage-editions.json");

  let data: StartupLandscapeData = FALLBACK_DATA;
  let dataSynced = false;
  if (fs.existsSync(landscapePath)) {
    try {
      data = JSON.parse(
        fs.readFileSync(landscapePath, "utf-8")
      ) as StartupLandscapeData;
      dataSynced = true;
    } catch {
      data = FALLBACK_DATA;
      dataSynced = false;
    }
  }

  let visualPlates: Record<string, string> | undefined;
  if (fs.existsSync(stagePath)) {
    try {
      const stageJson = JSON.parse(
        fs.readFileSync(stagePath, "utf-8")
      ) as StageEditionsPayload;
      if (stageJson.visualPlates) {
        const neededKeys = new Set<string>(GALLERY_PLATE_KEYS);
        for (const v of data.verticals ?? []) {
          if (v.visual_plate) neededKeys.add(v.visual_plate);
        }
        const subset: Record<string, string> = {};
        for (const key of neededKeys) {
          if (stageJson.visualPlates[key]) {
            subset[key] = stageJson.visualPlates[key];
          }
        }
        if (Object.keys(subset).length > 0) {
          visualPlates = subset;
        }
      }
    } catch {
      visualPlates = undefined;
    }
  }

  return (
    <StartupPatentLandscape
      data={data}
      visualPlates={visualPlates}
      dataSynced={dataSynced}
    />
  );
}
