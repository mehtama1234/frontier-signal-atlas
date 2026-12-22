import constellationData from "../../data/course-constellation.json";
import landscapeData from "../../data/frontier-landscape.json";
import type { FloorPageData } from "../../components/floor/floorData";
import ClientPage from "./ClientPage";

export const metadata = {
  title: "Platform Floor (S2S Drawing Set) · Signal-Desk Studio",
  description: "Sense-to-Silicon 2.5D architectural floor model, Breadth x Depth coverage matrix across 20 frontier topics & 5 hardware families, and file-and-line evidence register.",
};

function buildFloorPageData(): FloorPageData {
  const repoLabCounts: Record<string, number> = {};
  for (const repo of constellationData.repos) {
    repoLabCounts[repo.name] = repo.labs_count;
  }

  return {
    constellationSummary: {
      total_repos: constellationData.summary.total_repos,
      total_packets: constellationData.summary.total_packets,
      total_labs: constellationData.summary.total_labs,
      deep_surveys_count: constellationData.summary.deep_surveys_count,
    },
    repoLabCounts,
    landscapeSummary: {
      total_topics: landscapeData.summary.total_topics,
      total_subtopics: landscapeData.summary.total_subtopics,
      limit_counts: landscapeData.summary.limit_counts,
    },
    topics: landscapeData.topics.map((topic) => ({
      id: topic.id,
      title: topic.title,
      subtopic_count: topic.subtopic_count,
      limits: topic.limits,
      subtopics: topic.subtopics.map((sub) => ({
        slug: sub.slug,
        title: sub.title,
        fundamental_limit: sub.fundamental_limit,
        anchor_repo: sub.anchor_repo,
        claims_allowed: sub.claims_allowed,
        source_sha256: sub.source_sha256,
        research_problem: sub.research_problem,
        solution_approach: sub.solution_approach,
      })),
    })),
  };
}

export default function FloorPage() {
  const floorData = buildFloorPageData();
  return <ClientPage data={floorData} />;
}
