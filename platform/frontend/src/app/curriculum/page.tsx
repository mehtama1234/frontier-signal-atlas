import { REPO_COUNTS } from "../../lib/repoCounts";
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
    `Progressive 6-module first-principles syllabus organizing ${REPO_COUNTS.courseRepos} course repositories, ${REPO_COUNTS.mmlBriefs} Why-Ladder briefs, ${REPO_COUNTS.labs} interactive laptop labs, and ${REPO_COUNTS.topics} frontier topics across the 6 fundamental limits.`,
};

const CURRICULUM_PAGE_DATA = projectCurriculumPageData(
  rawConstellationData as RawCurriculumConstellationInput,
  rawLandscapeData as RawCurriculumLandscapeInput,
);

export default function CurriculumHubPage() {
  return <CurriculumClientPage data={CURRICULUM_PAGE_DATA} />;
}
