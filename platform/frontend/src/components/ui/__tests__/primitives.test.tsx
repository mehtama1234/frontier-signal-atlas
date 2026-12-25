import React from "react";
import "@testing-library/jest-dom/vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import {
  DigestPill,
  EvidenceClassBadge,
  RetryBanner,
  type EvidenceClass,
} from "../index";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

describe("EvidenceClassBadge", () => {
  const cases: Array<[EvidenceClass, string]> = [
    ["simulated", "Simulated"],
    ["local_measured_unattested", "Local Measured (Unattested)"],
    ["hardware_attested", "Hardware Attested"],
    ["operator_reported", "Operator Reported"],
    ["draft_awaiting_meaning_review", "Draft — awaiting human review"],
    ["unavailable", "Unavailable"],
  ];

  it.each(cases)(
    "renders distinct honest label for %s",
    (evidenceClass, expectedLabel) => {
      render(<EvidenceClassBadge evidenceClass={evidenceClass} />);
      const badge = screen.getByRole("status", {
        name: `Evidence class: ${expectedLabel}`,
      });
      expect(badge).toBeInTheDocument();
      expect(badge).toHaveTextContent(expectedLabel);
      expect(badge).toHaveAttribute("data-evidence-class", evidenceClass);
    }
  );
});

describe("DigestPill", () => {
  const fullDigest =
    "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855";

  it("renders truncated SHA-256 with accessible aria-label and copies on click", async () => {
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, "clipboard", {
      value: { writeText },
      configurable: true,
    });

    render(<DigestPill digest={fullDigest} />);

    const code = screen.getByLabelText(`Fingerprint: ${fullDigest}`);
    expect(code).toHaveTextContent("e3b0c442...52b855");

    const copyButton = screen.getByRole("button", {
      name: "Copy Fingerprint digest",
    });
    fireEvent.click(copyButton);

    await waitFor(() => {
      expect(writeText).toHaveBeenCalledWith(fullDigest);
    });
    expect(
      screen.getByRole("button", { name: "Fingerprint copied" })
    ).toBeInTheDocument();
  });

  it("renders optional inspect button and invokes onInspect with full digest", () => {
    const onInspect = vi.fn();
    render(<DigestPill digest={fullDigest} onInspect={onInspect} />);

    const inspectButton = screen.getByRole("button", {
      name: "Inspect digest",
    });
    fireEvent.click(inspectButton);

    expect(onInspect).toHaveBeenCalledTimes(1);
    expect(onInspect).toHaveBeenCalledWith(fullDigest);
  });

  it("omits inspect button when onInspect is not provided", () => {
    render(<DigestPill digest={fullDigest} />);
    expect(
      screen.queryByRole("button", { name: "Inspect digest" })
    ).not.toBeInTheDocument();
  });
});

describe("RetryBanner", () => {
  it("renders accessible alert banner and triggers onRetry when clicked", () => {
    const onRetry = vi.fn();
    render(
      <RetryBanner
        title="Sync failed"
        message="Backend returned HTTP 503."
        onRetry={onRetry}
      />
    );

    const alert = screen.getByRole("alert");
    expect(alert).toHaveTextContent("Sync failed");
    expect(alert).toHaveTextContent("Backend returned HTTP 503.");

    const retryButton = screen.getByRole("button", { name: "Retry" });
    expect(retryButton).toBeEnabled();
    fireEvent.click(retryButton);

    expect(onRetry).toHaveBeenCalledTimes(1);
  });

  it("disables retry button while retrying is true", () => {
    const onRetry = vi.fn();
    render(
      <RetryBanner
        message="Connection timed out."
        onRetry={onRetry}
        retrying={true}
      />
    );

    const retryButton = screen.getByRole("button", { name: "Retrying..." });
    expect(retryButton).toBeDisabled();
    expect(retryButton).toHaveAttribute("aria-busy", "true");

    fireEvent.click(retryButton);
    expect(onRetry).not.toHaveBeenCalled();
  });
});
