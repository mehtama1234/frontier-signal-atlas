import fs from "fs";
import path from "path";
import WhitepapersClientPage, { type WhitepaperRecord } from "./ClientPage";

export const metadata = {
  title: "First-Principles Whitepapers · Frontier Signal Studio",
  description:
    "9 evidence-pinned, plain-language SOTA whitepapers with deep 5-Whys, custom 2.5D isometric plates, and Zero-GPU verification.",
};

export default function WhitepapersPage() {
  const dataDir = path.join(process.cwd(), "src", "data");
  const wpJson = JSON.parse(fs.readFileSync(path.join(dataDir, "whitepapers.json"), "utf-8"));
  const whitepapers: WhitepaperRecord[] = wpJson.whitepapers ?? [];
  const limitCounts: Record<string, number> = whitepapers[0]?.limit_counts ?? {};
  return <WhitepapersClientPage whitepapers={whitepapers} limitCounts={limitCounts} />;
}
