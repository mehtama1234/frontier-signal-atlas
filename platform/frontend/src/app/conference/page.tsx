import rawConstellationData from "../../data/course-constellation.json";
import rawLandscapeData from "../../data/frontier-landscape.json";
import rawVisionMapData from "../../data/vision-map.json";
import {
  projectConferencePageData,
  type RawConstellationInput,
  type RawLandscapeInput,
  type RawVisionMapInput,
} from "../../components/conference/conferenceHelpers";
import ConferenceClientPage from "./ClientPage";

export const metadata = {
  title: "Conference Studio · Keynote Deck, 20-Topic Whitepapers & 2.5D Visuals · Frontier Signal Atlas",
  description:
    "Interactive 10-slide keynote presenter, 20-topic plain-language whitepaper reader with 5-Whys and Three-View triangulation, and 2.5D isometric limit cutaways.",
};

const CONFERENCE_PAGE_DATA = projectConferencePageData(
  rawConstellationData as RawConstellationInput,
  rawLandscapeData as RawLandscapeInput,
  rawVisionMapData as RawVisionMapInput,
);

export default function ConferenceStudioPage() {
  return <ConferenceClientPage data={CONFERENCE_PAGE_DATA} />;
}
