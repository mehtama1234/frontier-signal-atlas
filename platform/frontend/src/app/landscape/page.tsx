import { REPO_COUNTS } from "../../lib/repoCounts";
import rawLandscapeData from "../../data/frontier-landscape.json";
import {
  projectLandscapeDataset,
  type LandscapeDataset,
} from "../../components/landscape/landscapeHelpers";
import ClientPage from "./ClientPage";

export const metadata = {
  title: `Frontier Landscape · ${REPO_COUNTS.topics} Topics & ${REPO_COUNTS.landscapeSubtopics} Subtopics · Signal-Desk Studio`,
  description: `Complete source-pinned map of ${REPO_COUNTS.topics} AI & systems frontier topics, ${REPO_COUNTS.landscapeSubtopics} subtopics, core research problems, solution approaches, 3-Lens triangulation, and fundamental limits.`,
};

const LANDSCAPE_DATA = projectLandscapeDataset(rawLandscapeData as LandscapeDataset);

export default function LandscapePage() {
  return <ClientPage data={LANDSCAPE_DATA} />;
}
