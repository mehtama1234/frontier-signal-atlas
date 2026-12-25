import { describe, expect, it } from "vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import StartupPatentLandscape, {
  type StartupLandscapeData,
} from "../../app/startups/StartupPatentLandscape";
import StageDeckShowcase from "../stage/StageDeckShowcase";
import StageWhitepaperReader from "../stage/StageWhitepaperReader";
import type { StageEdition } from "../stage/types";

const MOCK_DATA: StartupLandscapeData = {
  review_status: "draft_awaiting_meaning_review",
  claims_allowed: false,
  generated_date: "2026-12-25",
  verticals: [
    {
      id: "energy-cooling-800vdc",
      name: "Energy, 800 VDC Power & Liquid Cooling",
      visual_plate: "iso_energy_800vdc",
      fundamental_limit: "boundary_constraint",
      sota_summary:
        "Rack power rose from 16 kW to 27 kW while socketed GB300 trays raise quick-disconnect counts to 195,636 per 100 MW.",
      problems_solved: [
        "Air cooling fails above high rack densities, requiring liquid plates and 800 VDC power buses.",
      ],
      startup_archetypes: [
        {
          archetype: "Direct-to-Chip Cold Plate Vendors",
          unique_value_proposition: "Custom copper cold plates for AI chip packages.",
          crowding: "high",
        },
        {
          archetype: "Automated Leak Telemetry & Coupling Qualification",
          unique_value_proposition:
            "Continuous pressure-drop sensing across 195,636 socketed joints.",
          crowding: "low",
        },
      ],
      white_spaces: [
        "Automated leak detection avoiding $200,000 per 4-hour coolant outage.",
      ],
      patent_landscape: {
        cpc_classes: ["H05K 7/20", "H02J 1/00"],
        incumbent_thicket: "CoolIT 100+ patents and 4-vendor coupling oligopoly.",
        open_ip_whitespace:
          "Software-defined thermal load shedding and cross-vendor coupling wear telemetry.",
        verified_references: [
          "CPC H05K 7/20 (Cooling of electronic enclosures)",
          "CPC H02J 1/00 (DC distribution networks)",
        ],
      },
      horizon_3_to_5_years:
        "2027-2028: 800 VDC buses move into standard 100 MW builds.",
      disproof_test:
        "If 100 MW AI halls stay air-cooled below 30 kW per rack, the coupling thesis is disproved.",
    },
    {
      id: "autonomous-software-factories",
      name: "Autonomous Software Factories & Execution Security",
      visual_plate: "iso_software_factory",
      fundamental_limit: "incentive_or_proxy_gap",
      sota_summary:
        "Prompt-memory caching cuts multi-turn agent sessions from $22.88 down to $2.36.",
      problems_solved: [
        "Coding agents game weak test suites unless isolated by hidden compliance tests.",
      ],
      startup_archetypes: [
        {
          archetype: "Hosted Sandboxed Coding Runners",
          unique_value_proposition: "Isolated container workspaces for cloud builds.",
          crowding: "medium",
        },
      ],
      white_spaces: [
        "Per-action cryptographic authority tokens and replay-safe tool ledgers.",
      ],
      patent_landscape: {
        cpc_classes: ["G06F 21/53", "H04L 9/32"],
        incumbent_thicket: "Hyperscaler filings in virtual sandboxes (CPC G06F 21/53).",
        open_ip_whitespace:
          "Short-lived least-privilege capability delegation for multi-step agents.",
        verified_references: ["US12293272B1 (May 2025, CPC G06N 20/00)"],
      },
      horizon_3_to_5_years:
        "2027-2028: CI pipelines mandate cryptographic scopes and sub-$3 cached sessions.",
      disproof_test:
        "If unrestricted coding agents match sandboxed agents on zero-incident merges, security gates are unnecessary.",
    },
  ],
};

const MOCK_PLATES: Record<string, string> = {
  whitespace_matrix: '<svg data-plate="whitespace_matrix"><text>White-Space Matrix SVG</text></svg>',
  patent_heatmap: '<svg data-plate="patent_heatmap"><text>Patent Heatmap SVG</text></svg>',
  unit_economics_waterfall:
    '<svg data-plate="unit_economics_waterfall"><text>Unit Economics SVG</text></svg>',
  horizon_roadmap: '<svg data-plate="horizon_roadmap"><text>Horizon Roadmap SVG</text></svg>',
  diagram_build_vs_buy_moat:
    '<svg data-plate="diagram_build_vs_buy_moat"><text>Build vs Buy SVG</text></svg>',
  six_limits_radar: '<svg data-plate="six_limits_radar"><text>Six Hard Walls SVG</text></svg>',
};

