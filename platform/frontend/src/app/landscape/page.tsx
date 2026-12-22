import rawLandscapeData from "../../data/frontier-landscape.json";
import {
  projectLandscapeDataset,
  type LandscapeDataset,
} from "../../components/landscape/landscapeHelpers";
import ClientPage from "./ClientPage";

export const metadata = {
  title: "Frontier Landscape · 20 Topics & 95 Subtopics · Signal-Desk Studio",
  description: "Complete source-pinned map of 20 AI & systems frontier topics, 95 subtopics, core research problems, solution approaches, 3-Lens triangulation, and fundamental limits.",
};

const LANDSCAPE_DATA = projectLandscapeDataset(rawLandscapeData as LandscapeDataset);

export default function LandscapePage() {
  return <ClientPage data={LANDSCAPE_DATA} />;
}
