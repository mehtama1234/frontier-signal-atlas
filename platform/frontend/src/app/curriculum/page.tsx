import rawConstellationData from "../../data/course-constellation.json";
import rawLandscapeData from "../../data/frontier-landscape.json";
import {
  projectCurriculumPageData,
  type RawCurriculumConstellationInput,
  type RawCurriculumLandscapeInput,
} from "../../components/curriculum/curriculumHelpers";
import CurriculumClientPage from "./ClientPage";

export const metadata = {
  title: "First-Principles Curriculum · 6 Progressive Modules · Frontier Signal Atlas",
  description:
    "Progressive 6-module first-principles syllabus organizing 44 course repositories, 582 Why-Ladder briefs, 378 Zero-GPU labs, and 20 frontier topics across the 6 fundamental limits.",
};

const CURRICULUM_PAGE_DATA = projectCurriculumPageData(
  rawConstellationData as RawCurriculumConstellationInput,
  rawLandscapeData as RawCurriculumLandscapeInput,
);

export default function CurriculumHubPage() {
  return <CurriculumClientPage data={CURRICULUM_PAGE_DATA} />;
}