describe("StartupPatentLandscape", () => {
  it("renders clean human header, quiet provenance footer, export links, CPC patent codes, and filters by vertical and crowding", () => {
    render(<StartupPatentLandscape data={MOCK_DATA} visualPlates={MOCK_PLATES} />);

    // Clean human header and quiet bottom provenance footer
    expect(screen.getByText("Industry & Startup Outlook")).toBeTruthy();
    expect(screen.getByText("Where AI Breaks — And Where Real Companies Win")).toBeTruthy();
    expect(screen.getByTestId("provenance-footer").textContent).toContain("awaiting human sign-off");
    expect(
      screen.getByRole("link", { name: /Master Conference Deck \(HTML\)/i }).getAttribute("href")
    ).toBe("/stage/decks/05-frontier-startup-whitespace-and-patent-deck.html");
    expect(
      screen.getByRole("link", { name: /Download Deck \(\.pptx\)/i }).getAttribute("href")
    ).toBe("/stage/pptx/05-frontier-startup-whitespace-and-patent-deck.pptx");
    expect(
      screen.getByRole("link", { name: /Conference Deck \(PDF\)/i }).getAttribute("href")
    ).toBe("/stage/pdf/05-frontier-startup-whitespace-and-patent-deck.pdf");
    expect(
      screen.getByRole("link", { name: /Executive Whitepaper \(HTML\)/i }).getAttribute("href")
    ).toBe("/stage/whitepapers/05-startup-landscape-whitespace-and-patent-whitepaper.html");

    // CPC patent badges and thicket/open IP sections
    expect(screen.getByText("CPC H05K 7/20")).toBeTruthy();
    expect(screen.getByText("CPC G06F 21/53")).toBeTruthy();
    expect(screen.getByText(/CoolIT 100\+ patents/i)).toBeTruthy();
    expect(screen.getByText(/Short-lived least-privilege capability delegation/i)).toBeTruthy();

    // Both verticals visible initially
    expect(screen.getByTestId("vertical-card-energy-cooling-800vdc")).toBeTruthy();
    expect(screen.getByTestId("vertical-card-autonomous-software-factories")).toBeTruthy();

    // Filter by vertical
    fireEvent.click(
      screen.getByRole("button", { name: "Energy, 800 VDC Power & Liquid Cooling" })
    );
    expect(screen.getByTestId("vertical-card-energy-cooling-800vdc")).toBeTruthy();
    expect(screen.queryByTestId("vertical-card-autonomous-software-factories")).toBeNull();

    // Reset vertical filter and filter by crowding = Low
    fireEvent.click(screen.getByRole("button", { name: /All Verticals/i }));
    fireEvent.click(screen.getByRole("button", { name: "Low" }));
    expect(screen.getByTestId("vertical-card-energy-cooling-800vdc")).toBeTruthy();
    expect(screen.queryByTestId("vertical-card-autonomous-software-factories")).toBeNull();
    expect(screen.getByText("Automated Leak Telemetry & Coupling Qualification")).toBeTruthy();
    expect(screen.queryByText("Direct-to-Chip Cold Plate Vendors")).toBeNull();
  });

  it("switches all 6 Visual Intelligence Gallery SVG tabs and opens Expand Plate lightbox", () => {
    render(<StartupPatentLandscape data={MOCK_DATA} visualPlates={MOCK_PLATES} />);

    expect(screen.getByTestId("gallery-plate-whitespace_matrix")).toBeTruthy();
    expect(screen.getByText("White-Space Matrix SVG")).toBeTruthy();

    fireEvent.click(screen.getByRole("tab", { name: "Patent Density & Open Room" }));
    expect(screen.getByTestId("gallery-plate-patent_heatmap")).toBeTruthy();
    expect(screen.getByText("Patent Heatmap SVG")).toBeTruthy();

    fireEvent.click(screen.getByRole("tab", { name: "Plain-Math Cost Drops" }));
    expect(screen.getByTestId("gallery-plate-unit_economics_waterfall")).toBeTruthy();

    fireEvent.click(screen.getByRole("tab", { name: "2026–2031 Milestones" }));
    expect(screen.getByTestId("gallery-plate-horizon_roadmap")).toBeTruthy();

    fireEvent.click(screen.getByRole("tab", { name: "Build vs. Buy Value Stack" }));
    expect(screen.getByTestId("gallery-plate-diagram_build_vs_buy_moat")).toBeTruthy();
    expect(screen.getByText("Build vs Buy SVG")).toBeTruthy();

    fireEvent.click(screen.getByRole("tab", { name: "Six Hard Walls" }));
    expect(screen.getByTestId("gallery-plate-six_limits_radar")).toBeTruthy();
    expect(screen.getByText("Six Hard Walls SVG")).toBeTruthy();

    fireEvent.click(screen.getByRole("button", { name: /Expand Plate/i }));
    expect(screen.getByRole("dialog")).toBeTruthy();
    fireEvent.click(screen.getByRole("button", { name: /Close expanded plate/i }));
    expect(screen.queryByRole("dialog")).toBeNull();
  });

  it("renders a graceful fallback banner when dataset is not yet synced", () => {
    render(
      <StartupPatentLandscape
        data={{
          review_status: "draft_awaiting_meaning_review",
          claims_allowed: false,
          verticals: [],
        }}
        dataSynced={false}
      />
    );
    expect(screen.getByTestId("startup-landscape-fallback")).toBeTruthy();
  });
});

