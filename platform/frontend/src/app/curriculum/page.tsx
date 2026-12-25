import rawConstellationData from "../../data/course-constellation.json";
import rawLandscapeData from "../../data/frontier-landscape.json";
import {
  projectCurriculumPageData,
  type RawCurriculumConstellationInput,
  type RawCurriculumLandscapeInput,
} from "../../components/curriculum/curriculumHelpers";
import CurriculumClientPage from "./ClientPage";

export const metadata = {
  title: "First-Principles Curriculum · Step-by-Step Study Path · Frontier Signal Atlas",
  description:
    "Progressive first-principles syllabus organizing foundational courses, plain-language proofs, laptop-reproducible labs, and frontier problems across six hard physical and data limits.",
};

const CURRICULUM_PAGE_DATA = projectCurriculumPageData(
  rawConstellationData as RawCurriculumConstellationInput,
  rawLandscapeData as RawCurriculumLandscapeInput,
);

export default function CurriculumHubPage() {
  return <CurriculumClientPage data={CURRICULUM_PAGE_DATA} />;
}
