import rawLandscapeData from "../../data/frontier-landscape.json";
import {
  projectLandscapeDataset,
  type LandscapeDataset,
} from "../../components/landscape/landscapeHelpers";
import ClientPage from "./ClientPage";

export const metadata = {
  title: "Frontier Landscape · Everyday Problems, Fixes & Physical Limits · Signal-Desk Studio",
  description:
    "Source-pinned map of AI and systems frontier problems, design changes, university theory vs. lab recipes vs. production reality, and the physical limits that govern them.",
};

const LANDSCAPE_DATA = projectLandscapeDataset(rawLandscapeData as LandscapeDataset);

export default function LandscapePage() {
  return <ClientPage data={LANDSCAPE_DATA} />;
}
