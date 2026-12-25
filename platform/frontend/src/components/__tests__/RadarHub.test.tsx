import { describe, expect, it } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import RadarHub from "../../app/radar/RadarHub";

describe("RadarHub", () => {
  it("filters 2027-2031 opportunities by limit and searches cross-course records", () => {
    render(
      <RadarHub
        opportunities={[
          {
            id: "o1",
            course: "AI for Systems",
            horizon: "2027-2029",
            limit: "incentive_or_proxy_gap",
            title: "Verification & Fleet Migration Factories",
            thesis: "Cut cloud bills with borrow-checker pipelines.",
            disproof: "Verify >90% first-pass merge rate on 500 services.",
            href: "https://mehtama1234.github.io/ai-for-systems-unified-concepts-research/",
          },
          {
            id: "o2",
            course: "AI for Biology",
            horizon: "2028-2031",
            limit: "sample_support",
            title: "Closed-Loop Wet-Lab Binder Triage",
            thesis: "Combine co-folding with robotic assays.",
            disproof: "Validate top-50 binders in physical assays.",
            href: "https://mehtama1234.github.io/ai-for-biology-virtual-cells-and-drug-discovery-concepts-research/",
          },
        ]}
        records={[
          {
            id: "r1",
            type: "lab",
            type_label: "Verified Lab",
            course_slug: "mit-65940",
            course_short: "MIT 6.5940",
            title: "NVFP4 W4A4 Compression Lab",
            limit: "boundary_constraint",
            summary: "4-bit floating-point calibration.",
            arxiv_ids: ["2501.00001"],
            href: "https://mehtama1234.github.io/mit-65940-efficient-ai-concepts-research/",
            github_url: "https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research",
          },
        ]}
        courses={[{ slug: "mit-65940", short: "MIT 6.5940" }]}
        fleetRepos={[
          {
            slug: "mit-65940",
            title: "MIT 6.5940 Efficient AI",
            github_url: "https://github.com/mehtama1234/mit-65940-efficient-ai-concepts-research",
            packet_count: 12,
            lab_count: 12,
            linkedin_posts: 76,
            frontier_briefs: 3,
            surfaces: { portal: "https://mehtama1234.github.io/mit-65940-efficient-ai-concepts-research/" },
          },
        ]}
        counts={{ courses: 8, records: 316, arxiv_papers: 74 }}
      />
    );

    expect(screen.getByText("Five-Year Outlook (2027–2031)")).toBeTruthy();
    expect(screen.getByText("Commercial Opportunities & Cross-Domain Search")).toBeTruthy();
    expect(screen.getByTestId("radar-draft-footer").textContent).toContain("awaiting human sign-off");

    expect(screen.getByText("Verification & Fleet Migration Factories")).toBeTruthy();
    expect(screen.getByText("Closed-Loop Wet-Lab Binder Triage")).toBeTruthy();

    fireEvent.click(screen.getByRole("button", { name: "sample_support" }));
    expect(screen.queryByText("Verification & Fleet Migration Factories")).toBeNull();
    expect(screen.getByText("Closed-Loop Wet-Lab Binder Triage")).toBeTruthy();

    fireEvent.click(screen.getByRole("tab", { name: /Cross-Course Master Search/i }));
    fireEvent.click(screen.getByRole("tab", { name: /Course Desk Launcher/i }));
    expect(screen.getByText("MIT 6.5940 Efficient AI")).toBeTruthy();
  });
});
