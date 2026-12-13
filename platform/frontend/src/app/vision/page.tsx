import rawVisionData from "../../data/vision-map.json";
import rawBetResultsData from "../../data/bet-results.json";
import rawAcademyData from "../../data/course-academy.json";
import rawConstellationVisionary from "../../data/course-constellation-visionary.json";
import {
  projectVisionPageData,
  type RawAcademyData,
  type RawBetResultsData,
  type RawConstellationVisionaryData,
  type RawVisionMapData,
} from "../../components/vision/visionHelpers";
import VisionClientPage from "./ClientPage";

const VISION_PAGE_DATA = projectVisionPageData(
  rawVisionData as RawVisionMapData,
  rawBetResultsData as RawBetResultsData,
  rawAcademyData as RawAcademyData,
  rawConstellationVisionary as RawConstellationVisionaryData,
);

export default function VisionaryNorthStarPage() {
  return <VisionClientPage data={VISION_PAGE_DATA} />;
}