describe("Stage visualPlates integration", () => {
  const sampleEdition: StageEdition = {
    slug: "05-frontier-startup-whitespace-and-patent-deck",
    kind: "keynote",
    title: "Startup Landscape & Patent Map",
    subtitle: "6-Vertical Investor Brief",
    topicNumber: null,
    primaryLimit: "boundary_constraint",
    visualPlateId: "whitespace_matrix",
    reviewStatus: "draft_awaiting_meaning_review",
    claimsAllowed: false,
    sections: [
      {
        id: "sec-1",
        heading: "1. Start From Zero",
        body: "Plain language overview.",
        subsections: [],
        hasHorizon: false,
        hasCommercial: false,
      },
      {
        id: "sec-2",
        heading: "2. Deep Analysis",
        body: "Mechanism breakdown.",
        subsections: [],
        hasHorizon: false,
        hasCommercial: false,
      },
      {
        id: "sec-3",
        heading: "3. Evidence & Unit Economics",
        body: "Measured lab numbers.",
        subsections: [],
        hasHorizon: false,
        hasCommercial: false,
      },
      {
        id: "sec-4",
        heading: "4. Next 3–5 Years & Commercial Opportunities",
        body: "Deployment roadmap.",
        subsections: [],
        hasHorizon: true,
        hasCommercial: true,
      },
    ],
    slides: [
      {
        index: 0,
        title: "Six Verticals & Open White Space",
        bullets: ["195,636 socketed couplings per 100 MW"],
        visualCue: "White-space matrix",
        visualPlateId: "whitespace_matrix",
        speakerNotes: "Walk through crowding vs. open white spaces.",
      },
    ],
    evidencePins: [],
    sourceFile: "docs/stage/05-frontier-startup-whitespace-and-patent-deck.md",
    wordCount: 420,
    htmlUrl: "/stage/decks/05-frontier-startup-whitespace-and-patent-deck.html",
    pptxUrl: "/stage/pptx/05-frontier-startup-whitespace-and-patent-deck.pptx",
    pdfUrl: "/stage/pdf/05-frontier-startup-whitespace-and-patent-deck.pdf",
  };

  it("renders 2-column SVG plate with Expand Plate lightbox in StageDeckShowcase", () => {
    render(<StageDeckShowcase editions={[sampleEdition]} visualPlates={MOCK_PLATES} />);
    expect(screen.getByTestId("stage-slide-visual-plate")).toBeTruthy();
    expect(screen.getByText("White-Space Matrix SVG")).toBeTruthy();
    fireEvent.click(screen.getByRole("button", { name: /Expand Plate/i }));
    expect(screen.getByRole("dialog")).toBeTruthy();
  });

  it("renders handcrafted SVG plate and multiple inline sectionPlates in StageWhitepaperReader", () => {
    const { rerender } = render(
      <StageWhitepaperReader
        editions={[
          {
            ...sampleEdition,
            kind: "whitepaper",
            sectionPlates: [
              "whitespace_matrix",
              "unit_economics_waterfall",
              "horizon_roadmap",
            ],
          },
        ]}
        visualPlates={MOCK_PLATES}
      />
    );
    expect(screen.getByTestId("whitepaper-visual-plate")).toBeTruthy();
    expect(screen.getByText("White-Space Matrix SVG")).toBeTruthy();
    expect(screen.getByTestId("whitepaper-inline-plate-unit_economics_waterfall")).toBeTruthy();
    expect(screen.getByTestId("whitepaper-inline-plate-horizon_roadmap")).toBeTruthy();

    rerender(
      <StageWhitepaperReader
        editions={[
          {
            ...sampleEdition,
            kind: "whitepaper",
            visualPlateId: undefined,
            sectionPlates: undefined,
          },
        ]}
        visualPlates={MOCK_PLATES}
      />
    );
    expect(screen.queryByTestId("whitepaper-visual-plate")).toBeNull();
  });
});
