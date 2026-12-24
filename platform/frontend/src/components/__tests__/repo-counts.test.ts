import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import constellation from "../../data/course-constellation.json";
import landscape from "../../data/frontier-landscape.json";
import taxonomy from "../../data/sota-taxonomy.json";
import { REPO_COUNTS, REPO_COUNTS_DATE } from "../../lib/repoCounts";

const repoCounts = JSON.parse(readFileSync(join(__dirname, "../../../../../data/repo-counts.json"), "utf-8"));

describe("REPO_COUNTS", () => {
  it("matches data/repo-counts.json", () => {
    expect(REPO_COUNTS_DATE).toBe(repoCounts.counted_on);
    expect(REPO_COUNTS.topics).toBe(repoCounts.topics);
    expect(REPO_COUNTS.trends).toBe(repoCounts.trends);
    expect(REPO_COUNTS.courseRepos).toBe(repoCounts.course_constellation_repos);
    expect(REPO_COUNTS.mmlBriefs).toBe(repoCounts.course_constellation_packets);
    expect(REPO_COUNTS.labs).toBe(repoCounts.course_constellation_labs);
    expect(REPO_COUNTS.landscapeSubtopics).toBe(repoCounts.landscape_subtopics);
  });

  it("matches the data files bundled with the frontend", () => {
    expect(REPO_COUNTS.courseRepos).toBe(constellation.summary.total_repos);
    expect(REPO_COUNTS.mmlBriefs).toBe(constellation.summary.total_packets);
    expect(REPO_COUNTS.labs).toBe(constellation.summary.total_labs);
    expect(REPO_COUNTS.landscapeSubtopics).toBe(landscape.summary.total_subtopics);
    expect(REPO_COUNTS.topics).toBe(taxonomy.theme_count);
    expect(REPO_COUNTS.trends).toBe(taxonomy.subtopic_count);
  });
});
