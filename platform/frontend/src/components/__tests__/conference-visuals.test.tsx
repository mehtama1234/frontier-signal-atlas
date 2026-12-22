import React from "react";
import { afterEach, describe, expect, it } from "vitest";
import { cleanup, render, screen, within } from "@testing-library/react";
import { IsometricTopicIllustration } from "../conference/IsometricTopicIllustration";
import { ConferenceCharts } from "../conference/ConferenceCharts";

afterEach(() => {
  cleanup();
});

const ALL_LIMITS = [
  "waiting_or_movement",
  "information",
  "feedback_or_delay",
  "sample_support",
  "boundary_constraint",
  "incentive_or_proxy_gap",
] as const;

const BANNED_CLICHES =
  /\b(revolutionary|paradigm shift|state-of-the-art|holistic|unlocks|seamless|game-changer|synergy)\b/i;

describe("IsometricTopicIllustration", () => {
  it("renders valid 2.5D isometric SVGs with distinct titles and captions for all 6 fundamental limits", () => {
    const seenTitles = new Set<string>();
    const seenCaptions = new Set<string>();

    for (const limit of ALL_LIMITS) {
      const { unmount } = render(<IsometricTopicIllustration limit={limit} />);

      const figure = screen.getByTestId("isometric-topic-illustration");
      expect(figure.getAttribute("data-limit")).toBe(limit);

      const svg = within(figure).getByRole("img");
      expect(svg.tagName.toLowerCase()).toBe("svg");

      // Genuine 3D isometric faces use SVG polygons
      const polygons = svg.querySelectorAll("polygon");
      expect(polygons.length).toBeGreaterThanOrEqual(6);

      const titleEl = svg.querySelector("title");
      expect(titleEl).not.toBeNull();
      const titleText = titleEl!.textContent?.trim() ?? "";
      expect(titleText.length).toBeGreaterThan(15);
      seenTitles.add(titleText);

      const captionEl = figure.querySelector("figcaption");
      expect(captionEl).not.toBeNull();
      const captionText = captionEl!.textContent?.trim() ?? "";
      expect(captionText.length).toBeGreaterThan(15);
      seenCaptions.add(captionText);

      // Enforce zero marketing clichés
      expect(figure.textContent ?? "").not.toMatch(BANNED_CLICHES);

      unmount();
    }

    expect(seenTitles.size).toBe(6);
    expect(seenCaptions.size).toBe(6);
  });

  it("falls back gracefully to waiting_or_movement for unknown or empty limit strings", () => {
    const { rerender } = render(<IsometricTopicIllustration limit="nonexistent_limit" />);
    let figure = screen.getByTestId("isometric-topic-illustration");
    expect(figure.getAttribute("data-limit")).toBe("waiting_or_movement");
    expect(figure.textContent).toContain("Fast math stalls waiting for bytes");

    rerender(<IsometricTopicIllustration limit="" />);
    figure = screen.getByTestId("isometric-topic-illustration");
    expect(figure.getAttribute("data-limit")).toBe("waiting_or_movement");
  });

  it("supports topicTitle and compact rendering props", () => {
    render(
      <IsometricTopicIllustration
        limit="boundary_constraint"
        topicTitle="Safe Control & Verification"
        compact
      />
    );

    const figure = screen.getByTestId("isometric-topic-illustration");
    expect(figure.getAttribute("data-limit")).toBe("boundary_constraint");
    expect(figure.textContent).toContain("Safe Control & Verification");
    const svg = within(figure).getByRole("img");
    expect(svg.querySelector("title")?.textContent).toContain("Safe Control & Verification");
  });
});

describe("ConferenceCharts", () => {
  const sampleCourseLimits: Record<string, number> = {
    waiting_or_movement: 42,
    information: 37,
    feedback_or_delay: 28,
    sample_support: 31,
    boundary_constraint: 24,
    incentive_or_proxy_gap: 19,
  };

  const sampleFrontierLimits: Record<string, number> = {
    waiting_or_movement: 21,
    information: 18,
    feedback_or_delay: 14,
    sample_support: 16,
    boundary_constraint: 12,
    incentive_or_proxy_gap: 14,
  };

  const sampleMaturity: Record<string, number> = {
    deploying: 22,
    inflecting: 29,
    emerging: 18,
    bottlenecked: 15,
    maturing: 11,
  };

  const sampleTopics = Array.from({ length: 22 }, (_, i) => ({
    id: `topic-${i + 1}`,
    title: `Frontier Topic ${i + 1}`,
    subtopicCount: (i + 1) * 2,
  }));

  it("renders all 3 quantitative SVG charts with expected counts, labels, and top-20 topic ranking", () => {
    const { container } = render(
      <ConferenceCharts
        courseLimitCounts={sampleCourseLimits}
        frontierLimitCounts={sampleFrontierLimits}
        maturityCounts={sampleMaturity}
        topics={sampleTopics}
      />
    );

    // 1. 6-Fundamental-Limit Distribution Chart
    const limitChart = screen.getByTestId("chart-limit-distribution");
    expect(within(limitChart).getByRole("img").tagName.toLowerCase()).toBe("svg");
    expect(limitChart.textContent).toContain("Waiting & Movement");
    expect(limitChart.textContent).toContain("Information");
    expect(limitChart.textContent).toContain("Feedback & Delay");
    expect(limitChart.textContent).toContain("Sample Support");
    expect(limitChart.textContent).toContain("Boundary Constraint");
    expect(limitChart.textContent).toContain("Incentive & Proxy Gap");
    expect(limitChart.textContent).toContain("42");
    expect(limitChart.textContent).toContain("19");

    // 2. Frontier Maturity Stage Chart
    const maturityChart = screen.getByTestId("chart-maturity-distribution");
    expect(within(maturityChart).getByRole("img").tagName.toLowerCase()).toBe("svg");
    for (const stage of ["deploying", "inflecting", "emerging", "bottlenecked", "maturing"]) {
      expect(maturityChart.textContent).toContain(stage);
    }
    expect(maturityChart.textContent).toContain("29");
    expect(maturityChart.textContent).toContain("15");

    // 3. Top Topics Breadth Chart (ranked top 20)
    const breadthChart = screen.getByTestId("chart-topic-breadth");
    const breadthSvg = within(breadthChart).getByRole("img");
    expect(breadthSvg.tagName.toLowerCase()).toBe("svg");
    // Top topic (subtopicCount = 44) should be present; bottom 2 of 22 (counts 2 and 4) excluded
    expect(breadthChart.textContent).toContain("Frontier Topic 22");
    expect(breadthChart.textContent).toContain("44");
    expect(breadthChart.textContent).not.toContain("Frontier Topic 1:");
    const bars = breadthSvg.querySelectorAll("rect");
    expect(bars.length).toBe(20);

    // Zero banned marketing clichés across all charts
    expect(container.textContent ?? "").not.toMatch(BANNED_CLICHES);
  });
});
