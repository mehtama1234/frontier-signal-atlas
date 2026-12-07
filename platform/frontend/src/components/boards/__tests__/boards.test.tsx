import React from "react";
import "@testing-library/jest-dom/vitest";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import {
  WatchlistRulerBoard,
  type WatchlistObservationItem,
  type WatchlistSignalItem,
} from "../WatchlistRulerBoard";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

const SAMPLE_SIGNALS: WatchlistSignalItem[] = [
  {
    id: "sig-01",
    status: "watch",
    kpi: "Speculative decoding tok/step",
    cadence: "monthly",
  },
  {
    id: "sig-02",
    status: "on_track",
    kpi: "Verifier pass rate",
    cadence: "weekly",
  },
];

const SAMPLE_OBSERVATIONS: WatchlistObservationItem[] = [
  {
    id: "obs-1",
    signal_id: "sig-01",
    proposed_status: "confirmed",
    observed_value: 2.77,
    unit: "tok/step",
    evidence: "Measured on benchmark suite",
    review_status: "draft_awaiting_meaning_review",
    created_at: "2026-12-07T20:00:00Z",
  },
  {
    id: "obs-2",
    signal_id: "sig-01",
    proposed_status: "watching",
    observed_value: 2.1,
    unit: "tok/step",
    evidence: "Baseline check",
    review_status: "pending_review",
    created_at: "2026-12-07T19:00:00Z",
  },
  {
    id: "obs-3",
    signal_id: "sig-02",
    proposed_status: "inconclusive",
    observed_value: 14.2,
    unit: "%",
    evidence: "Mixed variance across runs",
    review_status: "pending_review",
    created_at: "2026-12-07T18:00:00Z",
  },
];

describe("WatchlistRulerBoard", () => {
  it("renders published != candidate boundary, scaled SVG ruler, directional strip, and signal pills", () => {
    const onSelectSignal = vi.fn();
    render(
      <WatchlistRulerBoard
        signals={SAMPLE_SIGNALS}
        observations={SAMPLE_OBSERVATIONS}
        selectedSignalId="sig-01"
        onSelectSignal={onSelectSignal}
      />
    );

    expect(
      screen.getByTestId("published-candidate-boundary")
    ).toHaveTextContent("Published ≠ Candidate");

    const ruler = screen.getByRole("img", {
      name: "Signal mark ruler: 2 published signals and 3 candidate observations",
    });
    expect(ruler).toBeInTheDocument();
    expect(ruler).toHaveTextContent("PUBLISHED");
    expect(ruler).toHaveTextContent("CANDIDATE");

    const filterGroup = screen.getByRole("group", {
      name: "Directional signal filter strip",
    });
    expect(filterGroup).toHaveTextContent("All");
    expect(filterGroup).toHaveTextContent("Watching");
    expect(filterGroup).toHaveTextContent("Confirmed");
    expect(filterGroup).toHaveTextContent("Falsified");
    expect(filterGroup).toHaveTextContent("Inconclusive");

    // Published status on sig-01 remains "watch" even with a "confirmed" candidate observation.
    const sig1Pill = screen.getByRole("button", { name: /sig-01/i });
    expect(sig1Pill).toHaveAttribute("aria-pressed", "true");
    expect(sig1Pill).toHaveTextContent("watch");
    expect(sig1Pill).toHaveTextContent("2 cand");
  });

  it("filters the ruler and shows an explicit empty-lane note when a direction has zero observations", () => {
    const onSelectSignal = vi.fn();
    render(
      <WatchlistRulerBoard
        signals={SAMPLE_SIGNALS}
        observations={SAMPLE_OBSERVATIONS}
        selectedSignalId="sig-01"
        onSelectSignal={onSelectSignal}
      />
    );

    const falsifiedBtn = screen.getByRole("button", { name: /Falsified/i });
    fireEvent.click(falsifiedBtn);
    expect(falsifiedBtn).toHaveAttribute("aria-pressed", "true");

    expect(
      screen.getByRole("img", {
        name: "Signal mark ruler: 2 published signals and 0 candidate observations",
      })
    ).toBeInTheDocument();

    expect(screen.getByRole("status")).toHaveTextContent(
      "No candidate observations match the falsified direction filter. Published signal statuses remain unchanged."
    );

    // Clicking the active direction filter again resets to "all".
    fireEvent.click(falsifiedBtn);
    expect(falsifiedBtn).toHaveAttribute("aria-pressed", "false");
    expect(
      screen.getByRole("img", {
        name: "Signal mark ruler: 2 published signals and 3 candidate observations",
      })
    ).toBeInTheDocument();
  });

  it("invokes onSelectSignal when clicking a signal pill", () => {
    const onSelectSignal = vi.fn();
    render(
      <WatchlistRulerBoard
        signals={SAMPLE_SIGNALS}
        observations={SAMPLE_OBSERVATIONS}
        selectedSignalId="sig-01"
        onSelectSignal={onSelectSignal}
      />
    );

    const sig2Pill = screen.getByRole("button", { name: /sig-02/i });
    expect(sig2Pill).toHaveAttribute("aria-pressed", "false");
    fireEvent.click(sig2Pill);

    expect(onSelectSignal).toHaveBeenCalledTimes(1);
    expect(onSelectSignal).toHaveBeenCalledWith("sig-02");
  });
});
