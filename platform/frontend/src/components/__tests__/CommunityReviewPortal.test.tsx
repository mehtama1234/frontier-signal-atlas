import React from "react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import CommunityReviewPortal from "../../app/community/CommunityReviewPortal";

describe("CommunityReviewPortal", () => {
  beforeEach(() => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockRejectedValue(new Error("Network offline in test"))
    );
  });

  afterEach(() => {
    cleanup();
    vi.unstubAllGlobals();
  });

  it("renders offline demo fallback, disproof feed, and 0/2 quorum review queue", async () => {
    render(<CommunityReviewPortal />);

    expect(await screen.findByTestId("community-offline-banner")).toBeTruthy();
    expect(screen.getByText(/Live Community Disproof Feed/i)).toBeTruthy();
    expect(screen.getByText(/Blind Human Review Queue/i)).toBeTruthy();

    const firstItem = screen.getByTestId("review-item-trend:attention-memory-movement-wall");
    expect(firstItem.textContent).toContain("Draft only (awaiting human sign-off)");
    expect(firstItem.textContent).toContain("0/2 majority agreement");
  });

  it("submits a new disproof pin and enforces 2-reviewer quorum gating with duplicate-vote protection", async () => {
    render(<CommunityReviewPortal />);
    await screen.findByTestId("community-offline-banner");

    // Submit a new disproof test
    fireEvent.change(screen.getByPlaceholderText(/attention-memory-movement-wall/i), {
      target: { value: "speculative-decoding-bounds" },
    });
    fireEvent.change(
      screen.getByPlaceholderText(/Concise title of disproof/i),
      { target: { value: "Draft model overhead exceeds verify savings at low accept rate" } }
    );
    fireEvent.change(
      screen.getByPlaceholderText(/Which claim or assumption/i),
      { target: { value: "Speculative decoding always accelerates decode." } }
    );
    fireEvent.change(
      screen.getByPlaceholderText(/Exact observable measurement/i),
      { target: { value: "At acceptance rate 0.25, wall-clock latency rose 18%." } }
    );
    fireEvent.change(
      screen.getByPlaceholderText(/https:\/\/example\.org/i),
      { target: { value: "https://example.org/spec-decode-bench" } }
    );
    fireEvent.change(
      screen.getByPlaceholderText(/64-char verified source fingerprint/i),
      { target: { value: "c".repeat(64) } }
    );
    fireEvent.change(
      screen.getByPlaceholderText(/handle or researcher ID/i),
      { target: { value: "researcher_kai" } }
    );

    fireEvent.click(screen.getByRole("button", { name: /Submit Disproof Pin/i }));
    expect(
      await screen.findByText(/Submitted disproof "Draft model overhead/i)
    ).toBeTruthy();

    // Test blind review quorum on seeded trend item
    const item = screen.getByTestId("review-item-trend:attention-memory-movement-wall");
    const rationaleInput = within(item).getByPlaceholderText(
      /Enter blind review rationale/i
    );
    const acceptBtn = within(item).getByRole("button", { name: /^Accept$/i });

    // 1st reviewer accepts -> 1/2 quorum, claims_allowed stays false
    fireEvent.change(rationaleInput, {
      target: { value: "Verified roofline calculation against primary source." },
    });
    fireEvent.click(acceptBtn);

    expect(item.textContent).toContain("1/2 majority agreement");
    expect(item.textContent).toContain("Draft only (awaiting human sign-off)");

    // Same reviewer attempts duplicate vote -> blocked
    fireEvent.change(rationaleInput, { target: { value: "Trying again." } });
    fireEvent.click(acceptBtn);
    expect(await screen.findByText(/Duplicate vote blocked/i)).toBeTruthy();
    expect(item.textContent).toContain("1/2 majority agreement");

    // 2nd distinct reviewer accepts -> 2/2 quorum, claims_allowed flips true
    const reviewerInput = screen.getByLabelText(/Active Reviewer ID/i);
    fireEvent.change(reviewerInput, { target: { value: "reviewer_2" } });
    fireEvent.change(rationaleInput, {
      target: { value: "Independent verification confirms boundary condition." },
    });
    fireEvent.click(acceptBtn);

    expect(item.textContent).toContain("2/2 majority agreement");
    expect(item.textContent).toContain("Approved for sharing");
  });
});
