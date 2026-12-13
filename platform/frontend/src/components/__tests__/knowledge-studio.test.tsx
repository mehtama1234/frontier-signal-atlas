import { describe, expect, it } from "vitest";
import knowledgeData from "../../data/studio-knowledge.json";
import paperData from "../../data/paper-findings.json";
import landscapeData from "../../data/frontier-landscape.json";
import sotaData from "../../data/sota-landscape.json";

describe("Signal-Desk Studio Knowledge Bundle & Paper Registry", () => {
  it("bundles all discovered course repos (>= 19) with featured 3-layer MML packets", () => {
    expect(knowledgeData.total_course_repos).toBeGreaterThanOrEqual(19);
    expect(knowledgeData.courses.length).toBe(knowledgeData.total_course_repos);
    expect(knowledgeData.total_featured_packets).toBeGreaterThanOrEqual(80);
    for (const c of knowledgeData.courses) {
      expect(c.packets.length).toBeGreaterThanOrEqual(1);
      for (const p of c.packets) {
        expect(p.review_status).toBe("draft_awaiting_meaning_review");
        expect(p.claims_allowed).toBe(false);
        expect(p.layer_1.plain_answer.length).toBeGreaterThan(20);
        expect(p.layer_2.what_analogy_does_not_preserve.length).toBeGreaterThan(10);
      }
    }
  });

  it("includes MIT 14.12 verified labs (8/8 PASS) and Google Drive NotebookLM folder", () => {
    const gt = knowledgeData.courses.find((c) => c.repo === "mit-game-theory-concepts-research");
    expect(gt).toBeDefined();
    expect(gt!.verified_labs.length).toBe(8);
    expect(gt!.verified_labs.every((lb) => lb.passed)).toBe(true);
    expect(gt!.drive_folder_url).toContain("drive.google.com/drive/folders/");
  });

  it("maps all 16 paper findings across AgentOS, FabricOS, and AtlasOS with draft gates intact", () => {
    expect(paperData.papers.length).toBe(16);
    const owners = new Set(paperData.papers.map((p) => p.north_star_owner));
    expect(owners).toEqual(new Set(["AgentOS", "FabricOS", "AtlasOS"]));
    expect(paperData.papers.every((p) => p.claims_allowed === false)).toBe(true);
  });

  it("bundles the full-corpus search index (>= 700 packets) and inline deep surveys for MIT 14.12", () => {
    expect(knowledgeData.corpus_index.length).toBeGreaterThanOrEqual(700);
    const gt = knowledgeData.courses.find((c) => c.repo === "mit-game-theory-concepts-research");
    expect(gt).toBeDefined();
    const withSurveys = gt!.packets.filter(
      (p) => typeof p.deep_survey_md === "string" && p.deep_survey_md.length > 200
    );
    expect(withSurveys.length).toBeGreaterThanOrEqual(1);
  });

  it("enforces zero marketing clichés and zero circular result-words in Layer 1 and why_it_helps", () => {
    const banned = /\b(revolutionary|paradigm shift|state-of-the-art|holistic|unlocks|seamless|game-changer|synergy|more robust|more efficient|works better|better performance|higher accuracy|more scalable)\b/i;
    for (const c of knowledgeData.courses) {
      for (const p of c.packets) {
        expect(p.layer_1.plain_answer).not.toMatch(banned);
        expect(p.layer_3.why_it_helps).not.toMatch(banned);
      }
    }
  });

  it("maps all 20 SOTA frontier topics and 95 subtopics with populated research problems, solution approaches, and zero clichés", () => {
    expect(landscapeData.summary.total_topics).toBeGreaterThanOrEqual(20);
    expect(landscapeData.summary.total_subtopics).toBeGreaterThanOrEqual(95);
    for (const topic of landscapeData.topics) {
      for (const sub of topic.subtopics) {
        expect(sub.research_problem.length).toBeGreaterThan(15);
        expect(sub.plain_answer.length).toBeGreaterThan(15);
        expect(sub.solution_approach.length).toBeGreaterThan(15);
        expect(sub.plain_language_audit.cliche_count).toBe(0);
        expect(sub.plain_language_audit.circular_why_count).toBe(0);
        expect(sub.plain_language_audit.has_sha256).toBe(true);
        expect(sub.plain_language_audit.has_disproof_test).toBe(true);
      }
    }
  });

  it("bundles the SOTA Landscape (20 themes, 95 subtopics) with research problems, 3-lens solutions, and zero cliches", () => {
    expect(sotaData.summary.total_themes).toBe(20);
    expect(sotaData.summary.total_subtopics).toBe(95);
    for (const th of sotaData.themes) {
      expect(th.subtopics.length).toBeGreaterThanOrEqual(1);
      for (const s of th.subtopics) {
        expect(s.research_problem.length).toBeGreaterThan(20);
        expect(s.solution_approaches.academia.length).toBeGreaterThan(20);
        expect(s.solution_approaches.industrial_lab.length).toBeGreaterThan(20);
        expect(s.solution_approaches.industry.length).toBeGreaterThan(20);
        expect(s.why_ladder.disproof_test.length).toBeGreaterThan(10);
        expect(s.claims_allowed).toBe(false);
      }
    }
  });
});
